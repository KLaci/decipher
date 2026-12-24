"""Adversary batch 3, claims N3 and N4 (sign values from distribution).

The model of tools/sign_predict.py (same evidence from its collect(), same naive Bayes, same
smoothing, same tie rule), rewritten with matrices so that the leave-one-out and its null can be
run many times. Section A checks it against the registered script.

Sections:
  A  check against tools/sign_predict.py on la and lb-cut:1
  B  Linear A: nulls with more permutations, frequency-stratified null, which signs are right
  C  Linear B cut to Linear A size, many seeds: spread, power, hit rate by frequency and series,
     and the outside check on signs kept out of the grid
  D  free choices: minimum uses, relation subsets, tokens, cross-axis evidence
  E  size curve on Linear B, ten seeds, with a fixed sign set
  F  Linear A at smaller sizes
  G  shuffled controls on both scripts, power of the vowel test with cross-axis evidence

Usage: python3 -I tools/adversary/b3_n34_signs.py [--sections ABCDEFG] [--lb-seeds 40] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import sign_predict as SP  # noqa: E402

NB = ("left", "right")
ALT = ("alt_i", "alt_f", "alt_m")


class Model:
    def __init__(self, words, min_uses=5):
        self.ev, self.uses = SP.collect(words)
        self.labels = {s: lab.cv(s) for s in self.uses if lab.cv(s)}
        self.signs = sorted(self.labels)
        self.gix = {s: i for i, s in enumerate(self.signs)}
        g = len(self.signs)
        self.classes = (sorted({v[0] for v in self.labels.values()}), sorted({v[1] for v in self.labels.values()}))
        self.lab = tuple(np.array([self.classes[ax].index(self.labels[s][ax]) for s in self.signs]) for ax in (0, 1))
        self.M = {}
        for rel in SP.RELS:
            m = np.zeros((g, g))
            for x, ctr in self.ev[rel].items():
                if x in self.gix:
                    for y, n in ctr.items():
                        if y in self.gix:
                            m[self.gix[x], self.gix[y]] = n
            self.M[rel] = m
        self.set_min(min_uses)

    def set_min(self, min_uses):
        self.targets = np.array([self.uses[s] >= min_uses for s in self.signs])

    def scores(self, labs, axis, rels=SP.RELS, cross=False):
        g = len(self.signs)
        k = len(self.classes[axis])
        la = labs[axis]
        one = np.eye(k)[la]
        cnt = one.sum(0)
        sc = np.log((cnt[None, :] - one + 0.5) / (g - 1 + 0.5 * k))
        idx = np.arange(g)
        for ax2 in [axis] + ([1 - axis] if cross else []):
            k2 = len(self.classes[ax2])
            l2 = labs[ax2]
            one2 = np.eye(k2)[l2]
            for rel in rels:
                m = self.M[rel]
                r = m @ one2            # contexts of each sign by class
                cc = one.T @ m          # per context sign, how often it meets each class
                t_all = np.repeat((one.T @ r)[None], g, 0)
                t_all[idx, la, :] -= r           # the hidden sign as a member of its class
                t_all[idx, :, l2] -= cc.T        # the hidden sign as a context
                tot = t_all.sum(2, keepdims=True)
                sc += np.einsum("gd,gcd->gc", r, np.log((t_all + 0.5) / (tot + 0.5 * k2)))
        return sc

    def ranks(self, labs, axis, **kw):
        sc = self.scores(labs, axis, **kw)
        la = labs[axis]
        true = sc[np.arange(len(la)), la]
        higher = (sc > true[:, None]).sum(1)
        ties = ((sc == true[:, None]) & (np.arange(sc.shape[1])[None, :] < la[:, None])).sum(1)
        return 1 + higher + ties

    def metrics(self, labs, axis, **kw):
        r = self.ranks(labs, axis, **kw)[self.targets]
        return float((r == 1).mean()), float((r <= 2).mean()), float((1 / r).mean()), len(r)

    def null(self, axis, perms, seed, strat=False, **kw):
        """The script's label permutation (same random stream), or one inside frequency strata of 7."""
        rng = random.Random(seed)
        g = len(self.signs)
        out = []
        order = sorted(range(g), key=lambda i: (-self.uses[self.signs[i]], self.signs[i]))
        strata = [order[i:i + 7] for i in range(0, g, 7)]
        if len(strata) > 1 and len(strata[-1]) < 4:
            strata[-2] += strata.pop()
        for _ in range(perms):
            if strat:
                perm = list(range(g))
                for st in strata:
                    sh = st[:]
                    rng.shuffle(sh)
                    for i, j in zip(st, sh):
                        perm[i] = j
            else:
                perm = list(range(g))
                rng.shuffle(perm)
            perm = np.array(perm)
            out.append(self.metrics((self.lab[0][perm], self.lab[1][perm]), axis, **kw))
        return out

    def outside(self, t, axis, rels=SP.RELS):
        g = len(self.signs)
        k = len(self.classes[axis])
        one = np.eye(k)[self.lab[axis]]
        sc = np.log((one.sum(0) + 0.5) / (g + 0.5 * k))
        for rel in rels:
            x = np.zeros(g)
            for y, n in self.ev[rel][t].items():
                if y in self.gix:
                    x[self.gix[y]] = n
            it = x @ one
            if it.sum() == 0:
                continue
            tab = one.T @ self.M[rel] @ one
            sc = sc + np.log((tab + 0.5) / (tab.sum(1, keepdims=True) + 0.5 * k)) @ it
        return self.classes[axis][int(np.argmax(sc))]


def types_of(spec):
    return list(lab.word_types(lab.select(spec), min_len=2))


def pval(real, null):
    return (1 + sum(1 for v in null if v >= real)) / (1 + len(null))


def expected(name):
    """Consonant series an out-of-grid sign should get: strict, and with its second sound allowed."""
    base = name.rstrip("0123456789")
    if base in ("A", "AU"):
        return {""}, {""}
    strict = {base[0]}
    lenient = set(strict)
    if len(base) == 3:
        lenient.add(base[1])
    if name in ("RA2", "TA2", "RO2"):
        lenient.add("J")
    return strict, lenient


def bin_of(n):
    return "5-9" if n < 10 else "10-19" if n < 20 else "20-39" if n < 40 else "40+"


def section_a(seed):
    print("== A. check against tools/sign_predict.py")
    for spec in ("la", "lb-cut:1"):
        types = types_of(spec)
        m = Model(types)
        ev, uses = SP.collect(types)
        labels = {s: lab.cv(s) for s in uses if lab.cv(s)}
        cba = (sorted({v[0] for v in labels.values()}), sorted({v[1] for v in labels.values()}))
        ref = SP.loo(labels, ev, uses, 5, cba)
        mine = {ax: m.metrics(m.lab, ax) for ax in (0, 1)}
        same = all(abs(ref[ax][i] - mine[ax][i]) < 1e-12 for ax in (0, 1) for i in range(4))
        nl = m.null(0, 200, seed)
        print(f"   {spec}: script consonant {ref[0][0]:.3f} vowel {ref[1][0]:.3f}; matrices consonant {mine[0][0]:.3f} "
              f"vowel {mine[1][0]:.3f}; identical {same}; consonant null (200, seed {seed}) mean "
              f"{np.mean([x[0] for x in nl]):.3f}, p {pval(mine[0][0], [x[0] for x in nl]):.4f}")
        if spec == "la":
            for t in ("PA3", "RA2", "TA2", "PU2"):
                print(f"   outside sign {t}: uses {uses[t]}, consonant {m.outside(t, 0) or '0'}, vowel {m.outside(t, 1)}")


def section_b(seed):
    print("== B. Linear A, registered settings, 1000 permutations per null")
    m = Model(types_of("la"))
    for axis, name in ((0, "consonant"), (1, "vowel")):
        real = m.metrics(m.lab, axis)
        for strat in (False, True):
            nl = m.null(axis, 1000, seed, strat=strat)
            print(f"   {name}, {'stratified' if strat else 'plain'} label null: top-1 {real[0]:.3f} (null {np.mean([x[0] for x in nl]):.3f}, "
                  f"p {pval(real[0], [x[0] for x in nl]):.4f}); top-2 {real[1]:.3f} (null {np.mean([x[1] for x in nl]):.3f}, "
                  f"p {pval(real[1], [x[1] for x in nl]):.4f}); MRR {real[2]:.3f} (p {pval(real[2], [x[2] for x in nl]):.4f})")
    for seed2 in (2, 3, 4, 5):
        nl = m.null(0, 200, seed2)
        print(f"   consonant top-1 p with 200 permutations, seed {seed2}: {pval(m.metrics(m.lab, 0)[0], [x[0] for x in nl]):.4f}")
    r = m.ranks(m.lab, 0)
    right = [s for i, s in enumerate(m.signs) if m.targets[i] and r[i] == 1]
    print("   consonant right for: " + " ".join(f"{s}({m.uses[s]})" for s in right))
    rv = m.ranks(m.lab, 1)
    print("   vowel right for: " + " ".join(f"{s}({m.uses[s]})" for i, s in enumerate(m.signs) if m.targets[i] and rv[i] == 1))
    by = defaultdict(lambda: [0, 0])
    for i, s in enumerate(m.signs):
        if m.targets[i]:
            by[m.labels[s][0] or "0"][1] += 1
            by[m.labels[s][0] or "0"][0] += int(r[i] == 1)
    print("   by series (right/signs): " + " ".join(f"{c}:{a}/{b}" for c, (a, b) in sorted(by.items())))
    byb = defaultdict(lambda: [0, 0])
    for i, s in enumerate(m.signs):
        if m.targets[i]:
            byb[bin_of(m.uses[s])][1] += 1
            byb[bin_of(m.uses[s])][0] += int(r[i] == 1)
    print("   by uses (right/signs): " + " ".join(f"{b}:{x}/{y}" for b, (x, y) in byb.items()))
    for half in ("la-explore", "la-confirm"):
        mh = Model(types_of(half))
        print(f"   {half}: consonant top-1 {mh.metrics(mh.lab, 0)[0]:.3f} on {mh.metrics(mh.lab, 0)[3]} signs, vowel {mh.metrics(mh.lab, 1)[0]:.3f}")
    for kind in ("shuf", "mix", "syn"):
        vals = []
        for s in (1, 2, 3, 4, 5):
            mk = Model(types_of(f"{kind}:{s}"))
            vals.append((mk.metrics(mk.lab, 0)[0], mk.metrics(mk.lab, 1)[0]))
        print(f"   control {kind}, seeds 1..5: consonant top-1 " + " ".join(f"{v[0]:.3f}" for v in vals)
              + "; vowel " + " ".join(f"{v[1]:.3f}" for v in vals))


def section_c(seed, n_seeds):
    print(f"== C. Linear B cut to Linear A size, seeds 1..{n_seeds}, 100 permutations each")
    la_c = Model(types_of("la")).metrics(Model(types_of("la")).lab, 0)[0]
    c1, v1, pc, pv, c2 = [], [], [], [], []
    byb, bys = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    out_n = out_strict = out_len = 0
    out_rows = Counter()
    for s in range(1, n_seeds + 1):
        m = Model(types_of(f"lb-cut:{s}"))
        rc, rv = m.metrics(m.lab, 0), m.metrics(m.lab, 1)
        c1.append(rc[0])
        c2.append(rc[1])
        v1.append(rv[0])
        pc.append(pval(rc[0], [x[0] for x in m.null(0, 100, seed)]))
        pv.append(pval(rv[0], [x[0] for x in m.null(1, 100, seed)]))
        r = m.ranks(m.lab, 0)
        for i, sg in enumerate(m.signs):
            if m.targets[i]:
                for d, key in ((byb, bin_of(m.uses[sg])), (bys, m.labels[sg][0] or "0")):
                    d[key][1] += 1
                    d[key][0] += int(r[i] == 1)
        for t in m.uses:
            if t in C.EXTRA and m.uses[t] >= 5:
                strict, lenient = expected(t)
                got = m.outside(t, 0)
                out_n += 1
                out_strict += int(got in strict)
                out_len += int(got in lenient)
                out_rows[(t, got in strict)] += 1
    c1, v1, pc, pv = np.array(c1), np.array(v1), np.array(pc), np.array(pv)
    print(f"   consonant top-1 min / median / mean / max: {c1.min():.3f} / {np.median(c1):.3f} / {c1.mean():.3f} / {c1.max():.3f}; "
          f"top-2 mean {np.mean(c2):.3f}; seeds at or below the Linear A value {la_c:.3f}: {int((c1 <= la_c + 1e-9).sum())}; "
          f"p < 0.05 in {int((pc < 0.05).sum())}, p < 0.02 in {int((pc < 0.02).sum())}")
    print(f"   vowel top-1 min / median / mean / max: {v1.min():.3f} / {np.median(v1):.3f} / {v1.mean():.3f} / {v1.max():.3f}; "
          f"p < 0.05 in {int((pv < 0.05).sum())} of {n_seeds}")
    print("   consonant hit rate by uses, pooled: " + " ".join(f"{b}:{x}/{y}={x / y:.2f}" for b, (x, y) in sorted(byb.items())))
    print("   consonant hit rate by series, pooled: " + " ".join(f"{c}:{x}/{y}={x / y:.2f}" for c, (x, y) in sorted(bys.items())))
    tot = sum(y for _, y in bys.values())
    hit = sum(x for x, _ in bys.values())
    for drop in (("0",), ("J", "W"), ("0", "J", "W")):
        x = sum(v[0] for c, v in bys.items() if c not in drop)
        y = sum(v[1] for c, v in bys.items() if c not in drop)
        print(f"   pooled hit rate without series {'+'.join(drop)}: {x}/{y} = {x / y:.3f} (all series {hit}/{tot} = {hit / tot:.3f})")
    print(f"   outside check in Linear B at this size: {out_n} out-of-grid signs with a known value and 5+ uses over all seeds; "
          f"strict right {out_strict} ({out_strict / max(out_n, 1):.2f}), lenient right {out_len} ({out_len / max(out_n, 1):.2f})")
    names = sorted({t for t, _ in out_rows})
    print("   per sign (right/times seen): " + " ".join(f"{t}:{out_rows[(t, True)]}/{out_rows[(t, True)] + out_rows[(t, False)]}" for t in names))
    rate = out_strict / max(out_n, 1)
    print(f"   chance that four such signs are all wrong at that rate: {(1 - rate) ** 4:.2f}")


def variants():
    return [("registered", dict(), 5, False), ("min uses 3", dict(), 3, False), ("min uses 10", dict(), 10, False),
            ("neighbours only", dict(rels=NB), 5, False), ("alternations only", dict(rels=ALT), 5, False),
            ("mates only", dict(rels=("mate",)), 5, False), ("no mates", dict(rels=NB + ALT), 5, False),
            ("cross-axis added", dict(cross=True), 5, False), ("neighbours, cross-axis", dict(rels=NB, cross=True), 5, False),
            ("tokens", dict(), 5, True)]


def section_d(seed):
    print("== D. free choices: Linear A value with p (500 permutations), Linear B cuts 1..10 mean (consonant; vowel)")
    la_recs = lab.select("la")
    la_types = list(lab.word_types(la_recs, min_len=2))
    la_tokens = [w for _, _, w in C.words(la_recs, clean=True, min_len=2)]
    lbs = []
    for s in range(1, 11):
        recs = lab.select(f"lb-cut:{s}")
        lbs.append((list(lab.word_types(recs, min_len=2)), [w for _, _, w in C.words(recs, clean=True, min_len=2)]))
    for name, kw, mu, tok in variants():
        m = Model(la_tokens if tok else la_types, mu)
        cells = []
        for axis in (0, 1):
            real = m.metrics(m.lab, axis, **kw)
            nl = [x[0] for x in m.null(axis, 500, seed, **kw)]
            cells.append(f"{real[0]:.3f} on {real[3]} (null {np.mean(nl):.3f}, p {pval(real[0], nl):.4f})")
        lc, lv = [], []
        for ty, tk in lbs:
            mb = Model(tk if tok else ty, mu)
            lc.append(mb.metrics(mb.lab, 0, **kw)[0])
            lv.append(mb.metrics(mb.lab, 1, **kw)[0])
        print(f"   {name:24s} LA consonant {cells[0]}; vowel {cells[1]} | LB consonant {np.mean(lc):.3f} "
              f"({min(lc):.3f} to {max(lc):.3f}); vowel {np.mean(lv):.3f}")


def section_e(seed):
    print("== E. size curve on Linear B, seeds 1..10 (cuts of one seed are nested)")
    sizes = (400, 810, 1600, 3200, 6400)
    acc = {n: defaultdict(list) for n in sizes}
    for s in range(1, 11):
        fixed = None
        for n in sizes:
            m = Model(types_of(f"lb-size:{n}:{s}"))
            rc = m.ranks(m.lab, 0)
            if fixed is None:
                fixed = {sg for i, sg in enumerate(m.signs) if m.targets[i]}
            sel = np.array([sg in fixed for sg in m.signs])
            a = acc[n]
            a["c1"].append(float((rc[m.targets] == 1).mean()))
            a["c2"].append(float((rc[m.targets] <= 2).mean()))
            a["v1"].append(m.metrics(m.lab, 1)[0])
            a["cx"].append(m.metrics(m.lab, 0, cross=True)[0])
            a["vx"].append(m.metrics(m.lab, 1, cross=True)[0])
            a["fix"].append(float((rc[sel] == 1).mean()))
            a["n"].append(int(m.targets.sum()))
            a["nb"].append(m.metrics(m.lab, 0, rels=NB)[0])
    for n in sizes:
        a = acc[n]
        print(f"   {n:5d} words: signs {np.mean(a['n']):.1f}; consonant top-1 mean {np.mean(a['c1']):.3f} ({min(a['c1']):.3f} to {max(a['c1']):.3f}), "
              f"sd {np.std(a['c1'], ddof=1):.3f}; top-2 {np.mean(a['c2']):.3f}; fixed sign set {np.mean(a['fix']):.3f}; "
              f"cross-axis {np.mean(a['cx']):.3f}; neighbours only {np.mean(a['nb']):.3f}; vowel top-1 {np.mean(a['v1']):.3f} "
              f"({min(a['v1']):.3f} to {max(a['v1']):.3f}); vowel cross-axis {np.mean(a['vx']):.3f}")
        print(f"         seeds 1 and 2 (the registered pair): consonant {a['c1'][0]:.3f} {a['c1'][1]:.3f}")
    m = Model(types_of("lb"))
    print(f"   all of Linear B: consonant top-1 {m.metrics(m.lab, 0)[0]:.3f}, top-2 {m.metrics(m.lab, 0)[1]:.3f}, cross-axis "
          f"{m.metrics(m.lab, 0, cross=True)[0]:.3f}; vowel {m.metrics(m.lab, 1)[0]:.3f}, cross-axis {m.metrics(m.lab, 1, cross=True)[0]:.3f}")
    r = m.ranks(m.lab, 0)
    by = defaultdict(lambda: [0, 0])
    for i, sg in enumerate(m.signs):
        if m.targets[i]:
            by[m.labels[sg][0] or "0"][1] += 1
            by[m.labels[sg][0] or "0"][0] += int(r[i] == 1)
    print("   all of Linear B, by series (right/signs): " + " ".join(f"{c}:{a}/{b}" for c, (a, b) in sorted(by.items())))


def section_f():
    print("== F. Linear A at smaller sizes (random documents up to n clean words, seeds 1..10)")
    la = C.load("open")
    for n in (200, 400, 600):
        vals, cnt = [], []
        for s in range(1, 11):
            m = Model(list(lab.word_types(lab.lb_cut(la, s, target=n), min_len=2)))
            if m.targets.sum():
                vals.append(m.metrics(m.lab, 0)[0])
                cnt.append(int(m.targets.sum()))
        print(f"   {n} words: consonant top-1 mean {np.mean(vals):.3f} ({min(vals):.3f} to {max(vals):.3f}) on {np.mean(cnt):.1f} signs")
    m = Model(list(lab.word_types(la, min_len=2)))
    print(f"   810 words (all): {m.metrics(m.lab, 0)[0]:.3f} on {int(m.targets.sum())} signs")


def section_g(seed):
    print("== G. shuffled controls, and power of the vowel test with cross-axis evidence")
    la = Model(types_of("la"))
    la_c = la.metrics(la.lab, 0)[0]
    vals, vv = [], []
    for s in range(1, 21):
        m = Model(types_of(f"shuf:{s}"))
        vals.append(m.metrics(m.lab, 0)[0])
        vv.append(m.metrics(m.lab, 1)[0])
    print(f"   Linear A with the signs shuffled inside each word, seeds 1..20: consonant top-1 mean {np.mean(vals):.3f} "
          f"({min(vals):.3f} to {max(vals):.3f}); at or above the real {la_c:.3f} in {sum(1 for v in vals if v >= la_c - 1e-9)} of 20; "
          f"vowel mean {np.mean(vv):.3f}")
    vals = []
    for s in range(1, 21):
        m = Model(types_of(f"mix:{s}"))
        vals.append(m.metrics(m.lab, 0)[0])
    print(f"   Linear A with all signs redealt, seeds 1..20: consonant top-1 mean {np.mean(vals):.3f} ({min(vals):.3f} to {max(vals):.3f}); "
          f"at or above the real value in {sum(1 for v in vals if v >= la_c - 1e-9)} of 20")
    rows = defaultdict(list)
    for s in range(1, 11):
        recs = lab.select(f"lb-cut:{s}")
        for key, rr in (("real", recs), ("shuffled", lab.shuffled_within(recs, s)), ("redealt", lab.redealt(recs, s))):
            m = Model(list(lab.word_types(rr, min_len=2)))
            rows[key].append((m.metrics(m.lab, 0)[0], m.metrics(m.lab, 1)[0], m.metrics(m.lab, 0, rels=("mate",))[0]))
    for key, v in rows.items():
        print(f"   Linear B cuts 1..10, {key}: consonant top-1 mean {np.mean([x[0] for x in v]):.3f} "
              f"({min(x[0] for x in v):.3f} to {max(x[0] for x in v):.3f}); mates only {np.mean([x[2] for x in v]):.3f}; "
              f"vowel {np.mean([x[1] for x in v]):.3f}")
    ps, vals = [], []
    for s in range(1, 11):
        m = Model(types_of(f"lb-cut:{s}"))
        real = m.metrics(m.lab, 1, cross=True)[0]
        vals.append(real)
        ps.append(pval(real, [x[0] for x in m.null(1, 100, seed, cross=True)]))
    print(f"   vowel with cross-axis evidence, Linear B cuts 1..10: top-1 {min(vals):.3f} to {max(vals):.3f}, p < 0.05 in "
          f"{sum(1 for q in ps if q < 0.05)} of 10, p < 0.02 in {sum(1 for q in ps if q < 0.02)}")
    nl = [x[0] for x in la.null(1, 1000, seed, cross=True)]
    real = la.metrics(la.lab, 1, cross=True)[0]
    print(f"   vowel with cross-axis evidence, Linear A: top-1 {real:.3f} (null {np.mean(nl):.3f}, p {pval(real, nl):.4f}, 1000 permutations)")
    for t in ("PA3", "RA2", "TA2", "PU2"):
        print(f"   outside sign {t} with cross-axis evidence is not scored; neighbours only gives consonant "
              f"{la.outside(t, 0, rels=NB) or '0'}, mates only {la.outside(t, 0, rels=('mate',)) or '0'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", default="ABCDEFG")
    ap.add_argument("--lb-seeds", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    if "A" in a.sections:
        section_a(a.seed)
    if "B" in a.sections:
        section_b(a.seed)
    if "C" in a.sections:
        section_c(a.seed, a.lb_seeds)
    if "D" in a.sections:
        section_d(a.seed)
    if "E" in a.sections:
        section_e(a.seed)
    if "F" in a.sections:
        section_f()
    if "G" in a.sections:
        section_g(a.seed)


if __name__ == "__main__":
    main()

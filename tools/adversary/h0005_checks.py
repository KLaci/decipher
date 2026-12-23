"""Adversary checks for H0005, H0006 and H0007 (positional statistics of affix_stats.py).

Usage: python3 -I tools/adversary/h0005_checks.py <part> [--corpus la] [--perms 2000] [--seed 1]
Parts:
  ranks     H0005 under every listed and unlisted choice: where A, RE, RO, TE, TI, NE rank
  split     H0006 and H0007 taken apart: final against penultimate, E against O, each series,
            and the two classes crossed
  freedom   the class choices given to the null as well: best of all vowel pairs, best of all
            sets of four consonant series; and label permutation among signs
  signs     per-sign final excess: which signs carry H0005, H0006 and H0007 together
  dedupe    word types that differ in one sign are treated as one word (each family weighs 1)
"""
import argparse
import itertools
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

NRST = ("N", "R", "S", "T")


def shuffle_types(types, rng):
    out = []
    for w in types:
        s = list(w)
        rng.shuffle(s)
        out.append(tuple(s))
    return out


def counts(types, weights=None):
    """first, last, penultimate, total use of every sign."""
    first, last, pen, total = Counter(), Counter(), Counter(), Counter()
    for w in types:
        k = weights[w] if weights else 1
        first[w[0]] += k
        last[w[-1]] += k
        pen[w[-2]] += k
        for s in w:
            total[s] += k
    return first, last, pen, total


def null_counts(types, perms, rng, weights=None):
    nf, nl, npn = defaultdict(list), defaultdict(list), defaultdict(list)
    signs = sorted({s for w in types for s in w})
    for _ in range(perms):
        f, l, p, _ = counts(shuffle_types(types, rng), None) if not weights else counts_w(types, rng, weights)
        for s in signs:
            nf[s].append(f[s])
            nl[s].append(l[s])
            npn[s].append(p[s])
    return signs, {s: np.array(v, dtype=float) for s, v in nf.items()}, {s: np.array(v, dtype=float) for s, v in nl.items()}, \
        {s: np.array(v, dtype=float) for s, v in npn.items()}


def counts_w(types, rng, weights):
    first, last, pen, total = Counter(), Counter(), Counter(), Counter()
    for w in types:
        s = list(w)
        rng.shuffle(s)
        k = weights[w]
        first[s[0]] += k
        last[s[-1]] += k
        pen[s[-2]] += k
    return first, last, pen, total


def rank_table(real, null, total, min_uses):
    rows = []
    for s, n in total.items():
        if n < min_uses:
            continue
        arr = null[s]
        sd = arr.std(ddof=1)
        z = (real[s] - arr.mean()) / sd if sd > 0 else 0.0
        p = (1 + int((arr >= real[s]).sum())) / (1 + len(arr))
        ratio = real[s] / arr.mean() if arr.mean() > 0 else 0.0
        rows.append({"s": s, "z": z, "p": p, "ratio": ratio, "share": real[s] / n, "n": n, "c": real[s]})
    return rows


def rank_of(rows, key, sign):
    order = sorted(rows, key=lambda r: -r[key])
    for i, r in enumerate(order, 1):
        if r["s"] == sign:
            return i
    return None


def describe(types, perms, rng, weights=None, min_uses=5):
    first, last, pen, total = counts(types, weights)
    signs, nf, nl, _ = null_counts(types, perms, rng, weights)
    ri = rank_table(first, nf, total, min_uses)
    rl = rank_table(last, nl, total, min_uses)
    out = [f"{len(ri)} signs"]
    for key in ("z", "share"):
        a = rank_of(ri, key, "A")
        fin = {s: rank_of(rl, key, s) for s in ("RE", "RO", "TE", "TI", "NE")}
        pa = next((r["p"] for r in ri if r["s"] == "A"), None)
        ok_a = a is not None and a <= 2 and (key != "z" or pa < 0.01)
        n_top6 = sum(1 for s in ("RE", "RO", "TE") if fin[s] is not None and fin[s] <= 6
                     and next(r["p"] for r in rl if r["s"] == s) < 0.05)
        out.append(f"by {key}: A initial rank {a}; final ranks RE {fin['RE']}, RO {fin['RO']}, TE {fin['TE']}, TI {fin['TI']}, NE {fin['NE']}; "
                   f"prediction {'met' if ok_a and n_top6 >= 2 else 'NOT met'} ({n_top6} of RE RO TE in top six with p<0.05)")
    top_f = [r["s"] for r in sorted(rl, key=lambda r: -r["z"])[:7]]
    out.append("top seven final by z: " + " ".join(top_f))
    return " | ".join(out)


def class_stat(cnt, pred):
    return sum(n for s, n in cnt.items() if G.cv(s) and pred(G.cv(s)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-len", type=int, default=3)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    rng = random.Random(a.seed)

    def types_of(records, min_len=3, strict=False):
        tc = lab.word_types(records, min_len=min_len, strict=strict)
        return sorted(tc), tc

    if a.part == "ranks":
        t, tc = types_of(recs)
        print(f"registered (types of 3+, 5+ uses) [{len(t)} types]: {describe(t, a.perms, rng)}")
        for min_uses in (1, 3, 10, 20):
            print(f"signs with {min_uses}+ uses [unlisted]: {describe(t, a.perms, rng, min_uses=min_uses)}")
        t2, tc2 = types_of(recs, min_len=2)
        print(f"types of 2+ signs [{len(t2)} types]: {describe(t2, a.perms, rng)}")
        t4, tc4 = types_of(recs, min_len=4)
        print(f"types of 4+ signs [unlisted] [{len(t4)} types]: {describe(t4, a.perms, rng)}")
        print(f"tokens, 3+ signs [{sum(tc.values())} tokens]: {describe(t, a.perms, rng, weights=tc)}")
        print(f"tokens, 2+ signs [{sum(tc2.values())} tokens]: {describe(t2, a.perms, rng, weights=tc2)}")
        ts, _ = types_of(recs, strict=True)
        print(f"undotted only [unlisted] [{len(ts)} types]: {describe(ts, a.perms, rng)}")
        tl = [w for w in t if len(w) <= 8]
        print(f"without the two words of 16 and 19 signs [unlisted] [{len(tl)} types]: {describe(tl, a.perms, rng)}")
        for label, kw in (("half explore", None), ("half confirm", None), ("Haghia Triada only", {"site": "Haghia Triada"}),
                          ("without Haghia Triada", {"not_site": "Haghia Triada"}), ("tablets only", {"cls": "tablet"}),
                          ("without tablets", {"not_cls": "tablet"})):
            sub = [r for r in recs if r.get("half") == label.split()[1]] if kw is None else G.filter_records(recs, **kw)
            tx, _ = types_of(sub)
            print(f"{label} [unlisted] [{len(tx)} types]: {describe(tx, a.perms, rng)}")

    elif a.part == "split":
        for label, sub, min_len in (("registered, 3+ signs", recs, 3), ("2+ signs", recs, 2), ("4+ signs", recs, 4),
                                    ("half explore", [r for r in recs if r.get("half") == "explore"], 3),
                                    ("half confirm", [r for r in recs if r.get("half") == "confirm"], 3),
                                    ("Haghia Triada only", G.filter_records(recs, site="Haghia Triada"), 3),
                                    ("without Haghia Triada", G.filter_records(recs, not_site="Haghia Triada"), 3),
                                    ("tablets only", G.filter_records(recs, cls="tablet"), 3),
                                    ("without tablets", G.filter_records(recs, not_cls="tablet"), 3)):
            t, tc = types_of(sub, min_len=min_len)
            if len(t) < 40:
                continue
            first, last, pen, total = counts(t)
            tests = {
                "H0006 E/O in the last two": lambda f, l, p: class_stat(l, lambda cv: cv[1] in "EO") + class_stat(p, lambda cv: cv[1] in "EO"),
                "  E/O final": lambda f, l, p: class_stat(l, lambda cv: cv[1] in "EO"),
                "  E/O penultimate": lambda f, l, p: class_stat(p, lambda cv: cv[1] in "EO"),
                "  E in the last two": lambda f, l, p: class_stat(l, lambda cv: cv[1] == "E") + class_stat(p, lambda cv: cv[1] == "E"),
                "  O in the last two": lambda f, l, p: class_stat(l, lambda cv: cv[1] == "O") + class_stat(p, lambda cv: cv[1] == "O"),
                "  E final": lambda f, l, p: class_stat(l, lambda cv: cv[1] == "E"),
                "  O final": lambda f, l, p: class_stat(l, lambda cv: cv[1] == "O"),
                "  E penultimate": lambda f, l, p: class_stat(p, lambda cv: cv[1] == "E"),
                "  O penultimate": lambda f, l, p: class_stat(p, lambda cv: cv[1] == "O"),
                "  E/O final, consonant not N R S T": lambda f, l, p: class_stat(l, lambda cv: cv[1] in "EO" and cv[0] not in NRST),
                "H0007 N/R/S/T final": lambda f, l, p: class_stat(l, lambda cv: cv[0] in NRST),
                "  N final": lambda f, l, p: class_stat(l, lambda cv: cv[0] == "N"),
                "  R final": lambda f, l, p: class_stat(l, lambda cv: cv[0] == "R"),
                "  S final": lambda f, l, p: class_stat(l, lambda cv: cv[0] == "S"),
                "  T final": lambda f, l, p: class_stat(l, lambda cv: cv[0] == "T"),
                "  N/R/S/T final, vowel E or O": lambda f, l, p: class_stat(l, lambda cv: cv[0] in NRST and cv[1] in "EO"),
                "  N/R/S/T final, vowel A I U": lambda f, l, p: class_stat(l, lambda cv: cv[0] in NRST and cv[1] not in "EO"),
                "  N/R/S/T final without RE TE NE": lambda f, l, p: sum(n for s, n in l.items() if G.cv(s) and G.cv(s)[0] in NRST and s not in ("RE", "TE", "NE")),
                "  other consonants final, vowel A I U": lambda f, l, p: class_stat(l, lambda cv: cv[0] not in NRST and cv[1] not in "EO"),
            }
            real = {k: fn(first, last, pen) for k, fn in tests.items()}
            null = defaultdict(list)
            for _ in range(a.perms):
                f2, l2, p2, _ = counts(shuffle_types(t, rng))
                for k, fn in tests.items():
                    null[k].append(fn(f2, l2, p2))
            print(f"== {label} [{len(t)} types]")
            for k in tests:
                arr = np.array(null[k], dtype=float)
                sd = arr.std(ddof=1)
                z = (real[k] - arr.mean()) / sd if sd else 0.0
                p = (1 + int((arr >= real[k]).sum())) / (1 + len(arr))
                print(f"   {k}: {real[k]} (shuffled mean {arr.mean():.1f}, z {z:+.2f}, p {p:.4f})")

    elif a.part == "freedom":
        t, tc = types_of(recs, min_len=a.min_len)
        first, last, pen, total = counts(t)
        rows = sorted({G.cv(s)[0] for s in total if G.cv(s)})
        vows = sorted({G.cv(s)[1] for s in total if G.cv(s)})
        ri = {c: i for i, c in enumerate(rows)}
        vi = {v: i for i, v in enumerate(vows)}

        def vec_cons(l):
            v = np.zeros(len(rows))
            for s, n in l.items():
                if G.cv(s):
                    v[ri[G.cv(s)[0]]] += n
            return v

        def vec_vow2(l, p):
            v = np.zeros(len(vows))
            for cnt in (l, p):
                for s, n in cnt.items():
                    if G.cv(s):
                        v[vi[G.cv(s)[1]]] += n
            return v
        real_c, real_v = vec_cons(last), vec_vow2(last, pen)
        nc, nv = [], []
        for _ in range(a.perms):
            f2, l2, p2, _ = counts(shuffle_types(t, rng))
            nc.append(vec_cons(l2))
            nv.append(vec_vow2(l2, p2))
        nc, nv = np.array(nc), np.array(nv)
        for label, names, real, null, size, target in (
                ("H0007: sets of four consonant series, final position", rows, real_c, nc, 4, NRST),
                ("H0006: pairs of vowels, last two positions", vows, real_v, nv, 2, ("E", "O"))):
            subsets = list(itertools.combinations(range(len(names)), size))
            ind = np.zeros((len(subsets), len(names)))
            for k, sub in enumerate(subsets):
                ind[k, list(sub)] = 1
            null_s = null @ ind.T
            mean, sd = null_s.mean(axis=0), null_s.std(axis=0, ddof=1)
            sd[sd == 0] = 1
            z_real = (real @ ind.T - mean) / sd
            z_null = (null_s - mean) / sd
            tgt = subsets.index(tuple(sorted(names.index(x) for x in target)))
            order = np.argsort(-z_real)
            rank = int(np.where(order == tgt)[0][0]) + 1
            p_best = (1 + int((z_null.max(axis=1) >= z_real[tgt]).sum())) / (1 + a.perms)
            print(f"{label}: {len(subsets)} sets; the registered set has z {z_real[tgt]:+.2f}, rank {rank} of {len(subsets)}; "
                  f"best sets: " + ", ".join("".join((names[i] or "0") + " " for i in subsets[k]).strip() + f" ({z_real[k]:+.2f})" for k in order[:5])
                  + f"; p against the best set of each shuffle {p_best:.4f} (null best z mean {z_null.max(axis=1).mean():.2f}, max {z_null.max():.2f})")
        # label permutation among signs: is it the class, or a few signs
        g = G.Grid(t, "plain")
        tot, fst, lst = G.sign_profile(t, g)
        penv = np.zeros(g.n)
        for w in t:
            if w[-2] in g.ix:
                penv[g.ix[w[-2]]] += 1
        nrng = np.random.default_rng(a.seed)
        signs_null = {s: None for s in g.signs}
        # expected final count per sign under the within-word shuffle: each slot of a word is equally likely
        exp_last, exp_last2 = np.zeros(g.n), np.zeros(g.n)
        for w in t:
            for s in w:
                if s in g.ix:
                    exp_last[g.ix[s]] += 1 / len(w)
                    exp_last2[g.ix[s]] += 2 / len(w)
        is_nrst = np.isin(g.cons, [g.cnames.index(c) for c in NRST if c in g.cnames])
        is_eo = np.isin(g.vow, [g.vnames.index(v) for v in "EO" if v in g.vnames])
        for label, mask, obs, exp in (("H0007 N/R/S/T final", is_nrst, lst, exp_last),
                                      ("H0006 E/O in the last two", is_eo, lst + penv, exp_last2),
                                      ("3b E/O final", is_eo, lst, exp_last)):
            excess = obs - exp
            real = excess[mask].sum()
            ratio_real = obs[mask].sum() / exp[mask].sum()
            null_e, null_r = [], []
            for _ in range(20000):
                perm = nrng.permutation(g.n)
                m2 = mask[perm]
                null_e.append(excess[m2].sum())
                null_r.append(obs[m2].sum() / exp[m2].sum())
            null_e, null_r = np.array(null_e), np.array(null_r)
            print(f"{label}, labels permuted among the {g.n} grid signs ({int(mask.sum())} signs in the class): excess over the shuffle expectation "
                  f"{real:+.1f}, random classes of the same size mean {null_e.mean():+.1f}, p {(1 + int((null_e >= real).sum())) / (1 + len(null_e)):.4f}; "
                  f"observed/expected {ratio_real:.2f}, p {(1 + int((null_r >= ratio_real).sum())) / (1 + len(null_r)):.4f}")
        # the same with labels moved only by whole series or whole columns
        for label, groups, target, obs, exp in (("H0007 by whole series", g.cons, [g.cnames.index(c) for c in NRST], lst, exp_last),
                                                ("H0006 by whole vowel columns", g.vow, [g.vnames.index(v) for v in "EO"], lst + penv, exp_last2)):
            ids = sorted(set(groups.tolist()))
            ratios = []
            for sub in itertools.combinations(ids, len(target)):
                m2 = np.isin(groups, sub)
                ratios.append((obs[m2].sum() / exp[m2].sum(), sub))
            real_ratio = obs[np.isin(groups, target)].sum() / exp[np.isin(groups, target)].sum()
            rank = 1 + sum(1 for r, _ in ratios if r > real_ratio)
            print(f"{label}: observed/expected {real_ratio:.2f}, rank {rank} of {len(ratios)} sets of the same number of classes")

    elif a.part == "signs":
        t, tc = types_of(recs, min_len=a.min_len)
        first, last, pen, total = counts(t)
        signs, nf, nl, npn = null_counts(t, a.perms, rng)
        rows = []
        for s in signs:
            cvs = G.cv(s)
            if not cvs:
                continue
            rows.append((last[s] - nl[s].mean(), s, last[s], nl[s].mean(), cvs[0] in NRST, cvs[1] in "EO"))
        rows.sort(reverse=True)
        tot_nrst = sum(r[0] for r in rows if r[4])
        tot_eo = sum(r[0] for r in rows if r[5])
        both = sum(r[0] for r in rows if r[4] and r[5])
        print(f"final-position excess over the shuffle: N/R/S/T signs {tot_nrst:+.1f}, E/O signs {tot_eo:+.1f}, signs in both classes {both:+.1f}; "
              f"N/R/S/T with A I U {tot_nrst - both:+.1f}; E/O with other consonants {tot_eo - both:+.1f}")
        print("largest final excesses:", ", ".join(f"{s} {e:+.1f} ({c} against {m:.1f})" for e, s, c, m, _, _ in rows[:10]))
        print("largest final deficits:", ", ".join(f"{s} {e:+.1f} ({c} against {m:.1f})" for e, s, c, m, _, _ in rows[-8:]))
        top3 = sum(e for e, s, *_ in rows if s in ("RE", "TE", "NE"))
        print(f"RE, TE and NE together: {top3:+.1f} of the N/R/S/T excess {tot_nrst:+.1f} and of the E/O final excess {tot_eo:+.1f}")
        n_pos_nrst = sum(1 for r in rows if r[4] and r[0] > 0)
        n_nrst = sum(1 for r in rows if r[4])
        n_pos_eo = sum(1 for r in rows if r[5] and r[0] > 0)
        n_eo = sum(1 for r in rows if r[5])
        n_pos_all = sum(1 for r in rows if r[0] > 0)
        print(f"signs with a positive final excess: N/R/S/T {n_pos_nrst} of {n_nrst}; E/O {n_pos_eo} of {n_eo}; all grid signs {n_pos_all} of {len(rows)}")

    elif a.part == "dedupe":
        t, tc = types_of(recs, min_len=a.min_len)
        parent = {w: w for w in t}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        index = defaultdict(list)
        for w in t:
            for i in range(len(w)):
                index[(len(w), i, w[:i], w[i + 1:])].append(w)
        for ws in index.values():
            for v in ws[1:]:
                parent[find(v)] = find(ws[0])
        fam = Counter(find(w) for w in t)
        weights = {w: 1.0 / fam[find(w)] for w in t}
        print(f"{len(t)} types in {len(fam)} families (types one sign apart are joined); largest families {sorted(fam.values(), reverse=True)[:8]}")
        print("family-weighted: " + describe(t, a.perms, rng, weights=weights))
        first, last, pen, total = counts(t, weights)
        tests = {
            "H0006 E/O in the last two": lambda f, l, p: class_stat(l, lambda cv: cv[1] in "EO") + class_stat(p, lambda cv: cv[1] in "EO"),
            "H0007 N/R/S/T final": lambda f, l, p: class_stat(l, lambda cv: cv[0] in NRST),
            "3b E/O final": lambda f, l, p: class_stat(l, lambda cv: cv[1] in "EO"),
        }
        real = {k: fn(first, last, pen) for k, fn in tests.items()}
        null = defaultdict(list)
        for _ in range(a.perms):
            f2, l2, p2, _ = counts_w(t, rng, weights)
            for k, fn in tests.items():
                null[k].append(fn(f2, l2, p2))
        for k in tests:
            arr = np.array(null[k], dtype=float)
            print(f"   {k}: {real[k]:.1f} (shuffled mean {arr.mean():.1f}, z {(real[k] - arr.mean()) / arr.std(ddof=1):+.2f}, "
                  f"p {(1 + int((arr >= real[k]).sum())) / (1 + len(arr)):.4f})")


if __name__ == "__main__":
    main()

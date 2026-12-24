"""Adversary batch 3, claim N2 (paradigms). Statistic 5 of tools/affix_stats.py with its null, on
many Linear B cuts (power), on word lists of other languages spelled in the syllabary (decoys),
and with free choices the hypothesis did not list.

Variants:
  last1   the registered one: stem = type of 3+ signs minus its last sign
  last2   stem = type of 4+ signs minus its last two signs; the ending is the two signs together
  zero    last1, and a stem that is a word of its own also carries the empty ending "0"
  first1  mirror image: the first sign alternates on the rest of a type of 3+ signs

Usage: python3 -I tools/adversary/b3_n2.py --nelex FORMS.csv [--perms 2000] [--lb-seeds 40] [--seed 1]
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import affix_stats as AS  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

VARIANTS = ("last1", "last2", "zero", "first1")


def groups(all_types, variant):
    typeset = set(all_types)
    by = defaultdict(set)
    for w in all_types:
        if variant in ("last1", "zero") and len(w) >= 3:
            by[w[:-1]].add(w[-1])
        elif variant == "last2" and len(w) >= 4:
            by[w[:-2]].add("-".join(w[-2:]))
        elif variant == "first1" and len(w) >= 3:
            by[w[1:]].add(w[0])
    if variant == "zero":
        for stem in by:
            if stem in typeset:
                by[stem].add("0")
    return {k: sorted(v) for k, v in by.items() if len(v) >= 2}


def null_dist(multi, perms, rng, max_tries=200):
    pool = [x for e in multi for x in e]
    sizes = [len(e) for e in multi]
    nr, nw, late, failed = [], [], 0, 0
    for _ in range(perms):
        ok, t = False, 0
        for t in range(max_tries):
            rng.shuffle(pool)
            dealt, k, ok = [], 0, True
            for n in sizes:
                e = pool[k:k + n]
                k += n
                if len(set(e)) < n:
                    ok = False
                    break
                dealt.append(e)
            if ok:
                break
        if t >= 50:
            late += 1  # the registered script stops at 50 tries and scores the partial deal
        if not ok:
            failed += 1
            continue
        r2, w2, _ = AS.paradigm_stat(dealt)
        nr.append(r2)
        nw.append(w2)
    return nr, nw, late, failed


def swap_null(multi, perms, rng, sweeps=5):
    """Edge swaps on the stem by ending table: the same uniform null over deals without a repeated
    ending on a stem, reached without rejection. Used where rejection hardly ever succeeds."""
    edges = [(i, x) for i, e in enumerate(multi) for x in e]
    sets = [set(e) for e in multi]
    n = len(edges)

    def sweep(k):
        for _ in range(k * n):
            a, b = rng.randrange(n), rng.randrange(n)
            (s1, e1), (s2, e2) = edges[a], edges[b]
            if s1 == s2 or e1 == e2 or e2 in sets[s1] or e1 in sets[s2]:
                continue
            sets[s1].remove(e1)
            sets[s1].add(e2)
            sets[s2].remove(e2)
            sets[s2].add(e1)
            edges[a], edges[b] = (s1, e2), (s2, e1)

    nr, nw = [], []
    sweep(20)
    for _ in range(perms):
        sweep(sweeps)
        r2, w2, _ = AS.paradigm_stat([sorted(x) for x in sets])
        nr.append(r2)
        nw.append(w2)
    return nr, nw, 0, 0


def pz(real, null):
    arr = np.array(null, dtype=float)
    if len(arr) == 0:
        return float("nan"), float("nan"), 1.0
    sd = arr.std(ddof=1) if len(arr) > 1 else 0.0
    return arr.mean(), ((real - arr.mean()) / sd if sd > 0 else 0.0), (1 + int((arr >= real).sum())) / (1 + len(arr))


def run(types, variant, perms, rng, swap=False):
    g = groups(types, variant)
    multi = list(g.values())
    rec, wt, pair = AS.paradigm_stat(multi)
    npairs = sum(len(e) * (len(e) - 1) // 2 for e in multi)
    if not multi:
        return dict(stems=0, pairs=0, a=0, b=0, ma=0.0, mb=0.0, pa=1.0, pb=1.0, zb=0.0, late=0, failed=0, pair=pair, g=g)
    nr, nw, late, failed = (swap_null if swap or variant == "zero" else null_dist)(multi, perms, rng)
    ma, _, pa = pz(rec, nr)
    mb, zb, pb = pz(wt, nw)
    return dict(stems=len(multi), pairs=npairs, a=rec, b=wt, ma=ma, mb=mb, pa=pa, pb=pb, zb=zb, late=late,
                failed=failed, pair=pair, g=g)


def show(label, variant, r, detail=0):
    top = ", ".join(f"{x}/{y} x{n}" for (x, y), n in r["pair"].most_common(6) if n >= 2)
    print(f"{label:14s} {variant:6s} stems {r['stems']:3d} pairs {r['pairs']:4d} | 5a {r['a']:3d} (null {r['ma']:5.2f}) p {r['pa']:.4f} | "
          f"5b {r['b']:4d} (null {r['mb']:6.2f}, z {r['zb']:+5.2f}) p {r['pb']:.4f} | late {r['late']} failed {r['failed']} | {top}")
    if detail == 1:  # stems behind the recurring pairs
        for (x, y), n in r["pair"].most_common(6):
            if n >= 2:
                stems = [lab.fmt(k) for k, e in r["g"].items() if x in e and y in e]
                print(f"      {x}/{y}: " + ", ".join(stems))
    if detail == 2:  # every stem with its endings
        for k, e in sorted(r["g"].items()):
            print(f"      {lab.fmt(k)}: {' '.join(e)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex", required=True)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--lb-seeds", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    print(f"seed {a.seed}; {a.perms} redeals for la, {a.perms // 2} for controls, {a.perms // 4} for decoy lexica")
    la_types = len(lab.word_types(lab.select("la"), min_len=2))
    for spec in ("la", "la-explore", "la-confirm"):
        types = list(lab.word_types(lab.select(spec), min_len=2))
        for v in VARIANTS:
            show(spec, v, run(types, v, a.perms, rng), detail=2 if spec == "la" else 0)
        if spec == "la":  # the swap null against the rejection null on the registered variant
            show("la (swap null)", "last1", run(types, "last1", a.perms, rng, swap=True))
            show("la (swap null)", "first1", run(types, "first1", a.perms, rng, swap=True))
    for kind in ("shuf", "mix", "syn"):
        for s in range(1, 6):
            types = list(lab.word_types(lab.select(f"{kind}:{s}"), min_len=2))
            for v in ("last1", "first1"):
                show(f"{kind}:{s}", v, run(types, v, a.perms // 2, rng))
    types = list(lab.word_types(lab.select("lb"), min_len=2))
    for v in VARIANTS:
        show("lb", v, run(types, v, 200, rng, swap=True))
    acc = {v: [] for v in VARIANTS}
    for s in range(1, a.lb_seeds + 1):
        types = list(lab.word_types(lab.select(f"lb-cut:{s}"), min_len=2))
        for v in VARIANTS:
            r = run(types, v, a.perms // 2, rng)
            acc[v].append(r)
            if s <= 3:
                show(f"lb-cut:{s}", v, r, detail=1 if v == "last1" else 0)
    print(f"-- Linear B cut to Linear A size, seeds 1..{a.lb_seeds}")
    for v in VARIANTS:
        rs = acc[v]
        b = np.array([r["b"] for r in rs])
        pb = np.array([r["pb"] for r in rs])
        pa = np.array([r["pa"] for r in rs])
        st = np.array([r["stems"] for r in rs])
        pr = np.array([r["pairs"] for r in rs])
        print(f"   {v:6s} stems {st.min()} / {np.median(st):.0f} / {st.max()}; pairs {pr.min()} / {np.median(pr):.0f} / {pr.max()}; "
              f"5b {b.min()} / {np.median(b):.0f} / {b.max()}; 5b = 0 in {int((b == 0).sum())}; "
              f"5b p < 0.05 in {int((pb < 0.05).sum())}, p < 0.01 in {int((pb < 0.01).sum())}; "
              f"5a p < 0.05 in {int((pa < 0.05).sum())}; largest 5b p {pb.max():.3f}; late deals {sum(r['late'] for r in rs)}")
    # decoys: word lists (citation forms) spelled in the syllabary, cut to the Linear A type count
    lex = lexica.nelex(a.nelex)
    print(f"-- decoy word lists spelled with convention lbg, {la_types} types each (seed {a.seed}), variants last1 and first1")
    hits = {v: [] for v in ("last1", "first1")}
    n_lex = 0
    for name in sorted(lex):
        types = sorted({w for w in (S.spell(ph, "lbg") for ph in lex[name]) if w and len(w) >= 2})
        if len(types) < la_types:
            continue
        n_lex += 1
        types = random.Random(f"{a.seed}:{name}").sample(types, la_types)
        for v in ("last1", "first1"):
            r = run(types, v, a.perms // 4, rng)
            hits[v].append((r["pb"], name, r))
    for v in ("last1", "first1"):
        ps = np.array([h[0] for h in hits[v]])
        st = np.array([h[2]["stems"] for h in hits[v]])
        print(f"   {v}: {n_lex} lexica; stems with 2+ endings min / median / max {st.min()} / {np.median(st):.0f} / {st.max()}; "
              f"5b p < 0.05 in {int((ps < 0.05).sum())}, p < 0.01 in {int((ps < 0.01).sum())}")
        for p, name, r in sorted(hits[v], key=lambda h: (h[0], h[1]))[:8]:
            show(name, v, r)
    for name in ("nelex:ell", "nelex:fin", "nelex:lat", "nelex:tur", "nelex:hun", "nelex:eus"):
        for v in ("last1",):
            for p, nm, r in hits[v]:
                if nm == name:
                    show(name, v, r)


if __name__ == "__main__":
    main()

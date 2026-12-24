"""Adversary batch 3, claim N2, second pass: is statistic 5b the right eye for paradigms at this size?

All on the registered stems (type of 3+ signs minus its last sign, stems with 2+ endings), all
against the same null as the script (endings redealt among those stems, no ending twice on a stem),
drawn here by edge swaps so that it never fails.

  5b   the registered one: sum over ending pairs of n(n-1)/2
  T    triangles of the ending graph: three endings that alternate pairwise (a paradigm of three
       endings shows up like this when each stem is attested in only two of its forms)
  5c   5b on classes of pairs instead of exact pairs: "same consonant, vowels v1/v2" or
       "same vowel, consonants c1/c2" (uses the Linear B values of the signs)
  S    number of ending pairs inside one consonant series

Also: what the 50-try cap of the script does to its null on larger corpora.

Usage: python3 -I tools/adversary/b3_n2b.py --nelex FORMS.csv [--perms 2000] [--lb-seeds 40] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import affix_stats as AS  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402
from b3_n2 import groups  # noqa: E402

STATS = ("5b", "T", "5c", "S")


def measure(multi):
    pair = Counter()
    adj = defaultdict(set)
    cls = Counter()
    same_c = 0
    for ends in multi:
        e = sorted(set(ends))
        for i in range(len(e)):
            for j in range(i + 1, len(e)):
                x, y = e[i], e[j]
                pair[(x, y)] += 1
                adj[x].add(y)
                adj[y].add(x)
                a, b = lab.cv(x), lab.cv(y)
                if a and b:
                    if a[0] == b[0]:
                        cls[("V",) + tuple(sorted((a[1], b[1])))] += 1
                        same_c += 1
                    elif a[1] == b[1]:
                        cls[("C",) + tuple(sorted((a[0], b[0])))] += 1
    t = 0
    for x in adj:
        for y in adj[x]:
            if y > x:
                t += sum(1 for z in adj[x] & adj[y] if z > y)
    return (sum(n * (n - 1) // 2 for n in pair.values()), t, sum(n * (n - 1) // 2 for n in cls.values()), same_c), pair, cls


def swap_samples(multi, perms, rng, sweeps=5):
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

    out = []
    sweep(20)
    for _ in range(perms):
        sweep(sweeps)
        out.append(measure(sets)[0])
    return np.array(out, dtype=float)


def script_null(multi, perms, rng):
    """The null loop of tools/affix_stats.py, copied: 50 tries, then the last (partial) deal is scored."""
    pool = [x for e in multi for x in e]
    sizes = [len(e) for e in multi]
    nw, gave_up = [], 0
    for _ in range(perms):
        for _try in range(50):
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
        gave_up += int(not ok)
        nw.append(AS.paradigm_stat(dealt)[1])
    return float(np.mean(nw)), gave_up


def run(types, perms, rng):
    multi = list(groups(types, "last1").values())
    if not multi:
        return None
    real, pair, cls = measure(multi)
    null = swap_samples(multi, perms, rng)
    res = {}
    for k, name in enumerate(STATS):
        col = null[:, k]
        sd = col.std(ddof=1)
        res[name] = (real[k], col.mean(), (real[k] - col.mean()) / sd if sd > 0 else 0.0,
                     (1 + int((col >= real[k]).sum())) / (1 + len(col)))
    res["stems"] = len(multi)
    res["pairs"] = sum(len(e) * (len(e) - 1) // 2 for e in multi)
    res["cls"] = cls
    return res


def show(label, r):
    if r is None:
        print(f"{label:14s} no stem with two endings")
        return
    cells = " | ".join(f"{n} {r[n][0]:3d} (null {r[n][1]:6.2f}, z {r[n][2]:+5.2f}, p {r[n][3]:.4f})" for n in STATS)
    top = ", ".join(f"{k[0]}:{k[1] or '0'}/{k[2] or '0'} x{n}" for k, n in r["cls"].most_common(5) if n >= 2)
    print(f"{label:14s} stems {r['stems']:3d} pairs {r['pairs']:4d} | {cells} | {top}")


def summary(label, rs):
    rs = [r for r in rs if r is not None]
    cells = []
    for n in STATS:
        ps = np.array([r[n][3] for r in rs])
        zs = np.array([r[n][2] for r in rs])
        cells.append(f"{n}: p < 0.05 in {int((ps < 0.05).sum())}, p < 0.01 in {int((ps < 0.01).sum())}, median z {np.median(zs):+.2f}")
    print(f"   {label}, {len(rs)} runs: " + "; ".join(cells))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex", required=True)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--lb-seeds", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    print(f"seed {a.seed}; swap null, {a.perms} samples for la, {a.perms // 2} for Linear B cuts, {a.perms // 4} for other controls")
    for spec in ("la", "la-explore", "la-confirm"):
        show(spec, run(list(lab.word_types(lab.select(spec), min_len=2)), a.perms, rng))
    for kind in ("shuf", "mix", "syn"):
        rs = [run(list(lab.word_types(lab.select(f"{kind}:{s}"), min_len=2)), a.perms // 4, rng) for s in range(1, 21)]
        summary(f"control {kind}, seeds 1..20", rs)
    rs = []
    for s in range(1, a.lb_seeds + 1):
        r = run(list(lab.word_types(lab.select(f"lb-cut:{s}"), min_len=2)), a.perms // 2, rng)
        rs.append(r)
        if s <= 4:
            show(f"lb-cut:{s}", r)
    summary(f"Linear B cut to Linear A size, seeds 1..{a.lb_seeds}", rs)
    b = np.array([r["5b"][0] for r in rs])
    t = np.array([r["T"][0] for r in rs])
    c = np.array([r["5c"][0] for r in rs])
    print(f"   Linear B cuts: 5b = 0 in {int((b == 0).sum())}; 5b min / median / max {b.min()} / {np.median(b):.0f} / {b.max()}; "
          f"T {t.min()} / {np.median(t):.0f} / {t.max()}; 5c {c.min()} / {np.median(c):.0f} / {c.max()}")
    la_types = len(lab.word_types(lab.select("la"), min_len=2))
    lex = lexica.nelex(a.nelex)
    rs, named = [], {}
    for name in sorted(lex):
        types = sorted({w for w in (S.spell(ph, "lbg") for ph in lex[name]) if w and len(w) >= 2})
        if len(types) < la_types:
            continue
        r = run(random.Random(f"{a.seed}:{name}").sample(types, la_types), a.perms // 4, rng)
        rs.append(r)
        named[name] = r
    summary(f"decoy word lists, {la_types} spelled types each", rs)
    for name in ("nelex:ell", "nelex:fin", "nelex:lat", "nelex:tur"):
        if name in named:
            show(name, named[name])
    print("-- the 50-try cap of tools/affix_stats.py on larger corpora (5b; 200 deals)")
    for spec in ("lb-cut:1", "lb-size:1600:1", "lb-size:3200:1", "lb-size:6400:1", "lb"):
        multi = list(groups(list(lab.word_types(lab.select(spec), min_len=2)), "last1").values())
        real = measure(multi)[0][0]
        sw = swap_samples(multi, 200, rng)[:, 0]
        sm, gave_up = script_null(multi, 200, rng)
        print(f"   {spec:16s} stems {len(multi):4d}; 5b {real:5d}; swap null mean {sw.mean():8.1f} (z {(real - sw.mean()) / sw.std(ddof=1):+6.1f}); "
              f"script null mean {sm:8.1f}; deals where the script gave up and scored a partial deal: {gave_up} of 200")


if __name__ == "__main__":
    main()

"""Checks of locked/scoring.md and tools/score_locked.py before the one run. Open split and saved
power results only; never reads the locked documents.

Usage: .venv/bin/python -I tools/statistician_locked_check.py [--dump FILE] [--rerun FILE]
"""
import argparse
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import binom, hypergeom

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import score_locked as S  # noqa: E402

PRO = [i for i, t in enumerate(S.TESTS) if t[1] == "promote"]
KEYS = [t[0] for t in S.TESTS]


def tails():
    print("== tails against scipy and brute force (max absolute difference) ==")
    worst, n = 0.0, 0
    for N in list(range(0, 31)) + [200, 1000]:
        step = 1 if N <= 30 else N // 10
        for K in range(0, N + 1, step):
            for m in range(0, N + 1, step):
                for k in sorted({0, 1, min(K, m) // 2, min(K, m), min(K, m) + 1, m}):
                    ref = float(hypergeom.sf(k - 1, N, K, m)) if N else float(k <= 0)
                    worst, n = max(worst, abs(S.hyper_sf(k, N, K, m) - ref)), n + 1
    print(f"hyper_sf: {n} cases, {worst:.1e}; empty population p={S.hyper_sf(0, 0, 0, 0)}, "
          f"k above max p={S.hyper_sf(4, 10, 3, 5)}")
    worst, n = 0.0, 0
    for N in range(0, 201):
        for k in range(0, N + 1):
            worst, n = max(worst, abs(S.binom_tail(k, N) - float(binom.sf(k - 1, N, 0.5)))), n + 1
    print(f"binom_tail: {n} cases, {worst:.1e}; n=0 k=0 p={S.binom_tail(0, 0)}")
    rng = random.Random(1)
    worst, n = 0.0, 0
    for _ in range(400):
        ps = [rng.choice([0.0, 1.0, rng.random()]) for _ in range(rng.randint(0, 10))]
        dist = Counter()
        for bits in itertools.product((0, 1), repeat=len(ps)):
            dist[sum(bits)] += math.prod(p if b else 1 - p for p, b in zip(ps, bits))
        for k in range(len(ps) + 2):
            worst, n = max(worst, abs(S.pb_tail(ps, k) - sum(v for x, v in dist.items() if x >= k))), n + 1
    print(f"pb_tail vs enumeration: {n} cases, {worst:.1e}; empty k=0 p={S.pb_tail([], 0)}")
    worst, n = 0.0, 0
    for m in range(0, 60):
        for p in (0.0, 0.1, 1 / 3, 0.5, 1.0):
            for k in range(m + 1):
                worst, n = max(worst, abs(S.pb_tail([p] * m, k) - float(binom.sf(k - 1, m, p)))), n + 1
    print(f"pb_tail vs binom (equal p): {n} cases, {worst:.1e}")
    worst, n = 0.0, 0
    for _ in range(400):
        pmfs = []
        for _ in range(rng.randint(0, 6)):
            w = [rng.random() for _ in range(rng.randint(1, 4))]
            pmfs.append([x / sum(w) for x in w])
        dist = Counter()
        for c in itertools.product(*[range(len(p)) for p in pmfs]):
            dist[sum(c)] += math.prod(p[i] for p, i in zip(pmfs, c))
        for k in range(sum(len(p) - 1 for p in pmfs) + 2):
            worst, n = max(worst, abs(S.conv_tail(pmfs, k) - sum(v for x, v in dist.items() if x >= k))), n + 1
    print(f"conv_tail vs enumeration: {n} cases, {worst:.1e}")


def ref_holm(ps):
    """Adjusted p of H_i: max over the hypotheses not after it in sorted order of (m - rank) * p."""
    m = len(ps)
    s = sorted((p, i) for i, p in enumerate(ps))
    out = [0.0] * m
    for r, (_, i) in enumerate(s):
        out[i] = min(1.0, max((m - q) * s[q][0] for q in range(r + 1)))
    return out


def holm_mc():
    print("== holm and mc_p ==")
    ps = [0.01, 0.04, 0.03, 0.005]
    print(f"hand example {ps}: by hand [0.03, 0.06, 0.06, 0.02], holm "
          f"{[round(x, 6) for x in S.holm(ps)]}")
    rng, worst, bad = random.Random(2), 0.0, 0
    for _ in range(20000):
        ps = [rng.choice([0.0, 1.0, 0.01, rng.random(), rng.random() / 50]) for _ in range(rng.randint(0, 12))]
        a, b = S.holm(ps), ref_holm(ps)
        worst = max([worst] + [abs(x - y) for x, y in zip(a, b)])
        alpha, rej = 0.05, set()
        for r, i in enumerate(sorted(range(len(ps)), key=lambda i: ps[i])):
            if ps[i] * (len(ps) - r) >= alpha:
                break
            rej.add(i)
        bad += rej != {i for i, x in enumerate(a) if x < alpha}
    print(f"holm vs reference: 20000 vectors, max diff {worst:.1e}, step-down decisions differing {bad}")
    print(f"mc_p(3,[1,3,5,0])={S.mc_p(3, [1, 3, 5, 0])} (hand (1+2)/5=0.6); mc_p(9,[])={S.mc_p(9, [])}; "
          f"mc_p(0,[0]*9)={S.mc_p(0, [0] * 9)}")
    print("smallest p with Monte Carlo nulls against 0.05/9={:.5f}: H0043 {:.5f}, H0047 {:.6f}, H0054 {:.5f}, "
          "H0033 {:.5f}".format(0.05 / 9, 1 / 5001, 1 / 20001, 1 / 2001, 1 / 5001))


def power(path):
    rows = json.loads(Path(path).read_text())
    print(f"== power dump: {len(rows)} parts, {len(rows[0])} tests, keys in script order: "
          f"{all([x[0] for x in r] == KEYS for r in rows)} ==")
    print("test\tPASS\tp<.05\tFAILdump\tp10\tp50\tp90\tNEED_cumulative\tNEED_every_exact\tNEED_first_exact\tNEED_script")
    for j, k in enumerate(KEYS):
        col = [r[j] for r in rows]
        sizes = sorted(x[1] for x in col)
        ok = [(x[1], x[3] == "PASS") for x in col]
        vals = sorted({s for s, _ in ok})

        def share(f):
            v = [p for s, p in ok if f(s)]
            return sum(v) / len(v)

        cum = next((s for s in vals if share(lambda x: x >= s) >= 0.8), None)
        every = next((s for s in vals if all(share(lambda x: x == t) >= 0.8 for t in vals if t >= s)), None)
        first = next((s for s in vals if share(lambda x: x == s) >= 0.8), None)
        print(f"{k}\t{share(lambda x: True):.2f}\t{sum(x[2] < 0.05 for x in col) / len(col):.2f}\t"
              f"{sum(x[3] == 'FAIL' for x in col) / len(col):.2f}\t{sizes[len(sizes) // 10]}\t{sizes[len(sizes) // 2]}\t"
              f"{sizes[len(sizes) * 9 // 10]}\t{cum}\t{every}\t{first}\t{S.NEED.get(k, 'lead')}")
    print("== per exact size, passed/parts, near the NEED size ==")
    for k in ("H0028", "H0005a", "H0005b", "H0006", "H0007", "H0013", "H0024", "H0040"):
        j = KEYS.index(k)
        need = S.NEED[k]
        cells = []
        for s in sorted({r[j][1] for r in rows}):
            if need - 5 <= s <= need + 6:
                v = [r[j][3] == "PASS" for r in rows if r[j][1] == s]
                cells.append(f"{s}:{sum(v)}/{len(v)}")
        print(k, " ".join(cells))
    print("== never tests: best exact size (20+ parts) and best cumulative share (20+ parts) ==")
    for k, need in S.NEED.items():
        if need != S.INF:
            continue
        j = KEYS.index(k)
        ex, cu = [], []
        for s in sorted({r[j][1] for r in rows}):
            v = [r[j][3] == "PASS" for r in rows if r[j][1] == s]
            w = [r[j][3] == "PASS" for r in rows if r[j][1] >= s]
            if len(v) >= 20:
                ex.append((sum(v) / len(v), s, len(v)))
            if len(w) >= 20:
                cu.append((sum(w) / len(w), s, len(w)))
        small = [(s, r_) for r_, s, n in [(a, b, c) for a, b, c in ex] if r_ >= 0.8]
        anyc = [(s, sum(v) , len(v)) for s in sorted({r[j][1] for r in rows})
                for v in [[r[j][3] == "PASS" for r in rows if r[j][1] >= s]] if sum(v) / len(v) >= 0.8]
        best = ["none with 20+ parts" if not x else "{:.2f} at {} (n={})".format(*max(x)) for x in (ex, cu)]
        print(f"{k}: best exact {best[0]}; best cumulative {best[1]}; exact sizes with 20+ parts at 0.8: {small}; "
              f"smallest cumulative size at 0.8, any n: {anyc[0] if anyc else None}")
    print("== false kill: parts at or above NEED that did not pass ==")
    anyfail = [0] * len(rows)
    for k, need in S.NEED.items():
        if need == S.INF:
            continue
        j = KEYS.index(k)
        v = [(n, r[j][3] == "PASS") for n, r in enumerate(rows) if r[j][1] >= need]
        miss = [n for n, p in v if not p]
        for n in miss:
            anyfail[n] = 1
        rate = f"{len(miss) / len(v):.3f}" if v else "undefined (no part that large)"
        print(f"{k}: need {need}, parts at or above {len(v)}, not passed {len(miss)} = {rate} "
              f"of those, {len(miss) / len(rows):.3f} of all parts")
    print(f"parts with at least one false FAIL among the eight confirm tests: {sum(anyfail) / len(rows):.3f}")
    j5 = [KEYS.index("H0005a"), KEYS.index("H0005b")]
    both = sum(all(r[j][1] >= S.NEED[KEYS[j]] and r[j][3] != "PASS" for j in j5) for r in rows)
    print(f"H0005 row steps down (both halves FAIL): {both}/{len(rows)}")
    print("== leads: FAIL rate in the dump ==")
    for k in ("H0043", "H0044", "H0047", "H0048", "H0053", "H0054"):
        j = KEYS.index(k)
        dec = [r[j][3] for r in rows if r[j][3] != "NO VERDICT"]
        print(f"{k}: FAIL {dec.count('FAIL') / len(rows):.3f} of all parts, {dec.count('FAIL')}/{len(dec)} of parts with a verdict")
    print("== promote family: PASS before and after Holm over the 9 (p of the dump, scale 0.25) ==")
    cnt, cnt2 = Counter(), Counter()
    for r in rows:
        adj = S.holm([r[i][2] for i in PRO])
        for i, a in zip(PRO, adj):
            cnt[KEYS[i]] += r[i][3] == "PASS"
            cnt2[KEYS[i]] += r[i][3] == "PASS" and a < 0.05
    for i in PRO:
        print(f"{KEYS[i]}: PASS {cnt[KEYS[i]] / len(rows):.2f}, Probable (PASS and Holm) {cnt2[KEYS[i]] / len(rows):.2f}")


def logic():
    print("== status rules: every verdict pair of H0005 ==")
    v = ("PASS", "FAIL", "NO VERDICT")
    for a in v:
        for b in v:
            if a == b == "FAIL":
                out = "one step down"
            elif "FAIL" in (a, b):
                out = "status kept, claim cut to the half that held" + ("" if "PASS" in (a, b) else " <- the other half did not hold, it has no verdict")
            elif a == b == "PASS":
                out = "confirmed"
            elif a == b:
                out = "unchanged"
            else:
                out = "unchanged <- plan does not say whether the row reads confirmed"
            print(f"{a} / {b}: {out}")
    print("== cases in script logic where p<0.05 and the verdict is not PASS ==")
    print(f"H0043 3 stems, 1 pair inside, p 0.03: passed={3 >= 3 and 1 >= 2 and 0.03 < 0.05}, killed={3 >= 3 and 0.03 >= 0.05}"
          " -> NO VERDICT although there are 3 stems")
    r = S.plain("H0013", 13, "u", 1, 0.0, 0.03, ok=False)
    print(f"H0013 13 entries, 1 hit, p 0.03 -> {S.verdict(r)}")
    r = S.plain("H0024", 8, "u", 8, 0.0, 0.03, ok=True)
    print(f"H0024 8 pairs, p 0.03 -> {S.verdict(r)}")
    print("== promote tests: can one hit give PASS and Holm < 0.05? (exact nulls) ==")
    print(f"H0042, 1 use, text of 200 words with 1 goods-followed place: p={S.hyper_pmf(1, 200, 1, 1):.4f} "
          f"(Holm x9 = {9 * S.hyper_pmf(1, 200, 1, 1):.3f})")
    print(f"H0040, 8 of 8 pairs: p={S.binom_tail(8, 8):.4f} (x9={9 * S.binom_tail(8, 8):.4f}); 7 of 7: x9={9 * S.binom_tail(7, 7):.4f}")


def fractions_open():
    """H0040 treats every occurrence as its own coin; count how many are repeats of one kind."""
    print("== H0040: occurrences against distinct kinds in the parts of the power run (open split) ==")
    op = S.C.load("open")
    occ, kinds, shown = [], [], 0
    for seed in range(1, 401):
        o, l = S.split(op, seed)
        order = Counter(S._fractions(o)[0])
        seen = [(x, y) for x, y in S._fractions(l)[0] if order[(x, y)] != order[(y, x)]]
        occ.append(len(seen))
        kinds.append(len({frozenset(p) for p in seen}))
    both = [(a, b) for a, b in zip(occ, kinds) if a >= 8]
    print(f"parts with 8+ pairs: {len(both)}; kinds in them: {sorted(Counter(b for _, b in both).items())}")
    print(f"median occurrences {int(np.median(occ))}, median kinds {int(np.median(kinds))}; "
          f"parts where the two differ: {sum(a != b for a, b in zip(occ, kinds))}/400")
    pairs = Counter(S._fractions(op)[0])
    print(f"open split: {sum(pairs.values())} pairs, {len(pairs)} ordered kinds, commonest counts {sorted(pairs.values())[::-1][:6]}")
    m = 8
    print(f"8 repeats of one kind: binomial p={S.binom_tail(m, m):.4f}; one coin per kind p=0.5")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", default=str(ROOT / "out" / "locked" / "power-400.json"))
    ap.add_argument("--rerun")
    a = ap.parse_args()
    tails()
    holm_mc()
    power(a.dump)
    logic()
    fractions_open()
    if a.rerun:
        x, y = json.loads(Path(a.dump).read_text()), json.loads(Path(a.rerun).read_text())
        diff = Counter()
        for r, s in zip(x, y):
            for u, w in zip(r, s):
                if u[:3] != w[:3]:
                    diff[u[0], "size or p"] += 1
                elif u[3] != w[3]:
                    diff[u[0], f"verdict {u[3]} -> {w[3]}"] += 1
        print(f"== rerun from a clean export: {len(y)} parts; differences from the saved dump ==")
        print(dict(diff) if diff else "none")

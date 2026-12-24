"""Adversary batch 7: the exact nulls of tools/score_locked.py against their own shuffles.

  1. H0028, H0005a, H0005b, H0006, H0007, H0042 on parts of the open split: the exact p of the script
     against a Monte Carlo p from the shuffle that the plan names, and against rational arithmetic.
  2. hyper_sf, binom_tail, pb_tail, conv_tail against scipy and against fractions on random input.
  3. Where a floating point p lands on the wrong side of 0.05 although the true p is exactly 0.05.

Usage: .venv/bin/python -I tools/adversary/b7_exact.py [--parts 12] [--mc 100000]
"""
import argparse
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

from scipy.stats import binom, hypergeom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402


def frac_tail(pmfs, k):
    dist = [Fraction(1)]
    for pm in pmfs:
        nxt = [Fraction(0)] * (len(dist) + len(pm) - 1)
        for i, d in enumerate(dist):
            for j, q in enumerate(pm):
                nxt[i + j] += d * q
        dist = nxt
    return sum(dist[k:], Fraction(0))


def h0028(recs, mc, rng):
    texts = []
    for r in recs:
        ws = [w for w, _ in S.word_slots(r, 2)]
        if len(ws) >= 3 and S.TOTAL in ws:
            texts.append(ws)
    obs = sum(ws[-1] == S.TOTAL for ws in texts)
    ge = 0
    for _ in range(mc):
        n = 0
        for ws in texts:
            t = ws[:]
            rng.shuffle(t)
            n += t[-1] == S.TOTAL
        ge += n >= obs
    exact = frac_tail([[1 - Fraction(ws.count(S.TOTAL), len(ws)), Fraction(ws.count(S.TOTAL), len(ws))] for ws in texts], obs)
    return len(texts), obs, (ge + 1) / (mc + 1), float(exact)


def position(types, member, first, mc, rng):
    ws = [w for w in types if any(member(s) for s in w)]
    obs = sum(member(w[0] if first else w[-1]) for w in ws)
    ge = 0
    for _ in range(mc):
        n = 0
        for w in ws:
            s = list(w)
            rng.shuffle(s)
            n += member(s[0] if first else s[-1])
        ge += n >= obs
    ps = [Fraction(sum(1 for s in w if member(s)), len(w)) for w in ws]
    return len(ws), obs, (ge + 1) / (mc + 1), float(frac_tail([[1 - p, p] for p in ps], obs))


def h0042(recs, mc, rng):
    word, texts = ("SA", "RA2"), []
    for r in recs:
        slots = S.word_slots(r, 2)
        if len(slots) >= 2 and any(w == word for w, _ in slots):
            texts.append(([w for w, _ in slots], [g for _, g in slots]))
    obs = sum(g for ws, gs in texts for w, g in zip(ws, gs) if w == word)
    ge = 0
    for _ in range(mc):
        n = 0
        for ws, gs in texts:
            t = ws[:]
            rng.shuffle(t)
            n += sum(g for w, g in zip(t, gs) if w == word)
        ge += n >= obs
    pmfs = []
    for ws, gs in texts:
        n, k, g = len(ws), ws.count(word), sum(gs)
        pmfs.append([Fraction(math.comb(g, x) * math.comb(n - g, k - x), math.comb(n, k)) for x in range(k + 1)])
    return sum(ws.count(word) for ws, _ in texts), obs, (ge + 1) / (mc + 1), float(frac_tail(pmfs, obs))


MEMBERS = {"H0005a": (lambda s: s == "A", True), "H0005b": (lambda s: s in ("RE", "TE"), False),
           "H0006": (lambda s: bool(lab.cv(s)) and lab.cv(s)[1] == "E", False), "H0007": (lambda s: s in ("NE", "RE", "TE"), False)}


def part1(parts, mc):
    op = C.load("open")
    print(f"== exact p of the script | Monte Carlo p of the named shuffle ({mc} shuffles) | p in rational arithmetic")
    worst = 0.0
    for seed in range(1, parts + 1):
        o, l = S.split(op, seed)
        c = S.Ctx(o, l, 0.01, 1)
        rng = random.Random(seed)
        rows = []
        r = L.FNS["H0028"](c)
        rows.append(("H0028", r, h0028(l, mc, rng)))
        for key, (member, first) in MEMBERS.items():
            rows.append((key, L.FNS[key](c), position(c.new3, member, first, mc, rng)))
        rows.append(("H0042", L.FNS["H0042"](c), h0042(l, mc, rng)))
        for key, r, (size, obs, pmc, pex) in rows:
            assert (size, obs) == (r["size"], r["stat"]), (key, size, obs, r["size"], r["stat"])
            se = (pex * (1 - pex) / mc) ** 0.5
            z = (pmc - pex) / se if se > 0 else 0.0
            worst = max(worst, abs(r["p"] - pex))
            print(f"   part {seed:2d} {key:7s} size {size:3d} stat {obs:3d}  script {r['p']:.6f}  shuffle {pmc:.6f}  rational {pex:.6f}  "
                  f"(shuffle - rational in SE: {z:+.1f})")
    print(f"   largest |script - rational| {worst:.2e}")


def part2(n):
    rng = random.Random(7)
    worst = [0.0, 0.0, 0.0, 0.0]
    for _ in range(n):
        N = rng.randint(1, 400)
        K, d = rng.randint(0, N), rng.randint(0, N)
        k = rng.randint(0, min(K, d))
        worst[0] = max(worst[0], abs(S.hyper_sf(k, N, K, d) - hypergeom.sf(k - 1, N, K, d)))
        m = rng.randint(0, 60)
        j = rng.randint(0, m)
        worst[1] = max(worst[1], abs(S.binom_tail(j, m) - binom.sf(j - 1, m, 0.5)))
        ps = [Fraction(rng.randint(1, 5), rng.randint(5, 8)) for _ in range(rng.randint(0, 12))]
        j = rng.randint(0, len(ps))
        worst[2] = max(worst[2], abs(S.pb_tail([float(p) for p in ps], j) - float(frac_tail([[1 - p, p] for p in ps], j))))
        pm = []
        for _ in range(rng.randint(0, 6)):
            a, b, c = rng.randint(2, 9), rng.randint(0, 5), rng.randint(1, 4)
            kk = min(b, c)
            pm.append([Fraction(math.comb(b, x) * math.comb(a + 5 - b, c - x), math.comb(a + 5, c)) for x in range(c + 1)])
        tot = sum(len(x) - 1 for x in pm)
        j = rng.randint(0, tot)
        worst[3] = max(worst[3], abs(S.conv_tail([[float(q) for q in x] for x in pm], j) - float(frac_tail(pm, j))))
    print(f"== {n} random inputs: largest difference hyper_sf to scipy {worst[0]:.1e}, binom_tail to scipy {worst[1]:.1e}, "
          f"pb_tail to fractions {worst[2]:.1e}, conv_tail to fractions {worst[3]:.1e}")
    print(f"   edges: hyper_sf(0,0,0,0)={S.hyper_sf(0, 0, 0, 0)}, hyper_sf(0,5,0,0)={S.hyper_sf(0, 5, 0, 0)}, hyper_sf(1,5,0,3)={S.hyper_sf(1, 5, 0, 3)}, "
          f"binom_tail(0,0)={S.binom_tail(0, 0)}, pb_tail([],0)={S.pb_tail([], 0)}, conv_tail([],0)={S.conv_tail([], 0)}, mc_p(0,[])={S.mc_p(0, [])}")


def part3():
    """True p exactly 1/20 (not under 0.05, so no pass): does the float fall under 0.05?"""
    wrong, at = [], 0
    for N in range(2, 81):
        for K in range(0, N + 1):
            for d in range(0, N + 1):
                den = math.comb(N, d)
                tail = 0
                for k in range(min(K, d), -1, -1):
                    tail += math.comb(K, k) * math.comb(N - K, d - k)
                    if tail * 20 == den:
                        at += 1
                        if S.hyper_sf(k, N, K, d) < S.ALPHA:
                            wrong.append((k, N, K, d))
                    elif (tail * 20 < den) != (S.hyper_sf(k, N, K, d) < S.ALPHA):
                        wrong.append((k, N, K, d, "off the line"))
    print(f"== hypergeometric tails with N up to 80: {at} are exactly 0.05; float on the wrong side of 0.05: {len(wrong)} {wrong[:6]}")
    # sums of independent draws: words of 3 to 8 signs with one or two marked signs, up to 4 words
    probs = sorted({Fraction(a, b) for b in range(3, 9) for a in (1, 2, 3) if a < b})
    wrong, at = [], 0

    def walk(ps, start):
        nonlocal at
        if ps:
            for k in range(1, len(ps) + 1):
                ex = frac_tail([[1 - p, p] for p in ps], k)
                fl = S.pb_tail([float(p) for p in ps], k)
                if ex == Fraction(1, 20):
                    at += 1
                if (ex < Fraction(1, 20)) != (fl < S.ALPHA):
                    wrong.append((tuple(str(p) for p in ps), k, str(ex), fl))
        if len(ps) < 4:
            for i in range(start, len(probs)):
                walk(ps + [probs[i]], i)
    walk([], 0)
    print(f"== Poisson binomial tails, up to 4 words with chances a/b (b 3 to 8, a 1 to 3): {at} are exactly 0.05; "
          f"float on the wrong side of 0.05: {len(wrong)} {wrong[:4]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", type=int, default=12)
    ap.add_argument("--mc", type=int, default=100000)
    a = ap.parse_args()
    part1(a.parts, a.mc)
    part2(3000)
    part3()


if __name__ == "__main__":
    main()

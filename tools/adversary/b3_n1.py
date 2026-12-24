"""Adversary batch 3, claim N1 (glide spelling). Statistic C of tools/grid_test.py under five
nulls, with I+J and U+W apart, word-final and earlier pairs apart, on types and on tokens.

Nulls:
  label    the script's: grid labels permuted among all grid signs
  strat    labels permuted only among signs of similar frequency (strata of 7 by rank)
  order    the script's: signs shuffled inside each word
  slot     signs permuted among words inside each (word length, position) slot, so every sign
           keeps its positional profile and adjacency is random
  redeal   all signs redealt across the corpus (word lengths kept)
Extra count "hiatus": an I-vowel sign before a pure vowel sign other than I, or the same for U.

Usage: python3 -I tools/adversary/b3_n1.py [--perms 1000] [--lb-seeds 30] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402

KEYS = ("total", "IJ", "UW", "nonfinal", "final", "hiatus")
NULLS = ("label", "strat", "order", "slot", "redeal")


def flags(signs):
    out = [[], [], [], [], []]
    for s in signs:
        cv = lab.cv(s)
        out[0].append(bool(cv) and cv[1] == "I")
        out[1].append(bool(cv) and cv[1] == "U")
        out[2].append(bool(cv) and cv[0] == "J")
        out[3].append(bool(cv) and cv[0] == "W")
        out[4].append(bool(cv) and cv[0] == "")
    return out


def count(words, F):
    fI, fU, fJ, fW, fV = F
    ijn = ijf = uwn = uwf = hi = 0
    for w in words:
        last = len(w) - 1
        for i in range(last):
            a, b = w[i], w[i + 1]
            if a == b:  # the script drops repeated signs
                continue
            if fI[a]:
                if fJ[b]:
                    if i + 1 == last:
                        ijf += 1
                    else:
                        ijn += 1
                elif fV[b] and not fI[b]:
                    hi += 1
            elif fU[a]:
                if fW[b]:
                    if i + 1 == last:
                        uwf += 1
                    else:
                        uwn += 1
                elif fV[b] and not fU[b]:
                    hi += 1
    return np.array([ijn + ijf + uwn + uwf, ijn + ijf, uwn + uwf, ijn + uwn, ijf + uwf, hi])


def lab_counts(a, b, fin, cons, vow, ci, cu, cj, cw, c0):
    ij = (vow[a] == ci) & (cons[b] == cj)
    uw = (vow[a] == cu) & (cons[b] == cw)
    hi = ((vow[a] == ci) & (cons[b] == c0) & (vow[b] != ci)) | ((vow[a] == cu) & (cons[b] == c0) & (vow[b] != cu))
    g = ij | uw
    return np.array([g.sum(), ij.sum(), uw.sum(), (g & ~fin).sum(), (g & fin).sum(), hi.sum()])


def zp(real, null):
    null = np.asarray(null, dtype=float)
    sd = null.std(ddof=1)
    z = (real - null.mean()) / sd if sd > 0 else float("nan")
    p = (1 + int((null >= real).sum())) / (1 + len(null))
    return null.mean(), z, p


def analyse(spec, perms, lperms, seed, tokens=False, verbose=True):
    recs = lab.select(spec)
    if tokens:
        raw = [w for _, _, w in C.words(recs, clean=True, min_len=2)]
    else:
        raw = list(lab.word_types(recs, min_len=2))
    signs = sorted({s for w in raw for s in w})
    sid = {s: i for i, s in enumerate(signs)}
    words = [[sid[s] for s in w] for w in raw]
    F = flags(signs)
    real = count(words, F)

    grid = [s for s in signs if lab.cv(s)]
    gix = {s: k for k, s in enumerate(grid)}
    cnames = sorted({lab.cv(s)[0] for s in grid})
    vnames = sorted({lab.cv(s)[1] for s in grid})
    cons = np.array([cnames.index(lab.cv(s)[0]) for s in grid])
    vow = np.array([vnames.index(lab.cv(s)[1]) for s in grid])
    ci, cu = (vnames.index(v) if v in vnames else -1 for v in ("I", "U"))
    cj, cw, c0 = (cnames.index(c) if c in cnames else -1 for c in ("J", "W", ""))
    A, B, FIN = [], [], []
    uses = Counter()
    for w in raw:
        last = len(w) - 1
        for s in w:
            if s in gix:
                uses[s] += 1
        for i in range(last):
            x, y = w[i], w[i + 1]
            if x != y and x in gix and y in gix:
                A.append(gix[x])
                B.append(gix[y])
                FIN.append(i + 1 == last)
    A, B, FIN = np.array(A, dtype=int), np.array(B, dtype=int), np.array(FIN, dtype=bool)
    chk = lab_counts(A, B, FIN, cons, vow, ci, cu, cj, cw, c0)
    assert (chk == real).all(), (chk, real)

    null = {k: [] for k in NULLS}
    nrng = np.random.default_rng(seed)
    order = sorted(range(len(grid)), key=lambda k: (-uses[grid[k]], grid[k]))
    strata = [order[i:i + 7] for i in range(0, len(order), 7)]
    if len(strata) > 1 and len(strata[-1]) < 4:
        strata[-2] += strata.pop()
    for _ in range(lperms):
        perm = nrng.permutation(len(grid))
        null["label"].append(lab_counts(A, B, FIN, cons[perm], vow[perm], ci, cu, cj, cw, c0))
        perm = np.arange(len(grid))
        for st in strata:
            perm[st] = nrng.permutation(st)
        null["strat"].append(lab_counts(A, B, FIN, cons[perm], vow[perm], ci, cu, cj, cw, c0))

    rng = random.Random(seed)
    by_len = {}
    for w in words:
        by_len.setdefault(len(w), []).append(w)
    cols = {n: [list(c) for c in zip(*ws)] for n, ws in by_len.items()}
    pool = [s for w in words for s in w]
    lens = [len(w) for w in words]
    for _ in range(perms):
        sh = []
        for w in words:
            s = w[:]
            rng.shuffle(s)
            sh.append(s)
        null["order"].append(count(sh, F))
        sh = []
        for n, cs in cols.items():
            for c in cs:
                rng.shuffle(c)
            sh.extend(zip(*cs))
        null["slot"].append(count(sh, F))
        rng.shuffle(pool)
        sh, k = [], 0
        for n in lens:
            sh.append(pool[k:k + n])
            k += n
        null["redeal"].append(count(sh, F))

    res = {}
    for nm in NULLS:
        arr = np.array(null[nm])
        res[nm] = {key: zp(real[j], arr[:, j]) for j, key in enumerate(KEYS)}
    if verbose:
        unit = "tokens" if tokens else "types"
        print(f"corpus {spec} ({unit}): {len(raw)} words, {len(grid)} grid signs, {len(A)} neighbour pairs; observed "
              + ", ".join(f"{k} {real[j]}" for j, k in enumerate(KEYS)))
        for nm in NULLS:
            print(f"  {nm:7s}" + " | ".join(f"{k} mean {res[nm][k][0]:5.1f} z {res[nm][k][1]:+5.2f} p {res[nm][k][2]:.4f}"
                                           for k in KEYS))
        # shares: how often is a J sign preceded by an I-vowel sign, against other successors
        N = len(A)
        for lead, glide, li, gi in (("I", "J", ci, cj), ("U", "W", cu, cw)):
            K = int((vow[A] == li).sum())
            n = int((cons[B] == gi).sum())
            k = int(((vow[A] == li) & (cons[B] == gi)).sum())
            base = (K - k) / (N - n) if N > n else float("nan")
            p = hypergeom.sf(k - 1, N, K, n) if n else float("nan")
            occ = sum(uses[s] for s in grid if lab.cv(s)[0] == glide)
            ini = sum(1 for w in raw if w[0] in gix and lab.cv(w[0])[0] == glide)
            print(f"  share: {glide} signs {occ} uses, {ini} word-initial, {n} with a grid sign before; "
                  f"{k} after an {lead}-vowel sign = {k / n if n else float('nan'):.3f}, other successors {base:.3f}, "
                  f"hypergeometric p {p:.4f}")
        if spec == "la":
            for lead, glide in (("I", "J"), ("U", "W")):
                hits = [lab.fmt(w) for w in raw if any(lab.cv(x) and lab.cv(y) and lab.cv(x)[1] == lead
                                                     and lab.cv(y)[0] == glide for x, y in zip(w, w[1:]))]
                print(f"  {lead}+{glide} words: " + ", ".join(sorted(hits)))
            for glide in ("J", "W"):
                prev = Counter(x for w in raw for x, y in zip(w, w[1:]) if lab.cv(y) and lab.cv(y)[0] == glide)
                print(f"  signs before a {glide} sign: " + " ".join(f"{x}x{n}" for x, n in prev.most_common()))
        mean_all = np.mean([uses[s] for s in grid])
        cell = []
        for label, test in (("I-vowel", lambda s: lab.cv(s)[1] == "I"), ("U-vowel", lambda s: lab.cv(s)[1] == "U"),
                            ("J series", lambda s: lab.cv(s)[0] == "J"), ("W series", lambda s: lab.cv(s)[0] == "W")):
            sel = [uses[s] for s in grid if test(s)]
            cell.append(f"{label} {len(sel)} signs mean {np.mean(sel) if sel else 0:.1f}")
        print(f"  sign uses: all grid signs mean {mean_all:.1f}; " + "; ".join(cell))
    return real, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=1000)
    ap.add_argument("--lb-seeds", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    print(f"seed {a.seed}; label and strat nulls 5000 perms for la, 2000 elsewhere; shuffles {a.perms} for la, "
          f"{a.perms // 2} elsewhere")
    for spec in ("la", "la-explore", "la-confirm"):
        analyse(spec, a.perms, 5000, a.seed)
    analyse("la", a.perms, 5000, a.seed, tokens=True)
    for kind in ("shuf", "mix", "syn"):
        for s in (1, 2, 3):
            analyse(f"{kind}:{s}", a.perms // 2, 2000, a.seed)
    analyse("lb", 100, 2000, a.seed)
    zs = {nm: {k: [] for k in KEYS} for nm in NULLS}
    ps = {nm: {k: [] for k in KEYS} for nm in NULLS}
    obs = []
    for s in range(1, a.lb_seeds + 1):
        real, res = analyse(f"lb-cut:{s}", a.perms // 2, 2000, a.seed, verbose=s <= 3)
        obs.append(real)
        for nm in NULLS:
            for k in KEYS:
                zs[nm][k].append(res[nm][k][1])
                ps[nm][k].append(res[nm][k][2])
    obs = np.array(obs)
    print(f"-- Linear B cut to Linear A size, seeds 1..{a.lb_seeds}: observed min / median / max")
    print("   " + "; ".join(f"{k} {obs[:, j].min()} / {np.median(obs[:, j]):.0f} / {obs[:, j].max()}" for j, k in enumerate(KEYS)))
    print("-- z min / median / max and number of seeds with p < 0.01, by null and count")
    for nm in NULLS:
        cells = []
        for k in KEYS[:5]:
            v = np.array(zs[nm][k])
            cells.append(f"{k} {np.nanmin(v):+.1f} / {np.nanmedian(v):+.1f} / {np.nanmax(v):+.1f} [{sum(1 for p in ps[nm][k] if p < 0.01)}]")
        print(f"   {nm:7s}" + " | ".join(cells))
    for s in (1, 2, 3):
        analyse(f"lb-cut:{s}", a.perms // 2, 2000, a.seed, tokens=True)


if __name__ == "__main__":
    main()

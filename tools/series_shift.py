"""Do Linear A words recur in Linear B with one consonant series regularly changed?

For an ordered pair of consonant series X > Y: a Linear A word type (3+ signs) that holds an X sign
counts when the word with every X sign replaced by the Y sign of the same vowel is a Linear B word
type. "twin" also lets the vowel of the last sign differ. Null: nonsense Linear A lists (signs
swapped between types of the same length at the same position, tools/stem_share.py).
Reported: the pairs named in advance (--pairs) pooled, every pair alone, and the family-wise p of
the best pair over all pairs.

Usage: python3 -I tools/series_shift.py --corpus la [--pairs T>D,D>R,D>T,D>S,Z>K] [--perms 2000] [--seed 1]
"""
import argparse
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from stem_share import nonsense  # noqa: E402

SERIES = [c for c in C.CONSONANTS if c]
PAIRS = [(x, y) for x in SERIES for y in SERIES if x != y]


def shifted(w, x, y):
    out, hit = [], False
    for s in w:
        cv = lab.cv(s)
        if cv and cv[0] == x:
            out.append(y + cv[1])
            hit = True
        else:
            out.append(s)
    return tuple(out) if hit else None


def count(types, lb, lb_twin):
    exact, twin = np.zeros(len(PAIRS), dtype=int), np.zeros(len(PAIRS), dtype=int)
    for w in types:
        for k, (x, y) in enumerate(PAIRS):
            v = shifted(w, x, y)
            if v is None:
                continue
            if v in lb:
                exact[k] += 1
                twin[k] += 1
            else:
                cv = lab.cv(v[-1])
                if cv and (v[:-1], cv[0]) in lb_twin:
                    twin[k] += 1
    return exact, twin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--pairs", default="T>D,D>R,D>T,D>S,Z>K")
    ap.add_argument("--min-len", type=int, default=3)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    types = sorted(lab.word_types(lab.select(a.corpus), min_len=a.min_len))
    lb = set(lab.word_types(C.load("lb"), min_len=a.min_len))
    lb_twin = {(w[:-1], lab.cv(w[-1])[0]) for w in lb if lab.cv(w[-1])}
    named = [PAIRS.index(tuple(p.split(">"))) for p in a.pairs.split(",")]
    real = count(types, lb, lb_twin)
    null = [np.empty((a.perms, len(PAIRS)), dtype=int) for _ in range(2)]
    for i in range(a.perms):
        e, t = count(nonsense(types, rng), lb, lb_twin)
        null[0][i], null[1][i] = e, t
    print(f"corpus {a.corpus}: {len(types)} word types of {a.min_len}+ signs against {len(lb)} Linear B types")
    for label, r, nl in (("exact", real[0], null[0]), ("twin", real[1], null[1])):
        pooled, pn = r[named].sum(), nl[:, named].sum(axis=1)
        p = ((pn >= pooled).sum() + 1) / (a.perms + 1)
        print(f"-- {label}: named pairs {a.pairs} pooled {pooled} against {pn.mean():.2f}, p {p:.4f}")
        p_real, p_fw = lab.familywise(r, nl)
        for j in np.argsort(p_real)[:a.top]:
            fw = p_fw[j]
            mark = " (named)" if j in named else ""
            print(f"   {PAIRS[j][0]} > {PAIRS[j][1]}: {r[j]:2d} against {nl[:, j].mean():5.2f}  p {p_real[j]:.4f}  "
                  f"family-wise p {fw:.4f}{mark}")
        for j in named:
            print(f"   named {PAIRS[j][0]} > {PAIRS[j][1]}: {r[j]:2d} against {nl[:, j].mean():5.2f}  p {p_real[j]:.4f}")


if __name__ == "__main__":
    main()

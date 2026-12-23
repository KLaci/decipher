"""H0003 with identical neighbours (reduplication) kept in, the listed alternative.

Under the label null an identical pair shares its vowel whatever the labels are, so it adds the
same constant to the real count and to every permuted count. Only the order null can move.

Usage: python3 -I tools/adversary/h0003_redup.py [--corpus la] [--perms 2000] [--seed 1]
"""
import argparse
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
ap.add_argument("--perms", type=int, default=2000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
types = sorted(lab.word_types(lab.select(a.corpus), min_len=2))


def same_vowel(ts, keep_identical):
    n = sv = ident = 0
    for w in ts:
        for x, y in zip(w, w[1:]):
            if not (G.cv(x) and G.cv(y)):
                continue
            if x == y:
                ident += 1
                if not keep_identical:
                    continue
            n += 1
            sv += G.cv(x)[1] == G.cv(y)[1]
    return n, sv, ident


rng = random.Random(a.seed)
for keep in (False, True):
    n, sv, ident = same_vowel(types, keep)
    null = []
    for _ in range(a.perms):
        sh = []
        for w in types:
            s = list(w)
            rng.shuffle(s)
            sh.append(s)
        null.append(same_vowel(sh, keep)[1])
    null = np.array(null, dtype=float)
    print(f"corpus {a.corpus}, identical neighbours {'kept' if keep else 'excluded'}: {n} pairs, same vowel {sv} "
          f"({ident} identical pairs); order null mean {null.mean():.1f}, z {(sv - null.mean()) / null.std(ddof=1):+.2f}, "
          f"p {(1 + int((null >= sv).sum())) / (1 + a.perms):.4f}")

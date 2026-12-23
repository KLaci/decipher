"""Which frames carry the same-consonant minimal pairs of H0002, and what is left without them.

A frame is a word with one position left open. The frames that give the most same-consonant pairs
are dropped one group at a time and the count is tested again, under the registered label null
and under label permutation inside frequency strata of 5.

Usage: python3 -I tools/adversary/h0002_frames.py [--corpus la] [--perms 5000] [--seed 1]
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
ap.add_argument("--perms", type=int, default=5000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
types = sorted(lab.word_types(lab.select(a.corpus), min_len=2))
g = G.Grid(types, "plain")
rng = np.random.default_rng(a.seed)
frames = defaultdict(set)
for w in types:
    for i in range(len(w)):
        if w[i] in g.ix:
            frames[(len(w), i, w[:i], w[i + 1:])].add(w[i])
frames = {k: sorted(v) for k, v in frames.items() if len(v) >= 2}


def matrix(keys):
    m = np.zeros((g.n, g.n))
    for k in keys:
        ss = frames[k]
        for x in range(len(ss)):
            for y in range(x + 1, len(ss)):
                m[g.ix[ss[x]], g.ix[ss[y]]] += 1
    return m


def same_c(k):
    ss = frames[k]
    return sum(1 for x in range(len(ss)) for y in range(x + 1, len(ss)) if G.cv(ss[x])[0] == G.cv(ss[y])[0])


order = sorted(frames, key=lambda k: -same_c(k))
with_sc = [k for k in order if same_c(k) > 0]
print(f"corpus {a.corpus}: {len(frames)} frames with 2+ grid fillers; {len(with_sc)} of them hold a same-consonant pair; "
      f"same-consonant pairs per frame, largest first: {[same_c(k) for k in order[:12]]}")
print("frames with the most same-consonant pairs (word length, open position, fillers, same-consonant pairs):")
for k in order[:6]:
    shown = list(k[2]) + ["_"] + list(k[3])
    print(f"   {'-'.join(shown)}: {len(frames[k])} fillers, {same_c(k)} same-consonant pairs")
tot, first, last = G.sign_profile(types, g)
strata = G.strata_by(tot, 5)
for drop in (0, 1, 3, 5, 10):
    keep = order[drop:]
    m = matrix(keep)
    real = G.stat3(m, g.cons, g.vow)
    out = []
    for label, st in (("registered label null", None), ("frequency strata of 5", strata)):
        null = G.label_null(m, g, a.perms, rng, st)
        z, p, mean = G.zp(real[0], null[:, 0])
        out.append(f"{label}: null {mean:.1f}, z {z:+.2f}, p {p:.4f}")
    print(f"without the {drop} frames richest in same-consonant pairs: {m.sum():.0f} pairs, same consonant {real[0]:.0f}; " + "; ".join(out))

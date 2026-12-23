"""Stability of the same-consonant count of H0002 over frames: frames are resampled with
replacement and the count is tested again each time, under the registered label null and under
label permutation inside frequency strata of 5 (strata fixed from the real text).

Usage: python3 -I tools/adversary/h0002_frame_boot.py [--corpus la] [--boots 400] [--perms 2000] [--seed 1]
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
ap.add_argument("--boots", type=int, default=400)
ap.add_argument("--perms", type=int, default=2000)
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
mats = []
for k, v in frames.items():
    ss = sorted(v)
    if len(ss) < 2:
        continue
    m = np.zeros((g.n, g.n))
    for x in range(len(ss)):
        for y in range(x + 1, len(ss)):
            m[g.ix[ss[x]], g.ix[ss[y]]] += 1
    mats.append(m)
mats = np.array(mats)
tot, first, last = G.sign_profile(types, g)
strata = G.strata_by(tot, 5)
res = {"registered": [], "strata": []}
for _ in range(a.boots):
    pick = rng.integers(0, len(mats), len(mats))
    m = mats[pick].sum(axis=0)
    real = G.stat3(m, g.cons, g.vow)
    for label, st in (("registered", None), ("strata", strata)):
        null = G.label_null(m, g, a.perms, rng, st)
        z, p, _ = G.zp(real[0], null[:, 0])
        res[label].append((z, p))
for label, v in res.items():
    z = np.array([x[0] for x in v])
    p = np.array([x[1] for x in v])
    print(f"corpus {a.corpus}, same consonant, {len(mats)} frames resampled {a.boots} times, {label} null: z median {np.median(z):+.2f}, "
          f"5th to 95th pct {np.percentile(z, 5):+.2f} to {np.percentile(z, 95):+.2f}; p<0.01 in {np.mean(p < 0.01):.0%}, "
          f"p<0.05 in {np.mean(p < 0.05):.0%}, p at or above 0.05 in {np.mean(p >= 0.05):.0%}")

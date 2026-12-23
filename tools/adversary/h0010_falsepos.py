"""How often does the registered H0010 test pass on nonsense Linear A words?

The registered pass needs 5 or more exact matches and p below 0.01 under the relabel null and
under the order null. Both nulls are rebuilt here as in tools/name_match.py; the smallest match
count that passes each is read off, and nonsense word lists (type level) are scored against it.

Usage: python3 -I tools/adversary/h0010_falsepos.py [--perms 2000] [--samples 1000] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab, C  # noqa: E402
import h0010_checks as H  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--perms", type=int, default=2000)
ap.add_argument("--samples", type=int, default=1000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
rng = random.Random(a.seed)
la = sorted(H.la_types(lab.select("la"), 3))
lbt = set(H.lb_types(C.load("lb"), 3))
signs = sorted({s for w in la for s in w})
null_a, null_b = [], []
for _ in range(a.perms):
    p = signs[:]
    rng.shuffle(p)
    m = dict(zip(signs, p))
    null_a.append(len({tuple(m[s] for s in w) for w in la} & lbt))
    out = set()
    for w in la:
        s = list(w)
        for _t in range(10):
            rng.shuffle(s)
            if tuple(s) != w or len(set(w)) == 1:
                break
        out.add(tuple(s))
    null_b.append(len(out & lbt))
null_a, null_b = np.array(null_a), np.array(null_b)


def need(null):
    k = 0
    while (1 + int((null >= k).sum())) / (1 + len(null)) >= 0.01:
        k += 1
    return k


ka, kb = need(null_a), need(null_b)
print(f"real matches {len(set(la) & lbt)}; matches needed for p<0.01: relabel null {ka}, order null {kb}; the registered pass needs {max(5, ka, kb)}")
for mode in ("mix", "pos", "pos-len", "col-len"):
    cnt = np.array([len(set(G.redeal(la, rng, mode, sweeps=12)) & lbt) for _ in range(a.samples)])
    dist = Counter(cnt.tolist())
    print(f"nonsense {mode}: matches mean {cnt.mean():.2f}; passes the relabel null alone in {np.mean(cnt >= ka):.1%}, "
          f"the order null alone in {np.mean(cnt >= kb):.1%}, the whole registered test in {np.mean(cnt >= max(5, ka, kb)):.1%}; "
          f"distribution {sorted(dist.items())}")
cnt = np.array([len(x & lbt) for x in H.bigram_words(la, rng, a.samples)])
print(f"nonsense bigram: matches mean {cnt.mean():.2f}; passes the relabel null alone in {np.mean(cnt >= ka):.1%}, "
      f"the order null alone in {np.mean(cnt >= kb):.1%}, the whole registered test in {np.mean(cnt >= max(5, ka, kb)):.1%}; "
      f"distribution {sorted(Counter(cnt.tolist()).items())}")

"""Sign use by vowel column and consonant series in word types, and what share of random pairs
of grid signs would share a vowel under the real frequencies against equal frequencies.

Usage: python3 -I tools/adversary/sign_freq.py [--corpus la] [--min-len 2]
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
ap.add_argument("--min-len", type=int, default=2)
a = ap.parse_args()
types = sorted(lab.word_types(lab.select(a.corpus), min_len=a.min_len))
use = Counter(s for w in types for s in w if G.cv(s))
n = sum(use.values())
by_v = Counter()
by_c = Counter()
for s, k in use.items():
    by_v[G.cv(s)[1]] += k
    by_c[G.cv(s)[0] or "(vowel)"] += k
n_signs_v = Counter(G.cv(s)[1] for s in use)
print(f"corpus {a.corpus}: {len(use)} grid signs, {n} uses in {len(types)} types")
print("uses by vowel column:", ", ".join(f"{v} {by_v[v] / n:.3f} ({n_signs_v[v]} signs)" for v in "AEIOU"))
print("uses by series:", ", ".join(f"{c} {k / n:.3f}" for c, k in by_c.most_common()))
top = use.most_common(12)
print("most used signs:", ", ".join(f"{s} {k}" for s, k in top))
print(f"the 12 most used signs: vowel A in {sum(1 for s, _ in top if G.cv(s)[1] == 'A')}")
# chance that two different signs drawn by use share a vowel
same = sum(use[x] * use[y] for x in use for y in use if x != y and G.cv(x)[1] == G.cv(y)[1])
tot = sum(use[x] * use[y] for x in use for y in use if x != y)
samec = sum(use[x] * use[y] for x in use for y in use if x != y and G.cv(x)[0] == G.cv(y)[0])
ns = len(use)
same_eq = sum(1 for x in use for y in use if x != y and G.cv(x)[1] == G.cv(y)[1]) / (ns * (ns - 1))
samec_eq = sum(1 for x in use for y in use if x != y and G.cv(x)[0] == G.cv(y)[0]) / (ns * (ns - 1))
print(f"two different signs share a vowel: {same / tot:.3f} when drawn by use, {same_eq:.3f} when every sign is equally likely")
print(f"two different signs share a consonant: {samec / tot:.3f} when drawn by use, {samec_eq:.3f} when every sign is equally likely")

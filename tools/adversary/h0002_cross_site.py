"""Where the two words of a minimal pair stand: both at Haghia Triada, both elsewhere, or one
only at Haghia Triada and the other only elsewhere. Same-consonant share per group.

Usage: python3 -I tools/adversary/h0002_cross_site.py [--corpus la]
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
a = ap.parse_args()
recs = lab.select(a.corpus)
types = sorted(G.type_counts(recs, min_len=2))
ht = set(G.type_counts(G.filter_records(recs, site="Haghia Triada"), min_len=2))
rest = set(G.type_counts(G.filter_records(recs, not_site="Haghia Triada"), min_len=2))
g = G.Grid(types, "plain")
frames = defaultdict(list)
for w in types:
    for i in range(len(w)):
        if w[i] in g.ix:
            frames[(len(w), i, w[:i], w[i + 1:])].append(w)
n, sc = Counter(), Counter()
for ws in frames.values():
    for x in range(len(ws)):
        for y in range(x + 1, len(ws)):
            u, v = ws[x], ws[y]
            i = next(k for k in range(len(u)) if u[k] != v[k])
            if u in ht and v in ht:
                grp = "both at Haghia Triada"
            elif u in rest and v in rest:
                grp = "both outside Haghia Triada"
            else:
                grp = "one only at Haghia Triada, one only elsewhere"
            # a pair can be both at HT and both outside; count it in each
            groups = [grp]
            if grp == "both at Haghia Triada" and u in rest and v in rest:
                groups.append("both outside Haghia Triada")
            for gname in groups:
                n[gname] += 1
                sc[gname] += G.cv(u[i])[0] == G.cv(v[i])[0]
print(f"corpus {a.corpus}: {len(types)} types; at Haghia Triada {len(ht)}, elsewhere {len(rest)}, in both {len(ht & rest)}")
for k in n:
    print(f"   {k}: {n[k]} minimal pairs, same consonant {sc[k]} ({sc[k] / n[k]:.3f})")

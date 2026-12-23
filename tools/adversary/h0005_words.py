"""Lists the word types behind the leading positional outliers, with sites, to see whether a few
repeated words or spelling variants carry them.

Usage: python3 -I tools/adversary/h0005_words.py [--corpus la]
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab, C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
a = ap.parse_args()
recs = lab.select(a.corpus)
sites = defaultdict(set)
for r, _, w in C.words(recs, clean=True, min_len=3):
    sites[w].add(r["site"])
types = sorted(sites)


def near(ws):
    """Number of types in ws that differ from another type of ws in exactly one sign."""
    n = 0
    for w in ws:
        if any(len(v) == len(w) and sum(x != y for x, y in zip(v, w)) == 1 for v in ws if v != w):
            n += 1
    return n


for label, pick in (("final RE", lambda w: w[-1] == "RE"), ("final TE", lambda w: w[-1] == "TE"),
                    ("final NE", lambda w: w[-1] == "NE"), ("final RO", lambda w: w[-1] == "RO"),
                    ("final TI", lambda w: w[-1] == "TI"), ("initial A", lambda w: w[0] == "A")):
    ws = [w for w in types if pick(w)]
    by_site = Counter(s for w in ws for s in sites[w])
    stems = Counter(w[:-1] if label.startswith("final") else w[1:] for w in ws)
    print(f"{label}: {len(ws)} types; sites {by_site.most_common(5)}; types that are one sign away from another type of the list: {near(ws)}")
    print("   ", ", ".join(lab.fmt(w) for w in ws))
# initial A against JA: the same word with either
pairs = [(w, ("JA",) + w[1:]) for w in types if w[0] == "A" and ("JA",) + w[1:] in sites]
print(f"A-initial types whose JA-initial twin is also a type: {len(pairs)}:", ", ".join(lab.fmt(w) for w, _ in pairs))

"""Descriptive, post hoc (no hypothesis rests on it): the fraction equations behind H0017, and for every
total entry that is not exact the miss and whether a contiguous run above it sums to it.

Usage: python -I tools/acct_detail.py [--corpus la@anon]
"""
import argparse
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_columns as K  # noqa: E402
import acct_common as A  # noqa: E402
import acct_fractions as F  # noqa: E402
import acct_totals as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la@anon")
a = ap.parse_args()
docs = A.documents(A.select(a.corpus), A.total_word(a.corpus))
eqs = F.equations(docs)
best, sols, glyphs = F.solve(eqs)

print("fraction equations: const (in units) + glyph coefficients = 0, one bracket per candidate item set")
print("doc:entry\tmax_solutions_closing\tof\talternatives")
for d, k, alts in eqs:
    n = sum(F.closes(alts, s) for s in sols)
    cells = " ".join(f"[{Fraction(c, F.UNIT)}" + "".join(f" {m:+d}{g}" for g, m in cf) + "]" for c, cf in alts)
    print(f"{d}:{k}\t{n}\t{len(sols)}\t{cells}")
sets = Counter(tuple(f"{d}:{k}" for d, k, al in eqs if F.closes(al, s)) for s in sols)
print("\nsets of sums closed together by a maximal assignment")
for s, n in sets.most_common():
    print(f"{', '.join(s)}\t{n} assignments")

print("\ntotal entries that are not exact (all items, or one column)")
print("doc\tentry\tclass\ttotal\trun_of_n_above_sums_to_it\tmiss_all\tnearest_clean_miss")
for d, ents in docs.items():
    qs = [A.qty(e) for e in ents]
    runs = T.sum_hits(qs)
    for k, e in enumerate(ents):
        if not (e["is_total"] and e["has"]):
            continue
        c, res = K.classify(ents, k)
        if c.startswith("exact"):
            continue
        clean = [r for r in res if r[4] and r[3] >= 2]
        near = min((r[2] for r in clean), key=abs, default=None)
        miss = res[0][2] if res and res[0][4] and res[0][3] >= 2 else None
        show = lambda x: "-" if x is None else K.fmt_q(x)  # noqa: E731
        print(f"{d}\t{k}\t{c}\t{show(qs[k])}\t{runs.get(k, '-')}\t{show(miss)}\t{show(near)}")

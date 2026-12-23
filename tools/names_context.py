"""H0032: classify word types by the quantity after them; is a Linear B match tied to the class?

Class "one": every quantity directly following the word is 1. Class "more": any other.
Usage: .venv/bin/python -I tools/names_context.py --corpus lb [--mode validate|size|test]
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names_common import C, PLACES, lab, lb_types, parse, twins  # noqa: E402
from name_match import fisher_greater  # noqa: E402


def classes(records):
    qty = defaultdict(list)
    for r in records:
        if r["cls"] != "tablet":
            continue
        for e in C.entries(r):
            if e["qty"] is not None and e["words"]:
                w, clean = e["words"][-1]
                if clean and len(w) >= 3:
                    qty[w].append(e["qty"])
    return {w: "one" if all(q == 1 for q in qs) else "more" for w, qs in qty.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--mode", default="size", choices=["validate", "size", "test"])
    a = ap.parse_args()
    cl = classes(lab.select(a.corpus))
    one = sum(v == "one" for v in cl.values())
    print(f"corpus {a.corpus}: {len(cl)} quantified word types of 3+ signs; class one {one}, more {len(cl) - one}")
    if a.mode == "size":
        return
    if a.mode == "validate":
        group = set(parse(PLACES))
    else:
        ref = set(lb_types())
        group = {w for w in cl if w in ref or any(t in ref for t in twins(w))}
    x = sum(cl[w] == "one" for w in cl if w in group)
    n = sum(w in group for w in cl)
    y, m = one - x, len(cl) - n
    print(f"  group: {x} of {n} in class one; rest: {y} of {m}")
    print(f"  Fisher p, group has more 'one': {fisher_greater(x, n - x, y, m - y):.4f}; "
          f"group has fewer 'one': {fisher_greater(n - x, x, m - y, y):.4f}")


if __name__ == "__main__":
    main()

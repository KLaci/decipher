"""Adversary batch 5, Q3 follow-up: the composite sign JE (one code point, value 3/4) read as J then E.

tools/fraction_order.py counts that code point as one glyph. Here it is opened into its two parts
and both tests are repeated.

Usage: python3 -I tools/adversary/b5_q3b.py [--perms 100000] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402
from b5_q3 import a_test, nm, tail  # noqa: E402

JE, J, E = "\U00010755", "\U00010746", "\U00010743"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    single, comps = {}, []
    for r in lab.select("la"):
        for t in r["tokens"]:
            if t["t"] != "F":
                continue
            g = t.get("g", "").replace(JE, J + E)
            if len(g) == 1 and t["v"] is not None:
                single.setdefault(g, Counter())[t["v"]] += 1
            elif len(g) >= 2:
                comps.append((r, g))
    value = {g: Fraction(c.most_common(1)[0][0]) for g, c in single.items()}
    pairs, names, sites = [], [], []
    for r, g in comps:
        for x, y in zip(g, g[1:]):
            if x != y:
                pairs.append((x, y))
                names.append("+".join(nm(c) for c in g))
                sites.append((r["site"], tuple(sorted((x, y)))))
    order = Counter(pairs)
    print(f"with JE opened: {len(comps)} compound tokens, {len(pairs)} neighbouring pairs, "
          f"{len({tuple(sorted(p)) for p in pairs})} kinds")
    print(f"   J before E {order[(J, E)]} times, E before J {order[(E, J)]} times; "
          f"sites of E before J: {sorted({r['site'] for r, g in comps if E + J in g})}")
    for label, cl in (("every pair on its own", list(range(len(pairs)))), ("one kind at one site together", sites),
                      ("one compound spelling together", names)):
        real, n, k, p = a_test(pairs, cl, a.perms, rng)
        print(f"A  {label:32s} {real} of {n}, {k} units, p {p:.5f}")
    known = [(x, y, n) for (x, y), n in zip(pairs, names) if x in value and y in value and value[x] != value[y]]
    desc = sum(value[x] > value[y] for x, y, _ in known)
    print(f"B  larger value first: {desc} of {len(known)}; one-sided p {tail(desc, len(known)):.5f}")
    sp = {}
    for x, y, n in known:
        sp[(n, x, y)] = value[x] > value[y]
    kinds = {}
    for x, y, n in known:
        kinds.setdefault(tuple(sorted((x, y))), Counter())[value[x] > value[y]] += 1
    k = sum(sp.values())
    print(f"   by compound spellings: {k} of {len(sp)} descending; one-sided p {tail(k, len(sp)):.4f}")
    k = sum(c[True] > c[False] for c in kinds.values())
    print(f"   by kinds of pair (majority order): {k} of {len(kinds)} descending; one-sided p {tail(k, len(kinds)):.4f}")


if __name__ == "__main__":
    main()

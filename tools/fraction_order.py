"""Are the signs of a compound fraction written in a fixed order, the larger value first?

A compound is a fraction token of two or more glyphs. For every pair of neighbouring, different
glyphs inside a compound:
  A  consistency: the number of pairs standing in the commoner order of their two glyphs.
     Null: every pair turned round with probability one half.
  B  descending: of the pairs whose two glyphs both have a value in the corpus, the number with
     the larger value first. Null: binomial with one half.
The value of a glyph is the commonest value of its single-glyph tokens.
--lb reports the known answer of Linear B instead: neighbouring measure signs inside one
quantity, larger unit first.

Usage: python3 -I tools/fraction_order.py [--corpus la] [--perms 100000] [--seed 1] [--lb]
"""
import argparse
import random
import sys
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

LB_RANK = {"L": 4, "M": 3, "N": 2, "P": 1, "T": 3.5, "S": 3.5, "V": 2.5, "Z": 1.5}


def binom_tail(k, n):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--lb", action="store_true")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    if a.lb:
        good = total = 0
        for r in lab.select("lb"):
            toks = r["tokens"]
            for i in range(len(toks) - 3):
                x, y = toks[i], toks[i + 2]
                if x["t"] == "L" and y["t"] == "L" and toks[i + 1]["t"] == "N" and toks[i + 3]["t"] == "N" \
                        and x["v"] in LB_RANK and y["v"] in LB_RANK and x["v"] != y["v"]:
                    total += 1
                    good += LB_RANK[x["v"]] > LB_RANK[y["v"]]
        print(f"Linear B: neighbouring measure signs inside a quantity, larger unit first in {good} of {total}; "
              f"binomial p {binom_tail(good, total):.2e}")
        return
    single, pairs = {}, []
    for r in lab.select(a.corpus):
        for t in r["tokens"]:
            if t["t"] != "F":
                continue
            g = t.get("g", "")
            if len(g) == 1 and t["v"] is not None:
                single.setdefault(g, Counter())[t["v"]] += 1
            elif len(g) >= 2:
                pairs += [(x, y) for x, y in zip(g, g[1:]) if x != y]
    value = {g: Fraction(c.most_common(1)[0][0]) for g, c in single.items()}
    order = Counter(pairs)
    real = sum(max(order[(x, y)], order[(y, x)]) for x, y in {tuple(sorted(p)) for p in pairs})
    ge = 0
    for _ in range(a.perms):
        c = Counter((x, y) if rng.random() < 0.5 else (y, x) for x, y in pairs)
        ge += sum(max(c[(x, y)], c[(y, x)]) for x, y in {tuple(sorted(p)) for p in pairs}) >= real
    kinds = len({tuple(sorted(p)) for p in pairs})
    print(f"corpus {a.corpus}: {len(pairs)} neighbouring pairs of different fraction glyphs in compounds, {kinds} kinds of pair")
    print(f"A  pairs in the commoner order of their kind: {real} of {len(pairs)}; p {(ge + 1) / (a.perms + 1):.5f}")
    known = [(x, y) for x, y in pairs if x in value and y in value and value[x] != value[y]]
    desc = sum(value[x] > value[y] for x, y in known)
    print(f"B  pairs with both values known: {len(known)}; larger value first in {desc}; binomial p {binom_tail(desc, len(known)):.5f}")
    print(f"   glyphs with a value from single use: {len(value)}")


if __name__ == "__main__":
    main()

"""Do the signs that are plain vowels in Linear B stand at the start of words more than other signs?

Word types of --min-len or more signs. For a sign with --min-uses or more uses: the share of its
uses that are in first position. Statistic of a set of signs: the mean of these shares.
Null: sets of as many signs drawn at random from all signs with --min-uses or more uses.
Also printed: the count of first uses against the signs of every type shuffled inside the type.

Usage: python3 -I tools/vowel_signs.py --corpus la [--min-len 2] [--min-uses 10] [--draws 20000] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

SETS = {"A E I O U": "AEIOU", "E I O U": "EIOU"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--min-uses", type=int, default=10)
    ap.add_argument("--draws", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    types = sorted(lab.word_types(lab.select(a.corpus), min_len=a.min_len))
    n, first = Counter(), Counter()
    for w in types:
        n.update(w)
        first[w[0]] += 1
    pool = sorted(s for s in n if n[s] >= a.min_uses)
    share = {s: first[s] / n[s] for s in pool}
    by_share = sorted(pool, key=lambda s: -share[s])
    print(f"corpus {a.corpus}: {len(types)} word types of {a.min_len}+ signs, {len(pool)} signs with "
          f"{a.min_uses}+ uses, mean share of first uses {sum(share.values()) / len(pool):.3f}")
    for s in "AEIOU":
        if s in share:
            print(f"   {s}: {first[s]:3d} of {n[s]:3d} uses first ({share[s]:.2f}), rank {by_share.index(s) + 1} of {len(pool)}")
        else:
            print(f"   {s}: {n[s]} uses, under the minimum")
    order = []
    for _ in range(500):
        c = Counter()
        for w in types:
            c[rng.choice(w)] += 1  # a shuffle puts a uniformly chosen sign of the word first
        order.append(c)
    for label, members in SETS.items():
        members = [s for s in members if s in share]
        if len(members) < 2:
            print(f"-- set {label}: fewer than two signs with enough uses")
            continue
        real = sum(share[s] for s in members) / len(members)
        null = [sum(share[s] for s in rng.sample(pool, len(members))) / len(members) for _ in range(a.draws)]
        p = (sum(x >= real for x in null) + 1) / (a.draws + 1)
        obs = sum(first[s] for s in members)
        o = [sum(c[s] for s in members) for c in order]
        mo = sum(o) / len(o)
        so = (sum((x - mo) ** 2 for x in o) / len(o)) ** 0.5
        print(f"-- set {label} ({len(members)} signs): mean share {real:.3f}, random sets {sum(null) / len(null):.3f}, "
              f"p {p:.5f}; first uses {obs} against {mo:.1f} when shuffled inside words (z {(obs - mo) / (so or 1):+.1f})")


if __name__ == "__main__":
    main()

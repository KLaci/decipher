"""Which two signs replace each other at the start of otherwise equal words?

A pair of signs (x, y) scores one for every continuation of --share signs that follows x in one
word and y in another. Damaged words count when the first 1 + share signs can be read.
Null: the first signs are dealt out again among the words; the family-wise p of a pair compares
its count with the largest count of any pair in each deal.
With --fresh-from HALF only those continuations count that are attested with one of the two
signs in that half (la-explore or la-confirm), so that a pattern seen in the other half is
tested on new material.

With --drop-seen HALF every continuation that already alternates inside that half is removed
before the count, which is the stricter way to test a pattern first seen there.

Usage: python3 -I tools/initial_alt.py --corpus la [--share 3] [--perms 2000] [--seed 1]
           [--fresh-from la-confirm] [--drop-seen la-explore]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402


def heads(records, share):
    out = set()
    for r in records:
        for t in r["tokens"]:
            if t["t"] != "W":
                continue
            h = tuple(t["signs"][:share + 1])
            if len(h) == share + 1 and all(h):
                out.add(h)
    return out


def pair_counts(items, fresh=None):
    by_cont = defaultdict(set)
    for h in items:
        by_cont[h[1:]].add(h[0])
    c = Counter()
    for cont, firsts in by_cont.items():
        fs = sorted(firsts)
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                if fresh is None or (fs[i],) + cont in fresh or (fs[j],) + cont in fresh:
                    c[fs[i], fs[j]] += 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--share", type=int, default=3)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--fresh-from")
    ap.add_argument("--drop-seen")
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    items = sorted(heads(lab.select(a.corpus), a.share))
    fresh = heads(lab.select(a.fresh_from), a.share) if a.fresh_from else None
    if a.drop_seen:
        by_cont = defaultdict(set)
        for h in heads(lab.select(a.drop_seen), a.share):
            by_cont[h[1:]].add(h[0])
        seen = {c for c, f in by_cont.items() if len(f) > 1}
        items = [h for h in items if h[1:] not in seen]
        print(f"dropped {len(seen)} continuations that alternate inside {a.drop_seen}")
    real = pair_counts(items, fresh)
    firsts, conts = [h[0] for h in items], [h[1:] for h in items]
    fresh_conts = None
    exceed, maxes = Counter(), []
    for _ in range(a.perms):
        f = firsts[:]
        rng.shuffle(f)
        dealt = [(x,) + c for x, c in zip(f, conts)]
        if fresh is not None:  # the same word slots stay "fresh" after the deal
            if fresh_conts is None:
                fresh_conts = [h in fresh for h in items]
            fr = {d for d, ok in zip(dealt, fresh_conts) if ok}
        else:
            fr = None
        null = pair_counts(set(dealt), fr)
        m = max(null.values()) if null else 0
        maxes.append(m)
        for k, v in real.items():
            if null.get(k, 0) >= v:
                exceed[k] += 1
    print(f"corpus {a.corpus}: {len(items)} word heads of {a.share + 1} signs, {sum(real.values())} alternating pairs"
          + (f", continuations fresh from {a.fresh_from}" if a.fresh_from else ""))
    for k, v in sorted(real.items(), key=lambda kv: (-kv[1], kv[0]))[:a.top]:
        p = (exceed[k] + 1) / (a.perms + 1)
        fw = (sum(1 for m in maxes if m >= v) + 1) / (a.perms + 1)
        ex = [c for c in sorted(set(conts)) if (k[0],) + c in set(items) and (k[1],) + c in set(items)][:4]
        print(f"   {k[0]} ~ {k[1]}: {v}  p {p:.4f}  family-wise p {fw:.4f}  after: " + "; ".join("-".join(c) for c in ex))


if __name__ == "__main__":
    main()

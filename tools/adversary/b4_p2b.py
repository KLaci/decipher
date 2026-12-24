"""Adversary batch 4, P2 follow-up: the A ~ JA count against a deal that keeps the second sign fixed
(first signs are dealt only among words with the same second sign), and the frequency of the two signs.

Usage: .venv/bin/python -I tools/adversary/b4_p2b.py [--perms 5000] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import initial_alt as IA  # noqa: E402
import lab  # noqa: E402
from b4_p2 import PAIR, alternating, heads  # noqa: E402


def strat(items, perms, seed):
    items = sorted(items)
    firsts, conts = [h[0] for h in items], [h[1:] for h in items]
    groups = defaultdict(list)
    for i, c in enumerate(conts):
        groups[c[0]].append(i)
    v = IA.pair_counts(items).get(PAIR, 0)
    rng = random.Random(seed)
    ge, mean = 0, 0.0
    for _ in range(perms):
        f = firsts[:]
        for idx in groups.values():
            vals = [firsts[i] for i in idx]
            rng.shuffle(vals)
            for i, x in zip(idx, vals):
                f[i] = x
        k = IA.pair_counts(set((x,) + c for x, c in zip(f, conts))).get(PAIR, 0)
        ge += k >= v
        mean += k / perms
    fc = Counter(firsts)
    return f"heads {len(items)} (A first in {fc['A']}, JA in {fc['JA']}), A ~ JA {v}, deal inside second-sign classes mean {mean:.2f}, p {(ge + 1) / (perms + 1):.4f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    la = lab.select("la")
    ex = [r for r in la if r["half"] == "explore"]
    co = [r for r in la if r["half"] == "confirm"]
    for share in (2, 3):
        seen = set(alternating(heads(ex, share)))
        print(f"share {share}, registered drop: " + strat([h for h in heads(la, share) if h[1:] not in seen], a.perms, a.seed))
        print(f"share {share}, confirm half alone: " + strat(heads(co, share), a.perms, a.seed))
        print(f"share {share}, whole open split: " + strat(heads(la, share), a.perms, a.seed))
    # document overlap: documents holding a seen alternating word and documents holding a new one
    seen2 = {c for c, f in alternating(heads(ex, 2)).items() if set(PAIR) <= f}
    new2 = [("PA", "RA"), ("SA", "MU"), ("WA", "PI")]
    def docs_with(conts):
        return {r["doc"] for r in la for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) >= 3
                and t["signs"][0] in PAIR and tuple(t["signs"][1:3]) in conts}
    d_seen, d_new, d_form = docs_with(seen2), docs_with(set(new2)), docs_with({("TA", "I")})
    print(f"documents with a seen A ~ JA word {len(d_seen)}, with a new share-2 word {len(d_new)}, shared {len(d_seen & d_new)}; "
          f"documents with (J)A-TA-I {len(d_form)}, of them also holding a seen word {len(d_form & d_seen)}")


if __name__ == "__main__":
    main()

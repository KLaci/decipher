"""Known-answer control for the formula-order test (tools/formula.py).

The Linear B land-tenure records repeat one formula. Its words are the slots. The order of the
slots is learned from one half of the Linear B documents (mean relative position of each word)
and tested on the other half with the statistic and the null of tools/formula.py: slot pairs in
the learned order, against the words of each document in random order.
Samples at the size of the Linear A test: documents with two or more different slots are drawn
from the test half until they hold --pairs slot pairs.
--shuffled is the negative control: the word order inside every unit is shuffled first.
--unit entry takes the words leading up to each quantity as the unit instead of the whole
document: a land-tenure tablet repeats the formula in every entry.

--learner pairwise learns the order from which word of each pair of slots stands first more often
(the mean-position learner returns different orders on different halves). --salt names the split.

Usage: python3 -I tools/formula_control.py [--unit document|entry] [--learner mean|pairwise]
       [--salt formula-control-v1:] [--pairs 16] [--samples 200] [--perms 2000] [--seed 1] [--shuffled]
"""
import argparse
import hashlib
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from formula import concordant  # noqa: E402

SLOTS = ("O-NA-TO", "KE-KE-ME-NA", "KO-TO-NA", "PA-RO", "DA-MO", "PE-MO")


def half(doc_id, salt="formula-control-v1:"):
    return int(hashlib.sha1((salt + doc_id).encode()).hexdigest(), 16) % 2


def p_value(seqs, perms, rng):
    good = sum(concordant(s)[0] for s in seqs)
    total = sum(concordant(s)[1] for s in seqs)
    hits = 0
    for _ in range(perms):
        g = 0
        for s in seqs:
            t = s[:]
            rng.shuffle(t)
            g += concordant(t)[0]
        hits += g >= good
    return good, total, (hits + 1) / (perms + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=int, default=16)
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--shuffled", action="store_true")
    ap.add_argument("--unit", choices=("document", "entry"), default="document")
    ap.add_argument("--learner", choices=("mean", "pairwise"), default="mean")
    ap.add_argument("--salt", default="formula-control-v1:")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    docs = {0: [], 1: []}
    for r in lab.select("lb"):
        if a.unit == "entry":
            units = [[w for w, _ in e["words"]] for e in C.entries(r)]
        else:
            units = [[t["signs"] for t in r["tokens"] if t["t"] == "W"]]
        for unit in units:
            words = [lab.fmt(tuple(x or "?" for x in w)) for w in unit if len(w) >= 2]
            if a.shuffled:
                rng.shuffle(words)
            if any(w in SLOTS for w in words):
                docs[half(r["id"], a.salt)].append(words)
    # learn the order on half 0
    pos = {s: [] for s in SLOTS}
    for words in docs[0]:
        for i, w in enumerate(words):
            if w in pos and len(words) > 1:
                pos[w].append(i / (len(words) - 1))
    order = sorted(SLOTS, key=lambda s: statistics.mean(pos[s]) if pos[s] else 1.0)
    if a.learner == "pairwise":
        before = Counter()
        for words in docs[0]:
            sl = [w for w in words if w in SLOTS]
            before.update((x, y) for i, x in enumerate(sl) for y in sl[i + 1:] if x != y)
        wins = {s: sum(before[(s, t)] > before[(t, s)] for t in SLOTS if t != s) for s in SLOTS}
        net = {s: sum(before[(s, t)] - before[(t, s)] for t in SLOTS if t != s) for s in SLOTS}
        order = sorted(SLOTS, key=lambda s: (-wins[s], -net[s]))
    rank = {s: k + 1 for k, s in enumerate(order)}
    print(f"unit {a.unit}, learner {a.learner}, split {a.salt} learning half: {len(docs[0])} units with a formula word; "
          "learned order: " + " < ".join(order))
    seqs = [[rank.get(w, 0) for w in words] for words in docs[1]]
    multi = [s for s in seqs if len({x for x in s if x}) >= 2]
    good, total, p = p_value(multi, a.perms, rng)
    print(f"test half: {len(seqs)} units with a formula word, {len(multi)} with two or more slots; "
          f"slot pairs in the learned order {good} of {total}, p {p:.5f}")
    ps, n_docs, n_pairs, clean = [], [], [], 0
    for _ in range(a.samples):
        pool = multi[:]
        rng.shuffle(pool)
        sample, pairs = [], 0
        for s in pool:
            sample.append(s)
            pairs += concordant(s)[1]
            if pairs >= a.pairs:
                break
        g, t, p = p_value(sample, a.perms, rng)
        ps.append(p)
        n_docs.append(len(sample))
        n_pairs.append(t)
        clean += g == t
    print(f"{a.samples} samples of about {a.pairs} slot pairs (median {statistics.median(n_docs):.0f} units, "
          f"{statistics.median(n_pairs):.0f} pairs): p below 0.05 in {sum(p < 0.05 for p in ps) / a.samples:.0%}, "
          f"below 0.01 in {sum(p < 0.01 for p in ps) / a.samples:.0%}; every pair in order in {clean / a.samples:.0%}")


if __name__ == "__main__":
    main()

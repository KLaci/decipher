"""Predict the vowel and the consonant of a sign from how it behaves next to signs of known value.

Evidence for a target sign, each item being a known sign met in a given relation:
  mate     another sign of the same word type
  left     the sign directly before it        right    the sign directly after it
  alt_i    a sign it alternates with in word-initial position (minimal pairs)
  alt_f    the same in word-final position     alt_m    in medial position
A naive Bayes model learns, from the known signs only, how often a sign with vowel v (consonant c)
meets a sign with vowel u (consonant d) in each relation, and scores each candidate value.

Validation: every known grid sign is hidden in turn and predicted from the rest (leave one out).
Null: the grid labels are permuted among the signs and the whole leave-one-out is repeated.
Then the unread signs and the signs outside the plain grid are predicted.

Usage: python3 -I tools/sign_predict.py --corpus la [--perms 200] [--min-uses 5] [--seed 1]
"""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

RELS = ("mate", "left", "right", "alt_i", "alt_f", "alt_m")


def collect(types):
    ev = {r: defaultdict(Counter) for r in RELS}
    uses = Counter()
    for w in types:
        for i, s in enumerate(w):
            uses[s] += 1
            for j, y in enumerate(w):
                if i != j and y != s:
                    ev["mate"][s][y] += 1
            if i > 0 and w[i - 1] != s:
                ev["left"][s][w[i - 1]] += 1
            if i < len(w) - 1 and w[i + 1] != s:
                ev["right"][s][w[i + 1]] += 1
    buckets = defaultdict(set)
    for w in types:
        for i in range(len(w)):
            buckets[(len(w), i, w[:i], w[i + 1:])].add(w[i])
    for (n, i, _, _), signs in buckets.items():
        rel = "alt_i" if i == 0 else "alt_f" if i == n - 1 else "alt_m"
        for a in signs:
            for b in signs:
                if a != b:
                    ev[rel][a][b] += 1
    return ev, uses


def predict(target, labels, ev, axis, classes):
    """Log scores over classes for `target`, from signs in `labels` (target excluded)."""
    known = {s: lab_[axis] for s, lab_ in labels.items() if s != target}
    prior = Counter(known.values())
    scores = {c: math.log((prior[c] + 0.5) / (len(known) + 0.5 * len(classes))) for c in classes}
    for rel in RELS:
        table = {c: Counter() for c in classes}
        for a, ca in known.items():
            for b, n in ev[rel][a].items():
                if b in known:
                    table[ca][known[b]] += n
        items = [(known[y], n) for y, n in ev[rel][target].items() if y in known]
        if not items:
            continue
        for c in classes:
            tot = sum(table[c].values())
            for d, n in items:
                scores[c] += n * math.log((table[c][d] + 0.5) / (tot + 0.5 * len(classes)))
    return scores


def loo(labels, ev, uses, min_uses, classes_by_axis):
    out = {}
    for axis in (0, 1):
        classes = classes_by_axis[axis]
        ranks = []
        for t in labels:
            if uses[t] < min_uses:
                continue
            sc = predict(t, labels, ev, axis, classes)
            order = sorted(classes, key=lambda c: -sc[c])
            ranks.append(order.index(labels[t][axis]) + 1)
        n = len(ranks)
        out[axis] = (sum(1 for r in ranks if r == 1) / n, sum(1 for r in ranks if r <= 2) / n,
                     sum(1 / r for r in ranks) / n, n)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=200)
    ap.add_argument("--min-uses", type=int, default=5)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    types = list(lab.word_types(lab.select(a.corpus), min_len=2))
    ev, uses = collect(types)
    labels = {s: lab.cv(s) for s in uses if lab.cv(s)}
    classes_by_axis = (sorted({v[0] for v in labels.values()}), sorted({v[1] for v in labels.values()}))
    real = loo(labels, ev, uses, a.min_uses, classes_by_axis)
    rng = random.Random(a.seed)
    signs = sorted(labels)
    null = {0: [], 1: []}
    for _ in range(a.perms):
        vals = [labels[s] for s in signs]
        rng.shuffle(vals)
        res = loo(dict(zip(signs, vals)), ev, uses, a.min_uses, classes_by_axis)
        for axis in (0, 1):
            null[axis].append(res[axis])
    print(f"corpus {a.corpus}: {len(types)} word types, {len(labels)} grid signs")
    for axis, name in ((1, "vowel"), (0, "consonant")):
        top1, top2, mrr, n = real[axis]
        for k, label, val in ((0, "top-1", top1), (1, "top-2", top2), (2, "mean reciprocal rank", mrr)):
            vals = [x[k] for x in null[axis]]
            mean = sum(vals) / len(vals)
            p = (1 + sum(1 for v in vals if v >= val)) / (1 + len(vals))
            print(f"leave-one-out {name}, {label}: {val:.3f} on {n} signs (permuted labels mean {mean:.3f}, p {p:.4f})")
    print("-- signs outside the plain grid, best three values per axis with their share of the score mass")
    for t in sorted((s for s in uses if s not in labels and uses[s] >= a.min_uses), key=lambda s: -uses[s]):
        cells = []
        for axis, name in ((1, "V"), (0, "C")):
            sc = predict(t, labels, ev, axis, classes_by_axis[axis])
            m = max(sc.values())
            z = sum(math.exp(v - m) for v in sc.values())
            best = sorted(sc, key=lambda c: -sc[c])[:3]
            cells.append(name + ": " + " ".join(f"{c or '0'}={math.exp(sc[c] - m) / z:.2f}" for c in best))
        print(f"   {t}\tuses {uses[t]}\t" + "\t".join(cells))


if __name__ == "__main__":
    main()

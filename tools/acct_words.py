"""Search for further function words from arithmetic (H0015).

Every word (any length, clean) standing in entries with an exact quantity in 3 or more documents is
tested against a fixed list of relations. q is the entry's quantity; T a total-word entry.
  run_above      q = sum of a contiguous run of 2+ entries directly above
  column_above   q = sum of all 2+ entries above that carry one label (any label)
  run_below      q = sum of a contiguous run of 2+ entries directly below
  minus_total    q = a - t, a an earlier entry, t an earlier total entry
  minus_run      q = a - (sum of a run of 2+ entries directly above), a the entry before the run
  adjacent_diff  q = |difference of the two entries directly above|
  divisible      q is a multiple of n, n >= 3 the number of entries above since the previous total
  multiple_prev  q = m * (entry directly above), m >= 2
  sum_totals     q = sum of 2+ earlier total entries (all of them)
An inexact quantity ends a run. Statistic per (word, relation): number of hits. Null: exact
quantities shuffled within the document. Correction: minP over all (word, relation) pairs tested.
A pass needs family-wise p < 0.05, hits >= 3 and hits in 2 or more documents.

Usage: python -I tools/acct_words.py --corpus la@anon [--perms 5000] [--seed 1]
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_common as A  # noqa: E402
import lab  # noqa: E402

RELATIONS = ["run_above", "column_above", "run_below", "minus_total", "minus_run", "adjacent_diff",
             "divisible", "multiple_prev", "sum_totals"]


def runs(qs, start, step):
    """Sums of contiguous runs of 2+ exact entries walking from start."""
    s, n, i, out = 0, 0, start, []
    while 0 <= i < len(qs) and qs[i] is not None:
        s += qs[i]
        n += 1
        if n >= 2:
            out.append((s, i))
        i += step
    return out


def relations_at(ents, qs, k):
    q = qs[k]
    if q is None or q == 0:
        return
    above = runs(qs, k - 1, -1)
    if any(s == q for s, _ in above):
        yield 0
    cols = defaultdict(list)
    for i in range(k):
        if ents[i]["label"] and ents[i]["has"] and not ents[i]["is_total"]:
            cols[ents[i]["label"]].append(qs[i])
    if any(len(c) >= 2 and None not in c and sum(c) == q for c in cols.values()):
        yield 1
    if any(s == q for s, _ in runs(qs, k + 1, 1)):
        yield 2
    earlier = {qs[i] for i in range(k) if qs[i] is not None}
    if any(ents[t]["is_total"] and qs[t] is not None and q + qs[t] in
           {qs[i] for i in range(k) if i != t and qs[i] is not None} for t in range(k)):
        yield 3
    if earlier and any(i > 0 and qs[i - 1] is not None and qs[i - 1] - s == q for s, i in above):
        yield 4
    if k >= 2 and qs[k - 1] is not None and qs[k - 2] is not None and abs(qs[k - 1] - qs[k - 2]) == q:
        yield 5
    prev = max((i for i in range(k) if ents[i]["is_total"]), default=-1)
    n = sum(ents[i]["has"] for i in range(prev + 1, k))
    if n >= 3 and (q / n).denominator == 1:
        yield 6
    if k >= 1 and qs[k - 1] and q / qs[k - 1] >= 2 and (q / qs[k - 1]).denominator == 1:
        yield 7
    tots = [qs[i] for i in range(k) if ents[i]["is_total"] and ents[i]["has"]]
    if len(tots) >= 2 and None not in tots and sum(tots) == q:
        yield 8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    total = A.total_word(a.corpus)
    docs = A.documents(A.select(a.corpus), total)
    occ = defaultdict(set)
    for d, ents in docs.items():
        for e in ents:
            if A.qty(e) is not None:
                for w in set(e["words"]):
                    occ[w].add(d)
    words = sorted(w for w, ds in occ.items() if len(ds) >= 3)
    wid = {w: i for i, w in enumerate(words)}
    used = []  # (doc, ents, [(k, word ids)])
    for d, ents in docs.items():
        where = [(k, [wid[w] for w in set(e["words"]) if w in wid]) for k, e in enumerate(ents) if e["has"]]
        where = [(k, ws) for k, ws in where if ws]
        if where:
            used.append((d, ents, where))
    nw, nr = len(words), len(RELATIONS)

    def score(rng):
        m = np.zeros((nw, nr), dtype=np.int16)
        hitdocs = defaultdict(set)
        for d, ents, where in used:
            es = A.shuffled(ents, rng) if rng else ents
            qs = [A.qty(e) for e in es]
            for k, ws in where:
                for r in relations_at(es, qs, k):
                    for w in ws:
                        m[w, r] += 1
                        if rng is None:
                            hitdocs[(w, r)].add(d)
        return m.ravel(), hitdocs

    real, hitdocs = score(None)
    rng = random.Random(a.seed)
    null = np.stack([score(rng)[0] for _ in range(a.perms)])
    n = len(null)
    # p of every value against its own test's null, for the data and for each shuffle
    p_real = np.empty(nw * nr)
    p_null = np.empty((n, nw * nr))
    for j in range(nw * nr):
        s = np.sort(null[:, j])
        p_real[j] = (1 + n - np.searchsorted(s, real[j], "left")) / (1 + n)
        p_null[:, j] = (n - np.searchsorted(s, null[:, j], "left")) / n
    min_null = np.sort(p_null.min(axis=1))
    print(f"corpus {a.corpus}: {nw} words in 3+ documents x {nr} relations = {nw * nr} tests, "
          f"{int((null.max(axis=0) > 0).sum())} of them can occur under the shuffle, {a.perms} shuffles")
    print("word\trelation\thits\tdocs_with_hit\tdocs_with_word\tshuffle_mean\tp\tp_familywise\tverdict")
    passes = 0
    order = sorted((j for j in range(nw * nr) if real[j] > 0), key=lambda j: (p_real[j], -real[j]))
    for rank, j in enumerate(order):
        w, r = divmod(j, nr)
        pf = (1 + np.searchsorted(min_null, p_real[j], "right")) / (1 + n)
        nd = len(hitdocs[(w, r)])
        ok = pf < 0.05 and real[j] >= 3 and nd >= 2
        passes += bool(ok)
        if rank < 12 or ok:
            tag = "PASS" + (" (total word)" if words[w] == total else "") if ok else ""
            print(f"{lab.fmt(words[w])}\t{RELATIONS[r]}\t{real[j]}\t{nd}\t{len(occ[words[w]])}\t"
                  f"{null[:, j].mean():.2f}\t{p_real[j]:.4f}\t{pf:.4f}\t{tag}")
    print(f"passing pairs: {passes}")


if __name__ == "__main__":
    main()

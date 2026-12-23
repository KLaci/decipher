"""Find total words from arithmetic alone.

An entry is the run of tokens up to a quantity. An entry is a "sum hit" when its quantity equals
the sum of a contiguous run of two or more entries directly before it. Each word is scored by how
many of its entries are sum hits. Null: the quantities of each document are shuffled among its
entries, words stay in place; the p-value of a word compares its hits with the maximum over all
words in each shuffle (family-wise).

A second pass looks for grand totals: an entry whose quantity equals the sum of two or more earlier
sum-hit entries of the same document.

Usage: python3 -I tools/acct_totals.py --corpus la [--perms 2000] [--seed 1] [--by-doc]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402


def doc_entries(records, by_doc):
    """List of documents, each a list of (words, qty or None)."""
    groups = defaultdict(list)
    for r in records:
        groups[r["doc"] if by_doc else r["id"]].append(r)
    docs = []
    for key in sorted(groups):
        ents = []
        for r in sorted(groups[key], key=lambda r: r["id"]):
            for e in C.entries(r):
                ws = [w for w, clean in e["words"] if clean]
                q = e["qty"] if (e["qty"] is not None and e["exact"]) else None
                ents.append((ws, q))
        if sum(1 for _, q in ents if q is not None) >= 3:
            docs.append(ents)
    return docs


def sum_hits(qtys):
    """Indices k whose quantity is the sum of a contiguous run of >= 2 entries right before it."""
    hits = {}
    for k in range(2, len(qtys)):
        if qtys[k] is None or qtys[k] == 0:
            continue
        total, n = 0, 0
        for j in range(k - 1, -1, -1):
            if qtys[j] is None:
                break
            total += qtys[j]
            n += 1
            if n >= 2 and total == qtys[k]:
                hits[k] = n
                break
            if total > qtys[k]:
                break
    return hits


def score(docs, qty_lists):
    hit_count, grand = Counter(), Counter()
    for ents, qtys in zip(docs, qty_lists):
        hits = sum_hits(qtys)
        for k in hits:
            for w in set(ents[k][0]):
                hit_count[w] += 1
        hk = sorted(hits)
        for k in range(len(qtys)):
            if qtys[k] is None or k in hits:
                continue
            prev = [qtys[h] for h in hk if h < k]
            if len(prev) >= 2 and sum(prev) == qtys[k]:
                for w in set(ents[k][0]):
                    grand[w] += 1
    return hit_count, grand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--by-doc", action="store_true", help="join the faces of one object")
    a = ap.parse_args()
    docs = doc_entries(lab.select(a.corpus), a.by_doc)
    real_q = [[q for _, q in ents] for ents in docs]
    occ = Counter(w for ents in docs for ws, q in ents if q is not None for w in set(ws))
    hits, grand = score(docs, real_q)
    n_hit_entries = sum(len(sum_hits(q)) for q in real_q)
    rng = random.Random(a.seed)
    null_max, null_total, null_word = [], [], Counter()
    for _ in range(a.perms):
        perm_q = []
        for q in real_q:
            idx = [i for i, x in enumerate(q) if x is not None]
            vals = [q[i] for i in idx]
            rng.shuffle(vals)
            p = list(q)
            for i, v in zip(idx, vals):
                p[i] = v
            perm_q.append(p)
        h, _ = score(docs, perm_q)
        null_max.append(max(h.values()) if h else 0)
        null_total.append(sum(len(sum_hits(q)) for q in perm_q))
        for w, c in hits.items():
            if h.get(w, 0) >= c:
                null_word[w] += 1
    print(f"corpus {a.corpus}: {len(docs)} documents with 3+ exact quantities, "
          f"{sum(len(e) for e in docs)} entries")
    mean_total = sum(null_total) / len(null_total)
    p_total = (1 + sum(1 for x in null_total if x >= n_hit_entries)) / (1 + a.perms)
    print(f"sum-hit entries: {n_hit_entries}; shuffled mean {mean_total:.1f}, p = {p_total:.4f}")
    print(f"null max hits of any word: mean {sum(null_max) / len(null_max):.2f}, "
          f"95th pct {sorted(null_max)[int(0.95 * len(null_max))]}, max {max(null_max)}")
    print("word\thits\tentries_with_qty\tp_word\tp_familywise")
    for w, c in hits.most_common(12):
        p_w = (1 + null_word[w]) / (1 + a.perms)
        p_f = (1 + sum(1 for x in null_max if x >= c)) / (1 + a.perms)
        print(f"{lab.fmt(w)}\t{c}\t{occ[w]}\t{p_w:.4f}\t{p_f:.4f}")
    if grand:
        print("grand-total candidates (entry = sum of 2+ earlier sum hits):",
              ", ".join(f"{lab.fmt(w)} x{c}" for w, c in grand.most_common(5)))


if __name__ == "__main__":
    main()

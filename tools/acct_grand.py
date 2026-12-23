"""Grand totals (H0014).

In one document (faces joined), an entry k is a grand total if its exact quantity equals
  totals:       the sum of all other total-word entries with a quantity (at least 2 of them), or
  totals+tail:  the sum of all other total-word entries (at least 1) plus the exact non-total
                entries after the last of them, k excluded (at least 1 such entry).
All summands must be exact and stand anywhere in the document, k excluded.
Chance probability of an instance: share of document shuffles in which the same position qualifies.

Usage: python -I tools/acct_grand.py --corpus la@anon [--perms 20000] [--seed 1]
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_common as A  # noqa: E402
import lab  # noqa: E402


def instances(ents):
    out = {}
    for k in range(len(ents)):
        t = A.qty(ents[k])
        if t is None:
            continue
        tots = [i for i, e in enumerate(ents) if e["is_total"] and e["has"] and i != k]
        if not tots:
            continue
        qs = [A.qty(ents[i]) for i in tots]
        if any(q is None for q in qs):
            continue
        if len(tots) >= 2 and sum(qs) == t:
            out[k] = ("totals", len(tots), 0)
            continue
        tail = [A.qty(ents[i]) for i in range(max(tots) + 1, len(ents))
                if i != k and ents[i]["has"] and not ents[i]["is_total"]]
        if tail and all(q is not None for q in tail) and sum(qs) + sum(tail) == t:
            out[k] = ("totals+tail", len(tots), len(tail))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--perms", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    total = A.total_word(a.corpus)
    docs = A.documents(A.select(a.corpus), total)
    used = {d: e for d, e in docs.items() if any(x["is_total"] and x["has"] for x in e)}
    real = {d: instances(e) for d, e in used.items()}
    rng = random.Random(a.seed)
    hit = {(d, k): 0 for d, r in real.items() for k in r}
    counts = []
    for _ in range(a.perms):
        n = 0
        for d, ents in used.items():
            r = instances(A.shuffled(ents, rng))
            n += len(r)
            for k in r:
                if (d, k) in hit:
                    hit[(d, k)] += 1
        counts.append(n)
    n_real = sum(len(r) for r in real.values())
    n_multi = sum(sum(x["is_total"] and x["has"] for x in e) >= 2 for e in used.values())
    p = (1 + sum(c >= n_real for c in counts)) / (1 + a.perms)
    print(f"corpus {a.corpus}: {len(used)} documents with a total, {n_multi} with 2+ totals, {a.perms} shuffles")
    print(f"grand-total instances: {n_real}; shuffled mean {sum(counts) / len(counts):.2f}, p = {p:.4f}")
    print("doc\tentry\tform\ttotals\ttail\tquantity\tis_total_word\twords\tchance_p")
    shown = 0
    for d, r in real.items():
        for k, (form, nt, ntail) in r.items():
            e = used[d][k]
            shown += 1
            if shown <= 40:
                print(f"{d}\t{k}\t{form}\t{nt}\t{ntail}\t{A.qty(e)}\t{e['is_total']}\t"
                      f"{' '.join(lab.fmt(w) for w in e['words'])}\t{(1 + hit[(d, k)]) / (1 + a.perms):.4f}")
    if shown > 40:
        print(f"... {shown - 40} more")


if __name__ == "__main__":
    main()

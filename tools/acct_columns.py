"""Column-aware audit of every entry of the total word (H0013).

Candidate item sets for a total: all quantified non-total entries since the previous total, and the
entries of one label column (the total's own label, the label of the entry directly above) since the
previous total of that label. The label is the last logogram or single-sign word before the number.
A candidate needs 2 or more items. Classes, first that applies:
  damaged_total  the total's own quantity is not exact
  exact          the 'all' set, fully exact, sums to the total
  exact_column   a column set, fully exact, sums to the total
  no_list        no candidate has 2 items
  off_by_one     no lacuna, a fully exact candidate misses by exactly 1
  off_by_frac    no lacuna, a fully exact candidate misses by less than 1
  damaged        a lacuna in the section, or an inexact item in a candidate
  mismatch       otherwise
Null: exact quantities shuffled among the entries of the document.

Usage: python -I tools/acct_columns.py --corpus la@anon [--perms 10000] [--seed 1] [--list]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_common as A  # noqa: E402
import lab  # noqa: E402

CLASSES = ["exact", "exact_column", "off_by_one", "off_by_frac", "damaged", "damaged_total",
           "no_list", "mismatch"]


def classify(ents, k):
    """(class, misses) with misses = [(kind, label, total - sum, n items, fully exact)]."""
    sets, lacuna = A.candidate_sets(ents, k)
    t = A.qty(ents[k])
    if t is None:
        return "damaged_total", []
    res = []
    for kind, label, ids in sets:
        qs = [A.qty(ents[i]) for i in ids]
        clean = all(q is not None for q in qs)
        res.append((kind, label, t - sum(q for q in qs if q is not None), len(ids), clean))
    usable = [r for r in res if r[3] >= 2]
    for kind, name in (("all", "exact"), ("column", "exact_column")):
        if any(r[0] == kind and r[4] and r[2] == 0 for r in usable):
            return name, res
    if not usable:
        return "no_list", res
    if not lacuna:
        if any(r[4] and abs(r[2]) == 1 for r in usable):
            return "off_by_one", res
        if any(r[4] and 0 < abs(r[2]) < 1 for r in usable):
            return "off_by_frac", res
    if lacuna or any(not r[4] for r in usable):
        return "damaged", res
    return "mismatch", res


def tally(docs):
    out = Counter()
    for ents in docs:
        for k, e in enumerate(ents):
            if e["is_total"] and e["has"]:
                out[classify(ents, k)[0]] += 1
    return out


def fmt_q(q):
    return str(q) if q.denominator == 1 or abs(q) < 1 else f"{'-' if q < 0 else ''}{int(abs(q))} {abs(q) - int(abs(q))}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--perms", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    total = A.total_word(a.corpus)
    docs = A.documents(A.select(a.corpus), total)
    used = {d: e for d, e in docs.items() if any(x["is_total"] and x["has"] for x in e)}
    real = tally(used.values())
    rng = random.Random(a.seed)
    null = [tally([A.shuffled(e, rng) for e in used.values()]) for _ in range(a.perms)]
    groups = {c: [c] for c in CLASSES}
    groups["exact+exact_column"] = ["exact", "exact_column"]
    print(f"corpus {a.corpus}: total word {lab.fmt(total)}, {len(used)} documents, "
          f"{sum(real.values())} total entries, {a.perms} shuffles")
    print("class\tn\tshuffle_mean\tp(shuffle>=n)")
    for name, cs in groups.items():
        n = sum(real[c] for c in cs)
        ns = [sum(x[c] for c in cs) for x in null]
        p = (1 + sum(v >= n for v in ns)) / (1 + a.perms)
        print(f"{name}\t{n}\t{sum(ns) / len(ns):.2f}\t{p:.4f}")
    if a.list:
        print("\ndoc\tentry\tclass\ttotal\tlabel\tmisses (set[label] total-sum /items; * = set has inexact items)")
        for d, ents in used.items():
            for k, e in enumerate(ents):
                if not (e["is_total"] and e["has"]):
                    continue
                c, res = classify(ents, k)
                t = A.qty(e)
                cells = [f"{kind}[{l or ''}] {fmt_q(m)} /{n}{'' if clean else '*'}" for kind, l, m, n, clean in res]
                print(f"{d}\t{k}\t{c}\t{fmt_q(t) if t is not None else '?'}\t{e['label'] or ''}\t{'; '.join(cells)}")


if __name__ == "__main__":
    main()

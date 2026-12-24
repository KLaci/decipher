"""Adversary batch 4, P4 follow-up: one free choice the search did not list. A single sign standing as a
word is counted together with the only multi-sign word of 3 or more documents that begins with it
(a sign used as the short form of a word). tools/acct_words.py then runs unchanged.

Usage: .venv/bin/python -I tools/adversary/b4_p4b.py [--perms 5000] [--seed 1]
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_common as A  # noqa: E402
import acct_words as AW  # noqa: E402
import lab  # noqa: E402

ORIG = A.documents


def pooled(records, total):
    docs = ORIG(records, total)
    occ = defaultdict(set)
    for d, ents in docs.items():
        for e in ents:
            if A.qty(e) is not None:
                for w in set(e["words"]):
                    occ[w].add(d)
    starts = defaultdict(list)
    for w, ds in occ.items():
        if len(w) >= 2 and len(ds) >= 3:
            starts[w[0]].append(w)
    mapping = {(s,): ws[0] for s, ws in starts.items() if len(ws) == 1 and (s,) in occ}
    print("pooled short forms: " + "; ".join(f"{k[0]} ({len(occ[k])} documents) with {lab.fmt(v)} ({len(occ[v])})"
                                             for k, v in sorted(mapping.items())))
    for ents in docs.values():
        for e in ents:
            e["words"] = list(dict.fromkeys(mapping.get(w, w) for w in e["words"]))
    return docs


def detail(corpus, word):
    """Every entry of the pooled word: document, half, its number, the two numbers above, relations met."""
    total = A.total_word(corpus)
    recs = A.select(corpus)
    half = {r["doc"]: r.get("half", "") for r in recs}
    plain = ORIG(recs, total)
    docs = pooled(recs, total)
    print("doc\thalf\tentry\twritten_as\tnumber\ttwo_entries_above (number, words, T for a total entry)\trelations_met")
    for d, ents in docs.items():
        qs = [A.qty(e) for e in ents]
        for k, e in enumerate(ents):
            if word in e["words"] and e["has"]:
                rel = [AW.RELATIONS[r] for r in AW.relations_at(ents, qs, k)] if qs[k] is not None else ["(inexact)"]
                above = "; ".join(f"{qs[i] if qs[i] is not None else '?'} {','.join(lab.fmt(w) for w in ents[i]['words']) or '-'}"
                                  f"{' T' if ents[i]['is_total'] else ''}" for i in (k - 2, k - 1) if i >= 0)
                form = ",".join(lab.fmt(w) for w in plain[d][k]["words"])
                print(f"{d}\t{half[d]}\t{k}\t{form}\t{qs[k]}\t{above}\t{' '.join(rel) or '-'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--detail", help="list every entry of this pooled word, for example S103-S133")
    a = ap.parse_args()
    if a.detail:
        detail(a.corpus, tuple(a.detail.split("-")))
        return
    A.documents = pooled
    sys.argv = ["acct_words.py", "--corpus", a.corpus, "--perms", str(a.perms), "--seed", str(a.seed)]
    AW.main()


if __name__ == "__main__":
    main()

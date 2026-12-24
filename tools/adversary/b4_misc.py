"""Adversary batch 4, small counts cited in the report: vessel label tokens (P3) and the shape of the
accounts the word search sees (P4).

Usage: .venv/bin/python -I tools/adversary/b4_misc.py
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_common as A  # noqa: E402
import lab  # noqa: E402
import vessel_names as VN  # noqa: E402


def main():
    recs = lab.select("la")
    rows = []
    for r in recs:
        for t in r["tokens"]:
            if t["t"] == "W" and t.get("label_of"):
                sk = VN.label_skeleton(t["signs"]) if all(t["signs"]) else None
                rows.append((r["id"], r["half"], t["label_of"], "-".join(s or "?" for s in t["signs"]), t["clean"], sk))
    used = [x for x in rows if x[4] and x[5] and len(x[5]) >= 2]
    print(f"P3: vessel label tokens {len(rows)}, clean {sum(x[4] for x in rows)}, used {len(used)}; "
          f"documents of the used labels: {dict(Counter(x[0] for x in used))}")

    total = A.total_word("la@anon")
    docs = A.documents(lab.select("la@anon"), total)
    n_ent = sum(e["has"] for ents in docs.values() for e in ents)
    n_exact = sum(A.qty(e) is not None for ents in docs.values() for e in ents)
    with3 = sum(1 for ents in docs.values() if sum(A.qty(e) is not None for e in ents) >= 3)
    occ = defaultdict(set)
    for d, ents in docs.items():
        for e in ents:
            if A.qty(e) is not None:
                for w in set(e["words"]):
                    occ[w].add(d)
    by = Counter(min(len(ds), 6) for ds in occ.values())
    tot_docs = sum(1 for ents in docs.values() if any(e["is_total"] and e["has"] for e in ents))
    print(f"P4: documents {len(docs)}, entries with a number {n_ent}, of them exact {n_exact}; documents with 3 or more exact entries {with3}; "
          f"documents with a total entry {tot_docs}")
    print(f"P4: words before an exact number, by number of documents (6 = 6 or more): {dict(sorted(by.items()))}; "
          f"tested (3 or more) {sum(n for k, n in by.items() if k >= 3)}, untested {sum(n for k, n in by.items() if k < 3)}")


if __name__ == "__main__":
    main()

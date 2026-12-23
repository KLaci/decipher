"""Aggregate facts about the open split and the Linear B control, and a check that no locked id is in the open files.

Usage: python3 -I tools/adversary/corpus_stats.py
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from lock import doc_key, is_locked  # noqa: E402

la = C.load("open")
locked_ids = {l.strip() for l in (ROOT / "locked" / "ids.txt").read_text().splitlines() if l.strip()}
ids = {r["id"] for r in la}
print("open records", len(la), "documents", len({r["doc"] for r in la}))
print("open ids listed in locked/ids.txt:", len(ids & locked_ids))
print("open ids that tools/lock.py calls locked:", sum(1 for i in ids if is_locked(i)))
print("open doc keys shared with a locked id:", len({doc_key(i) for i in ids} & {doc_key(i) for i in locked_ids}))
print("halves:", Counter(r["half"] for r in la))
site_words = Counter()
for r, _, w in C.words(la, clean=True, min_len=2):
    site_words[r["site"]] += 1
print("clean 2+ word tokens by site:", site_words.most_common(12), "total", sum(site_words.values()))
print("clean 2+ word tokens by class:", Counter(r["cls"] for r, _, w in C.words(la, clean=True, min_len=2)).most_common())
for ml in (2, 3, 4):
    t = lab.word_types(la, min_len=ml)
    print(f"types of {ml}+ signs: {len(t)}, tokens {sum(t.values())}; strict (undotted) types {len(lab.word_types(la, min_len=ml, strict=True))}")
t = lab.word_types(la, min_len=2)
print("length distribution of types:", sorted(Counter(len(w) for w in t).items()))
print("most frequent types:", [(lab.fmt(w), n) for w, n in t.most_common(15)])
lb = C.load("lb")
print("LB records", len(lb), "sites", Counter(r["site"] for r in lb).most_common(12))
for ml in (2, 3, 4):
    t = lab.word_types(lb, min_len=ml)
    print(f"LB types of {ml}+ signs: {len(t)}, tokens {sum(t.values())}")
for seed in range(1, 6):
    cut = lab.lb_cut(lb, seed)
    t2, t3 = lab.word_types(cut, min_len=2), lab.word_types(cut, min_len=3)
    print(f"lb-cut:{seed}: {len(cut)} docs, tokens {sum(t2.values())}, types2+ {len(t2)}, types3+ {len(t3)}, "
          f"length dist {sorted(Counter(len(w) for w in t2).items())}")

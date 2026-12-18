"""Quick replication target from Davis 2026, ch. 6 (printed pp. 229 to 230).

Counts unique word-internal pairs among the 50 syllabograms shared by Linear A and Linear B.
Book: LB 1,527, LA 841, both 607, LA-only 234, LB-only 920 (LB from DAMOS, LA from Younger).
Prints aggregates only.

Usage: python3 -I tools/pair_counts.py <kaphtor corpus.json> <damos-corpus.json>
"""
import json
import re
import sys
import unicodedata

SIGNS = set(
    "a da ja ka ma na pa qa ra sa ta wa za e de je ke me ne qe re se te "
    "i di ki mi ni pi qi ri si ti wi o ko po ro to u du ju ku mu nu pu ru su tu zu".split()
)
assert len(SIGNS) == 50


def clean(sign):
    # drop underdots and other combining marks that flag uncertain readings
    s = unicodedata.normalize("NFD", sign)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().strip("[]⟦⟧<>'\"?!⌞⌟()")


def pairs_of(words):
    pairs, signs_seen, words_used = set(), 0, 0
    for w in words:
        parts = [clean(p) for p in w.split("-")]
        if len(parts) < 2:
            continue
        words_used += 1
        signs_seen += len(parts)
        for a, b in zip(parts, parts[1:]):
            if a in SIGNS and b in SIGNS:
                pairs.add((a, b))
    return pairs, signs_seen, words_used


def la_words(path):
    d = json.load(open(path, encoding="utf-8"))
    for rec in d.values():
        for t in rec.get("transliteratedWords", []):
            if isinstance(t, str) and "-" in t:
                yield t


def lb_words(path):
    d = json.load(open(path, encoding="utf-8"))
    for doc in d["documents"]:
        for tok in re.split(r"[\s,/]+", doc.get("content") or ""):
            if "-" in tok and not tok.startswith("."):
                yield tok


def main():
    la, la_signs, la_n = pairs_of(la_words(sys.argv[1]))
    lb, lb_signs, lb_n = pairs_of(lb_words(sys.argv[2]))
    print(f"LA: {la_n} multi-sign word tokens, {la_signs} signs in them, {len(la)} unique pairs (book 841)")
    print(f"LB: {lb_n} multi-sign word tokens, {lb_signs} signs in them, {len(lb)} unique pairs (book 1527)")
    print(f"both: {len(la & lb)} (book 607)")
    print(f"LA only: {len(la - lb)} (book 234), share of LA pairs {len(la - lb) / len(la):.1%} (book 27.8%)")
    print(f"LB only: {len(lb - la)} (book 920), share of LB pairs {len(lb - la) / len(lb):.1%} (book 60.2%)")
    print(f"either: {len(la | lb)} (book 1761)")


if __name__ == "__main__":
    main()

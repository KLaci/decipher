"""The locked test set: a fixed fifth of all documents, chosen by hash of the document id.

A document is locked if sha256(SEED + ":" + document key) falls in the lowest fifth. The rule
depends on nothing but the id, so it gives the same answer for every source and every future
edition, and it was committed before any analysis ran. Documents in ALWAYS are locked as well.

Usage: python3 -I tools/lock.py <kaphtor corpus.json>   # prints the locked ids and a summary
"""
import hashlib
import json
import re
import sys

SEED = "decipher-lock-v1"
FRACTION = 0.2
# The Knossos ivory sceptre (Kanta, Nakassis, Palaima, Perna 2025): locked whatever id it gets.
ALWAYS = {"KNZg57", "KNZg58"}


def doc_key(record_id):
    """Faces of one object share a key: HT123+124a and HT123+124b are one document."""
    rid = re.sub(r"\s+", "", record_id)
    return re.sub(r"(?<=\d)[a-z]$", "", rid)


def is_locked(record_id):
    key = doc_key(record_id)
    if key in ALWAYS:
        return True
    h = hashlib.sha256(f"{SEED}:{key}".encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big") / 2**64 < FRACTION


def main():
    corpus = json.load(open(sys.argv[1], encoding="utf-8"))
    locked = sorted(r for r in corpus if is_locked(r))
    docs = {doc_key(r) for r in corpus}
    locked_docs = {doc_key(r) for r in locked}
    words = lambda ids: sum(
        1 for r in ids for t in corpus[r].get("transliteratedWords", []) if isinstance(t, str) and "-" in t
    )
    for r in locked:
        print(r)
    print(
        f"# {len(locked)} of {len(corpus)} records, {len(locked_docs)} of {len(docs)} documents, "
        f"{words(locked)} of {words(corpus)} multi-sign words",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()

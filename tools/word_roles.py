"""Which words open documents, and which close them, more often than their frequency explains?

For every word type found in --min-docs or more texts: the number of texts in which it is the
first word (role "first"), the second word ("second") or the last word ("last"). Null: the order of the words inside
each text is shuffled. The family-wise p of a type is the share of shuffles in which some type
has a pointwise p as small as its own. Texts with fewer than three words are left out.

Usage: python3 -I tools/word_roles.py --corpus la@anon [--min-docs 3] [--min-len 2] [--max-len 99]
           [--roles first,last] [--perms 5000] [--seed 1]
--max-len limits the word types that are tested; the texts keep all words of --min-len or more.
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--min-docs", type=int, default=3)
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--max-len", type=int, default=99)
    ap.add_argument("--roles", default="first,last")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    texts = []
    for r in lab.select(a.corpus):
        ws = [tuple(t["signs"]) for t in r["tokens"]
              if t["t"] == "W" and t["clean"] and len(t["signs"]) >= a.min_len]
        if len(ws) >= 3:
            texts.append(ws)
    docs = Counter(w for ws in texts for w in set(ws))
    types = sorted(w for w, n in docs.items() if n >= a.min_docs and len(w) <= a.max_len)
    idx = {w: i for i, w in enumerate(types)}
    print(f"corpus {a.corpus}: {len(texts)} texts of 3+ words, {len(types)} word types in {a.min_docs}+ texts")
    if not types:
        return
    for role, pick in (("first", 0), ("second", 1), ("last", -1)):
        if role not in a.roles.split(","):
            continue
        real = np.zeros(len(types), dtype=int)
        for ws in texts:
            if ws[pick] in idx:
                real[idx[ws[pick]]] += 1
        null = np.zeros((a.perms, len(types)), dtype=int)
        for k in range(a.perms):
            for ws in texts:
                w = ws[rng.randrange(len(ws))]  # a uniformly chosen word is what a shuffle puts first
                if w in idx:
                    null[k, idx[w]] += 1
        # pointwise p of every count under the null, for the real row and for each null row
        ge = (null[None, :, :] >= null[:, None, :]).sum(axis=1) if a.perms <= 1500 else None
        p_real = ((null >= real).sum(axis=0) + 1) / (a.perms + 1)
        if ge is not None:
            p_null = ge / a.perms
        else:
            order = np.sort(null, axis=0)
            p_null = np.empty(null.shape)
            for j in range(len(types)):
                p_null[:, j] = (a.perms - np.searchsorted(order[:, j], null[:, j], side="left")) / a.perms
        min_null = p_null.min(axis=1)
        print(f"-- role {role}")
        for j in np.argsort(p_real)[:a.top]:
            fw = ((min_null <= p_real[j]).sum() + 1) / (a.perms + 1)
            print(f"   {lab.fmt(types[j]):24s} {real[j]:2d} of {docs[types[j]]:2d} texts  expected {null[:, j].mean():5.2f}  "
                  f"p {p_real[j]:.4f}  family-wise p {fw:.4f}")


if __name__ == "__main__":
    main()

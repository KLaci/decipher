"""Which words stand directly before a sign for goods, or before a number, more often than chance?

A slot is the place of a clean word of --min-len or more signs. A slot is "before goods" when
the next token, dividers and line breaks aside, is a logogram, and "before a number" when it is
a number or a fraction. For every word type with --min-uses or more uses in texts of two or
more slots: its uses in such slots. Null: the words of each text dealt out again among its
slots. Family-wise p: the share of deals in which some type has a pointwise p as small.

Usage: python3 -I tools/word_before.py --corpus la@anon [--min-uses 4] [--min-len 2] [--perms 5000] [--seed 1]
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
    ap.add_argument("--min-uses", type=int, default=4)
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--deal-once", type=int, default=0, help="control: deal the words of each text once first, with this seed")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    texts = []  # (words, goods flags, number flags)
    for r in lab.select(a.corpus):
        toks = r["tokens"]
        ws, goods, nums = [], [], []
        for i, t in enumerate(toks):
            if t["t"] != "W" or not t["clean"] or len(t["signs"]) < a.min_len:
                continue
            j = i + 1
            while j < len(toks) and toks[j]["t"] in ("D", "B"):
                j += 1
            nxt = toks[j]["t"] if j < len(toks) else ""
            ws.append(tuple(t["signs"]))
            goods.append(nxt == "L")
            nums.append(nxt in ("N", "F"))
        if len(ws) >= 2:
            texts.append((ws, goods, nums))
    if a.deal_once:
        deal = random.Random(a.deal_once)
        for ws, _, _ in texts:
            deal.shuffle(ws)
    uses = Counter(w for ws, _, _ in texts for w in ws)
    types = sorted(w for w, n in uses.items() if n >= a.min_uses)
    idx = {w: i for i, w in enumerate(types)}
    print(f"corpus {a.corpus}: {len(texts)} texts of 2+ words, {len(types)} word types with {a.min_uses}+ uses")
    if not types:
        return
    for role, col in (("before goods", 1), ("before a number", 2)):
        real = np.zeros(len(types), dtype=int)
        for text in texts:
            for w, flag in zip(text[0], text[col]):
                if flag and w in idx:
                    real[idx[w]] += 1
        null = np.zeros((a.perms, len(types)), dtype=int)
        for k in range(a.perms):
            for text in texts:
                ws = text[0][:]
                rng.shuffle(ws)
                for w, flag in zip(ws, text[col]):
                    if flag and w in idx:
                        null[k, idx[w]] += 1
        p_real = ((null >= real).sum(axis=0) + 1) / (a.perms + 1)
        order = np.sort(null, axis=0)
        p_null = np.empty(null.shape)
        for j in range(len(types)):
            p_null[:, j] = (a.perms - np.searchsorted(order[:, j], null[:, j], side="left")) / a.perms
        min_null = p_null.min(axis=1)
        print(f"-- role {role}")
        for j in np.argsort(p_real)[:a.top]:
            fw = ((min_null <= p_real[j]).sum() + 1) / (a.perms + 1)
            print(f"   {lab.fmt(types[j]):24s} {real[j]:2d} of {uses[types[j]]:2d} uses  expected {null[:, j].mean():5.2f}  "
                  f"p {p_real[j]:.4f}  family-wise p {fw:.4f}")


if __name__ == "__main__":
    main()

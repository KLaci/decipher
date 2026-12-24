"""Adversary batch 5, Q4 (H0042): the word that stands before goods signs, under other free choices.

Re-implements the statistic and the null of tools/word_before.py (same random draws for the role
"before goods" at the same seed), adds an exact pointwise p, a null that keeps the first word of
each text in place, and the alternatives of every free choice.

Usage: python3 -I tools/adversary/b5_q4.py [--big 100000]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402

SARA, KURO = ("SA", "RA2"), ("KU", "RO")


def build(records, min_len=2, skip=("D", "B"), single_goods=False, by_doc=False):
    if by_doc:
        groups = defaultdict(list)
        for r in records:
            groups[r["doc"]].append(r)
        units = []
        for doc in sorted(groups):
            toks = []
            for r in sorted(groups[doc], key=lambda r: r["id"]):
                toks += r["tokens"] + [{"t": "B"}]
            units.append((toks, groups[doc][0]))
    else:
        units = [(r["tokens"], r) for r in records]
    texts = []
    for toks, r in units:
        ws, goods, nums = [], [], []
        for i, t in enumerate(toks):
            if t["t"] != "W" or not t["clean"] or len(t["signs"]) < min_len:
                continue
            j = i + 1
            while j < len(toks) and toks[j]["t"] in skip:
                j += 1
            nx = toks[j] if j < len(toks) else {"t": ""}
            ws.append(tuple(t["signs"]))
            goods.append(nx["t"] == "L" or (single_goods and nx["t"] == "W" and len(nx["signs"]) == 1))
            nums.append(nx["t"] in ("N", "F"))
        if len(ws) >= 2:
            texts.append((ws, goods, nums, r))
    return texts


def test(texts, col, perms, seed, min_uses=4, fixed_first=False):
    rng = random.Random(seed)
    uses = Counter(w for t in texts for w in t[0])
    types = sorted(w for w, n in uses.items() if n >= min_uses)
    idx = {w: i for i, w in enumerate(types)}
    if not types:
        return []
    real = np.zeros(len(types), dtype=int)
    for t in texts:
        for w, flag in zip(t[0], t[col]):
            if flag and w in idx:
                real[idx[w]] += 1
    null = np.zeros((perms, len(types)), dtype=np.int32)
    for k in range(perms):
        for t in texts:
            ws = t[0][:]
            if fixed_first:
                rest = ws[1:]
                rng.shuffle(rest)
                ws = ws[:1] + rest
            else:
                rng.shuffle(ws)
            for w, flag in zip(ws, t[col]):
                if flag and w in idx:
                    null[k, idx[w]] += 1
    p_real = ((null >= real).sum(axis=0) + 1) / (perms + 1)
    order = np.sort(null, axis=0)
    p_null = np.empty(null.shape)
    for j in range(len(types)):
        p_null[:, j] = (perms - np.searchsorted(order[:, j], null[:, j], side="left")) / perms
    min_null = p_null.min(axis=1)
    out = []
    for j in range(len(types)):
        fw = ((min_null <= p_real[j]).sum() + 1) / (perms + 1)
        out.append((types[j], int(real[j]), uses[types[j]], float(null[:, j].mean()), float(p_real[j]), float(fw)))
    return sorted(out, key=lambda r: (r[4], r[5]))


def exact_p(texts, col, w, fixed_first=False):
    """Exact pointwise p of one type: a hypergeometric draw in every text, convolved."""
    dist, real = {0: 1.0}, 0
    for t in texts:
        ws, flags = list(t[0]), list(t[col])
        if fixed_first:
            real += ws[0] == w and flags[0]
            if ws[0] == w and flags[0]:
                dist = {k + 1: p for k, p in dist.items()}
            ws, flags = ws[1:], flags[1:]
        n, m, g = len(ws), ws.count(w), sum(flags)
        if not m:
            continue
        real += sum(1 for x, f in zip(ws, flags) if x == w and f)
        pmf = {k: comb(g, k) * comb(n - g, m - k) / comb(n, m) for k in range(max(0, m - (n - g)), min(m, g) + 1)}
        new = defaultdict(float)
        for k0, p0 in dist.items():
            for k1, p1 in pmf.items():
                new[k0 + k1] += p0 * p1
        dist = dict(new)
    return real, sum(k * p for k, p in dist.items()), sum(p for k, p in dist.items() if k >= real)


def row(res, w):
    for r in res:
        if r[0] == w:
            return f"{lab.fmt(w)} {r[1]} of {r[2]}, expected {r[3]:.2f}, p {r[4]:.4f}, family-wise {r[5]:.4f}"
    return f"{lab.fmt(w)} not among the types tested"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--big", type=int, default=100000)
    a = ap.parse_args()
    la = lab.select("la")
    base = build(la)
    print(f"Linear A open split, named: {len(base)} texts of 2+ words")
    print("== the texts that hold SA-RA2 (word:g = directly before a goods sign, word:n = before a number)")
    for ws, goods, nums, r in base:
        if SARA in ws:
            print(f"   {r['id']} {r['site'][:14]} {r['cls']}: " + " ".join(
                lab.fmt(w) + (":g" if g else ":n" if n else ":-") for w, g, n in zip(ws[:14], goods, nums))
                + (" ..." if len(ws) > 14 else ""))
    for col, role, w in ((1, "before goods", SARA), (2, "before a number", KURO)):
        real, exp, p = exact_p(base, col, w)
        print(f"== {lab.fmt(w)}, role {role}: {real} uses in the role, expected {exp:.2f}, exact pointwise p {p:.5f}")
        real, exp, p = exact_p(base, col, w, fixed_first=True)
        print(f"   first word of each text kept in place: expected {exp:.2f}, exact pointwise p {p:.5f}")
        big = test(base, col, a.big, 11, 4)
        print(f"   {a.big} deals, seed 11: " + row(big, w))
        big = test(base, col, a.big // 2, 12, 4, fixed_first=True)
        print(f"   {a.big // 2} deals, first word kept, seed 12: " + row(big, w))
        fws = []
        for seed in range(1, 11):
            res = test(base, col, 5000, seed, 4)
            fws.append(next(r[5] for r in res if r[0] == w))
        print(f"   family-wise p at 5,000 deals, seeds 1 to 10: " + " ".join(f"{x:.4f}" for x in fws))
    print("== free choices (5,000 deals, seed 1); the SA-RA2 row and the best row of each run, role before goods")
    variants = [
        ("registered", dict()),
        ("min uses 3", dict(min_uses=3)), ("min uses 5", dict(min_uses=5)), ("min uses 6", dict(min_uses=6)),
        ("words of 1+ signs", dict(min_len=1)), ("words of 3+ signs", dict(min_len=3)),
        ("a line break ends the search", dict(skip=("D",))),
        ("damaged places skipped too", dict(skip=("D", "B", "X"))),
        ("a single sign after the word counts as goods", dict(single_goods=True)),
        ("faces of one object joined", dict(by_doc=True)),
        ("first word of each text kept in place", dict(fixed_first=True)),
    ]
    subsets = [("tablets only", [r for r in la if r["cls"] == "tablet"]),
               ("Haghia Triada only", [r for r in la if r["site"] == "Haghia Triada"]),
               ("explore half", [r for r in la if r["half"] == "explore"]),
               ("confirm half", [r for r in la if r["half"] == "confirm"])]
    for name, kw in variants:
        kw = dict(kw)
        mu, ff = kw.pop("min_uses", 4), kw.pop("fixed_first", False)
        texts = build(la, **kw)
        res = test(texts, 1, 5000, 1, mu, ff)
        best = res[0]
        print(f"   {name:46s} {len(texts)} texts, {len(res)} types | {row(res, SARA)} | best {lab.fmt(best[0])} p {best[4]:.4f} fw {best[5]:.4f}")
    for name, recs in subsets:
        texts = build(recs)
        res = test(texts, 1, 5000, 1, 4)
        print(f"   {name:46s} {len(texts)} texts, {len(res)} types | {row(res, SARA)}")
        real, exp, p = exact_p(texts, 1, SARA)
        print(f"   {'':46s} exact: {real} in the role, expected {exp:.2f}, p {p:.5f}")
    print("== the registered control: words of each text dealt once first, 40 seeds, 2,000 deals each")
    lows = []
    for seed in range(1, 41):
        texts = [(t[0][:], t[1], t[2], t[3]) for t in base]
        deal = random.Random(seed)
        for t in texts:
            deal.shuffle(t[0])
        res = test(texts, 1, 2000, 1, 4)
        lows.append(min(r[5] for r in res))
    print(f"   smallest family-wise p below 0.025 in {sum(x < 0.025 for x in lows)} of 40, below 0.05 in {sum(x < 0.05 for x in lows)}")
    print("== Linear B, role before goods: every type under family-wise 0.025")
    for spec, perms in (("lb-cut:1", 5000), ("lb-cut:2", 5000), ("lb-cut:3", 5000), ("lb-cut:4", 5000), ("lb", 1000)):
        texts = build(lab.select(spec))
        res = test(texts, 1, perms, 1, 4)
        sig = [r for r in res if r[5] < 0.025]
        print(f"   {spec}: {len(texts)} texts, {len(res)} types; " + ("; ".join(
            f"{lab.fmt(r[0])} {r[1]}/{r[2]} exp {r[3]:.1f} fw {r[5]:.4f}" for r in sig[:14]) or "none"))
        res2 = test(texts, 2, perms, 2, 4)
        sig2 = [r for r in res2 if r[5] < 0.025]
        print(f"      before a number: " + ("; ".join(
            f"{lab.fmt(r[0])} {r[1]}/{r[2]} exp {r[3]:.1f} fw {r[5]:.4f}" for r in sig2[:10]) or "none"))


if __name__ == "__main__":
    main()

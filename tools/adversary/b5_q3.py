"""Adversary batch 5, Q3 (H0040): what the 28 neighbouring fraction pairs are made of.

Counts kinds, documents and sites behind the consistency test, repeats it with whole compounds or
documents as the unit, and breaks the descending test down by compound.

Usage: python3 -I tools/adversary/b5_q3.py [--corpus la] [--perms 100000] [--seed 1]
"""
import argparse
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402


def nm(ch):
    try:
        return unicodedata.name(ch).split()[-1]
    except ValueError:
        return "U+%04X" % ord(ch)


def a_stat(pairs):
    order = Counter(pairs)
    return sum(max(order[(x, y)], order[(y, x)]) for x, y in {tuple(sorted(p)) for p in pairs})


def a_test(pairs, clusters, perms, rng):
    """Consistency statistic; every cluster of pairs is turned round together."""
    real, ge = a_stat(pairs), 0
    keys = sorted(set(clusters))
    for _ in range(perms):
        flip = {k: rng.random() < 0.5 for k in keys}
        ge += a_stat([(y, x) if flip[k] else (x, y) for (x, y), k in zip(pairs, clusters)]) >= real
    return real, len(pairs), len(keys), (ge + 1) / (perms + 1)


def tail(k, n):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    single, comps = defaultdict(Counter), []
    for r in lab.select(a.corpus):
        for t in r["tokens"]:
            if t["t"] != "F":
                continue
            g = t.get("g", "")
            if len(g) == 1 and t["v"] is not None:
                single[g][t["v"]] += 1
            elif len(g) >= 2:
                comps.append((r, t, g))
    value = {g: Fraction(c.most_common(1)[0][0]) for g, c in single.items()}
    print("single glyphs and their values in the transliteration:")
    for g, c in sorted(single.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"   {nm(g):6s} U+{ord(g):05X}  " + ", ".join(f"{v} x{n}" for v, n in c.most_common()))
    print(f"compound tokens: {len(comps)}")
    rows = []
    for r, t, g in comps:
        known = all(x in value for x in g)
        rows.append({"doc": r["doc"], "id": r["id"], "site": r["site"], "half": r["half"], "scribe": r.get("scribe") or "",
                     "g": g, "name": "+".join(nm(x) for x in g), "v": t["v"], "ok": t["ok"], "approx": t.get("approx"),
                     "sum": sum((value[x] for x in g), Fraction(0)) if known else None})
    for name, n in Counter(x["name"] for x in rows).most_common():
        ex = [x for x in rows if x["name"] == name]
        vals = Counter(str(x["v"]) for x in ex)
        print(f"   {name:12s} x{n}  documents {len({x['doc'] for x in ex})}, sites {len({x['site'] for x in ex})} "
              f"({', '.join(sorted({x['site'] for x in ex}))[:60]}); value in the transliteration {dict(vals)}; "
              f"sum of its glyph values {ex[0]['sum']}; halves {dict(Counter(x['half'] for x in ex))}")
    pairs, meta = [], []
    for x in rows:
        for p, q in zip(x["g"], x["g"][1:]):
            if p != q:
                pairs.append((p, q))
                meta.append(x)
    kinds = Counter(tuple(sorted(p)) for p in pairs)
    print(f"neighbouring pairs of different glyphs: {len(pairs)}, kinds {len(kinds)}; kinds seen more than once: "
          + ", ".join(f"{nm(k[0])}/{nm(k[1])} x{n}" for k, n in kinds.most_common() if n > 1))
    print(f"   pairs in code point order (the order of the sign list): {sum(ord(p) < ord(q) for p, q in pairs)} of {len(pairs)}")
    print("A  consistency, with different units turned round together (pairs, units, p):")
    units = [("every pair on its own (registered)", list(range(len(pairs)))),
             ("the pairs of one compound token together", [id(m) for m in meta]),
             ("one kind inside one document together", [(m["doc"], tuple(sorted(p))) for m, p in zip(meta, pairs)]),
             ("one kind at one site together", [(m["site"], tuple(sorted(p))) for m, p in zip(meta, pairs)]),
             ("one compound spelling together", [m["name"] for m in meta])]
    for name, cl in units:
        real, n, k, p = a_test(pairs, cl, a.perms, rng)
        print(f"   {name:42s} {real} of {n}, {k} units, p {p:.5f}")
    seen, upairs = set(), []
    for m, p in zip(meta, pairs):
        if (m["name"], p) not in seen:
            seen.add((m["name"], p))
            upairs.append(p)
    real, n, k, p = a_test(upairs, list(range(len(upairs))), a.perms, rng)
    uk = Counter(tuple(sorted(p)) for p in upairs)
    print(f"   every compound spelling counted once         {real} of {n}, p {p:.5f}; kinds shared by two or more spellings: "
          + (", ".join(f"{nm(k_[0])}/{nm(k_[1])} x{c}" for k_, c in uk.items() if c > 1) or "none"))
    for half in ("explore", "confirm"):
        sel = [(p, i) for i, (p, m) in enumerate(zip(pairs, meta)) if m["half"] == half]
        real, n, k, p = a_test([s[0] for s in sel], [s[1] for s in sel], a.perms // 5, rng)
        print(f"   {half} half alone                          {real} of {n}, p {p:.5f}")
    known = [(p, m) for p, m in zip(pairs, meta) if p[0] in value and p[1] in value and value[p[0]] != value[p[1]]]
    desc = sum(value[x] > value[y] for (x, y), _ in known)
    print(f"B  larger value first: {desc} of {len(known)}; one-sided p {tail(desc, len(known)):.4f}, "
          f"two-sided p {min(1.0, 2 * tail(max(desc, len(known) - desc), len(known))):.4f}")
    by_name = defaultdict(list)
    for (x, y), m in known:
        by_name[(m["name"], nm(x), nm(y), value[x], value[y])].append(m)
    for (name, x, y, vx, vy), ms in sorted(by_name.items(), key=lambda kv: -len(kv[1])):
        print(f"   in {name:10s} {x} {vx} before {y} {vy}: {'descending' if vx > vy else 'ASCENDING'}, x{len(ms)}, "
              f"documents {len({m['doc'] for m in ms})}, sites {len({m['site'] for m in ms})}")
    spell = {(name, x, y): vx > vy for (name, x, y, vx, vy) in by_name}
    kind = {}
    for (name, x, y, vx, vy) in by_name:
        kind[tuple(sorted((x, y)))] = vx > vy
    for label, d in (("compound spellings", spell), ("kinds of pair", kind)):
        k, n = sum(d.values()), len(d)
        print(f"   by {label}: {k} of {n} descending; one-sided p {tail(k, n):.4f}")
    for half in ("explore", "confirm"):
        sel = [(p, m) for p, m in known if m["half"] == half]
        k = sum(value[x] > value[y] for (x, y), _ in sel)
        print(f"   {half} half alone: {k} of {len(sel)}; one-sided p {tail(k, len(sel)):.4f}")
    mism = [x for x in rows if x["sum"] is not None and x["v"] is not None and Fraction(x["v"]) != x["sum"]]
    print(f"compounds whose transliterated value differs from the sum of their glyph values: {len(mism)} of "
          f"{sum(1 for x in rows if x['sum'] is not None and x['v'] is not None)} with both known")


if __name__ == "__main__":
    main()

"""Does the last (or first) sign of a word depend on what follows the word?

Role of a clean word of --min-len or more signs: what comes next, dividers and line breaks aside:
W another word, L a logogram, N a number or fraction, E anything else or the end of the text.
Units: word types found in one text only, each with its commonest role there; texts with two or
more units in two or more roles. Statistic: G of the table sign class by role, signs with fewer
than --min-units units pooled as one class. Null: the roles of each text dealt out again among its
units, so nothing but the place of a word inside its own text is tested.

Usage: python3 -I tools/ending_role.py --corpus la@anon [--min-len 2] [--min-units 5] [--perms 5000] [--seed 1]
"""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

ROLES = "WLNE"


def texts_units(records, min_len):
    where, rows = defaultdict(set), []
    for ti, r in enumerate(records):
        toks, seen = r["tokens"], defaultdict(list)
        for i, t in enumerate(toks):
            if t["t"] != "W" or not t["clean"] or len(t["signs"]) < min_len:
                continue
            j = i + 1
            while j < len(toks) and toks[j]["t"] in ("D", "B"):
                j += 1
            nxt = toks[j]["t"] if j < len(toks) else ""
            role = "W" if nxt == "W" else "L" if nxt == "L" else "N" if nxt in ("N", "F") else "E"
            w = tuple(t["signs"])
            seen[w].append(role)
            where[w].add(ti)
        rows.append(seen)
    out = []
    for seen in rows:
        us = [(w, Counter(rs).most_common(1)[0][0]) for w, rs in seen.items() if len(where[w]) == 1]
        if len(us) >= 2 and len({r for _, r in us}) >= 2:
            out.append(us)
    return out


def type_units(records, min_len):
    """One unit per word type: (type, commonest role, stratum = commonest site and one text or more)."""
    roles, sites, where = defaultdict(list), defaultdict(list), defaultdict(set)
    for ti, r in enumerate(records):
        toks = r["tokens"]
        for i, t in enumerate(toks):
            if t["t"] != "W" or not t["clean"] or len(t["signs"]) < min_len:
                continue
            j = i + 1
            while j < len(toks) and toks[j]["t"] in ("D", "B"):
                j += 1
            nxt = toks[j]["t"] if j < len(toks) else ""
            w = tuple(t["signs"])
            roles[w].append("W" if nxt == "W" else "L" if nxt == "L" else "N" if nxt in ("N", "F") else "E")
            sites[w].append(r["site"])
            where[w].add(ti)
    strata = defaultdict(list)
    for w in sorted(roles):
        key = (Counter(sites[w]).most_common(1)[0][0], len(where[w]) > 1)
        strata[key].append((w, Counter(roles[w]).most_common(1)[0][0]))
    return [us for us in strata.values() if len(us) >= 2]


def g_stat(signs, roles):
    cell, row, col = Counter(zip(signs, roles)), Counter(signs), Counter(roles)
    n = len(signs)
    return 2 * sum(c * math.log(c * n / (row[s] * col[r])) for (s, r), c in cell.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--min-units", type=int, default=5)
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--design", choices=("text", "type"), default="text",
                    help="type: one unit per word type, roles dealt among the types of one site")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    recs = lab.select(a.corpus)
    texts = texts_units(recs, a.min_len) if a.design == "text" else type_units(recs, a.min_len)
    units = [u for us in texts for u in us]
    roles = [r for _, r in units]
    print(f"corpus {a.corpus}, design {a.design}: {len(texts)} groups, {len(units)} units, roles "
          + ", ".join(f"{r} {roles.count(r)}" for r in ROLES))
    if not units:
        return
    for side, pos in (("last sign", -1), ("first sign", 0)):
        raw = [w[pos] for w, _ in units]
        freq = Counter(raw)
        signs = [s if freq[s] >= a.min_units else "other" for s in raw]
        real = g_stat(signs, roles)
        null = []
        for _ in range(a.perms):
            sh = []
            for us in texts:
                rs = [r for _, r in us]
                rng.shuffle(rs)
                sh.extend(rs)
            null.append(g_stat(signs, sh))
        mean = sum(null) / len(null)
        sd = (sum((x - mean) ** 2 for x in null) / len(null)) ** 0.5
        p = (sum(x >= real for x in null) + 1) / (a.perms + 1)
        print(f"-- {side}: {len(set(signs))} sign classes, G {real:.1f}, null {mean:.1f} (sd {sd:.1f}), "
              f"z {(real - mean) / (sd or 1):+.2f}, p {p:.4f}")
        cell, row, col = Counter(zip(signs, roles)), Counter(signs), Counter(roles)
        n = len(signs)
        parts = sorted(((c - row[s] * col[r] / n) / math.sqrt(row[s] * col[r] / n), s, r, c, row[s] * col[r] / n)
                       for (s, r), c in cell.items())
        for resid, s, r, c, e in parts[::-1][:a.top]:
            print(f"   {s:8s} before {r}: {c:3d} units, expected {e:5.1f}")


if __name__ == "__main__":
    main()

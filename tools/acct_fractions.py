"""Fraction signs as unknowns (H0016).

An equation is one total-word entry; its candidate item sets are those of acct_columns.py (2 or more
items, no broken number). It closes under an assignment if any candidate sums to the total. Only
candidates containing a fraction sign count. A composite glyph (F10F17) is the sum of its parts.
Fractions without a glyph keep the corpus value. Each glyph takes any value of CANDIDATES,
independently; the search is exhaustive (branch and bound).

Reports the sums closed by the corpus values, the maximum over all assignments, the values each
glyph takes across the maximal assignments, and the maximum on shuffled quantities.

Usage: python -I tools/acct_fractions.py --corpus la@anon [--perms 200] [--seed 1]
"""
import argparse
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_common as A  # noqa: E402

UNIT = 240
CANDIDATES = [Fraction(s) for s in
              "1/2 1/3 1/4 1/5 1/6 1/8 1/10 1/12 1/16 1/20 1/24 3/4 2/3".split()]
CINT = [int(c * UNIT) for c in CANDIDATES]


def parts(g):
    return re.findall(r"F\d\d|F[A-Z]", g)


def side(e):
    """(constant in units, glyph counts) of one quantity, or None if broken or unreadable."""
    _, _, base, terms, broken = e["pay"]
    if broken or not e["has"]:
        return None
    const, coef = base * UNIT, Counter()
    for g, v in terms:
        if parts(g):
            coef.update(parts(g))
        elif v is not None:
            const += int(Fraction(v) * UNIT)
        else:
            return None
    return const, coef


def equations(docs):
    eqs = []
    for d, ents in docs.items():
        for k, e in enumerate(ents):
            if not (e["is_total"] and e["has"]):
                continue
            t = side(e)
            if t is None:
                continue
            alts = []
            for _, _, ids in A.candidate_sets(ents, k)[0]:
                items = [side(ents[i]) for i in ids]
                if len(items) < 2 or None in items:
                    continue
                if not t[1] and not any(c for _, c in items):
                    continue
                coef = Counter(t[1])
                for _, c in items:
                    coef.subtract(c)
                alts.append((t[0] - sum(x for x, _ in items), tuple(sorted((g, n) for g, n in coef.items() if n))))
            if alts:
                eqs.append((d, k, alts))
    return eqs


def closes(alts, val):
    return any(all(g in val for g, _ in cf) and c + sum(n * val[g] for g, n in cf) == 0 for c, cf in alts)


def feasible(c, cf):
    """Can any values from the candidate range make this zero?"""
    lo = c + sum(n * (min(CINT) if n > 0 else max(CINT)) for _, n in cf)
    hi = c + sum(n * (max(CINT) if n > 0 else min(CINT)) for _, n in cf)
    return lo <= 0 <= hi


def solve(eqs, keep_all=True):
    """(best count, list of maximal assignments, glyphs)."""
    eqs = [(d, k, [(c, cf) for c, cf in alts if feasible(c, cf)]) for d, k, alts in eqs]
    eqs = [e for e in eqs if e[2]]
    freq = Counter(g for _, _, alts in eqs for g in {g for _, cf in alts for g, _ in cf})
    glyphs = sorted(freq, key=lambda g: (-freq[g], g))
    pos = {g: i for i, g in enumerate(glyphs)}
    # equations decided at depth i: all their glyphs are assigned once glyph i is
    at = defaultdict(list)
    fixed = 0
    for _, _, alts in eqs:
        used = [pos[g] for _, cf in alts for g, _ in cf]
        if used:
            at[max(used)].append(alts)
        else:
            fixed += closes(alts, {})
    remaining = [0] * (len(glyphs) + 1)
    for i in range(len(glyphs) - 1, -1, -1):
        remaining[i] = remaining[i + 1] + len(at[i])
    best, sols, val = [-1], [], {}

    def rec(i, score):
        bound = score + remaining[i]
        if bound < best[0] or (not keep_all and bound <= best[0]):
            return
        if i == len(glyphs):
            if score > best[0]:
                best[0] = score
                sols.clear()
            sols.append(dict(val))
            return
        for v in CINT:
            val[glyphs[i]] = v
            rec(i + 1, score + sum(closes(al, val) for al in at[i]))
        del val[glyphs[i]]

    rec(0, fixed)
    return best[0], sols, glyphs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la@anon")
    ap.add_argument("--perms", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    total = A.total_word(a.corpus)
    docs = A.documents(A.select(a.corpus), total)
    eqs = equations(docs)
    given = {}
    for ents in docs.values():
        for e in ents:
            for g, v in e["pay"][3]:
                if len(parts(g)) == 1 and v is not None:
                    given.setdefault(g, int(Fraction(v) * UNIT))

    def closes_given(alts):
        return any(all(g in given for g, _ in cf) and closes([(c, cf)], given) for c, cf in alts)

    g_closed = [(d, k) for d, k, alts in eqs if closes_given(alts)]
    best, sols, glyphs = solve(eqs)
    print(f"corpus {a.corpus}: {len(eqs)} checkable sums with fractions, in {len({d for d, _, _ in eqs})} documents")
    print(f"glyphs that can affect a sum: {' '.join(glyphs)}")
    print(f"closed by corpus values: {len(g_closed)}  ({', '.join(f'{d}:{k}' for d, k in g_closed)})")
    print(f"best over all assignments: {best}, reached by {len(sols)} assignments")
    print("glyph\tsums_containing\tgiven\tvalues_in_maximal_assignments")
    for g in glyphs:
        vals = sorted({s[g] for s in sols})
        n = sum(any(g in dict(cf) for _, cf in alts) for _, _, alts in eqs)
        gv = str(Fraction(given[g], UNIT)) if g in given else "-"
        shown = "any" if len(vals) == len(CINT) else " ".join(str(Fraction(v, UNIT)) for v in vals)
        print(f"{g}\t{n}\t{gv}\t{shown}")
    print("sums closed in every maximal assignment:",
          ", ".join(f"{d}:{k}" for d, k, alts in eqs if all(closes(alts, s) for s in sols)))
    rng = random.Random(a.seed)
    null_best, null_given = [], []
    movable = lambda e: e["has"] and not e["pay"][4]  # noqa: E731
    for _ in range(a.perms):
        perm = {d: A.shuffled(e, rng, movable) for d, e in docs.items()}
        pe = equations(perm)
        null_best.append(solve(pe, keep_all=False)[0])
        null_given.append(sum(closes_given(alts) for _, _, alts in pe))
    for name, obs, null in (("corpus values", len(g_closed), null_given), ("best assignment", best, null_best)):
        p = (1 + sum(x >= obs for x in null)) / (1 + a.perms)
        print(f"shuffle, {name}: mean {sum(null) / len(null):.2f}, max {max(null)}, p = {p:.4f} ({a.perms} shuffles)")


if __name__ == "__main__":
    main()

"""Adversary batch 4, P5: can the sums fix a fraction value? Is the solver blind at this size?

Sections: A glyph values in the corpus; B the equations and their miss under the corpus values;
C maximal assignments with distinct values per glyph; D leave one sum out; E best case: every sum made
to close under the corpus values; F synthetic accounts at this size; G a wider set of candidate item
sets (runs directly above the total).

Usage: .venv/bin/python -I tools/adversary/b4_p5.py [--seed 4] [--perms 200]
"""
import argparse
import itertools
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_common as A  # noqa: E402
import acct_fractions as F  # noqa: E402

U = F.UNIT


def fr(x):
    return str(Fraction(x, U))


def given_values(docs):
    seen, given = defaultdict(Counter), {}
    for ents in docs.values():
        for e in ents:
            for g, v in e["pay"][3]:
                if len(F.parts(g)) == 1:
                    seen[F.parts(g)[0]][str(v)] += 1
                    if v is not None:
                        given.setdefault(g, int(Fraction(v) * U))
                elif len(F.parts(g)) > 1:
                    seen["composite " + g][str(v)] += 1
    return seen, given


def closes_given(alts, given):
    return any(all(g in given for g, _ in cf) and F.closes([(c, cf)], given) for c, cf in alts)


def pinned(sols, glyphs):
    out = {}
    for g in glyphs:
        vals = sorted({s[g] for s in sols})
        out[g] = "any" if len(vals) == len(F.CINT) else " ".join(fr(v) for v in vals)
    return out


def brute(eqs, glyphs, distinct):
    eqs = [(d, k, [(c, cf) for c, cf in alts if F.feasible(c, cf)]) for d, k, alts in eqs]
    best, sols = -1, []
    for vals in itertools.product(F.CINT, repeat=len(glyphs)):
        if distinct and len(set(vals)) < len(vals):
            continue
        val = dict(zip(glyphs, vals))
        sc = sum(F.closes(alts, val) for _, _, alts in eqs if alts)
        if sc > best:
            best, sols = sc, []
        if sc == best:
            sols.append(val)
    return best, sols


def equations_runs(docs):
    """As acct_fractions.equations, plus every run of 2 or more entries directly above the total."""
    eqs = []
    for d, ents in docs.items():
        for k, e in enumerate(ents):
            if not (e["is_total"] and e["has"]):
                continue
            t = F.side(e)
            if t is None:
                continue
            sets = [ids for _, _, ids in A.candidate_sets(ents, k)[0]]
            run = []
            for i in range(k - 1, -1, -1):
                if ents[i]["is_total"]:
                    break
                if not ents[i]["has"]:
                    continue
                run.append(i)
                if len(run) >= 2:
                    sets.append(list(run))
            alts, done = [], set()
            for ids in sets:
                key = tuple(sorted(ids))
                if key in done:
                    continue
                done.add(key)
                items = [F.side(ents[i]) for i in ids]
                if len(items) < 2 or None in items:
                    continue
                if not t[1] and not any(c for _, c in items):
                    continue
                coef = Counter(t[1])
                for _, c in items:
                    coef.subtract(c)
                alt = (t[0] - sum(x for x, _ in items), tuple(sorted((g, n) for g, n in coef.items() if n)))
                if alt not in alts:
                    alts.append(alt)
            if alts:
                eqs.append((d, k, alts))
    return eqs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=4)
    ap.add_argument("--perms", type=int, default=200)
    a = ap.parse_args()
    docs = A.documents(A.select("la@anon"), A.total_word("la@anon"))
    eqs = F.equations(docs)
    seen, given = given_values(docs)

    print("A. values the corpus gives each fraction glyph (value: tokens)")
    for g in sorted(seen):
        print(f"   {g}: " + ", ".join(f"{v}: {n}" for v, n in seen[g].most_common()))

    print("B. the equations; per candidate item set: glyphs, and the miss under the corpus values")
    informative = 0
    for d, k, alts in eqs:
        cells = []
        for c, cf in alts:
            known = all(g in given for g, _ in cf)
            miss = fr(c + sum(n * given[g] for g, n in cf)) if known else "?"
            cells.append(f"[{fr(c)}" + "".join(f" {n:+d}{g}" for g, n in cf) + f" | miss {miss} | "
                         + ("can close" if F.feasible(c, cf) else "cannot close for any value") + "]")
        free = any(not cf and c == 0 for c, cf in alts)
        can = any(F.feasible(c, cf) and cf for c, cf in alts)
        informative += can and not free
        print(f"   {d}:{k} " + " ".join(cells) + ("  <- closes whatever the values" if free else ""))
    print(f"   sums that constrain a value (can close, and not closed for free): {informative} of {len(eqs)}")

    best, sols, glyphs = F.solve(eqs)
    print(f"C. registered search: best {best}, {len(sols)} maximal assignments, glyphs {' '.join(glyphs)}; closed by corpus values "
          f"{sum(closes_given(al, given) for _, _, al in eqs)}")
    print("   values per glyph: " + "; ".join(f"{g} {v}" for g, v in pinned(sols, glyphs).items()))
    b2, s2 = brute(eqs, glyphs, distinct=False)
    b3, s3 = brute(eqs, glyphs, distinct=True)
    print(f"   brute force check: best {b2}, {len(s2)} assignments")
    print(f"   one value per glyph, no two glyphs alike: best {b3}, {len(s3)} assignments; values per glyph: "
          + "; ".join(f"{g} {v}" for g, v in pinned(s3, glyphs).items()))
    hb = sum(all(s[g] == given[g] for g in glyphs if g in given) for s in sols)
    near = Counter(sum(s[g] != given[g] for g in glyphs if g in given) for s in sols)
    print(f"   maximal assignments equal to the corpus values: {hb}; by number of glyphs changed from the corpus values: {dict(sorted(near.items()))}")

    print("D. leave one sum out: best, corpus values, values of each glyph over the maximal assignments")
    for i, (d, k, _) in enumerate(eqs):
        rest = eqs[:i] + eqs[i + 1:]
        b, s, gl = F.solve(rest)
        print(f"   without {d}:{k}: best {b}, corpus {sum(closes_given(al, given) for _, _, al in rest)}; "
              + "; ".join(f"{g} {v}" for g, v in pinned(s, gl).items()))

    print("E. best case: the total of every sum rewritten so that it closes under the corpus values")
    ideal = []
    for d, k, alts in eqs:
        new = []
        for c, cf in alts:
            if all(g in given for g, _ in cf):
                new.append((-sum(n * given[g] for g, n in cf), cf))
                break
        if new:
            ideal.append((d, k, new))
    b, s, gl = F.solve(ideal)
    print(f"   sums {len(ideal)}; best {b}, maximal assignments {len(s)}; closed by corpus values {sum(closes_given(al, given) for _, _, al in ideal)}")
    print("   values per glyph: " + "; ".join(f"{g} {v}" + (" (corpus " + fr(given[g]) + ")" if g in given else "") for g, v in pinned(s, gl).items()))
    only = [e for e in ideal if any(cf for _, cf in e[2])]
    print(f"   of these, sums in which a glyph survives the subtraction: {len(only)}")

    print("F. synthetic accounts with planted values 1/2, 1/4, 3/4, cut to few documents (seeds 1 to 40)")
    truth = {g: int(v * U) for g, v in A.SYN_VALUES.items()}
    for n_docs in (6, 9, 12, 20):
        n_eq, all_ok, any_ok, per = [], 0, 0, Counter()
        for sd in range(1, 41):
            sd_docs = A.documents(A.planted(sd, n_docs=n_docs), A.TOTAL_SYN)
            se = F.equations(sd_docs)
            b, s, gl = F.solve(se)
            n_eq.append(len(se))
            ok = [g for g in gl if {x[g] for x in s} == {truth[g]}]
            per.update(ok)
            all_ok += len(ok) == 3
            any_ok += len(ok) >= 1
        print(f"   {n_docs} documents: checkable sums mean {sum(n_eq) / 40:.1f} (min {min(n_eq)}, max {max(n_eq)}); all three values fixed and right "
              f"in {all_ok} of 40, at least one in {any_ok}; per glyph {dict(sorted(per.items()))}")

    print("G. wider candidate item sets: the registered ones plus runs of 2 or more entries directly above the total")
    wide = equations_runs(docs)
    b, s, gl = F.solve(wide)
    cg = [(d, k) for d, k, al in wide if closes_given(al, given)]
    print(f"   sums {len(wide)}, candidate sets {sum(len(al) for _, _, al in wide)} (registered {sum(len(al) for _, _, al in eqs)}); "
          f"closed by corpus values {len(cg)} ({', '.join(f'{d}:{k}' for d, k in cg)}); best {b}, maximal assignments {len(s)}")
    print("   values per glyph: " + "; ".join(f"{g} {v}" for g, v in pinned(s, gl).items()))
    rng = random.Random(a.seed)
    movable = lambda e: e["has"] and not e["pay"][4]  # noqa: E731
    ng, nb = [], []
    for _ in range(a.perms):
        perm = {d: A.shuffled(e, rng, movable) for d, e in docs.items()}
        pe = equations_runs(perm)
        nb.append(F.solve(pe, keep_all=False)[0])
        ng.append(sum(closes_given(al, given) for _, _, al in pe))
    print(f"   shuffle ({a.perms}): corpus values mean {sum(ng) / len(ng):.2f}, p {(1 + sum(x >= len(cg) for x in ng)) / (1 + a.perms):.4f}; "
          f"best assignment mean {sum(nb) / len(nb):.2f}, p {(1 + sum(x >= b for x in nb)) / (1 + a.perms):.4f}")


if __name__ == "__main__":
    main()

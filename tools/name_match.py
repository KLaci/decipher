"""Do Linear A words recur in Linear B, and where?

Signs are matched by their conventional name (the shape-based identification of the two scripts).
  1. Exact matches of Linear A word types against Linear B word types of Knossos and of the
     mainland sites.
  2. Null A (relabel): the sign names of Linear A are permuted among themselves before matching.
     Null B (order): the signs of each Linear A word are shuffled inside the word.
  3. Knossos against mainland: among Linear B types found only at Knossos or only on the mainland,
     compare the share that matches a Linear A word (Fisher exact, one-sided).
  4. Final-vowel table: Linear A types ending in consonant C + vowel V1 whose twin ending in
     C + V2 stands at Knossos.
  5. One-substitution matches and the sign pairs they imply.

The target corpus can be swapped for a control with --target (for example lb-cut:1 or syn:1).

Usage: python3 -I tools/name_match.py --corpus la [--min-len 3] [--perms 2000] [--seed 1]
"""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402

MAINLAND = {"Pylos", "Thebes", "Mycenae", "Tiryns", "Midea", "Hagios Vasileios", "Volos", "Iklaina",
            "Medeon", "Dimini"}


def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for the 2x2 table [[a, b], [c, d]], P(X >= a)."""
    n, k, m = a + b + c + d, a + c, a + b
    def pmf(x):
        return math.comb(k, x) * math.comb(n - k, m - x) / math.comb(n, m)
    return sum(pmf(x) for x in range(a, min(k, m) + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--min-len", type=int, default=3)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--exclude-target-docs", action="store_true",
                    help="when the corpus is a Linear B cut, drop its documents from the reference")
    a = ap.parse_args()
    target_recs = lab.select(a.corpus)
    la = sorted(lab.word_types(target_recs, min_len=a.min_len))
    lb = C.load("lb")
    skip = {r["id"] for r in target_recs} if a.exclude_target_docs else set()
    kn, ml = set(), set()
    for r, _, w in C.words(lb, clean=True, min_len=a.min_len):
        if r["id"] in skip:
            continue
        if r["site"] == "Knossos":
            kn.add(w)
        elif r["site"] in MAINLAND:
            ml.add(w)
    both = kn | ml
    signs = sorted({s for w in la for s in w})
    print(f"corpus {a.corpus}: {len(la)} word types of {a.min_len}+ signs; Linear B types: Knossos {len(kn)}, mainland {len(ml)}")

    def count(words):
        ws = set(words)
        return len(ws & kn), len(ws & ml), len(ws & both)

    real = count(la)
    rng = random.Random(a.seed)
    null_a, null_b = [], []
    for _ in range(a.perms):
        perm = signs[:]
        rng.shuffle(perm)
        m = dict(zip(signs, perm))
        null_a.append(count(tuple(m[s] for s in w) for w in la))
        sh = []
        for w in la:
            s = list(w)
            for _try in range(10):
                rng.shuffle(s)
                if tuple(s) != w or len(set(w)) == 1:
                    break
            sh.append(tuple(s))
        null_b.append(count(sh))

    def report(label, k):
        r = real[k]
        for name, null in (("relabel", null_a), ("order", null_b)):
            vals = [x[k] for x in null]
            mean = sum(vals) / len(vals)
            sd = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
            p = (1 + sum(1 for v in vals if v >= r)) / (1 + len(vals))
            print(f"   {label}: {r}; null {name} mean {mean:.2f}, sd {sd:.2f}, max {max(vals)}, p {p:.4f}")

    print("-- exact matches")
    report("Knossos", 0)
    report("mainland", 1)
    report("any Linear B", 2)
    hits = sorted(set(la) & both)
    print("   matched:", ", ".join(f"{lab.fmt(w)}[{'K' if w in kn else ''}{'M' if w in ml else ''}]" for w in hits))

    las = set(la)
    kn_only, ml_only = kn - ml, ml - kn
    t = (len(las & kn_only), len(kn_only) - len(las & kn_only), len(las & ml_only), len(ml_only) - len(las & ml_only))
    print(f"-- Knossos-only types matched {t[0]} of {len(kn_only)}, mainland-only {t[2]} of {len(ml_only)}; "
          f"Fisher one-sided p {fisher_greater(*t):.5f}")

    print("-- final vowel: Linear A -C+V1 against Knossos -C+V2 (rows V1, columns V2; exact matches on the diagonal)")
    table, opp = defaultdict(Counter), Counter()
    for w in la:
        cvl = lab.cv(w[-1])
        if not cvl:
            continue
        opp[cvl[1]] += 1
        for v2 in "AEIOU":
            if w[:-1] + (cvl[0] + v2,) in kn:
                table[cvl[1]][v2] += 1
    print("   V1\\V2\tA\tE\tI\tO\tU\ttypes")
    for v1 in "AEIOU":
        print(f"   {v1}\t" + "\t".join(str(table[v1][v2]) for v2 in "AEIOU") + f"\t{opp[v1]}")
    off = [(table[v1][v2], v1, v2) for v1 in "AEIOU" for v2 in "AEIOU" if v1 != v2]
    uo = table["U"]["O"]
    rest_hits = sum(n for n, v1, v2 in off if (v1, v2) != ("U", "O"))
    rest_opp = sum(opp[v1] for _, v1, v2 in off if (v1, v2) != ("U", "O"))
    if opp["U"]:
        print(f"   U to O: {uo} of {opp['U']} types; all other vowel changes: {rest_hits} of {rest_opp} chances; "
              f"Fisher one-sided p {fisher_greater(uo, opp['U'] - uo, rest_hits, rest_opp - rest_hits):.5f}")

    print("-- one-substitution matches against Knossos (same length, one sign differs)")
    index = defaultdict(set)
    for w in kn:
        for i in range(len(w)):
            index[(i, w[:i], w[i + 1:])].add(w[i])
    subs, n_sub = Counter(), 0
    for w in la:
        for i in range(len(w)):
            for s in index.get((i, w[:i], w[i + 1:]), ()):
                if s != w[i]:
                    n_sub += 1
                    pos = "initial" if i == 0 else "final" if i == len(w) - 1 else "medial"
                    subs[(w[i], s, pos)] += 1
    print(f"   {n_sub} near matches; most frequent Linear A sign > Linear B sign:",
          ", ".join(f"{x}>{y}@{p} x{n}" for (x, y, p), n in subs.most_common(14)))


if __name__ == "__main__":
    main()

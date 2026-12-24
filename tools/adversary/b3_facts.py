"""Adversary batch 3: small facts behind the report.

  1. Size of Linear B in clean multi-sign words, and how much two seeds of lb-size share.
  2. With how many pseudo lexica the saved out/curve/lm-1600-1.txt was made: the chain draws of
     tools/lang_match.py are replayed and the null mean is printed for every prefix length.

Usage: python3 -I tools/adversary/b3_facts.py --nelex FORMS.csv --cog LINEAR_B_GREEK.cog
"""
import argparse
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lang_match as LM  # noqa: E402
import lexica  # noqa: E402


def nw(recs):
    return sum(1 for _ in C.words(recs, clean=True, min_len=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex", required=True)
    ap.add_argument("--cog", required=True)
    a = ap.parse_args()
    lb, la = C.load("lb"), C.load("open")
    print(f"Linear B: {len(lb)} records, {nw(lb)} clean words of 2+ signs, {len(lab.word_types(lb))} types")
    print(f"Linear A open split: {len(la)} records, {nw(la)} clean words of 2+ signs, {len(lab.word_types(la))} types")
    for n in (810, 1600, 3200, 6400):
        x, y = lab.lb_cut(lb, 1, target=n), lab.lb_cut(lb, 2, target=n)
        iy = {r["id"] for r in y}
        shared = nw([r for r in x if r["id"] in iy])
        tx, ty = set(lab.word_types(x)), set(lab.word_types(y))
        print(f"lb-size:{n}: seed 1 has {nw(x)} words, seed 2 has {nw(y)}; words in documents common to both {shared}; "
              f"types {len(tx)} and {len(ty)}, shared {len(tx & ty)}")
    lex = lexica.load_all(a.nelex, None, a.cog)
    words = sorted(w for w in lab.word_types(lab.select("lb-size:1600:1"), min_len=2) if all(s in C.BASIC for s in w))
    w3 = [w for w in words if len(w) >= 3]
    print("replay of the chain null for lb-size:1600:1, lexicon cut seed 1, convention lbg (saved null means: "
          "greek-oracle 56.15, nelex:ell 18.30, nelex:kpv 2.92; saved z +19.55, +3.33, +2.92)")
    for name in ("greek-oracle", "nelex:ell", "nelex:kpv"):
        forms = lex[name]
        lrng = random.Random(f"1:{name}")
        sub = lrng.sample(forms, 800) if len(forms) > 800 else forms
        full, _ = LM.spelled(sub, "lbg", False)
        prefixes = {f[:3] for f in full if len(f) >= 3}
        real = sum(1 for w in w3 if w[:3] in prefixes)
        chain, flist = LM.Chain(sorted(full)), len(full)
        pp = []
        for _ in range(200):
            pseudo = set(chain.draw(lrng, flist))
            ppre = {f[:3] for f in pseudo if len(f) >= 3}
            pp.append(sum(1 for w in w3 if w[:3] in ppre))
        print(f"   {name}: real {real}; " + "; ".join(
            f"{n} draws mean {statistics.fmean(pp[:n]):.2f} z {LM.zscore(real, pp[:n]):+.2f}" for n in (40, 50, 60, 100, 200)))


if __name__ == "__main__":
    main()

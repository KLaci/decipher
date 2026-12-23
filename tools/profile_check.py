"""Which part of the syllable profile makes a lexicon near to the corpus?

Repeats the profile ranking of tools/lang_match.py under four views of a sign: whole, with O
read as U, consonant series only, vowel only. Prints the vowel shares of the corpus and of the
nearest lexica.

Usage: python3 -I tools/profile_check.py --corpus la --nelex forms.csv [--kaphtor DIR] [--cog FILE]
           [--convention lb] [--size 800] [--top 8] [--watch NAME ...]
"""
import argparse
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lang_match as LM  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

VIEWS = {
    "whole": lambda s: s,
    "o-as-u": lambda s: s[:-1] + ("U" if s[-1] == "O" else s[-1]),
    "consonant": lambda s: s[:-1] or "0",
    "vowel": lambda s: s[-1],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--cog")
    ap.add_argument("--convention", default="lb")
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--watch", nargs="*", default=[])
    a = ap.parse_args()
    lex = lexica.load_all(a.nelex, a.kaphtor, a.cog)
    words = sorted(w for w in lab.word_types(lab.select(a.corpus), min_len=2) if all(s in C.BASIC for s in w))
    spelled = {}
    for name, forms in lex.items():
        if name.endswith("#"):
            continue
        sub = random.Random(f"{a.seed}:{name}").sample(forms, a.size) if len(forms) > a.size else forms
        full, _ = LM.spelled(sub, a.convention, False)
        if full:
            spelled[name] = sorted(full)

    def vowels(ws):
        c = Counter(s[-1] for w in ws for s in w)
        n = sum(c.values())
        return " ".join(f"{v} {c[v] / n:.2f}" for v in "AEIOU")

    print(f"corpus {a.corpus}: {len(words)} word types, convention {a.convention}; vowel shares {vowels(words)}")
    for view, fn in VIEWS.items():
        cw = [tuple(fn(s) for s in w) for w in words]
        cp = LM.profile(cw)
        dist = {}
        for name, full in spelled.items():
            lp = LM.profile([tuple(fn(s) for s in f) for f in full])
            dist[name] = statistics.fmean(LM.jsd(cp[i], lp[i]) for i in range(3))
        order = sorted(dist, key=dist.get)
        print(f"-- view {view}: nearest " + ", ".join(f"{k} {dist[k]:.3f}" for k in order[:a.top]))
        for k in a.watch:
            if k in dist:
                print(f"   {k}: rank {order.index(k) + 1} of {len(order)}, distance {dist[k]:.3f}")
        if view == "whole":
            for k in order[:a.top]:
                print(f"   vowels of {k}: {vowels(spelled[k])}")


if __name__ == "__main__":
    main()

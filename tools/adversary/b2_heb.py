"""Adversary batch 2: the Hebrew list writes het as ch, which tools/spell.py reads as the Z series.
Reread ch as h-dot (K series, the rule spell.py has for that sound) and rerun the baseline. Check only.

Usage: python3 -I tools/adversary/b2_heb.py --nelex forms.csv --kaphtor DIR [--corpus la]
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import b2_c567 as B  # noqa: E402
import spell as S  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--corpus", default="la")
    a = ap.parse_args()
    orig = S.to_phonemes

    def wrapped(form, scheme):
        if scheme == "translit" and sys._getframe(1).f_locals.get("name") == "hebrew":
            form = form.lower().replace("ch", "\u1e25")
        return orig(form, scheme)

    S.to_phonemes = wrapped
    print("== Hebrew list with ch read as h-dot")
    B.plant_part(argparse.Namespace(translit="", nelex=a.nelex, kaphtor=a.kaphtor, corpus=a.corpus, roots_only=False,
                                    seed=1, size=800, perms=200, convention="lb", donor=["hebrew"], plant_conv=["lb"],
                                    shares=[], reps=1, seeds=10, boot=500))


if __name__ == "__main__":
    main()

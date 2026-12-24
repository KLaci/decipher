"""Adversary batch 2, follow-ups on how tools/spell.py reads h and the gutturals. Checks only.

digraph    how the letter h is used in the transliterated lists (counts only)
profile-h  the profile checks of b2_c567.py with h read as the K series in the Anatolian and Amarna lists
roots-g    the roots statistic with every guttural read as the K series
roots-hd   the roots statistic with h-dot left out like the other gutturals

Usage: python3 -I tools/adversary/b2_extra.py --part digraph|profile-h|roots-g|roots-hd --nelex forms.csv --kaphtor DIR
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import b2_c567 as B  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

WATCH = {"hebrew", "hittite", "hittite-1936", "luwian", "amarna-canaanite", "akkadian", "syriac"}
H_AS_K = {"hittite", "hittite-1936", "luwian", "amarna-canaanite"}


def digraph(a):
    stats = {}
    orig = S.to_phonemes

    def wrapped(form, scheme):
        name = sys._getframe(1).f_locals.get("name")
        if name in WATCH and scheme == "translit":
            st = stats.setdefault(name, dict(parts=0, prev=Counter(), final=0, letters=Counter()))
            s = form.lower()
            st["parts"] += 1
            st["letters"].update(s)
            for i, ch in enumerate(s):
                if ch == "h":
                    st["prev"]["start" if i == 0 else s[i - 1]] += 1
                    st["final"] += i == len(s) - 1
        return orig(form, scheme)

    S.to_phonemes = wrapped
    lexica.load_all(a.nelex, a.kaphtor)
    S.to_phonemes = orig
    print("== digraph: the letter before each h, and the letters of each list")
    for name, st in stats.items():
        print(f"   {name}: {st['parts']} parts; h after: " + ", ".join(f"{k} x{v}" for k, v in st["prev"].most_common(10))
              + f"; h at the end x{st['final']}")
        print("      letters: " + " ".join(f"{k}{v}" for k, v in st["letters"].most_common(40)))


def namespace(a):
    return argparse.Namespace(translit="", nelex=a.nelex, kaphtor=a.kaphtor, corpus="la", roots_only=True, seed=1,
                              size=800, perms=200, convention="lb", donor=[], plant_conv=["lb"], shares=[], reps=1,
                              seeds=10, boot=500)


def profile_h(a):
    orig = S.to_phonemes

    def wrapped(form, scheme):
        if scheme == "translit" and sys._getframe(1).f_locals.get("name") in H_AS_K:
            form = form.replace("h", "\u1e2b").replace("H", "\u1e2b")
        return orig(form, scheme)

    S.to_phonemes = wrapped
    print("== h read as the K series in: " + ", ".join(sorted(H_AS_K)))
    B.profile_part(namespace(a))


def roots_g(a):
    for k in ("\u02be", "\u02bf", "\u0294", "\u0295", "'", "h", "\ua723", "\ua725"):
        S.TRANSLIT[k] = "K"
    for k in ("h", "\u0266", "\u0127", "\u0295", "\u0294", "\u02a1", "\u02a2"):
        S.IPA_C[k] = "K"
    print("== every guttural read as the K series")
    B.plant_part(namespace(a))


def roots_hd(a):
    S.TRANSLIT["\u1e25"] = ""
    print("== h-dot left out")
    B.plant_part(namespace(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["digraph", "profile-h", "roots-g", "roots-hd"], required=True)
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    a = ap.parse_args()
    {"digraph": digraph, "profile-h": profile_h, "roots-g": roots_g, "roots-hd": roots_hd}[a.part](a)


if __name__ == "__main__":
    main()

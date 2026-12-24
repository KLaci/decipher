"""Adversary batch 7: how often does a test of tools/score_locked.py say PASS when its claim is
false by construction? Parts of the open split stand in for the locked records (the split of the
script), and the unseen part, or the whole corpus before the split, is changed so that the claim
cannot hold.

  --part unseen   one change of the unseen part per row (see CASES)
  --part world    the whole corpus changed before the split: made-up words, signs shuffled inside
                  words, all signs dealt again
  --part plain    nothing changed (the power run of the plan, for comparison)

Usage: .venv/bin/python -I tools/adversary/b7_null.py --part unseen [--n 300] [--scale 0.1] [--cases a,b] [--keys H0039] [--procs 7]
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402

ACCT = ("H0001", "H0013", "H0014", "H0047")
PLACE = ("H0028", "H0042", "H0053", "H0024")
# name: (change of the unseen part, tests whose claim it makes false)
CASES = {
    "shufsigns": (L.t_shufsigns, ("H0005a", "H0005b", "H0006", "H0007", "H0010", "H0039", "H0033", "H0043", "H0044", "H0048", "H0054")),
    "shufother": (L.t_shufother, ("H0010", "H0033", "H0054", "H0044", "H0048", "H0005a", "H0005b", "H0006", "H0007")),
    "reverse": (L.t_reverse, ("H0010", "H0033", "H0054", "H0044", "H0048", "H0005a", "H0005b", "H0006", "H0007")),
    "nonsense": (L.t_nonsense, ("H0010", "H0039", "H0033", "H0043", "H0044", "H0054")),
    "mix": (L.t_mix, ("H0005a", "H0005b", "H0006", "H0007", "H0010", "H0039", "H0033", "H0043", "H0044", "H0048", "H0054")),
    "finals": (L.t_finals, ("H0033", "H0043", "H0039")),
    "finals-samelen": (lambda r, g: L.t_finals(r, g, True), ("H0033", "H0043", "H0039")),
    "firsts": (L.t_firsts, ("H0005a", "H0048")),
    "shufwords-all": (L.t_shufwords, PLACE + ACCT),
    "shufwords-clean2": (lambda r, g: L.t_shufwords(r, g, L.clean2), ("H0028", "H0042")),
    "shufwords-clean": (lambda r, g: L.t_shufwords(r, g, L.clean_any), ("H0028", "H0042", "H0053")),
    "singles-in-text": (lambda r, g: L.t_shufwords(r, g, L.single), ("H0053",)),
    "singles-pool": (L.t_singles_pool, ("H0053",)),
    "shufnum-doc": (lambda r, g: L.t_shufnum(r, g, "doc"), ("H0013", "H0014", "H0047", "H0001")),
    "shufnum-rec": (lambda r, g: L.t_shufnum(r, g, "rec"), ("H0001", "H0013", "H0014", "H0047")),
    "fracflip-token": (lambda r, g: L.t_fracflip(r, g, "token"), ("H0040",)),
    "fracflip-kind": (lambda r, g: L.t_fracflip(r, g, "kind"), ("H0040",)),
}
WORLDS = {
    "synth": lambda recs, g: L.synth_words(recs, g),
    # made-up words, then signs exchanged between words at one position: exchangeable given the positional counts
    "synth-dealt": lambda recs, g: L.t_nonsense(L.synth_words(recs, g), g),
    "shuf": L.t_shufsigns,
    "shufother": L.t_shufother,
    "mix": L.t_mix,
    "nonsense": L.t_nonsense,
}
MINSIZE = {"H0040": 5, "H0028": 3, "H0042": 3, "H0044": 5, "H0047": 5, "H0048": 15, "H0053": 5, "H0043": 3, "H0024": 4}


def job(args):
    part, name, seed, scale, only = args
    recs = C.load("open")
    rng = random.Random(f"b7:{name}:{seed}")
    if part == "world":
        recs = WORLDS[name](recs, rng)
        o, l = S.split(recs, seed)
        return L.score(o, l, only or L.WORDLIST, scale)
    o, l = S.split(recs, seed)
    if part == "plain":
        return L.score(o, l, [k for k, _, _, _ in S.TESTS], scale)
    fn, keys = CASES[name]
    return L.score(o, fn(l, rng), [k for k in keys if not only or k in only], scale)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--scale", type=float, default=0.1)
    ap.add_argument("--cases", default="")
    ap.add_argument("--procs", type=int, default=7)
    ap.add_argument("--keys", default="", help="only these tests, comma separated")
    a = ap.parse_args()
    print(f"{a.n} parts of the open split (split seeds 1 to {a.n}), permutations scaled by {a.scale}")
    if a.part == "plain":
        rows = L.pmap(job, [("plain", "", s, a.scale, None) for s in range(1, a.n + 1)], a.procs)
        L.summary("nothing changed", rows, [k for k, _, _, _ in S.TESTS], MINSIZE)
        return
    table = CASES if a.part == "unseen" else WORLDS
    names = [x for x in a.cases.split(",") if x] or list(table)
    for name in names:
        only = tuple(x for x in a.keys.split(",") if x) or None
        rows = L.pmap(job, [(a.part, name, s, a.scale, only) for s in range(1, a.n + 1)], a.procs)
        keys = CASES[name][1] if a.part == "unseen" else L.WORDLIST
        keys = [k for k in keys if not only or k in only]
        L.summary(f"{a.part} {name}", rows, keys, MINSIZE)


if __name__ == "__main__":
    main()

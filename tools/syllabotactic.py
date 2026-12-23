"""Davis's syllabotactic test, with decoy languages.

Unit: unique word-internal sign pairs over the plain grid signs found in both scripts. Score: the
pairs of a target that also stand in the benchmark. Null: the signs of the target's pairs are
permuted among themselves and the target is rescored. A target "matches" at 2 SD above the
permutation mean (Davis 2026, chapters 6 and 7).

Modes
  control  Linear B only: Linear B sites and every lexicon spelled in the syllabary against the
           Pylos benchmark
  la       Linear A regions against the Linear A benchmark (south central Crete) and against
           Pylos; Linear B sites and every spelled lexicon against the Linear A benchmark

Usage: python3 -I tools/syllabotactic.py --mode control --nelex forms.csv [--kaphtor DIR]
           [--convention lbg] [--decoy-size 120] [--perms 5000] [--seed 1] [--top 10]
"""
import argparse
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

REGIONS = {
    "south-central": {"Haghia Triada", "Phaistos", "Kamilari", "Kophinas", "Kophinas (?)", "Inatos", "Trypiti"},
    "west": {"Khania", "Nerokurou", "Armenoi", "Vrysinas", "Apodoulou"},
    "north-central": {"Knossos", "Arkhanes", "Iouktas", "Tylissos", "Poros Herakleiou", "Anemospilia",
                      "Skoteino Cave", "Prassa", "Zominthos", "Arkhalkhori", "Troullos"},
    "east-central": {"Malia", "Psykhro", "Syme", "Pyrgos"},
    "east": {"Zakros", "Palaikastro", "Petras", "Gournia", "Mokhlos", "Pseira", "Sitia", "Traostalos"},
}
LB_TARGETS = {"Mycenae": {"Mycenae"}, "Thebes": {"Thebes"}, "Knossos": {"Knossos"}}


def word_list(records, sites):
    return [w for r, _, w in C.words(records, clean=True, min_len=2) if r["site"] in sites]


def pairs(words, allowed, cap=None):
    out = []
    seen = set()
    for w in words:
        for x, y in zip(w, w[1:]):
            if x in allowed and y in allowed and (x, y) not in seen:
                seen.add((x, y))
                out.append((x, y))
                if cap and len(out) >= cap:
                    return set(out)
    return set(out)


def test(target, bench, perms, rng):
    real = len(target & bench)
    signs = sorted({s for p in target for s in p})
    null = []
    for _ in range(perms):
        m = dict(zip(signs, rng.sample(signs, len(signs))))
        null.append(sum(1 for x, y in target if (m[x], m[y]) in bench))
    mu, sd = statistics.fmean(null), statistics.stdev(null)
    p = (sum(1 for v in null if v >= real) + 1) / (perms + 1)
    return real, mu, sd, (real - mu) / sd if sd else 0.0, p


def row(label, target, bench, perms, rng):
    real, mu, sd, z, p = test(target, bench, perms, rng)
    print(f"   {label:44s} {real:3d} of {len(target):3d}  chance {mu:6.2f}  SD {sd:5.2f}  {z:+5.2f} SD  p {p:.4f}")
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["control", "la"], default="control")
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--convention", default="lbg")
    ap.add_argument("--decoy-size", type=int, default=120)
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    lb = C.load("lb")
    lb_signs = {s for _, _, w in C.words(lb, clean=True, min_len=2) for s in w}
    if a.mode == "la":
        la = C.load("open")
        la_signs = {s for _, _, w in C.words(la, clean=True, min_len=2) for s in w}
        allowed = C.BASIC & lb_signs & la_signs
        la_bench = pairs(word_list(la, REGIONS["south-central"]), allowed)
        sizes = {k: len(pairs(word_list(la, v), allowed)) for k, v in REGIONS.items()}
        pylos = pairs(word_list(lb, {"Pylos"}), allowed, cap=len(la_bench))
        print(f"{len(allowed)} shared signs; Linear A benchmark {len(la_bench)} pairs; Pylos benchmark cut to {len(pylos)}")
        print("-- Linear A regions against the Linear A benchmark")
        for k in ("west", "north-central", "east-central", "east"):
            row(k, pairs(word_list(la, REGIONS[k]), allowed), la_bench, a.perms, rng)
        print("-- Linear A regions against the Pylos benchmark")
        for k in ("west", "north-central", "east-central", "east"):
            row(k, pairs(word_list(la, REGIONS[k]), allowed), pylos, a.perms, rng)
        print("-- Linear B sites, cut to the size of the east target, against the Linear A benchmark")
        for k, v in LB_TARGETS.items():
            row(k, pairs(word_list(lb, v), allowed, cap=sizes["east"]), la_bench, a.perms, rng)
        bench, bench_name, dsize = la_bench, "Linear A benchmark", sizes["east"]
    else:
        allowed = C.BASIC & lb_signs
        pylos = pairs(word_list(lb, {"Pylos"}), allowed, cap=522)
        print(f"{len(allowed)} plain grid signs; Pylos benchmark cut to {len(pylos)} pairs")
        print(f"-- Linear B sites, cut to {a.decoy_size} pairs, against the Pylos benchmark")
        for k, v in LB_TARGETS.items():
            row(k, pairs(word_list(lb, v), allowed, cap=a.decoy_size), pylos, a.perms, rng)
        bench, bench_name, dsize = pylos, "Pylos benchmark", a.decoy_size
    lex = lexica.load_all(a.nelex, a.kaphtor) if (a.nelex or a.kaphtor) else {}
    spelled = {}
    for name in sorted(lex):
        if name.endswith("#"):
            continue
        forms = [f for f in (S.spell(ph, a.convention) for ph in lex[name]) if f and len(f) >= 2]
        random.Random(f"{a.seed}:{name}").shuffle(forms)
        spelled[name] = forms

    def decoys(size):
        zs = {}
        for name, forms in spelled.items():
            target = pairs(forms, allowed, cap=size)
            if len(target) == size:
                zs[name] = test(target, bench, min(a.perms, 500), rng)[3]
        return zs

    if not spelled:
        return
    zs = decoys(dsize)
    over = [k for k in zs if zs[k] >= 2]
    print(f"-- {len(zs)} lexica spelled with convention {a.convention}, {dsize} pairs each, against the {bench_name}: "
          f"{len(over)} reach 2 SD, median {statistics.median(zs.values()):+.2f} SD")
    order = sorted(zs, key=lambda k: -zs[k])
    print("   highest: " + ", ".join(f"{k} {zs[k]:+.1f}" for k in order[:a.top]))
    print("   lowest: " + ", ".join(f"{k} {zs[k]:+.1f}" for k in order[-5:]))
    named = ["nelex:ell", "greek-substrate-words", "hittite", "hittite-1936", "luwian", "akkadian", "hebrew",
             "syriac", "amarna-canaanite", "nelex:heb", "nelex:arb", "hattic", "hurrian", "nelex:eus", "nelex:spa"]
    print("   named: " + ", ".join(f"{k} {zs[k]:+.1f} (rank {order.index(k) + 1})" for k in named if k in zs))
    if a.mode == "la":
        print("-- each Linear A region against lexica cut to its own size")
        for k in ("west", "north-central", "east-central", "east"):
            target = pairs(word_list(la, REGIONS[k]), allowed)
            z = test(target, la_bench, a.perms, rng)[3]
            dz = sorted(decoys(len(target)).values())
            above = sum(1 for v in dz if v >= z)
            q95 = dz[int(0.95 * (len(dz) - 1))]
            print(f"   {k:14s} {len(target):3d} pairs  {z:+5.2f} SD; lexica at this size: {sum(1 for v in dz if v >= 2)} of {len(dz)} "
                  f"reach 2 SD, 95th percentile {q95:+.2f}, highest {dz[-1]:+.2f}; {above} at or above the region")


if __name__ == "__main__":
    main()

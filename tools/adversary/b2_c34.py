"""Adversary batch 2, claims C3 (regions against lexica) and C4 (false match rate). Checks only.

Usage: python3 -I tools/adversary/b2_c34.py --part c3|c4 --nelex forms.csv --kaphtor DIR
           [--convention lb,cv] [--perms 2000] [--dperms 400] [--seeds 5] [--redeals 30] [--seed 1]
"""
import argparse
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402
import syllabotactic as SY  # noqa: E402

ADMIN = {"tablet", "nodule", "roundel", "sealing", "bar"}
TARGETS = ("west", "north-central", "east-central", "east")


def spell_all(lex, convention, seed):
    out = {}
    for name in sorted(lex):
        if name.endswith("#"):
            continue
        forms = [f for f in (S.spell(ph, convention) for ph in lex[name]) if f and len(f) >= 2]
        random.Random(f"{seed}:{name}").shuffle(forms)
        out[name] = forms
    return out


def decoy_z(spelled, allowed, bench, size, perms, rng, transform=None):
    zs = {}
    for name, forms in spelled.items():
        if transform:
            forms = transform(forms)
        target = SY.pairs(forms, allowed, cap=size)
        if len(target) == size:
            zs[name] = SY.test(target, bench, perms, rng)[3]
    return zs


def redeal(forms, rng):
    """Same signs, same word lengths, order of signs destroyed: sign frequencies without phonotactics."""
    pool = [s for f in forms for s in f]
    rng.shuffle(pool)
    it = iter(pool)
    return [tuple(next(it) for _ in f) for f in forms]


def summary(zs, z):
    dz = sorted(zs.values())
    if not dz:
        return "no lexicon reaches this size"
    above = sorted((k for k, v in zs.items() if v >= z), key=lambda k: -zs[k])
    q95 = dz[int(0.95 * (len(dz) - 1))]
    return (f"lexica {len(dz)}: {sum(v >= 2 for v in dz)} reach 2 SD, 95th pct {q95:+.2f}, highest {dz[-1]:+.2f}; "
            f"{len(above)} at or above" + (" (" + ", ".join(above[:4]) + ")" if above else ""))


def signs_of(records):
    return {s for _, _, w in C.words(records, clean=True, min_len=2) for s in w}


def c3(a):
    rng = random.Random(a.seed)
    la, lb = C.load("open"), C.load("lb")
    allowed = C.BASIC & signs_of(lb) & signs_of(la)
    lex = lexica.load_all(a.nelex, a.kaphtor)
    print("== C3")
    cnt = Counter(r["site"] for r, _, w in C.words(la, clean=True, min_len=2))
    region_of = {s: k for k, v in SY.REGIONS.items() for s in v}
    for k in SY.REGIONS:
        print(f"   region {k}: " + ", ".join(f"{s} {n}" for s, n in cnt.most_common() if region_of.get(s) == k))
    print("   sites in no region: " + ", ".join(f"{s} {n}" for s, n in cnt.most_common() if s not in region_of))
    print("   names in REGIONS that match no site: " + ", ".join(s for s in region_of if s not in cnt))

    def types(records, region):
        return list(dict.fromkeys(SY.word_list(records, SY.REGIONS[region])))

    bench_words = types(la, "south-central")
    bench_types = set(bench_words)
    la_bench = SY.pairs(bench_words, allowed)
    pylos = SY.pairs(SY.word_list(lb, {"Pylos"}), allowed, cap=len(la_bench))
    adm = [r for r in la if r.get("cls") in ADMIN]
    bench_adm = SY.pairs(types(adm, "south-central"), allowed)
    print(f"{len(allowed)} shared signs; benchmark {len(bench_types)} word types, {len(la_bench)} pairs "
          f"({len(bench_adm)} from administrative supports alone); Pylos cut to {len(pylos)}")

    def drop_shared(forms):
        return [f for f in forms if f not in bench_types]

    for conv in a.convention.split(","):
        spelled = spell_all(lex, conv, a.seed)
        print(f"-- convention {conv}, {len(spelled)} lexica")
        lex_la = {}
        for k in TARGETS:
            words = types(la, k)
            target = SY.pairs(words, allowed)
            own = drop_shared(words)
            t_own = SY.pairs(own, allowed)
            real, _, _, z, _ = SY.test(target, la_bench, a.perms, rng)
            zs = decoy_z(spelled, allowed, la_bench, len(target), a.dperms, rng)
            lex_la[len(target)] = zs
            print(f"   {k}: {len(words)} word types, {len(words) - len(own)} of them also in the benchmark region")
            print(f"      all words         {len(target):3d} pairs, {real:3d} shared, {z:+5.2f} SD; {summary(zs, z)}")
            real2, _, _, z2, _ = SY.test(t_own, la_bench, a.perms, rng)
            zs2 = decoy_z(spelled, allowed, la_bench, len(t_own), a.dperms, rng, transform=drop_shared)
            print(f"      shared types out  {len(t_own):3d} pairs, {real2:3d} shared, {z2:+5.2f} SD; {summary(zs2, z2)}")
            for label, wl, tgt, zz_lex in (("all words", words, target, zs), ("shared types out", own, t_own, zs2)):
                cs, zz = [], []
                for _ in range(a.redeals):
                    t = SY.pairs(redeal(wl, rng), allowed, cap=len(tgt))
                    r_, _, _, z_, _ = SY.test(t, la_bench, a.dperms, rng)
                    cs.append(r_)
                    zz.append(z_)
                realc = len(tgt & la_bench)
                mu, sd = statistics.fmean(cs), statistics.stdev(cs)
                top = max(zz_lex.values()) if zz_lex else float("nan")
                print(f"      signs redealt ({label}): shared {mu:.1f} SD {sd:.1f} against real {realc}: "
                      f"{(realc - mu) / sd:+.2f} SD, {sum(c >= realc for c in cs)} of {a.redeals} redeals at or above; "
                      f"their own z mean {statistics.fmean(zz):+.2f}, highest {max(zz):+.2f}; "
                      f"{sum(v > top for v in zz)} of {a.redeals} beat every lexicon")
            zp = SY.test(target, pylos, a.perms, rng)[3]
            zsp = decoy_z(spelled, allowed, pylos, len(target), a.dperms, rng)
            print(f"      against Pylos     {len(target):3d} pairs, {zp:+5.2f} SD; {summary(zsp, zp)}")
            ta = SY.pairs(types(adm, k), allowed)
            if len(ta) >= 30:
                za = SY.test(ta, bench_adm, a.perms, rng)[3]
                zsa = decoy_z(spelled, allowed, bench_adm, len(ta), a.dperms, rng)
                print(f"      administrative supports only, both sides: {len(ta):3d} pairs, {za:+5.2f} SD; {summary(zsa, za)}")
        print("   known answer and wrong answer: Linear B sites cut to the size of a Linear A region")
        sizes = sorted(lex_la)
        for size in (sizes[0], sizes[-1]):
            zsp = decoy_z(spelled, allowed, pylos, size, a.dperms, rng)
            for site in ("Knossos", "Mycenae", "Thebes"):
                t = SY.pairs(SY.word_list(lb, {site}), allowed, cap=size)
                if len(t) < size:
                    print(f"      {site}: only {len(t)} pairs")
                    continue
                zP = SY.test(t, pylos, a.perms, rng)[3]
                zA = SY.test(t, la_bench, a.perms, rng)[3]
                print(f"      {site:8s} {size:3d} pairs: against Pylos {zP:+5.2f} SD, {sum(v >= zP for v in zsp.values())} of {len(zsp)} "
                      f"lexica at or above (highest {max(zsp.values()):+.2f}); against the Linear A benchmark {zA:+5.2f} SD, "
                      f"{sum(v >= zA for v in lex_la[size].values())} of {len(lex_la[size])} lexica at or above "
                      f"(highest {max(lex_la[size].values()):+.2f})")


def c4(a):
    rng = random.Random(a.seed)
    la, lb = C.load("open"), C.load("lb")
    al_c = C.BASIC & signs_of(lb)
    al_a = al_c & signs_of(la)
    pylos_all = SY.pairs(SY.word_list(lb, {"Pylos"}), al_c)
    pylos = SY.pairs(SY.word_list(lb, {"Pylos"}), al_c, cap=522)
    la_bench = SY.pairs(SY.word_list(la, SY.REGIONS["south-central"]), al_a)
    east = len(SY.pairs(SY.word_list(la, SY.REGIONS["east"]), al_a))
    setups = {"Pylos": (al_c, pylos, 120), "Linear A": (al_a, la_bench, east)}
    lex = lexica.load_all(a.nelex, a.kaphtor)
    print(f"== C4: Pylos benchmark {len(pylos)} of {len(pylos_all)} pairs over {len(al_c)} signs, decoys of 120 pairs; "
          f"Linear A benchmark {len(la_bench)} pairs over {len(al_a)} signs, decoys of {east} pairs")

    def rate(zs):
        v = list(zs.values())
        return f"{sum(x >= 2 for x in v):3d} of {len(v):3d} ({100 * sum(x >= 2 for x in v) / max(1, len(v)):3.0f}%), median {statistics.median(v):+.2f}"

    print("-- lexica at 2 SD or more, by benchmark, convention and seed (seed changes which forms are drawn)")
    keep, shares = {}, defaultdict(list)
    for conv in ("lb", "cv", "echo", "lbg"):
        for seed in range(1, a.seeds + 1):
            sp = spell_all(lex, conv, seed)
            if seed == 1:
                keep[conv] = sp
            for b, (al, bench, size) in setups.items():
                v = list(decoy_z(sp, al, bench, size, a.dperms, rng).values())
                shares[(b, conv)].append(100 * sum(x >= 2 for x in v) / len(v))
        for b in setups:
            s = shares[(b, conv)]
            print(f"   {b:9s} {conv:4s} percent by seed: " + " ".join(f"{x:.0f}" for x in s)
                  + f"   mean {statistics.fmean(s):.0f}, range {min(s):.0f} to {max(s):.0f}")

    vow = set("AEIOU")
    for conv in ("lb", "lbg"):
        sp = keep[conv]
        print(f"-- what drives the rate, convention {conv}, seed 1")
        for b, (al, bench, size) in setups.items():
            signs = sorted(al)

            def relabel(forms):
                m = dict(zip(signs, rng.sample(signs, len(signs))))
                return [tuple(m.get(s, s) for s in f) for f in forms]

            print(f"   {b}: as claimed                                {rate(decoy_z(sp, al, bench, size, a.dperms, rng))}")
            print(f"   {b}: signs of each lexicon relabelled at random {rate(decoy_z(sp, al, bench, size, a.dperms, rng, transform=relabel))}")
            print(f"   {b}: signs of each lexicon redealt across forms {rate(decoy_z(sp, al, bench, size, a.dperms, rng, transform=lambda f: redeal(f, rng)))}")
            nv = al - vow
            print(f"   {b}: pure vowel signs left out                  "
                  f"{rate(decoy_z(sp, nv, {p for p in bench if p[0] in nv and p[1] in nv}, size, a.dperms, rng))}")
            print(f"   {b}: target keeps signs the benchmark lacks     {rate(decoy_z(sp, C.BASIC, bench, size, a.dperms, rng))}")
            for alt in (60, 240):
                print(f"   {b}: decoys of {alt:3d} pairs                        {rate(decoy_z(sp, al, bench, alt, a.dperms, rng))}")
            if b == "Pylos":
                print(f"   {b}: benchmark uncut ({len(pylos_all)} pairs)              {rate(decoy_z(sp, al, pylos_all, size, a.dperms, rng))}")
                rnd = set(rng.sample(sorted(pylos_all), 522))
                print(f"   {b}: benchmark of 522 pairs drawn at random     {rate(decoy_z(sp, al, rnd, size, a.dperms, rng))}")
                cut = SY.pairs(SY.word_list(lb, {"Pylos"}), al_a, cap=len(la_bench))
                print(f"   {b}: cut to the Linear A benchmark size, its signs, decoys of {east}: "
                      f"{rate(decoy_z(sp, al_a, cut, east, a.dperms, rng))}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["c3", "c4"], required=True)
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--convention", default="lb,cv")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--dperms", type=int, default=400)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--redeals", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    (c3 if a.part == "c3" else c4)(a)


if __name__ == "__main__":
    main()

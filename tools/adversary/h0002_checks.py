"""Adversary checks for H0002 (minimal pairs, statistic A) and H0003 (neighbours, statistic B).

Usage: python3 -I tools/adversary/h0002_checks.py <part> [--corpus la] [--perms 5000] [--seed 1]
                                                  [--min-len 2] [--samples 300]
Parts:
  repro     the registered numbers from the matrix code
  listed    every listed free choice of H0002 and H0003
  unlisted  free choices that were not listed
  strat     label permutation inside strata of sign frequency and positional profile
  text      real labels on nonsense text (sign frequencies kept, or positional frequencies kept)
  decoy     the registered label test run on nonsense text
  drivers   which signs and frames carry the same-consonant excess
  battery   one compact block per corpus: registered z, stratified label nulls, nonsense texts
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

NAMES = ("same consonant", "same vowel", "either")


def cells(real, null):
    out = []
    for k, name in enumerate(NAMES):
        z, p, mean = G.zp(real[k], null[:, k])
        out.append(f"{name} {real[k]:.0f} (null {mean:.1f}, z {z:+.2f}, p {p:.4f})")
    return "; ".join(out)


def label_test(types, grid, perms, rng, weights=None, strata_fn=None, which=("mp", "nb")):
    g = G.Grid(types, grid)
    strata = strata_fn(types, g) if strata_fn else None
    res = {}
    if "mp" in which:
        m = G.mp_matrix(types, g, weights)
        for key in ("all",) + G.POS:
            res["mp_" + key] = (G.stat3(m[key], g.cons, g.vow), G.label_null(m[key], g, perms, rng, strata), m[key].sum())
    if "nb" in which:
        nb = G.nb_matrix(types, g, weights)
        res["nb"] = (G.stat3(nb, g.cons, g.vow), G.label_null(nb, g, perms, rng, strata), nb.sum())
    return res, g


def print_res(label, res, keys=("mp_all", "nb")):
    for key in keys:
        real, null, n = res[key]
        tag = {"mp_all": "A all", "mp_initial": "A initial", "mp_medial": "A medial", "mp_final": "A final", "nb": "B neighbours"}[key]
        print(f"{label} | {tag} [n={n:.0f}]: {cells(real, null)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--samples", type=int, default=300)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    rng = np.random.default_rng(a.seed)
    tc = G.type_counts(recs, min_len=a.min_len)
    types = sorted(tc)

    if a.part == "repro":
        res, g = label_test(types, "plain", a.perms, rng)
        print(f"corpus {a.corpus}: {len(types)} types, {g.n} grid signs")
        print_res("registered", res, ("mp_all", "mp_initial", "mp_medial", "mp_final", "nb"))

    elif a.part == "listed":
        for min_len in (2, 3):
            for strict in (False, True):
                tcx = G.type_counts(recs, min_len=min_len, strict=strict)
                tx = sorted(tcx)
                for weights, wl in ((None, "types"), (tcx, "tokens")):
                    for grid in ("plain", "ext"):
                        res, g = label_test(tx, grid, a.perms, rng, weights)
                        print_res(f"min-len {min_len}, {'undotted only' if strict else 'dotted kept'}, {wl}, grid {grid} [{len(tx)} types, {g.n} signs]", res)

    elif a.part == "unlisted":
        for grid in ("novowelrow", "novowels"):
            res, g = label_test(types, grid, a.perms, rng)
            print_res(f"grid {grid} [{g.n} signs]", res, ("mp_all", "mp_initial", "mp_final", "nb"))
        # two-sign words alone, and the frames of two-sign words removed
        two = [w for w in types if len(w) == 2]
        res, g = label_test(two, "plain", a.perms, rng)
        print_res(f"two-sign types only [{len(two)} types]", res, ("mp_all", "mp_initial", "mp_final", "nb"))
        for label, kw in (("Haghia Triada only", {"site": "Haghia Triada"}), ("without Haghia Triada", {"not_site": "Haghia Triada"}),
                          ("tablets only", {"cls": "tablet"}), ("without tablets", {"not_cls": "tablet"})):
            tx = sorted(G.type_counts(G.filter_records(recs, **kw), min_len=a.min_len))
            if len(tx) < 30:
                continue
            res, g = label_test(tx, "plain", a.perms, rng)
            print_res(f"{label} [{len(tx)} types]", res)
        for half in ("explore", "confirm"):
            tx = sorted(G.type_counts([r for r in recs if r.get("half") == half], min_len=a.min_len))
            res, g = label_test(tx, "plain", a.perms, rng)
            print_res(f"half {half} [{len(tx)} types]", res)
        # each frame counted once: a frame filled by k signs gives k(k-1)/2 pairs in the registered count
        g = G.Grid(types, "plain")
        buckets = defaultdict(set)
        for w in types:
            for i in range(len(w)):
                if w[i] in g.ix:
                    buckets[(len(w), i, w[:i], w[i + 1:])].add(w[i])
        sizes = sorted((len(s) for s in buckets.values() if len(s) >= 2), reverse=True)
        pairs = [k * (k - 1) // 2 for k in sizes]
        print(f"frames with 2+ fillers: {len(sizes)}; pairs {sum(pairs)}; the 10 largest frames hold {sum(pairs[:10])} pairs, "
              f"the 20 largest {sum(pairs[:20])}; largest frame sizes {sizes[:12]}")
        m = np.zeros((g.n, g.n))
        for s in buckets.values():
            ss = sorted(s)
            k = len(ss)
            if k < 2:
                continue
            for x in range(k):
                for y in range(x + 1, k):
                    m[g.ix[ss[x]], g.ix[ss[y]]] += 1.0 / (k - 1)  # each frame weighs k/2 in total, not k(k-1)/2
        real, null = G.stat3(m, g.cons, g.vow), G.label_null(m, g, a.perms, rng)
        print("frame-size weighted (each pair divided by k-1) | A all:",
              "; ".join(f"{nm} {real[k]:.1f} (null {null[:, k].mean():.1f}, z {G.zp(real[k], null[:, k])[0]:+.2f}, p {G.zp(real[k], null[:, k])[1]:.4f})" for k, nm in enumerate(NAMES)))

    elif a.part == "strat":
        def by_freq(size):
            return lambda t, g: G.strata_by(G.sign_profile(t, g)[0], size)

        def by_final(size):
            def fn(t, g):
                tot, first, last = G.sign_profile(t, g)
                return G.strata_by(last / np.maximum(tot, 1), size)
            return fn

        def by_initial(size):
            def fn(t, g):
                tot, first, last = G.sign_profile(t, g)
                return G.strata_by(first / np.maximum(tot, 1), size)
            return fn

        def by_freq_pos(bands, size):
            return lambda t, g: G.strata_freq_pos(*G.sign_profile(t, g), bands=bands, size=size)

        res, g = label_test(types, "plain", a.perms, rng)
        print_res("uniform label permutation (registered)", res, ("mp_all", "mp_final", "mp_initial", "nb"))
        for label, fn in (("frequency strata of 3", by_freq(3)), ("frequency strata of 5", by_freq(5)),
                          ("frequency strata of 7", by_freq(7)), ("frequency strata of 10", by_freq(10)),
                          ("final-share strata of 5", by_final(5)), ("initial-share strata of 5", by_initial(5)),
                          ("3 frequency bands x position lean, strata of 4", by_freq_pos(3, 4)),
                          ("2 frequency bands x position lean, strata of 5", by_freq_pos(2, 5))):
            res, g = label_test(types, "plain", a.perms, rng, strata_fn=fn)
            print_res(label, res, ("mp_all", "mp_final", "mp_initial", "nb"))

    elif a.part == "text":
        g = G.Grid(types, "plain")
        m = G.mp_matrix(types, g)
        nb = G.nb_matrix(types, g)
        real_mp = {k: G.stat3(m[k], g.cons, g.vow) for k in m}
        real_nb = G.stat3(nb, g.cons, g.vow)
        r = random.Random(a.seed)
        print(f"corpus {a.corpus}: {len(types)} types; real A all n={m['all'].sum():.0f} {real_mp['all']}, "
              f"final n={m['final'].sum():.0f} {real_mp['final']}, initial n={m['initial'].sum():.0f} {real_mp['initial']}; "
              f"B n={nb.sum():.0f} {real_nb}")
        for mode in ("mix", "pos", "pos-len", "col-len"):
            acc = defaultdict(list)
            for _ in range(a.samples):
                fake = G.redeal(types, r, mode)
                fm = G.mp_matrix(fake, g)
                for k in ("all", "final", "initial"):
                    acc["mp_" + k].append(np.append(G.stat3(fm[k], g.cons, g.vow), fm[k].sum()))
                fn = G.nb_matrix(fake, g)
                acc["nb"].append(np.append(G.stat3(fn, g.cons, g.vow), fn.sum()))
            for key, real, n in (("mp_all", real_mp["all"], m["all"].sum()), ("mp_final", real_mp["final"], m["final"].sum()),
                                 ("mp_initial", real_mp["initial"], m["initial"].sum()), ("nb", real_nb, nb.sum())):
                arr = np.array(acc[key])
                out = [f"n pairs real {n:.0f}, nonsense mean {arr[:, 3].mean():.0f}"]
                for k, name in enumerate(NAMES):
                    z, p, mean = G.zp(real[k], arr[:, k])
                    share_real = real[k] / n if n else float("nan")
                    share = arr[:, k] / np.maximum(arr[:, 3], 1)
                    zs, ps, ms = G.zp(share_real, share)
                    out.append(f"{name}: count {real[k]:.0f} against {mean:.1f} (z {z:+.2f}, p {p:.4f}); "
                               f"share {share_real:.3f} against {ms:.3f} (z {zs:+.2f}, p {ps:.4f})")
                print(f"text null {mode} | {key}: " + " | ".join(out))

    elif a.part == "decoy":
        g = G.Grid(types, "plain")
        r = random.Random(a.seed)
        res, _ = label_test(types, "plain", a.perms, rng)
        real_z = {key: [G.zp(res[key][0][k], res[key][1][:, k])[0] for k in range(3)] for key in ("mp_all", "mp_final", "nb")}
        print(f"corpus {a.corpus}: real z under the registered label null: A all {np.round(real_z['mp_all'], 2)}, "
              f"A final {np.round(real_z['mp_final'], 2)}, B {np.round(real_z['nb'], 2)} (same consonant, same vowel, either)")
        for mode in ("shuffle-in-word", "mix", "pos", "pos-len", "col-len"):
            zs, ps = defaultdict(list), defaultdict(list)
            for _ in range(a.samples):
                fake = G.within_word_shuffle(types, r) if mode == "shuffle-in-word" else G.redeal(types, r, mode)
                fm = G.mp_matrix(fake, g)
                fn = G.nb_matrix(fake, g)
                for key, mat in (("mp_all", fm["all"]), ("mp_final", fm["final"]), ("nb", fn)):
                    real = G.stat3(mat, g.cons, g.vow)
                    null = G.label_null(mat, g, a.perms, rng)
                    for k in range(3):
                        z, p, _ = G.zp(real[k], null[:, k])
                        zs[(key, k)].append(z)
                        ps[(key, k)].append(p)
            for key, tag in (("mp_all", "A all"), ("mp_final", "A final"), ("nb", "B neighbours")):
                out = []
                for k, name in enumerate(NAMES):
                    zz, pp = np.array(zs[(key, k)]), np.array(ps[(key, k)])
                    out.append(f"{name}: z mean {np.nanmean(zz):+.2f} (5th to 95th pct {np.nanpercentile(zz, 5):+.2f} to {np.nanpercentile(zz, 95):+.2f}), "
                               f"p<0.01 in {np.mean(pp < 0.01):.0%}, p<0.05 in {np.mean(pp < 0.05):.0%}, "
                               f"z at or above the real one in {np.mean(zz >= real_z[key][k]):.1%}")
                print(f"nonsense {mode} ({a.samples} texts, {a.perms} label permutations each) | {tag}: " + " | ".join(out))

    elif a.part == "drivers":
        g = G.Grid(types, "plain")
        m = G.mp_matrix(types, g)
        null = G.label_null(m["all"], g, a.perms, rng)
        print(f"corpus {a.corpus}: A all same consonant {G.stat3(m['all'], g.cons, g.vow)[0]:.0f}, null mean {null[:, 0].mean():.1f}")
        for pos in ("all", "initial", "final"):
            by_row = Counter()
            for i in range(g.n):
                for j in range(g.n):
                    if m[pos][i, j] and g.cons[i] == g.cons[j]:
                        by_row[g.cnames[g.cons[i]] or "(vowel)"] += int(m[pos][i, j])
            print(f"same-consonant pairs by series, {pos}: {by_row.most_common()}")
        pairs = [(int(m['all'][i, j]), g.signs[i], g.signs[j]) for i in range(g.n) for j in range(g.n) if m['all'][i, j] and g.cons[i] == g.cons[j]]
        print("same-consonant sign pairs:", ", ".join(f"{x}/{y} x{n}" for n, x, y in sorted(pairs, reverse=True)))
        # leave one consonant series out: labels of that series made unique
        for row in g.cnames:
            cons = g.cons.copy()
            idx = np.where(cons == g.cnames.index(row))[0]
            sub = [i for i in range(g.n) if i not in set(idx)]
            ms = m["all"][np.ix_(sub, sub)]
            mf = m["final"][np.ix_(sub, sub)]
            gs = G.Grid(types, "plain", signs=[g.signs[i] for i in sub])
            real, nl = G.stat3(ms, gs.cons, gs.vow), G.label_null(ms, gs, a.perms, rng)
            realf, nlf = G.stat3(mf, gs.cons, gs.vow), G.label_null(mf, gs, a.perms, rng)
            print(f"without the {row or 'vowel'} series [{gs.n} signs, {ms.sum():.0f} pairs]: A all {cells(real, nl)} || final same consonant "
                  f"{realf[0]:.0f} (null {nlf[:, 0].mean():.1f}, z {G.zp(realf[0], nlf[:, 0])[0]:+.2f}, p {G.zp(realf[0], nlf[:, 0])[1]:.4f})")
        # the two-sign words: how many of the pairs come from them
        two = [w for w in types if len(w) == 2]
        m2 = G.mp_matrix(two, g)
        print(f"pairs from two-sign types: {m2['all'].sum():.0f} of {m['all'].sum():.0f}; same consonant {G.stat3(m2['all'], g.cons, g.vow)[0]:.0f} "
              f"of {G.stat3(m['all'], g.cons, g.vow)[0]:.0f}")

    elif a.part == "battery":
        g = G.Grid(types, "plain")
        r = random.Random(a.seed)
        m = G.mp_matrix(types, g)["all"]
        nb = G.nb_matrix(types, g)
        tot, first, last = G.sign_profile(types, g)
        print(f"corpus {a.corpus}: {len(types)} types, {g.n} grid signs, {m.sum():.0f} minimal pairs, {nb.sum():.0f} neighbour pairs")
        real_z = {}
        for label, strata in (("uniform (registered)", None), ("frequency strata of 5", G.strata_by(tot, 5)),
                              ("frequency strata of 10", G.strata_by(tot, 10)),
                              ("3 frequency bands x position lean", G.strata_freq_pos(tot, first, last, 3, 4))):
            out = []
            for key, mat, ks in (("A", m, (0, 1, 2)), ("B", nb, (1,))):
                real, null = G.stat3(mat, g.cons, g.vow), G.label_null(mat, g, a.perms, rng, strata)
                for k in ks:
                    z, p, _ = G.zp(real[k], null[:, k])
                    if strata is None:
                        real_z[(key, k)] = z
                    out.append(f"{key} {NAMES[k]} z {z:+.2f} p {p:.4f}")
            print(f"   label null, {label}: " + "; ".join(out))
        for mode in ("mix", "pos-len"):
            zs = defaultdict(list)
            ps = defaultdict(list)
            for _ in range(a.samples):
                fake = G.redeal(types, r, mode)
                for key, mat, ks in (("A", G.mp_matrix(fake, g)["all"], (0, 1, 2)), ("B", G.nb_matrix(fake, g), (1,))):
                    real, null = G.stat3(mat, g.cons, g.vow), G.label_null(mat, g, min(a.perms, 1000), rng)
                    for k in ks:
                        z, p, _ = G.zp(real[k], null[:, k])
                        zs[(key, k)].append(z)
                        ps[(key, k)].append(p)
            out = []
            for (key, k) in (("A", 0), ("A", 1), ("A", 2), ("B", 1)):
                zz, pp = np.array(zs[(key, k)]), np.array(ps[(key, k)])
                out.append(f"{key} {NAMES[k]}: nonsense z mean {np.nanmean(zz):+.2f}, passes p<0.01 in {np.mean(pp < 0.01):.0%}, "
                           f"reaches the real z in {np.mean(zz >= real_z[(key, k)]):.1%}")
            print(f"   registered test on {a.samples} nonsense texts ({mode}): " + "; ".join(out))


if __name__ == "__main__":
    main()

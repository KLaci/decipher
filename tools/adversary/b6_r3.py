"""Adversary batch 6, R3 (H0046): five named consonant changes between Linear A and Linear B words.

Re-implements the pooled count of tools/series_shift.py for the named changes (same nonsense lists
at the same seed) and adds: what the 21 are made of, counts that take a word or a stem once,
other nulls, the halves and other free choices, and decoy word lists in place of Linear A
(redealt and synthetic lists, Linear B cuts against the rest of Linear B, dictionary lists spelled
in the syllabary).

Usage: python3 -I tools/adversary/b6_r3.py --part what|synsize|counts|seeds|choices|targets|decoys|nelex [--nelex-dir DIR] [--procs 6]
"""
import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import spell as S  # noqa: E402
from series_shift import PAIRS, count, shifted  # noqa: E402
from stem_share import nonsense  # noqa: E402

NAMED = (("T", "D"), ("D", "R"), ("D", "T"), ("D", "S"), ("Z", "K"))


def lb_sets(records, min_len=3):
    lb = set(lab.word_types(records, min_len=min_len))
    return lb, {(w[:-1], lab.cv(w[-1])[0]) for w in lb if lab.cv(w[-1])}


def matches(types, lb, lb_twin, pairs=NAMED, one_at_a_time=False):
    """(word, change, kind) for every word that becomes a Linear B word, exactly or up to the last vowel."""
    out = []
    for w in types:
        for x, y in pairs:
            if one_at_a_time:
                cands = []
                for i, s in enumerate(w):
                    cv = lab.cv(s)
                    if cv and cv[0] == x:
                        cands.append(w[:i] + (y + cv[1],) + w[i + 1:])
            else:
                v = shifted(w, x, y)
                cands = [v] if v is not None else []
            kind = None
            for v in cands:
                if v in lb:
                    kind = "exact"
                    break
                cv = lab.cv(v[-1])
                if cv and (v[:-1], cv[0]) in lb_twin:
                    kind = "twin"
            if kind:
                out.append((w, (x, y), kind))
    return out


def tclass(w):
    """A word up to the vowel of its last sign."""
    cv = lab.cv(w[-1])
    return (w[:-1], cv[0]) if cv else (w, None)


def stats(m):
    """Counts made from one list of matches. exact/twin: the registered pooled counts."""
    return dict(
        exact=sum(1 for _, _, k in m if k == "exact"),
        twin=len(m),
        words=len({w for w, _, _ in m}),
        classes=len({(tclass(w), ch) for w, ch, _ in m}),
        stems=len({w[:2] for w, _, _ in m}),
    )


KEYS = ("exact", "twin", "words", "classes", "stems")
LABEL = {"exact": "exact, pooled over changes (registered)", "twin": "twin, pooled over changes (registered)",
         "words": "different Linear A words with a twin under any named change",
         "classes": "twin, a word and its final-vowel variants counted once per change",
         "stems": "different first two signs among the matching words"}


def run(types, lb, lb_twin, perms, seed, pairs=NAMED, sweeps=8, one=False):
    rng = random.Random(seed)
    real = stats(matches(types, lb, lb_twin, pairs, one))
    null = {k: [] for k in KEYS}
    for _ in range(perms):
        st = stats(matches(nonsense(types, rng, sweeps), lb, lb_twin, pairs, one))
        for k in KEYS:
            null[k].append(st[k])
    return {k: (real[k], statistics.mean(null[k]), (sum(x >= real[k] for x in null[k]) + 1) / (perms + 1)) for k in KEYS}


def show(res, keys=KEYS):
    return "; ".join(f"{k} {res[k][0]} against {res[k][1]:.2f} p {res[k][2]:.4f}" for k in keys)


def la_types(spec="la", min_len=3):
    return sorted(lab.word_types(lab.select(spec), min_len=min_len))


def part_what():
    types = la_types()
    lb, lb_twin = lb_sets(C.load("lb"))
    m = matches(types, lb, lb_twin)
    print(f"{len(types)} Linear A word types of 3+ signs; lengths: " + ", ".join(f"{k} signs {v}" for k, v in sorted(Counter(len(w) for w in types).items())))
    print(f"matches under the five named changes: {len(m)} (exact {sum(k == 'exact' for _, _, k in m)}); different Linear A words: {len({w for w, _, _ in m})}; "
          f"lengths of the matching words: {sorted(Counter(len(w) for w, _, _ in m).items())}")
    by_word = Counter(w for w, _, _ in m)
    print("words counted more than once: " + ", ".join(f"{lab.fmt(w)} x{n}" for w, n in by_word.most_common() if n > 1))
    by_stem = defaultdict(list)
    for w, ch, k in m:
        by_stem[w[:2]].append((w, ch))
    print(f"different first two signs: {len(by_stem)}; matches by first two signs: "
          + ", ".join(f"{lab.fmt(s)}- {len(v)}" for s, v in sorted(by_stem.items(), key=lambda kv: -len(kv[1]))))
    by_cls = Counter((tclass(w), ch) for w, ch, _ in m)
    print(f"matches with final-vowel variants of one word counted once per change: {len(by_cls)}")
    by_stem_lb = defaultdict(set)
    for w in lb:
        if lab.cv(w[-1]):
            by_stem_lb[tclass(w)].add(w)
    targets = Counter()
    for w, (x, y), k in m:
        v = shifted(w, x, y)
        targets[tclass(v)] += 1
    print(f"different Linear B targets (up to the last vowel): {len(targets)}; hit more than once: "
          + ", ".join(f"{lab.fmt(t[0])}-{t[1]}* x{n} ({', '.join(sorted(lab.fmt(u) for u in by_stem_lb[t]))})" for t, n in targets.most_common() if n > 1))
    # final-vowel families inside the Linear A list and inside nonsense lists
    fam = len(types) - len({tclass(w) for w in types})
    rng = random.Random(1)
    nf = [len(types) - len({tclass(w) for w in nonsense(types, rng)}) for _ in range(200)]
    print(f"Linear A words that are a final-vowel variant of another word of the list: {fam}; in nonsense lists mean {statistics.mean(nf):.1f} "
          f"(largest {max(nf)})")
    sites = defaultdict(set)
    halves = defaultdict(set)
    for r in lab.select("la"):
        for t in r["tokens"]:
            if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 3:
                sites[tuple(t["signs"])].add(r["site"])
                halves[tuple(t["signs"])].add(r["half"])
    ws = sorted({w for w, _, _ in m})
    print("sites of the matching words: " + ", ".join(f"{s} {n}" for s, n in Counter(s for w in ws for s in sites[w]).most_common()))
    print("halves of the matching words: " + ", ".join(f"{s} {n}" for s, n in Counter(h for w in ws for h in halves[w]).most_common()))


def part_counts(perms):
    types = la_types()
    lb, lb_twin = lb_sets(C.load("lb"))
    res = run(types, lb, lb_twin, perms, 1)
    print(f"== named changes, {perms} nonsense lists, seed 1 (the lists of the registered run)")
    for k in KEYS:
        print(f"   {LABEL[k]:70s} {res[k][0]:3d} against {res[k][1]:6.2f}  p {res[k][2]:.4f}")
    res = run(types, lb, lb_twin, perms, 1, sweeps=40)
    print(f"== 40 sweeps of swaps instead of 8: {show(res, ('exact', 'twin', 'classes'))}")
    # no change at all: how near the two lists are before any change is made
    rng = random.Random(1)
    ident = lambda ts: (sum(1 for w in ts if w in lb), sum(1 for w in ts if w in lb or (lab.cv(w[-1]) and tclass(w) in lb_twin)))
    real = ident(types)
    null = [ident(nonsense(types, rng)) for _ in range(perms)]
    for i, name in ((0, "the same word in Linear B, no change"), (1, "the same word up to the last vowel, no change")):
        xs = [n[i] for n in null]
        print(f"== {name}: {real[i]} against {statistics.mean(xs):.2f}, p {(sum(x >= real[i] for x in xs) + 1) / (perms + 1):.4f}")
    # leave out the stems that give most matches
    m = matches(types, lb, lb_twin)
    by_stem = Counter(w[:2] for w, _, _ in m)
    for k in (1, 2, 3):
        drop = {s for s, _ in by_stem.most_common(k)}
        sub = [w for w in types if w[:2] not in drop]
        res = run(sub, lb, lb_twin, perms, 1)
        print(f"== without the words that open with {', '.join(lab.fmt(s) for s in drop)}: {len(sub)} types; {show(res, ('exact', 'twin', 'classes'))}")


def _seed_job(args):
    seed, perms = args
    types = la_types()
    lb, lb_twin = lb_sets(C.load("lb"))
    return seed, run(types, lb, lb_twin, perms, seed)


def part_seeds(perms, procs):
    with Pool(procs) as pool:
        out = pool.map(_seed_job, [(s, perms) for s in range(1, 11)], chunksize=1)
    for k in ("twin", "exact", "classes", "words"):
        ps = [r[k][2] for _, r in out]
        print(f"{LABEL[k]:70s} p over seeds 1 to 10 ({perms} lists each): " + " ".join(f"{p:.4f}" for p in ps)
              + f" | under 0.025 in {sum(p < 0.025 for p in ps)}")


def _choice_job(args):
    name, spec, min_len, max_len, lbsel, one, perms = args
    types = la_types(spec, min_len)
    if max_len:
        types = [w for w in types if len(w) <= max_len]
    recs = C.load("lb")
    if lbsel == "knossos":
        recs = [r for r in recs if r["site"] == "Knossos"]
    elif lbsel == "mainland":
        recs = [r for r in recs if r["site"] != "Knossos"]
    lb, lb_twin = lb_sets(recs, min(min_len, 3))
    return name, len(types), len(lb), run(types, lb, lb_twin, perms, 1, one=one)


def part_choices(perms, procs):
    jobs = [("registered", "la", 3, 0, "all", False, perms),
            ("explore half", "la-explore", 3, 0, "all", False, perms),
            ("confirm half", "la-confirm", 3, 0, "all", False, perms),
            ("words of exactly 3 signs", "la", 3, 3, "all", False, perms),
            ("words of 4+ signs", "la", 4, 0, "all", False, perms),
            ("words of 2+ signs", "la", 2, 0, "all", False, perms),
            ("Linear B of Knossos only", "la", 3, 0, "knossos", False, perms),
            ("Linear B of the mainland only", "la", 3, 0, "mainland", False, perms),
            ("one sign of the series changed at a time", "la", 3, 0, "all", True, perms)]
    with Pool(procs) as pool:
        out = pool.map(_choice_job, jobs, chunksize=1)
    for name, n, nlb, res in out:
        print(f"{name:42s} {n:3d} types against {nlb:4d} | {show(res, ('exact', 'twin', 'classes', 'words'))}")
    # Haghia Triada against the rest: the list is cut by site here
    la = lab.select("la")
    lb, lb_twin = lb_sets(C.load("lb"))
    for name, keep in (("Haghia Triada only", lambda r: r["site"] == "Haghia Triada"), ("without Haghia Triada", lambda r: r["site"] != "Haghia Triada")):
        types = sorted(lab.word_types([r for r in la if keep(r)], min_len=3))
        res = run(types, lb, lb_twin, perms, 1)
        print(f"{name:42s} {len(types):3d} types against {len(lb):4d} | {show(res, ('exact', 'twin', 'classes', 'words'))}")


def part_targets(perms, sets):
    """The named set against sets with the same five sources and other targets, and against all sets of five."""
    types = la_types()
    lb = set(lab.word_types(C.load("lb"), min_len=3))
    lb_twin = {(w[:-1], lab.cv(w[-1])[0]) for w in lb if lab.cv(w[-1])}
    rng = random.Random(1)
    real = count(types, lb, lb_twin)
    null = [np.empty((perms, len(PAIRS)), dtype=int) for _ in range(2)]
    for i in range(perms):
        e, t = count(nonsense(types, rng), lb, lb_twin)
        null[0][i], null[1][i] = e, t
    named = [PAIRS.index(p) for p in NAMED]
    series = sorted({x for x, _ in PAIRS})
    for label, r, nl in (("exact", real[0], null[0]), ("twin", real[1], null[1])):
        pooled, pn = r[named].sum(), nl[:, named].sum(axis=1)
        p = ((pn >= pooled).sum() + 1) / (perms + 1)
        same_src, any_set = [], []
        for _ in range(sets):
            js = []
            for x, _ in NAMED:
                while True:
                    y = rng.choice(series)
                    if y != x and PAIRS.index((x, y)) not in js:
                        js.append(PAIRS.index((x, y)))
                        break
            c, cn = r[js].sum(), nl[:, js].sum(axis=1)
            same_src.append(((cn >= c).sum() + 1) / (perms + 1))
            js = rng.sample(range(len(PAIRS)), len(named))
            c, cn = r[js].sum(), nl[:, js].sum(axis=1)
            any_set.append(((cn >= c).sum() + 1) / (perms + 1))
        same_src, any_set = np.array(same_src), np.array(any_set)
        print(f"-- {label}: named set {pooled} against {pn.mean():.2f}, p {p:.4f}; sets with the same sources (T, D, D, D, Z) and random targets: "
              f"p at or under that in {(same_src <= p).mean():.3f}, under 0.025 in {(same_src < 0.025).mean():.3f}; any five changes: "
              f"{(any_set <= p).mean():.3f}, under 0.025 in {(any_set < 0.025).mean():.3f}")
        rev = [PAIRS.index((y, x)) for x, y in NAMED]
        c, cn = r[rev].sum(), nl[:, rev].sum(axis=1)
        print(f"   the five changes turned round (D>T, R>D, T>D, S>D, K>Z): {c} against {cn.mean():.2f}, p {((cn >= c).sum() + 1) / (perms + 1):.4f}")
        for name, ch in (("the three changes named one way only (D>R, D>S, Z>K)", (("D", "R"), ("D", "S"), ("Z", "K"))),
                         ("their mirror images (R>D, S>D, K>Z)", (("R", "D"), ("S", "D"), ("K", "Z"))),
                         ("the two named both ways (T>D, D>T)", (("T", "D"), ("D", "T")))):
            js = [PAIRS.index(x) for x in ch]
            c, cn = r[js].sum(), nl[:, js].sum(axis=1)
            print(f"   {name}: {c} against {cn.mean():.2f}, p {((cn >= c).sum() + 1) / (perms + 1):.4f}")
        src_d = [PAIRS.index(("D", y)) for y in series if y != "D"]
        c, cn = r[src_d].sum(), nl[:, src_d].sum(axis=1)
        print(f"   all eleven changes of D: {c} against {cn.mean():.2f}, p {((cn >= c).sum() + 1) / (perms + 1):.4f}")
        tot, tn = r.sum(), nl.sum(axis=1)
        print(f"   all 132 changes: {tot} against {tn.mean():.1f}, p {((tn >= tot).sum() + 1) / (perms + 1):.4f}")


def profile(types):
    return Counter(min(len(w), 6) for w in types)


def cut_like(types, prof, rng):
    """A sample of the list with the length profile of the Linear A list, or None when it is too small."""
    by = defaultdict(list)
    for w in types:
        by[min(len(w), 6)].append(w)
    out = []
    for k, n in prof.items():
        if len(by[k]) < n:
            return None
        out += rng.sample(sorted(by[k]), n)
    return sorted(out)


def synlist(seed, prof):
    """A grammarless list with the length profile of the Linear A list (the syllable weights of lab.synthetic)."""
    rng = random.Random(seed)
    sylls = [c + v for c in C.CONSONANTS for v in "AEIOU"]
    rng.shuffle(sylls)
    weights = [1 / (i + 1) ** 0.8 for i in range(len(sylls))]
    out = set()
    for k, n in prof.items():
        got = set()
        while len(got) < n:
            got.add(tuple(rng.choices(sylls, weights, k=k)))
        out |= got
    return sorted(out)


def _decoy_job(args):
    name, types, lbsel, perms, seed = args
    recs = C.load("lb")
    if lbsel is not None:
        recs = [r for r in recs if r["id"] not in lbsel]
    lb, lb_twin = lb_sets(recs)
    return name, len(types), run(types, lb, lb_twin, perms, seed)


def summarise(name, rows):
    if not rows:
        print(f"== {name}: no list")
        return
    for k in ("twin", "classes", "exact"):
        ps = [r[k][2] for _, _, r in rows]
        real = [r[k][0] for _, _, r in rows]
        exp = [r[k][1] for _, _, r in rows]
        print(f"== {name}: {len(rows)} lists | {k}: count median {statistics.median(real):.0f} (range {min(real)} to {max(real)}), nonsense median "
              f"{statistics.median(exp):.1f}; p<0.025 in {sum(p < 0.025 for p in ps)}, p<0.05 in {sum(p < 0.05 for p in ps)}; "
              f"lists with a count of 21 or more: {sum(x >= 21 for x in real)}; ratio to nonsense median "
              f"{statistics.median(a / b if b else 0 for a, b in zip(real, exp)):.2f}"
              + (f"; p at or under 0.0175 (Linear A, whole list) in {sum(p <= 0.0175 for p in ps)}, at or under 0.0135 (Linear A, three-sign words) "
                 f"in {sum(p <= 0.0135 for p in ps)}" if k == "twin" else ""))


def part_decoys(perms, procs, n, three):
    la = la_types()
    prof = profile(la)
    if three:
        prof = Counter({3: prof[3]})
    print(f"Linear A list: {len(la)} types, lengths {sorted(profile(la).items())}; every decoy list is cut to the profile {sorted(prof.items())}")
    jobs = defaultdict(list)
    for kind in ("mix", "syn", "shuf"):
        for s in range(1, n + 1):
            if kind == "syn":
                jobs[kind].append((f"{kind}:{s}", synlist(s, prof), None, perms, s))
                continue
            ts = sorted(lab.word_types(lab.select(f"{kind}:{s}"), min_len=3))
            if three:
                ts = [w for w in ts if len(w) == 3]
            jobs[kind].append((f"{kind}:{s}", ts, None, perms, s))
    lb_all = C.load("lb")
    for s in range(1, n + 1):
        cut_recs = lab.lb_cut(lb_all, s, target=2400)
        ts = cut_like(sorted(lab.word_types(cut_recs, min_len=3)), prof, random.Random(s))
        if ts:
            jobs["lb"].append((f"lb:{s}", ts, {r["id"] for r in cut_recs}, perms, s))
    names = {"mix": "Linear A signs redealt over the words (mix)", "syn": "synthetic list without grammar",
             "shuf": "Linear A words with their signs shuffled (shuf)", "lb": "Linear B documents against the rest of Linear B"}
    with Pool(procs) as pool:
        for kind, js in jobs.items():
            rows = pool.map(_decoy_job, js, chunksize=1)
            summarise(names[kind], rows)


def part_nelex(nelex_dir, perms, procs, three):
    la = la_types()
    prof = profile(la)
    if three:
        prof = Counter({3: prof[3]})
    print(f"every list is cut to the profile {sorted(prof.items())}")
    for conv in ("lb", "cv"):
        by = defaultdict(set)
        with open(Path(nelex_dir) / "forms.csv", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                seg = row["Segments"]
                if not seg or "_" in seg:
                    continue
                sp = S.spell(S.to_phonemes(seg.replace("+", " "), "ipa"), conv)
                if sp and len(sp) >= 3:
                    by[row["Language_ID"]].add(sp)
        jobs = []
        for k, lang in enumerate(sorted(by)):
            ts = cut_like(sorted(by[lang]), prof, random.Random(7000 + k))
            if ts:
                jobs.append((lang, ts, None, perms, 100 + k))
        with Pool(procs) as pool:
            rows = pool.map(_decoy_job, jobs, chunksize=1)
        summarise(f"dictionary lists (NorthEuraLex), spelling {conv}, {len(by)} languages, {len(jobs)} with enough words", rows)
        top = sorted(rows, key=lambda r: r[2]["twin"][2])[:8]
        print("   lowest p (twin): " + ", ".join(f"{n} {r['twin'][0]} against {r['twin'][1]:.1f} p {r['twin'][2]:.3f}" for n, _, r in top))


def part_synsize():
    ns = [len(lab.word_types(lab.select(f"syn:{s}"), min_len=3)) for s in range(1, 41)]
    print(f"syn:1 to syn:40 hold {min(ns)} to {max(ns)} word types of 3+ signs; the Linear A list has {len(la_types())}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--sets", type=int, default=5000)
    ap.add_argument("--nelex-dir", default="")
    ap.add_argument("--three", action="store_true", help="decoy lists of three-sign words only, as many as Linear A has")
    a = ap.parse_args()
    if a.part == "what":
        part_what()
    elif a.part == "synsize":
        part_synsize()
    elif a.part == "counts":
        part_counts(a.perms)
    elif a.part == "seeds":
        part_seeds(a.perms, a.procs)
    elif a.part == "choices":
        part_choices(a.perms, a.procs)
    elif a.part == "targets":
        part_targets(a.perms, a.sets)
    elif a.part == "decoys":
        part_decoys(a.perms, a.procs, a.n, a.three)
    elif a.part == "nelex":
        part_nelex(a.nelex_dir, a.perms, a.procs, a.three)


if __name__ == "__main__":
    main()

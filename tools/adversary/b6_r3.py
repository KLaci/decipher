"""Adversary batch 6, R3 (H0046): five named consonant changes between Linear A and Linear B words.

Re-implements the pooled count of tools/series_shift.py for the named changes (same nonsense lists
at the same seed) and adds: what the 21 are made of, counts that take a word or a stem once,
other nulls, the halves and other free choices, and decoy word lists in place of Linear A
(redealt and synthetic lists, Linear B cuts against the rest of Linear B, dictionary lists spelled
in the syllabary).

Usage: python3 -I tools/adversary/b6_r3.py --part what|synsize|counts|seeds|choices|targets|subsets|nulls|randsplit|backwards|shufshare|decoys|nelex [--min-len 2] [--site not-ht] [--lens 2,3] [--nelex-dir DIR] [--procs 6]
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
        xwords=len({w for w, _, k in m if k == "exact"}),
    )


KEYS = ("exact", "twin", "words", "classes", "stems", "xwords")
LABEL = {"exact": "exact, pooled over changes (registered)", "twin": "twin, pooled over changes (registered)",
         "words": "different Linear A words with a twin under any named change",
         "classes": "twin, a word and its final-vowel variants counted once per change",
         "stems": "different first two signs among the matching words",
         "xwords": "different Linear A words with an exact match under any named change"}


def nonsense_keep(types, rng, sweeps, keep):
    """As stem_share.nonsense, but two signs change places only when they share the vowel (keep=0... index 1)
    or the consonant series (index 0); signs outside the grid stay where they are."""
    words = [list(w) for w in types]
    seen = {tuple(w) for w in words}
    by_len = defaultdict(list)
    for i, w in enumerate(words):
        by_len[len(w)].append(i)
    for _ in range(sweeps * len(words)):
        i = rng.randrange(len(words))
        group = by_len[len(words[i])]
        if len(group) < 2:
            continue
        j = rng.choice(group)
        k = rng.randrange(len(words[i]))
        x, y = words[i][k], words[j][k]
        if i == j or x == y:
            continue
        cx, cy = lab.cv(x), lab.cv(y)
        if not cx or not cy or cx[keep] != cy[keep]:
            continue
        a, b = list(words[i]), list(words[j])
        a[k], b[k] = y, x
        ta, tb = tuple(a), tuple(b)
        if ta in seen or tb in seen:
            continue
        seen.discard(tuple(words[i]))
        seen.discard(tuple(words[j]))
        seen.update((ta, tb))
        words[i], words[j] = a, b
    return [tuple(w) for w in words]


def run(types, lb, lb_twin, perms, seed, pairs=NAMED, sweeps=8, one=False, keep=None):
    rng = random.Random(seed)
    real = stats(matches(types, lb, lb_twin, pairs, one))
    null = {k: [] for k in KEYS}
    for _ in range(perms):
        fake = nonsense(types, rng, sweeps) if keep is None else nonsense_keep(types, rng, sweeps, keep)
        st = stats(matches(fake, lb, lb_twin, pairs, one))
        for k in KEYS:
            null[k].append(st[k])
    return {k: (real[k], statistics.mean(null[k]), (sum(x >= real[k] for x in null[k]) + 1) / (perms + 1)) for k in KEYS}


def show(res, keys=KEYS):
    return "; ".join(f"{k} {res[k][0]} against {res[k][1]:.2f} p {res[k][2]:.4f}" for k in keys)


SITE = "all"


def la_recs(spec="la"):
    recs = lab.select(spec)
    if SITE == "ht":
        recs = [r for r in recs if r["site"] == "Haghia Triada"]
    elif SITE == "not-ht":
        recs = [r for r in recs if r["site"] != "Haghia Triada"]
    return recs


def la_types(spec="la", min_len=3):
    return sorted(lab.word_types(la_recs(spec), min_len=min_len))


def part_what(min_len=3):
    types = la_types(min_len=min_len)
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
    m = matches(types, lb, lb_twin)
    ex = [(w, ch) for w, ch, k in m if k == "exact"]
    print(f"exact matches: {len(ex)} from {len({w for w, _ in ex})} words; by length of the word: {sorted(Counter(len(w) for w, _ in ex).items())}; "
          f"by change: {', '.join(f'{x}>{y} {n}' for (x, y), n in Counter(ch for _, ch in ex).most_common())}")
    print(f"{len(types)} Linear A word types of {min_len}+ signs; lengths: " + ", ".join(f"{k} signs {v}" for k, v in sorted(Counter(len(w) for w in types).items())))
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
    for r in la_recs():
        for t in r["tokens"]:
            if t["t"] == "W" and t["clean"] and len(t["signs"]) >= min_len:
                sites[tuple(t["signs"])].add(r["site"])
                halves[tuple(t["signs"])].add(r["half"])
    ws = sorted({w for w, _, _ in m})
    print("sites of the matching words: " + ", ".join(f"{s} {n}" for s, n in Counter(s for w in ws for s in sites[w]).most_common()))
    print("halves of the matching words: " + ", ".join(f"{s} {n}" for s, n in Counter(h for w in ws for h in halves[w]).most_common()))
    xs = sorted({w for w, _ in ex})
    print("sites of the words with an exact match: " + ", ".join(f"{s} {n}" for s, n in Counter(s for w in xs for s in sites[w]).most_common()))
    print("halves of the words with an exact match: " + ", ".join(f"{s} {n}" for s, n in Counter(h for w in xs for h in halves[w]).most_common()))


def part_counts(perms, min_len=3):
    types = la_types(min_len=min_len)
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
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
    # the same for the exact count: leave out the words that give most exact matches
    by_word = Counter(w for w, _, k in m if k == "exact")
    for k in (1, 2, 3):
        drop = {w for w, _ in by_word.most_common(k)}
        if len(drop) < k:
            break
        sub = [w for w in types if w not in drop]
        res = run(sub, lb, lb_twin, perms, 1)
        print(f"== without the {k} words with most exact matches ({sum(by_word[w] for w in drop)} matches): {show(res, ('exact', 'xwords'))}")


def _seed_job(args):
    seed, perms, min_len = args
    types = la_types(min_len=min_len)
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
    return seed, run(types, lb, lb_twin, perms, seed)


def part_seeds(perms, procs, min_len=3):
    with Pool(procs) as pool:
        out = pool.map(_seed_job, [(s, perms, min_len) for s in range(1, 11)], chunksize=1)
    for k in ("twin", "exact", "classes", "words", "xwords"):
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


def part_choices(perms, procs, min_len=3):
    if min_len != 3:
        return part_choices_at(perms, procs, min_len)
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


def part_choices_at(perms, procs, min_len):
    """The halves and the other choices for a list of min_len+ signs."""
    jobs = [(f"words of {min_len}+ signs", "la", min_len, 0, "all", False, perms),
            ("explore half", "la-explore", min_len, 0, "all", False, perms),
            ("confirm half", "la-confirm", min_len, 0, "all", False, perms),
            (f"words of exactly {min_len} signs", "la", min_len, min_len, "all", False, perms),
            ("Linear B of Knossos only", "la", min_len, 0, "knossos", False, perms),
            ("Linear B of the mainland only", "la", min_len, 0, "mainland", False, perms),
            ("one sign of the series changed at a time", "la", min_len, 0, "all", True, perms)]
    with Pool(procs) as pool:
        out = pool.map(_choice_job, jobs, chunksize=1)
    keys = ("exact", "xwords", "twin", "classes")
    for name, n, nlb, res in out:
        print(f"{name:42s} {n:3d} types against {nlb:4d} | {show(res, keys)}")
    la = lab.select("la")
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
    for name, keep in (("Haghia Triada only", lambda r: r["site"] == "Haghia Triada"), ("without Haghia Triada", lambda r: r["site"] != "Haghia Triada")):
        types = sorted(lab.word_types([r for r in la if keep(r)], min_len=min_len))
        res = run(types, lb, lb_twin, perms, 1)
        print(f"{name:42s} {len(types):3d} types against {len(lb):4d} | {show(res, keys)}")


def part_targets(perms, sets, min_len=3):
    """The named set against sets with the same five sources and other targets, and against all sets of five."""
    types = la_types(min_len=min_len)
    lb = set(lab.word_types(C.load("lb"), min_len=min_len))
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
    name, types, lbsel, perms, seed, min_len = args
    recs = C.load("lb")
    if lbsel is not None:
        recs = [r for r in recs if r["id"] not in lbsel]
    lb, lb_twin = lb_sets(recs, min_len)
    return name, len(types), run(types, lb, lb_twin, perms, seed)


REF = {}


def summarise(name, rows):
    if not rows:
        print(f"== {name}: no list")
        return
    if REF:
        for k in ("exact", "xwords", "twin", "classes"):
            ps = [r[k][2] for _, _, r in rows]
            real = [r[k][0] for _, _, r in rows]
            exp = [r[k][1] for _, _, r in rows]
            print(f"== {name}: {len(rows)} lists | {k}: count median {statistics.median(real):.0f} (range {min(real)} to {max(real)}), nonsense median "
                  f"{statistics.median(exp):.1f}; p<0.025 in {sum(p < 0.025 for p in ps)}, p<0.05 in {sum(p < 0.05 for p in ps)}; ratio to nonsense median "
                  f"{statistics.median(a / b if b else 0 for a, b in zip(real, exp)):.2f}"
                  + (f"; p at or under {REF[k]} (Linear A) in {sum(p <= REF[k] for p in ps)}" if k in REF else ""))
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


def part_decoys(perms, procs, n, three, min_len=3, lens=None):
    la = la_types(min_len=min_len)
    prof = profile(la)
    if three:
        prof = Counter({3: prof[3]})
    if lens:
        prof = Counter({k: prof[k] for k in lens})
    print(f"Linear A list: {len(la)} types, lengths {sorted(profile(la).items())}; every decoy list is cut to the profile {sorted(prof.items())}")
    jobs = defaultdict(list)
    for kind in ("mix", "syn", "shuf"):
        for s in range(1, n + 1):
            if kind == "syn":
                jobs[kind].append((f"{kind}:{s}", synlist(s, prof), None, perms, s, min_len))
                continue
            ts = sorted(lab.word_types(lab.select(f"{kind}:{s}"), min_len=min_len))
            if three:
                ts = [w for w in ts if len(w) == 3]
            if lens:
                ts = [w for w in ts if min(len(w), 6) in lens]
            jobs[kind].append((f"{kind}:{s}", ts, None, perms, s, min_len))
    lb_all = C.load("lb")
    for s in range(1, n + 1):
        cut_recs = lab.lb_cut(lb_all, s, target=2400)
        ts = cut_like(sorted(lab.word_types(cut_recs, min_len=min_len)), prof, random.Random(s))
        if ts:
            jobs["lb"].append((f"lb:{s}", ts, {r["id"] for r in cut_recs}, perms, s, min_len))
    names = {"mix": "Linear A signs redealt over the words (mix)", "syn": "synthetic list without grammar",
             "shuf": "Linear A words with their signs shuffled (shuf)", "lb": "Linear B documents against the rest of Linear B"}
    with Pool(procs) as pool:
        for kind, js in jobs.items():
            rows = pool.map(_decoy_job, js, chunksize=1)
            summarise(names[kind], rows)


def part_nelex(nelex_dir, perms, procs, three, min_len=3, lens=None):
    la = la_types(min_len=min_len)
    prof = profile(la)
    if three:
        prof = Counter({3: prof[3]})
    if lens:
        prof = Counter({k: prof[k] for k in lens})
    print(f"every list is cut to the profile {sorted(prof.items())}")
    for conv in ("lb", "cv"):
        by = defaultdict(set)
        with open(Path(nelex_dir) / "forms.csv", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                seg = row["Segments"]
                if not seg or "_" in seg:
                    continue
                sp = S.spell(S.to_phonemes(seg.replace("+", " "), "ipa"), conv)
                if sp and len(sp) >= min_len:
                    by[row["Language_ID"]].add(sp)
        jobs = []
        for k, lang in enumerate(sorted(by)):
            ts = cut_like(sorted(by[lang]), prof, random.Random(7000 + k))
            if ts:
                jobs.append((lang, ts, None, perms, 100 + k, min_len))
        with Pool(procs) as pool:
            rows = pool.map(_decoy_job, jobs, chunksize=1)
        summarise(f"dictionary lists (NorthEuraLex), spelling {conv}, {len(by)} languages, {len(jobs)} with enough words", rows)
        key = "exact" if REF else "twin"
        top = sorted(rows, key=lambda r: r[2][key][2])[:8]
        print(f"   lowest p ({key}): " + ", ".join(f"{n} {r[key][0]} against {r[key][1]:.1f} p {r[key][2]:.3f}" for n, _, r in top))


def _back_job(args):
    name, types, perms, seed, min_len = args
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
    return name, len(types), run(types, lb, lb_twin, perms, seed)


def part_backwards(perms, procs, min_len, n):
    """The list with the order of the signs destroyed type by type: written backwards, and with the signs
    of each type in a random other order. A sound change needs the word; a liking for certain signs in one
    word does not."""
    types = la_types(min_len=min_len)
    keys = ("exact", "xwords", "twin", "classes")
    jobs = [("as it stands", types, perms, 1, min_len),
            ("every word backwards", sorted({w[::-1] for w in types}), perms, 1, min_len)]
    for k in range(1, n + 1):
        rng = random.Random(k)
        out = set()
        for w in types:
            v = list(w)
            for _ in range(20):
                rng.shuffle(v)
                if tuple(v) != w:
                    break
            out.add(tuple(v))
        jobs.append((f"signs of each word in another order, seed {k}", sorted(out), perms, k, min_len))
    with Pool(procs) as pool:
        rows = pool.map(_back_job, jobs, chunksize=1)
    print(f"== Linear A list ({SITE} sites, {min_len}+ signs), {perms} nonsense lists each")
    for name, n_types, res in rows[:2]:
        print(f"   {name:46s} {n_types:3d} types | {show(res, keys)}")
    rest = rows[2:]
    for key in keys:
        ps = [r[key][2] for _, _, r in rest]
        real = [r[key][0] for _, _, r in rest]
        exp = [r[key][1] for _, _, r in rest]
        print(f"   signs of each word in another order, {len(rest)} lists | {key}: count median {statistics.median(real):.0f} (range {min(real)} to {max(real)}), "
              f"nonsense median {statistics.median(exp):.1f}; p<0.025 in {sum(p < 0.025 for p in ps)}, p<0.05 in {sum(p < 0.05 for p in ps)}; "
              f"ratio to nonsense median {statistics.median(a / b if b else 0 for a, b in zip(real, exp)):.2f}")


def part_subsets(perms, procs, min_len):
    """Where the count comes from: sites, kinds of support, halves; each list against its own nonsense lists."""
    from formula import ADMIN
    la = lab.select("la")
    ht = lambda r: r["site"] == "Haghia Triada"
    adm = lambda r: r.get("cls") in ADMIN
    subsets = [("all sites", lambda r: True), ("Haghia Triada", ht), ("other sites", lambda r: not ht(r)),
               ("administrative supports", adm), ("other supports", lambda r: not adm(r)),
               ("other sites, administrative supports", lambda r: not ht(r) and adm(r)),
               ("other sites, other supports", lambda r: not ht(r) and not adm(r)),
               ("other sites, explore half", lambda r: not ht(r) and r["half"] == "explore"),
               ("other sites, confirm half", lambda r: not ht(r) and r["half"] == "confirm"),
               ("Haghia Triada, explore half", lambda r: ht(r) and r["half"] == "explore"),
               ("Haghia Triada, confirm half", lambda r: ht(r) and r["half"] == "confirm")]
    sites = Counter()
    for r in la:
        if not ht(r):
            sites[r["site"]] += sum(1 for t in r["tokens"] if t["t"] == "W" and t["clean"] and len(t["signs"]) >= min_len)
    for site, _ in sites.most_common(5):
        subsets.append((f"other sites without {site}", lambda r, site=site: not ht(r) and r["site"] != site))
    jobs = [(name, sorted(lab.word_types([r for r in la if keep(r)], min_len=min_len)), perms, 1, min_len) for name, keep in subsets]
    with Pool(procs) as pool:
        rows = pool.map(_back_job, jobs, chunksize=1)
    print(f"== words of {min_len}+ signs, {perms} nonsense lists each")
    for name, n_types, res in rows:
        print(f"   {name:40s} {n_types:3d} types | {show(res, ('exact', 'xwords', 'twin', 'classes'))}")


def _null_job(args):
    name, types, perms, min_len, keep, sweeps = args
    lb, lb_twin = lb_sets(C.load("lb"), min_len)
    rng = random.Random(5)
    same = 0
    for _ in range(20):
        fake = nonsense(types, rng, sweeps) if keep is None else nonsense_keep(types, rng, sweeps, keep)
        same += len(set(fake) & set(types))
    return name, len(types), same / (20 * len(types)), run(types, lb, lb_twin, perms, 1, sweeps=sweeps, keep=keep)


def part_nulls(perms, procs):
    """Tighter nonsense: every word keeps its vowels, or keeps its consonants."""
    la = lab.select("la")
    ht = lambda r: r["site"] == "Haghia Triada"
    jobs = []
    for lname, keep_rec, ml in (("all sites, 3+ signs", lambda r: True, 3), ("all sites, 2+ signs", lambda r: True, 2),
                                ("other sites, 3+ signs", lambda r: not ht(r), 3), ("other sites, 2+ signs", lambda r: not ht(r), 2),
                                ("Haghia Triada, 2+ signs", ht, 2)):
        types = sorted(lab.word_types([r for r in la if keep_rec(r)], min_len=ml))
        for nname, keep, sweeps in (("registered swaps", None, 8), ("swaps that keep the vowel", 1, 40), ("swaps that keep the consonant", 0, 40)):
            jobs.append((f"{lname:24s} {nname}", types, perms, ml, keep, sweeps))
    with Pool(procs) as pool:
        rows = pool.map(_null_job, jobs, chunksize=1)
    for name, n_types, same, res in rows:
        print(f"{name:54s} {n_types:3d} types, {same:4.0%} of words unchanged | {show(res, ('exact', 'xwords', 'twin', 'classes'))}")


def part_shufshare(min_len):
    real = set(lab.word_types(lab.select("la"), min_len=min_len))
    rows = defaultdict(list)
    for seed in range(1, 41):
        ty = set(lab.word_types(lab.select(f"shuf:{seed}"), min_len=min_len))
        for n in (2, 3):
            of = [w for w in ty if len(w) == n]
            rows[n].append(sum(w in real for w in of) / len(of))
    for n in (2, 3):
        print(f"shuf:1..40, types of {n} signs that are Linear A words as they stand: median {statistics.median(rows[n]):.0%} "
              f"(range {min(rows[n]):.0%} to {max(rows[n]):.0%})")


_W = {}


def _split_init(min_len):
    _W["la"] = lab.select("la")
    _W["lb"], _W["lb_twin"] = lb_sets(C.load("lb"), min_len)
    _W["min_len"] = min_len


def _split_job(args):
    k, n_a, perms = args
    la = _W["la"]
    if k == 0:
        parts = ([i for i, r in enumerate(la) if r["site"] != "Haghia Triada"], [i for i, r in enumerate(la) if r["site"] == "Haghia Triada"])
    else:
        idx = list(range(len(la)))
        random.Random(1000 + k).shuffle(idx)
        parts = (idx[:n_a], idx[n_a:])
    out = []
    for part in parts:
        types = sorted(lab.word_types([la[i] for i in part], min_len=_W["min_len"]))
        rng = random.Random(k)
        real = stats(matches(types, _W["lb"], _W["lb_twin"]))
        null = {key: [] for key in ("exact", "xwords", "twin")}
        for _ in range(perms):
            st = stats(matches(nonsense(types, rng), _W["lb"], _W["lb_twin"]))
            for key in null:
                null[key].append(st[key])
        out.append({key: (real[key] - statistics.mean(null[key])) / (statistics.pstdev(null[key]) or 1) for key in null} | {"n": len(types)})
    return k, out


def part_randsplit(perms, procs, min_len, n):
    """The cut by site against random cuts of the texts into two parts of the same numbers of texts."""
    la = lab.select("la")
    n_a = sum(r["site"] != "Haghia Triada" for r in la)
    with Pool(procs, initializer=_split_init, initargs=(min_len,)) as pool:
        rows = dict(pool.map(_split_job, [(k, n_a, perms) for k in range(n + 1)], chunksize=1))
    obs = rows.pop(0)
    print(f"== {len(la)} texts, {n_a} outside Haghia Triada; words of {min_len}+ signs; {n} random cuts, {perms} nonsense lists per part; "
          f"z = (count - nonsense mean) / nonsense sd")
    sizes = [r[0]["n"] for r in rows.values()]
    print(f"   types in the first part of a random cut: median {statistics.median(sizes):.0f} (range {min(sizes)} to {max(sizes)}); by site {obs[0]['n']} and {obs[1]['n']}")
    for key in ("exact", "xwords", "twin"):
        za, zb = obs[0][key], obs[1][key]
        best = [max(r[0][key], r[1][key]) for r in rows.values()]
        gap = [abs(r[0][key] - r[1][key]) for r in rows.values()]
        print(f"   {key:7s} by site: z {za:.2f} outside Haghia Triada, {zb:.2f} inside; random cuts with a part at or above {za:.2f}: "
              f"{sum(b >= za for b in best)} of {n}; with a gap between the parts at or above {abs(za - zb):.2f}: {sum(g >= abs(za - zb) for g in gap)} of {n}; "
              f"median best part {statistics.median(best):.2f}")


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
    ap.add_argument("--min-len", type=int, default=3)
    ap.add_argument("--lens", default="", help="decoy lists of these word lengths only, e.g. 2,3")
    ap.add_argument("--ref-exact", type=float, default=0, help="the p of Linear A on the exact count, for the decoy summary")
    ap.add_argument("--ref-twin", type=float, default=0)
    ap.add_argument("--site", default="all", choices=("all", "ht", "not-ht"), help="Linear A list of Haghia Triada only or of the other sites (what, counts, targets)")
    a = ap.parse_args()
    global SITE
    SITE = a.site
    lens = [int(x) for x in a.lens.split(",") if x]
    if a.ref_exact:
        REF["exact"] = a.ref_exact
    if a.ref_twin:
        REF["twin"] = a.ref_twin
    if a.part == "what":
        part_what(a.min_len)
    elif a.part == "synsize":
        part_synsize()
    elif a.part == "shufshare":
        part_shufshare(a.min_len)
    elif a.part == "randsplit":
        part_randsplit(a.perms, a.procs, a.min_len, a.n)
    elif a.part == "nulls":
        part_nulls(a.perms, a.procs)
    elif a.part == "subsets":
        part_subsets(a.perms, a.procs, a.min_len)
    elif a.part == "backwards":
        part_backwards(a.perms, a.procs, a.min_len, a.n)
    elif a.part == "counts":
        part_counts(a.perms, a.min_len)
    elif a.part == "seeds":
        part_seeds(a.perms, a.procs, a.min_len)
    elif a.part == "choices":
        part_choices(a.perms, a.procs, a.min_len)
    elif a.part == "targets":
        part_targets(a.perms, a.sets, a.min_len)
    elif a.part == "decoys":
        part_decoys(a.perms, a.procs, a.n, a.three, a.min_len, lens)
    elif a.part == "nelex":
        part_nelex(a.nelex_dir, a.perms, a.procs, a.three, a.min_len, lens)


if __name__ == "__main__":
    main()

"""Adversary batch 6, R2 (H0050, H0051, H0024): the formula-order control at Linear A size.

Re-implements cut_to_size() and the sampling of main() of tools/formula_control.py with parameters
(same random draws for the registered settings; the statistic and the p value are concordant() and
p_value() of the registered scripts) and adds: the tie rule of the learner, exact sample sizes,
samples without a complete entry, the grid of learning and test sizes, the document unit, slots
left out, series as halves.

Usage: python3 -I tools/adversary/b6_r2.py --part describe|repro|ties|size|long|grid|unit|slots|series|copies [--procs 6]
"""
import argparse
import hashlib
import random
import statistics
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from formula import concordant  # noqa: E402
from formula_control import SLOTS, p_value  # noqa: E402

_LB = None


def lb():
    global _LB
    if _LB is None:
        _LB = lab.select("lb")
    return _LB


def short(s):
    return "".join(x[0] for x in s.split("-"))


def units_of(r, unit):
    if unit == "entry":
        us = [[w for w, _ in e["words"]] for e in C.entries(r)]
    else:
        us = [[t["signs"] for t in r["tokens"] if t["t"] == "W"]]
    return [[lab.fmt(tuple(x or "?" for x in w)) for w in u if len(w) >= 2] for u in us]


def which_half(r, cfg):
    if cfg["split"] == "hash":
        return int(hashlib.sha1((cfg["salt"] + r["id"]).encode()).hexdigest(), 16) % 2
    learn, test = cfg["split"]
    s = r.get("series") or ""
    return 0 if s in learn else 1 if s in test else None


def load(cfg, rng):
    slots = cfg["slots"]
    docs = {0: [], 1: []}
    for r in lb():
        h = which_half(r, cfg)
        for words in units_of(r, cfg["unit"]):
            if cfg["shuffled"]:
                rng.shuffle(words)
            if h is not None and any(w in slots for w in words):
                docs[h].append(words)
    return docs


def learn_order(units, slots, tie="listed", tie_rng=None):
    """Pairwise majority, ties by net count, as pairwise_order() of the registered script. What is left
    equal falls to the order in which the slots are handed in: listed, reversed or random."""
    before, seen = Counter(), set()
    for words in units:
        sl = [w for w in words if w in slots]
        seen.update(sl)
        before.update((x, y) for i, x in enumerate(sl) for y in sl[i + 1:] if x != y)
    base = [s for s in slots if s in seen]
    if tie == "reversed":
        base = base[::-1]
    elif tie == "random":
        tie_rng.shuffle(base)
    wins = {s: sum(before[(s, t)] > before[(t, s)] for t in base if t != s) for s in base}
    net = {s: sum(before[(s, t)] - before[(t, s)] for t in base if t != s) for s in base}
    order = sorted(base, key=lambda s: (-wins[s], -net[s]))
    blind = sum(1 for i, s in enumerate(order) for t in order[i + 1:] if before[(s, t)] == before[(t, s)])
    return order, blind


def n_pairs(words, slots):
    sl = [w for w in words if w in slots]
    return sum(1 for i, x in enumerate(sl) for y in sl[i + 1:] if x != y)


def draw(pool, want, size, exact):
    """Units in the given order until they hold `want` pairs; exact: never more than `want`."""
    out, got = [], 0
    for u in pool:
        k = size(u)
        if not k or (exact and got + k > want):
            continue
        out.append(u)
        got += k
        if got >= want:
            break
    return out, got


def run(cfg):
    rng = random.Random(cfg["seed"])
    tie_rng = random.Random(cfg["seed"] + 1000)
    slots = cfg["slots"]
    docs = load(cfg, rng)
    learn = [w for w in docs[0] if n_pairs(w, slots)]
    test = [w for w in docs[1] if n_pairs(w, slots)]
    if cfg.get("test_max_slots"):
        test = [w for w in test if len({x for x in w if x in slots}) <= cfg["test_max_slots"]]
    if cfg.get("learn_max_slots"):
        learn = [w for w in learn if len({x for x in w if x in slots}) <= cfg["learn_max_slots"]]
    res = dict(label=cfg["label"], ps=[], lp=[], tp=[], tu=[], lu=[], share=[], six=[], full=0, true=0, blind=[], clean=0)
    fixed = None
    if not cfg["learn_pairs"]:  # the order from the whole learning half, as in H0050
        fixed, _ = learn_order(docs[0], slots, cfg["tie"], tie_rng)
        res["order"] = " < ".join(short(s) for s in fixed)
        rk = {s: k + 1 for k, s in enumerate(fixed)}
        whole = [[rk.get(x, 0) for x in w] for w in test]
        if whole:  # the registered script scores the whole test half first; kept for the same random draws
            g, t, p = p_value(whole, cfg["perms"], rng)
            res["order"] += f" | test half {g}/{t} in order"
    for _ in range(cfg["samples"]):
        if fixed is None:
            rng.shuffle(learn)
            units, got = draw(learn, cfg["learn_pairs"], lambda u: n_pairs(u, slots), cfg["exact"])
            order, blind = learn_order(units, slots, cfg["tie"], tie_rng)
            res["lp"].append(got)
            res["lu"].append(len(units))
            res["blind"].append(blind)
        else:
            order = fixed
        rank = {s: k + 1 for k, s in enumerate(order)}
        res["full"] += len(order) == len(slots)
        res["true"] += order == [s for s in slots if s in order]
        if fixed is None:
            rng.shuffle(test)
            pool = test
        else:  # main() of the registered script shuffles a copy of the units with two or more slots
            pool = test[:]
            rng.shuffle(pool)
        seqs = ([rank.get(x, 0) for x in w] for w in pool)
        sample, pairs = draw(seqs, cfg["pairs"], lambda s: concordant(s)[1], cfg["exact"])
        if not sample:
            continue
        g, t, p = p_value(sample, cfg["perms"], rng)
        res["ps"].append(p)
        res["tp"].append(t)
        res["tu"].append(len(sample))
        res["share"].append(max(concordant(s)[1] for s in sample) / t)
        res["six"].append(any(len({x for x in s if x}) >= 6 for s in sample))
        res["clean"] += g == t
    return res


def line(res):
    ps = res["ps"]
    if not ps:
        return f"{res['label']:52s} no sample"
    n = len(ps)
    out = f"{res['label']:52s} p<0.05 in {sum(p < 0.05 for p in ps) / n:4.0%}, p<0.01 in {sum(p < 0.01 for p in ps) / n:4.0%}"
    out += f" | test pairs mean {statistics.mean(res['tp']):.1f} (median {statistics.median(res['tp']):.0f}), units median {statistics.median(res['tu']):.0f}"
    if res["lp"]:
        out += f" | learning pairs mean {statistics.mean(res['lp']):.1f}, units median {statistics.median(res['lu']):.0f}"
        out += f", listed order learned in {res['true'] / n:.0%}, pairs of slots left to the tie rule mean {statistics.mean(res['blind']):.2f}"
    else:
        out += f" | order {res.get('order', '')}"
    return out


def base(label, **kw):
    c = dict(label=label, salt="formula-control-v25:", unit="entry", pairs=16, learn_pairs=21, samples=200, perms=1000,
             seed=1, shuffled=False, slots=SLOTS, split="hash", tie="listed", exact=False)
    c.update(kw)
    return c


def pct(res, bar=0.05):
    return round(100 * sum(p < bar for p in res["ps"]) / max(len(res["ps"]), 1))


def many(jobs, procs):
    with Pool(procs) as pool:
        return pool.map(run, jobs, chunksize=1)


def summary(name, rs):
    xs = sorted(pct(r) for r in rs)
    print(f"{name:60s} p<0.05 in percent of samples, by split: {' '.join(str(x) for x in xs)} | median {statistics.median(xs):.0f}, "
          f"splits at 70 or more: {sum(x >= 70 for x in xs)} of {len(xs)}")


def part_describe():
    ser, scr, nsl, seqs = Counter(), Counter(), Counter(), Counter()
    for r in lb():
        for words in units_of(r, "entry"):
            sl = [w for w in words if w in SLOTS]
            if sl:
                ser[(r["site"], r.get("series") or "")] += 1
                scr[r.get("scribe") or "?"] += 1
                nsl[len(set(sl))] += 1
                seqs[" ".join(short(s) for s in sl)] += 1
    n = sum(nsl.values())
    site = Counter()
    for (a, _), k in ser.items():
        site[a] += k
    print("entries with a formula word by site: " + ", ".join(f"{a} {k}" for a, k in site.most_common()))
    print(f"entries with a formula word: {n}; by site and series: " + ", ".join(f"{a[:3]} {b} {k}" for (a, b), k in ser.most_common(10)))
    print("by scribe: " + ", ".join(f"{a} {k}" for a, k in scr.most_common(6)))
    print("different slots in the entry: " + ", ".join(f"{k} slots {v}" for k, v in sorted(nsl.items())))
    print("most frequent slot sequences: " + ", ".join(f"[{a}] {k}" for a, k in seqs.most_common(8)))


def part_repro(procs):
    rs = many([base(f"H0051 v{k}", salt=f"formula-control-v{k}:") for k in range(25, 37)], procs)
    for r in rs:
        print(line(r))
    summary("H0051 as registered, splits v25 to v36", rs)
    rs = many([base(f"H0050 v{k}", salt=f"formula-control-v{k}:", learn_pairs=0) for k in range(13, 25)], procs)
    for r in rs:
        print(line(r))
    summary("H0050 as registered, splits v13 to v24", rs)


def part_ties(procs):
    for tie in ("listed", "random", "reversed"):
        for lp in (8, 12, 21):
            rs = many([base("", salt=f"formula-control-v{k}:", tie=tie, learn_pairs=lp) for k in range(25, 37)], procs)
            blind = statistics.mean(x for r in rs for x in r["blind"])
            true = sum(r["true"] for r in rs) / sum(len(r["ps"]) for r in rs)
            summary(f"tie rule {tie}, about {lp} learning pairs", rs)
            print(f"{'':60s} slot pairs left to the tie rule, mean per learning set {blind:.2f} of 15; listed order learned in {true:.0%}")
    for tie in ("listed", "random", "reversed"):
        rs = many([base("", salt=f"formula-control-v{k}:", tie=tie, learn_pairs=21, shuffled=True) for k in range(25, 37)], procs)
        summary(f"shuffled words, tie rule {tie}, about 21 learning pairs", rs)


def part_size(procs):
    for exact, name in ((False, "units drawn until the size is reached (registered)"), (True, "never more pairs than the size")):
        rs = many([base("", salt=f"formula-control-v{k}:", exact=exact) for k in range(25, 37)], procs)
        summary(name, rs)
        lp = [x for r in rs for x in r["lp"]]
        tp = [x for r in rs for x in r["tp"]]
        print(f"{'':60s} learning pairs mean {statistics.mean(lp):.1f} (range {min(lp)} to {max(lp)}), test pairs mean {statistics.mean(tp):.1f} "
              f"(range {min(tp)} to {max(tp)}), test units median {statistics.median([x for r in rs for x in r['tu']]):.0f}")


def part_long(procs):
    rs = many([base("", salt=f"formula-control-v{k}:") for k in range(25, 37)], procs)
    n = sum(len(r["ps"]) for r in rs)
    six = [(p, s) for r in rs for p, s in zip(r["ps"], r["six"])]
    w, wo = [p for p, s in six if s], [p for p, s in six if not s]
    share = [x for r in rs for x in r["share"]]
    print(f"registered settings, {n} samples over 12 splits: a complete entry (all six slots) is in {len(w) / n:.0%} of the samples; "
          f"p<0.05 in {sum(p < 0.05 for p in w) / max(len(w), 1):.0%} of those and in {sum(p < 0.05 for p in wo) / max(len(wo), 1):.0%} of the "
          f"{len(wo)} samples without one")
    print(f"share of the slot pairs of a sample that come from its fullest entry: median {statistics.median(share):.0%}, "
          f"at least half in {sum(x >= 0.5 for x in share) / n:.0%} of samples, at least 10 of 16 (62.5 percent) in {sum(x >= 0.625 for x in share) / n:.0%}")
    for mx, name in ((5, "test entries of at most five slots"), (4, "test entries of at most four slots"),
                     (3, "test entries of at most three slots"), (2, "test entries of two slots")):
        rs = many([base("", salt=f"formula-control-v{k}:", test_max_slots=mx) for k in range(25, 37)], procs)
        summary(name, rs)
    for mx, name in ((5, "learning and test entries of at most five slots"), (3, "learning and test entries of at most three slots")):
        rs = many([base("", salt=f"formula-control-v{k}:", test_max_slots=mx, learn_max_slots=mx) for k in range(25, 37)], procs)
        summary(name, rs)
    for pairs in (6, 16):
        rs = many([base("", salt=f"formula-control-v{k}:", test_max_slots=3, pairs=pairs, exact=True) for k in range(25, 37)], procs)
        summary(f"test entries of at most three slots, exactly {pairs} pairs", rs)


def part_grid(procs):
    print("rows: learning pairs; columns: test pairs 8, 12, 16; cell: median over splits v25 to v36 of the percent of samples with p<0.05 "
          "(lowest to highest split)")
    for lp in (8, 12, 16, 21, 30):
        cells = []
        for tp in (8, 12, 16):
            rs = many([base("", salt=f"formula-control-v{k}:", learn_pairs=lp, pairs=tp) for k in range(25, 37)], procs)
            xs = sorted(pct(r) for r in rs)
            cells.append(f"{statistics.median(xs):3.0f} ({xs[0]} to {xs[-1]})")
        print(f"   {lp:2d} learning pairs: " + " | ".join(cells))
    print("the same with never more pairs than the size")
    for lp in (8, 12, 16, 21, 30):
        cells = []
        for tp in (8, 12, 16):
            rs = many([base("", salt=f"formula-control-v{k}:", learn_pairs=lp, pairs=tp, exact=True) for k in range(25, 37)], procs)
            xs = sorted(pct(r) for r in rs)
            cells.append(f"{statistics.median(xs):3.0f} ({xs[0]} to {xs[-1]})")
        print(f"   {lp:2d} learning pairs: " + " | ".join(cells))


def part_unit(procs):
    rs = many([base(f"document unit, order from the learning half, v{k}", salt=f"formula-control-v{k}:", learn_pairs=0, unit="document")
               for k in range(13, 25)], procs)
    for r in rs:
        print(line(r))
    summary("document unit, order from the learning half, v13 to v24", rs)
    rs = many([base("", salt=f"formula-control-v{k}:", unit="document") for k in range(25, 37)], procs)
    summary("document unit, about 21 learning pairs, v25 to v36", rs)
    print(f"{'':60s} learning pairs mean {statistics.mean(x for r in rs for x in r['lp']):.0f}, test pairs mean "
          f"{statistics.mean(x for r in rs for x in r['tp']):.0f}, listed order learned in "
          f"{sum(r['true'] for r in rs) / sum(len(r['ps']) for r in rs):.0%}")
    rs = many([base("", salt=f"formula-control-v{k}:", unit="document", shuffled=True) for k in range(25, 37)], procs)
    summary("document unit, shuffled words, about 21 learning pairs", rs)


def part_slots(procs):
    for s in SLOTS:
        sl = tuple(x for x in SLOTS if x != s)
        rs = many([base("", salt=f"formula-control-v{k}:", slots=sl) for k in range(25, 37)], procs)
        summary(f"without {s}, about 21 learning pairs", rs)
    for name, sl in (("without DA-MO and PE-MO", SLOTS[:4]), ("without O-NA-TO and PE-MO", SLOTS[1:5]),
                     ("only KE-KE-ME-NA, KO-TO-NA, PA-RO, DA-MO", SLOTS[1:5]), ("only O-NA-TO, PA-RO, PE-MO", (SLOTS[0], SLOTS[3], SLOTS[5]))):
        rs = many([base("", salt=f"formula-control-v{k}:", slots=sl) for k in range(25, 37)], procs)
        summary(f"{name}, about 21 learning pairs", rs)


def part_series(procs):
    ser = Counter()
    for r in lb():
        for words in units_of(r, "entry"):
            if n_pairs(words, SLOTS):
                ser[r.get("series") or ""] += 1
    print("entries with two or more slots by series: " + ", ".join(f"{a} {k}" for a, k in ser.most_common(10)))
    jobs = []
    for learn, test in ((("Eb", "Ep"), ("En", "Eo")), (("En", "Eo"), ("Eb", "Ep")), (("Eb",), ("Ep",)), (("Ep",), ("Eb",)),
                        (("Eb", "Ep"), ("Ea",)), (("Ea",), ("Eb", "Ep")), (("En", "Eo"), ("Ea",)), (("Ea",), ("En", "Eo")),
                        (("Eb", "Ep", "En", "Eo"), ("Ea",)), (("Eb", "Ep", "En", "Eo", "Ea"), ("Cn",))):
        for lp in (0, 21):
            jobs.append(base(f"learn on {'+'.join(learn)}, test on {'+'.join(test)}, " + ("whole learning side" if not lp else "21 learning pairs"),
                             split=(learn, test), learn_pairs=lp))
    for r in many(jobs, procs):
        print(line(r))


def part_copies(procs):
    """Do the two halves hold the same entries? Entries with two or more slots, word for word and slot for slot."""
    for k in (25, 26, 27, 28, 29, 30):
        cfg = base("", salt=f"formula-control-v{k}:")
        docs = load(cfg, random.Random(1))
        learn = [w for w in docs[0] if n_pairs(w, SLOTS)]
        test = [w for w in docs[1] if n_pairs(w, SLOTS)]
        lw = {tuple(w) for w in learn}
        ls = {tuple(x for x in w if x in SLOTS) for w in learn}
        same_w = sum(tuple(w) in lw for w in test)
        same_s = sum(tuple(x for x in w if x in SLOTS) in ls for w in test)
        print(f"split v{k}: {len(learn)} learning and {len(test)} test entries with two or more slots; test entries found word for word in the "
              f"learning half: {same_w}; with a slot sequence that the learning half also has: {same_s} ({same_s / len(test):.0%})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    if a.part == "describe":
        part_describe()
    else:
        globals()["part_" + a.part](a.procs)


if __name__ == "__main__":
    main()

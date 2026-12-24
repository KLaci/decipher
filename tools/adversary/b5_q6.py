"""Adversary batch 5, Q6 (H0037): how the formula-order control moves with the split, the learner,
the sample size and the slot list.

Re-implements main() of tools/formula_control.py with parameters (same random draws for the
registered settings); the statistic is tools/formula.py concordant().

Usage: python3 -I tools/adversary/b5_q6.py [--procs 6] [--samples 200] [--perms 1000]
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


def which_half(r, cfg):
    if cfg["split"] == "hash":
        return int(hashlib.sha1((cfg["salt"] + r["id"]).encode()).hexdigest(), 16) % 2
    learn, test = cfg["split"]
    s = r.get("series") or ""
    return 0 if s in learn else 1 if s in test else None


def run(cfg):
    rng = random.Random(cfg["seed"])
    slots = cfg["slots"]
    docs = {0: [], 1: []}
    for r in lb():
        if cfg["unit"] == "entry":
            units = [[w for w, _ in e["words"]] for e in C.entries(r)]
        else:
            units = [[t["signs"] for t in r["tokens"] if t["t"] == "W"]]
        h = which_half(r, cfg)
        for unit in units:
            words = [lab.fmt(tuple(x or "?" for x in w)) for w in unit if len(w) >= 2]
            if cfg["shuffled"]:
                rng.shuffle(words)
            if h is not None and any(w in slots for w in words):
                docs[h].append(words)
    if cfg["learner"] == "mean":
        pos = {s: [] for s in slots}
        for words in docs[0]:
            for i, w in enumerate(words):
                if w in pos and len(words) > 1:
                    pos[w].append(i / (len(words) - 1))
        order = sorted(slots, key=lambda s: statistics.mean(pos[s]) if pos[s] else 1.0)
    elif cfg["learner"] == "listed":
        order = list(slots)
    else:  # pairwise majority
        before = Counter()
        for words in docs[0]:
            sl = [w for w in words if w in slots]
            for i in range(len(sl)):
                for j in range(i + 1, len(sl)):
                    if sl[i] != sl[j]:
                        before[(sl[i], sl[j])] += 1
        wins = {s: sum(before[(s, t)] > before[(t, s)] for t in slots if t != s) for s in slots}
        net = {s: sum(before[(s, t)] - before[(t, s)] for t in slots if t != s) for s in slots}
        order = sorted(slots, key=lambda s: (-wins[s], -net[s]))
    rank = {s: k + 1 for k, s in enumerate(order)}
    seqs = [[rank.get(w, 0) for w in words] for words in docs[1]]
    multi = [s for s in seqs if len({x for x in s if x}) >= 2]
    if not multi:
        return cfg["label"], f"learning units {len(docs[0])}, test units {len(seqs)}: no unit with two slots"
    good, total, p = p_value(multi, cfg["perms"], rng)
    ps, n_units = [], []
    for _ in range(cfg["samples"]):
        pool = multi[:]
        rng.shuffle(pool)
        sample, pairs = [], 0
        for s in pool:
            sample.append(s)
            pairs += concordant(s)[1]
            if pairs >= cfg["pairs"]:
                break
        ps.append(p_value(sample, cfg["perms"], rng)[2])
        n_units.append(len(sample))
    short = " < ".join("".join(x[0] for x in s.split("-")) for s in order)
    return cfg["label"], (f"learn {len(docs[0]):3d}, test {len(multi):3d} units | order {short} | in order {good}/{total} "
                          f"({good / max(total, 1):.0%}) p {p:.4f} | samples (median {statistics.median(n_units):.0f} units): "
                          f"p<0.05 in {sum(x < 0.05 for x in ps) / len(ps):.0%}, p<0.01 in {sum(x < 0.01 for x in ps) / len(ps):.0%}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--perms", type=int, default=1000)
    a = ap.parse_args()
    ser = Counter()
    for r in lb():
        for e in C.entries(r):
            if any(lab.fmt(tuple(x or "?" for x in w)) in SLOTS for w, _ in e["words"]):
                ser[(r.get("series") or "", r["site"])] += 1
    print("entries with a formula word by series and site: " + ", ".join(f"{k[0]} {k[1]} {v}" for k, v in ser.most_common(14)))

    def cfg(label, **kw):
        c = dict(label=label, salt="formula-control-v1:", unit="entry", pairs=16, samples=a.samples, perms=a.perms,
                 seed=1, shuffled=False, slots=SLOTS, learner="mean", split="hash")
        c.update(kw)
        return c

    jobs = [cfg("registered settings, 2000 perms, seed 1", perms=2000),
            cfg("registered, shuffled, 2000 perms, seed 1", perms=2000, shuffled=True)]
    jobs += [cfg(f"seed {s}", seed=s) for s in (2, 3, 4, 5)]
    jobs += [cfg(f"split v{k}", salt=f"formula-control-v{k}:") for k in range(2, 13)]
    jobs += [cfg(f"split v{k}, shuffled", salt=f"formula-control-v{k}:", shuffled=True) for k in range(2, 8)]
    jobs += [cfg(f"about {n} pairs", pairs=n) for n in (8, 32, 64)]
    jobs += [cfg(f"learner pairwise majority, split v{k}", salt=f"formula-control-v{k}:", learner="pairwise") for k in range(1, 7)]
    jobs += [cfg(f"order as listed in the script, split v{k}", salt=f"formula-control-v{k}:", learner="listed") for k in (1, 2, 3)]
    jobs += [cfg(f"without {s}", slots=tuple(x for x in SLOTS if x != s)) for s in SLOTS]
    series = sorted({k[0] for k in ser if k[0]})
    for learn, test in ((("Eb", "Ep"), ("En", "Eo")), (("En", "Eo"), ("Eb", "Ep")), (("Eb", "Eo"), ("Ep", "En")),
                        (("Ep", "En"), ("Eb", "Eo")), (("Ep",), ("Eb",)), (("Eb",), ("Ep",))):
        if all(s in series for s in learn + test):
            jobs.append(cfg(f"learn on {'+'.join(learn)}, test on {'+'.join(test)}", split=(learn, test)))
    jobs += [cfg("whole tablet as unit, split v1", unit="document")]
    jobs += [cfg(f"whole tablet as unit, split v{k}", unit="document", salt=f"formula-control-v{k}:") for k in (2, 3)]
    with Pool(a.procs) as pool:
        out = pool.map(run, jobs, chunksize=1)
    for label, text in out:
        print(f"{label:44s} {text}")


if __name__ == "__main__":
    main()

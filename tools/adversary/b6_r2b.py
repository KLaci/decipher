"""Adversary batch 6, R2: decoys for the formula-order control.

The registered control takes six words of one formula, fixed by hand. Here the slots are chosen by
rule from the learning half alone and the rest is the registered procedure (pairwise order from the
learning half, samples of about 16 slot pairs from the test half, statistic and null of
tools/formula.py). Linear B: the most frequent words of a series, frequency bands of the whole
corpus, random sets of frequent words, sets grown by co-occurrence. Linear A: sets of word classes
(same first two signs, or the same word) learned on the explore half and tested on the confirm half.

Usage: python3 -I tools/adversary/b6_r2b.py --part genres|bands|random|grown|other|la|laentry [--procs 6]
"""
import argparse
import hashlib
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from formula import ADMIN, concordant, slot  # noqa: E402
from formula_control import SLOTS, p_value  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from b6_r2 import draw, learn_order, n_pairs, short, units_of  # noqa: E402

_LB = None
LAND = ("Eb", "Ep", "En", "Eo")


def lb():
    global _LB
    if _LB is None:
        _LB = lab.select("lb")
    return _LB


def half(rid, salt):
    return int(hashlib.sha1((salt + rid).encode()).hexdigest(), 16) % 2


def top_words(units, k, exclude=()):
    """The k words held by most units; ties by name."""
    df = Counter()
    for u in units:
        df.update({w for w in u if "?" not in w and w not in exclude})
    return tuple(w for w, _ in sorted(df.items(), key=lambda kv: (-kv[1], kv[0]))[:k])


def grown(units, seed_word, k, exclude=()):
    """A set grown from one word: add the word that shares most units with the set so far."""
    holds = defaultdict(set)
    for i, u in enumerate(units):
        for w in set(u):
            if "?" not in w and w not in exclude:
                holds[w].add(i)
    chosen, cover = [seed_word], set(holds[seed_word])
    while len(chosen) < k:
        best = max(((len(holds[w] & cover), len(holds[w]), w) for w in holds if w not in chosen), default=None)
        if best is None or best[0] == 0:
            break
        chosen.append(best[2])
        cover |= holds[best[2]]
    return tuple(chosen)


def control(cfg):
    """The registered procedure on one split, with the slots given or chosen by rule from the learning half."""
    rng = random.Random(cfg.get("seed", 1))
    recs = lab.select(cfg["source"]) if cfg.get("source") else [r for r in lb() if keep(r, cfg)]
    all_units = {0: [], 1: []}
    for r in recs:
        h = half(r["id"], cfg["salt"])
        for words in units_of(r, cfg["unit"]):
            if words:
                if cfg.get("shuffled"):
                    rng.shuffle(words)
                all_units[h].append(words)
    if cfg.get("slots"):
        slots = cfg["slots"]
    elif cfg.get("grow"):
        slots = grown(all_units[0], cfg["grow"], cfg["k"], cfg.get("exclude", ()))
    else:
        slots = top_words(all_units[0], cfg["k"] + cfg.get("skip", 0), cfg.get("exclude", ()))[cfg.get("skip", 0):]
    learn = [u for u in all_units[0] if n_pairs(u, slots)]
    test = [u for u in all_units[1] if n_pairs(u, slots)]
    out = dict(label=cfg["label"], slots=slots, n_learn=len(learn), n_test=len(test), ps=[], tp=[], share=None, order=None)
    lp_all = sum(n_pairs(u, slots) for u in learn)
    tp_all = sum(n_pairs(u, slots) for u in test)
    out["lp_all"], out["tp_all"] = lp_all, tp_all
    if lp_all < cfg.get("min_learn", 21) or tp_all < cfg["pairs"]:
        return out
    fixed = None
    if not cfg.get("learn_pairs"):
        fixed, _ = learn_order(learn, slots)
        rk = {s: i + 1 for i, s in enumerate(fixed)}
        g = sum(concordant([rk.get(x, 0) for x in u])[0] for u in test)
        out["share"], out["order"] = g / tp_all, fixed
    for _ in range(cfg["samples"]):
        if fixed is None:
            rng.shuffle(learn)
            units, _ = draw(learn, cfg["learn_pairs"], lambda u: n_pairs(u, slots), False)
            order, _ = learn_order(units, slots)
        else:
            order = fixed
        rank = {s: i + 1 for i, s in enumerate(order)}
        rng.shuffle(test)
        seqs = ([rank.get(x, 0) for x in u] for u in test)
        sample, _ = draw(seqs, cfg["pairs"], lambda s: concordant(s)[1], False)
        if not sample:
            continue
        g, t, p = p_value(sample, cfg["perms"], rng)
        out["ps"].append(p)
        out["tp"].append(t)
    return out


def keep(r, cfg):
    g = cfg["genre"]
    if g == "all":
        return True
    if g == "not-land":
        return not (r["site"] == "Pylos" and (r.get("series") or "") in LAND)
    if g == "not-E":
        return not (r["site"] == "Pylos" and (r.get("series") or "").startswith("E"))
    site, ser = g
    s = r.get("series") or ""
    return r["site"] == site and (s in ser if isinstance(ser, tuple) else s.startswith(ser))


def pct(o, bar=0.05):
    return round(100 * sum(p < bar for p in o["ps"]) / len(o["ps"])) if o["ps"] else None


def cfg(label, **kw):
    c = dict(label=label, salt="formula-control-v25:", unit="entry", pairs=16, learn_pairs=0, samples=200, perms=1000, k=6, genre="all")
    c.update(kw)
    return c


def many(jobs, procs):
    with Pool(procs) as pool:
        return pool.map(control, jobs, chunksize=1)


SALTS = [f"formula-control-v{k}:" for k in range(25, 31)]


def report(name, outs):
    """outs: the same configuration on several splits."""
    xs = [pct(o) for o in outs]
    ok = [x for x in xs if x is not None]
    slots = Counter(tuple(sorted(o["slots"])) for o in outs).most_common(1)[0][0]
    tp = statistics.median(o["tp_all"] for o in outs)
    sh = [o["share"] for o in outs if o["share"] is not None]
    line = f"{name:44s} test pairs {tp:5.0f} | "
    if not ok:
        return line + "not testable (under 16 test pairs or 21 learning pairs) | " + " ".join(slots), None
    line += f"in order {statistics.median(sh):4.0%} | " if sh else ""
    line += f"p<0.05 in {' '.join(str(x) if x is not None else '-' for x in xs)} percent of samples, median {statistics.median(ok):.0f} | " + " ".join(slots)
    return line, statistics.median(ok)


def part_genres(procs):
    """The six most frequent words of a series, chosen on the learning half."""
    size = Counter()
    for r in lb():
        size[(r["site"], r.get("series") or "")] += sum(1 for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) >= 2)
    genres = [("land tenure, Pylos Eb Ep En Eo", ("Pylos", LAND)), ("Pylos, all E series", ("Pylos", "E"))]
    genres += [(f"{site} {ser}", (site, (ser,))) for (site, ser), n in size.most_common() if n >= 150 and ser not in ("X-",)]
    groups = [("Pylos A series", ("Pylos", "A")), ("Pylos J series", ("Pylos", "J")), ("Pylos C series", ("Pylos", "C")),
              ("Pylos F series", ("Pylos", "F")), ("Pylos N and M series", ("Pylos", ("Na", "Ng", "Nn", "Ma", "Mb", "Mn"))),
              ("Pylos V and U series", ("Pylos", ("Vn", "Va", "Un", "Ua", "Ub", "Uq"))), ("Pylos S and T series", ("Pylos", ("Sa", "Sh", "Ta", "Tn"))),
              ("Knossos D series", ("Knossos", "D")), ("Knossos A and B series", ("Knossos", ("Ak", "Ap", "As", "Ai", "Am", "B-", "Bk", "Bg"))),
              ("Knossos L series", ("Knossos", "L")), ("Knossos F and G series", ("Knossos", ("Fh", "Fp", "Fs", "Ga", "Gg", "Gv"))),
              ("Knossos S and V series", ("Knossos", ("Sd", "Sc", "Se", "Sf", "So", "V-", "Vc", "Vd"))),
              ("Thebes, all series", ("Thebes", "")), ("Mycenae, all series", ("Mycenae", ""))]
    for unit in ("entry", "document"):
        for lp in (0, 21):
            how = "order from the whole learning half" if not lp else "order from about 21 learning pairs"
            print(f"== unit {unit}, {how}; six most frequent words of the learning half; splits v25 to v30")
            passed = tested = 0
            for name, g in genres + groups:
                samples, perms = (200, 1000) if unit == "entry" else (100, 300)
                outs = many([cfg(name, genre=g, unit=unit, learn_pairs=lp, salt=s, samples=samples, perms=perms) for s in SALTS], procs)
                line, med = report(name, outs)
                print("   " + line)
                if med is not None and "land" not in name and "all E" not in name and not name.startswith(("Pylos E", "Thebes, all", "Mycenae, all")):
                    tested += 1
                    passed += med >= 70
            print(f"   series and groups outside the Pylos E series that can be tested: {tested}; median at 70 percent or more: {passed}")


def part_bands(procs):
    """Frequency bands of the whole corpus: words ranked 1 to 6, 7 to 12 and so on by the number of units that hold them."""
    for genre, name in (("all", "all of Linear B"), ("not-land", "without Pylos Eb Ep En Eo"), ("not-E", "without the Pylos E series")):
        for unit in ("entry", "document"):
            print(f"== {name}, unit {unit}: words ranked by units that hold them (learning half), six at a time; splits v25 to v30")
            for skip in (0, 6, 12, 18, 24, 30):
                samples, perms = (200, 1000) if unit == "entry" else (100, 300)
                outs = many([cfg("", genre=genre, unit=unit, skip=skip, salt=s, samples=samples, perms=perms) for s in SALTS], procs)
                print("   " + report(f"ranks {skip + 1} to {skip + 6}", outs)[0])
            outs = many([cfg("", genre=genre, unit=unit, exclude=SLOTS, salt=s, samples=100, perms=300) for s in SALTS], procs)
            print("   " + report("top six without the six registered words", outs)[0])


def frequent(n, exclude=(), genre="all"):
    df = Counter()
    for r in lb():
        if not keep(r, dict(genre=genre)):
            continue
        for words in units_of(r, "document"):
            df.update({w for w in words if "?" not in w and w not in exclude})
    return [w for w, _ in sorted(df.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def part_random(procs, n_sets):
    """Six words drawn at random from the frequent words that are not among the registered six."""
    for genre, name in (("all", "all of Linear B"), ("not-E", "without the Pylos E series")):
        pool_words = frequent(60, SLOTS, genre)
        rng = random.Random(6)
        sets = [tuple(rng.sample(pool_words, 6)) for _ in range(n_sets)]
        for unit in ("entry", "document"):
            samples, perms = (100, 500) if unit == "entry" else (60, 200)
            outs = many([cfg("", genre=genre, unit=unit, slots=s, samples=samples, perms=perms, min_learn=1) for s in sets], procs)
            ok = [o for o in outs if o["ps"]]
            xs = sorted(pct(o) for o in ok)
            sh = sorted(round(100 * o["share"]) for o in ok)
            print(f"== {name}, unit {unit}: {n_sets} random sets of six from the 60 most frequent words outside the registered six; "
                  f"with 16 or more test pairs: {len(ok)}")
            if ok:
                print(f"   percent of samples with p<0.05, set by set: {' '.join(str(x) for x in xs)}")
                print(f"   sets at 70 percent or more: {sum(x >= 70 for x in xs)} of {len(ok)}; at 50 or more: {sum(x >= 50 for x in xs)}; "
                      f"median {statistics.median(xs):.0f}; pairs in learned order on the test half, median {statistics.median(sh):.0f} percent")
                for o in sorted(ok, key=lambda o: -pct(o))[:5]:
                    print(f"      {pct(o):3d} percent, {o['tp_all']} test pairs: {' '.join(o['slots'])}")


def part_grown(procs):
    """Sets grown by co-occurrence in the learning half from each of the frequent words."""
    for genre, name in (("not-E", "without the Pylos E series"), ("not-land", "without Pylos Eb Ep En Eo")):
        seeds = frequent(60, (), genre)
        for unit in ("entry", "document"):
            samples, perms = (200, 1000) if unit == "entry" else (60, 200)
            outs = many([cfg(w, genre=genre, unit=unit, grow=w, samples=samples, perms=perms) for w in seeds], procs)
            uniq = {}
            for o in outs:
                uniq.setdefault(tuple(sorted(o["slots"])), o)
            ok = [o for o in uniq.values() if o["ps"]]
            xs = sorted(pct(o) for o in ok)
            print(f"== {name}, unit {unit}: sets of six grown from the 60 most frequent words: {len(uniq)} different sets, "
                  f"{len(ok)} with 16 or more test pairs and 21 or more learning pairs")
            if ok:
                print(f"   percent of samples with p<0.05, set by set: {' '.join(str(x) for x in xs)}")
                print(f"   sets at 70 percent or more: {sum(x >= 70 for x in xs)} of {len(ok)}; median {statistics.median(xs):.0f}; "
                      f"pairs in learned order on the test half, median {statistics.median(round(100 * o['share']) for o in ok):.0f} percent")
                for o in sorted(ok, key=lambda o: -pct(o)):
                    print(f"      {pct(o):3d} percent, {o['tp_all']:4d} test pairs, {o['share']:.0%} in order: {' < '.join(o['order'])}")


def part_other(procs):
    """The same rule (six most frequent words of the learning half) on a synthetic language without
    grammar, on Linear A signs redealt, and on cuneiform accounts as a decoy language."""
    for name, specs, unit in (("synthetic language, unit document", [f"syn:{k}" for k in range(1, 21)], "document"),
                              ("cuneiform accounts, 600 texts a draw, unit entry", [f"cun:600:{k}" for k in range(1, 11)], "entry"),
                              ("cuneiform accounts, 600 texts a draw, unit document", [f"cun:600:{k}" for k in range(1, 11)], "document")):
        for lp in (0, 21):
            samples, perms = (200, 1000) if unit == "entry" or name.startswith("syn") else (60, 200)
            outs = many([cfg(sp, source=sp, unit=unit, learn_pairs=lp, samples=samples, perms=perms) for sp in specs], procs)
            ok = [o for o in outs if o["ps"]]
            xs = sorted(pct(o) for o in ok)
            how = "order from the whole learning half" if not lp else "order from about 21 learning pairs"
            print(f"== {name}, {how}: {len(ok)} of {len(outs)} draws can be tested; percent of samples with p<0.05, draw by draw: "
                  f"{' '.join(str(x) for x in xs)}" + (f" | median {statistics.median(xs):.0f}, draws at 70 or more: {sum(x >= 70 for x in xs)}" if xs else ""))
            if ok and not lp:
                o = ok[0]
                print(f"      first draw: {o['tp_all']} test pairs, {o['share']:.0%} in learned order: {' < '.join(o['order'])}")


# ---- Linear A --------------------------------------------------------------------------------

def la_seqs(recs, kind, unit="document"):
    """Per text the classes of its words of 2+ signs (None where a sign is unread), by the rule `kind`."""
    out = []
    for r in recs:
        if unit == "entry":
            groups = [[w for w, _ in e["words"]] for e in C.entries(r)]
        else:
            groups = [[t["signs"] for t in r["tokens"] if t["t"] == "W"]]
        for g in groups:
            seq = []
            for signs in g:
                if len(signs) < 2:
                    continue
                if kind == "word":
                    seq.append(None if None in signs else lab.fmt(tuple(signs)))
                else:
                    seq.append(None if None in signs[:2] else lab.fmt(tuple(signs[:2])) + "-")
            if seq:
                out.append((r, seq))
    return out


def score(seqs, order, perms, rng):
    rank = {s: i + 1 for i, s in enumerate(order)}
    multi = [[rank.get(x, 0) for x in s] for _, s in seqs]
    multi = [s for s in multi if len({x for x in s if x}) >= 2]
    if not multi:
        return 0, 0, 1.0, 0
    g, t, p = p_value(multi, perms, rng)
    return g, t, p, len(multi)


def la_sets(ex, kind, k, min_df, drop):
    df, holds = Counter(), defaultdict(set)
    for i, (_, seq) in enumerate(ex):
        for c in set(seq):
            if c and c not in drop:
                df[c] += 1
                holds[c].add(i)
    seeds = [c for c, n in sorted(df.items(), key=lambda kv: (-kv[1], kv[0])) if n >= min_df]
    sets = {}
    for s in seeds:
        chosen, cover = [s], set(holds[s])
        while len(chosen) < k:
            best = max(((len(holds[c] & cover), df[c], c) for c in holds if c not in chosen), default=None)
            if best is None or best[0] == 0:
                break
            chosen.append(best[2])
            cover |= holds[best[2]]
        if len(chosen) >= 2:
            sets.setdefault(tuple(sorted(chosen)), chosen)
    return list(sets.values()), df


def part_la(perms):
    la = lab.select("la")
    rng = random.Random(1)
    form = set()
    for r in la:
        for t in r["tokens"]:
            if t["t"] == "W" and len(t["signs"]) >= 2 and slot(t["signs"]):
                s = t["signs"]
                form.add(None if None in s else lab.fmt(tuple(s)))
                form.add(None if None in s[:2] else lab.fmt(tuple(s[:2])) + "-")
    form.discard(None)
    for sup_name, sup in (("off the administrative supports (the supports of H0024)", lambda r: r.get("cls") not in ADMIN),
                          ("administrative supports", lambda r: r.get("cls") in ADMIN)):
        ex = [r for r in la if r["half"] == "explore" and sup(r)]
        co = [r for r in la if r["half"] == "confirm" and sup(r)]
        for kind, kname in (("pre2", "words with the same first two signs"), ("word", "the same word")):
            for drop, dname in ((set(), "formula words left in"), (form, "formula words taken out")):
                exs, cos = la_seqs(ex, kind), la_seqs(co, kind)
                sets, df = la_sets(exs, kind, 5, 2, drop)
                rows = []
                for chosen in sets:
                    order, blind = learn_order([s for _, s in exs], tuple(chosen))
                    g0, t0, p0, n0 = score(exs, order, 200, rng)
                    g, t, p, n = score(cos, order, perms, rng)
                    rows.append((p, g, t, n, g0, t0, order))
                testable = [x for x in rows if x[2] >= 4]
                print(f"== {sup_name}; slot = {kname}; {dname}: {len(ex)} explore and {len(co)} confirm texts; "
                      f"classes in 2+ explore texts: {sum(1 for c, n in df.items() if n >= 2)}; sets of up to five grown from them: {len(rows)}; "
                      f"with four or more slot pairs in the confirm half: {len(testable)}; of those p<0.05: {sum(x[0] < 0.05 for x in testable)}")
                for p, g, t, n, g0, t0, order in sorted(testable)[:6]:
                    print(f"      confirm {g}/{t} in order in {n} texts, p {p:.4f} (explore {g0}/{t0}): {' < '.join(order)}")
                if not testable and rows:
                    best = max(rows, key=lambda x: x[2])
                    print(f"      most confirm pairs of any set: {best[1]}/{best[2]}: {' < '.join(best[6])}")


def part_laentry(perms):
    """H0024 with the unit of the Linear B control: the words leading up to each quantity."""
    rng = random.Random(1)
    for spec in ("la-confirm", "la-explore"):
        recs = [r for r in lab.select(spec) if r.get("cls") not in ADMIN]
        for unit in ("document", "entry"):
            seqs = []
            for r in recs:
                if unit == "entry":
                    groups = [[w for w, _ in e["words"]] for e in C.entries(r)]
                else:
                    groups = [[t["signs"] for t in r["tokens"] if t["t"] == "W"]]
                for g in groups:
                    seq = [slot(s) for s in g if len(s) >= 2]
                    if len({x for x in seq if x}) >= 2:
                        seqs.append((r["id"], seq))
            g, t, p = p_value([s for _, s in seqs], perms, rng)
            big = max((concordant(s)[1], rid) for rid, s in seqs)
            print(f"{spec}, unit {unit}: {len(seqs)} units with two or more slots, {g} of {t} pairs in order, p {p:.5f}; "
                  f"fullest unit {big[1]} gives {big[0]} pairs; pairs by unit: " + ", ".join(f"{rid} {concordant(s)[1]}" for rid, s in seqs))
            rest = [s for rid, s in seqs if rid != big[1]]
            if rest:
                g, t, p = p_value(rest, perms, rng)
                print(f"   without {big[1]}: {g} of {t}, p {p:.5f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--sets", type=int, default=300)
    ap.add_argument("--perms", type=int, default=20000)
    a = ap.parse_args()
    if a.part == "genres":
        part_genres(a.procs)
    elif a.part == "bands":
        part_bands(a.procs)
    elif a.part == "random":
        part_random(a.procs, a.sets)
    elif a.part == "grown":
        part_grown(a.procs)
    elif a.part == "other":
        part_other(a.procs)
    elif a.part == "la":
        part_la(a.perms)
    elif a.part == "laentry":
        part_laentry(a.perms)


if __name__ == "__main__":
    main()

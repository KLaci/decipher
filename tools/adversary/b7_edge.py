"""Adversary batch 7: can unusual records stop tools/score_locked.py? The real run stops on any
exception, so every case here must come back with a full report.

  made    hand-made unseen parts: nothing, empty records, damaged words only, fractions without
          glyphs, a zero after KU-RO, one word per length, and so on
  fuzz    random small and odd cuts of the open split as unseen part, random cuts as open part,
          token lists cut short
  deal    how often the rejection loop of H0043 finds a valid deal

Usage: .venv/bin/python -I tools/adversary/b7_edge.py --part made|fuzz|deal [--n 300]
"""
import argparse
import random
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402


def W(*signs, clean=True):
    return {"t": "W", "signs": list(signs), "clean": clean, "dotted": False, "lb": False, "rb": False, "restored": False, "raw": ""}


def N(v, ok=True):
    return {"t": "N", "v": v, "ok": ok, "dotted": False, "raw": str(v)}


def F(v, g, ok=True, approx=False, drop_g=False):
    t = {"t": "F", "v": v, "approx": approx, "ok": ok, "dotted": False, "g": g, "raw": ""}
    if drop_g:
        del t["g"]
    return t


def Lg(v, *mods):
    return {"t": "L", "v": v, "mods": list(mods), "ok": True, "raw": v}


B, D, X = {"t": "B"}, {"t": "D"}, {"t": "X", "raw": "?"}


def rec(i, toks, site="Haghia Triada", cls="tablet", doc=None):
    return {"id": f"ZZ{i}", "doc": doc or f"ZZ{i}", "half": "explore", "site": site, "support": "", "cls": cls,
            "scribe": "", "context": "", "findspot": "", "tokens": toks}


def made_cases(op):
    ku, ki, sa = W("KU", "RO"), W("KI", "RO"), W("SA", "RA2")
    g = [t["g"] for r in op for t in r["tokens"] if t["t"] == "F" and len(t.get("g") or "") == 2][:3]
    cases = {
        "no unseen records": [],
        "records without tokens": [rec(1, []), rec(2, [])],
        "only dividers and breaks": [rec(1, [B, D, B, X])],
        "damaged words only": [rec(1, [W("KU", None, clean=False), N(3), W(None, clean=False), N(2), W("A", "TA", "I", "*301", clean=False)], cls="stone vessel")],
        "fraction tokens without glyphs": [rec(1, [W("DA", "RE"), F("1/2", ""), W("PA", "TE"), F(None, "", ok=False), W("KU", "RO"), F("1/2", None),
                                                   W("KU", "RO"), F("1/4", "", drop_g=True), F(None, g[0] if g else "", approx=True)])],
        "compounds turned round": [rec(1, [W("DA", "RE"), F(None, x[::-1]), F(None, x), F(None, x + x[::-1])]) for x in g],
        "zero after KU-RO and KI": [rec(1, [W("A", "DU"), N(0), W("DA", "RE"), N(0), ku, N(0), ki, N(0), W("KI"), N(0), ku, N(0)])],
        "KU-RO alone": [rec(1, [ku]), rec(2, [ku, N(5)]), rec(3, [ku, ku, ku]), rec(4, [ku, N(1), ku, N(1), ku, N(2)])],
        "numbers without words": [rec(1, [N(1), N(2), N(3), N(6), F("1/2", ""), N(1, ok=False)])],
        "one new word of every length": [rec(1, [W("QA", "QA"), W("QA", "QA", "QA"), W("QE", "QE", "QE", "QE"), W("A", "A", "A", "A", "A"), W("I"), W("TE"), Lg("GRA")])],
        "one word": [rec(1, [W("A", "RE", "TE")], site="Knossos")],
        "single signs only": [rec(1, [W("I"), Lg("GRA"), N(1), W("TE"), Lg("OLE"), N(2), W("I"), N(1), W("TE"), Lg("VIN"), W("KI"), N(3), W("KI"), N(3), W("KI"), N(0)])],
        "SA-RA2 everywhere": [rec(1, [sa, Lg("GRA"), sa, Lg("GRA"), sa, Lg("GRA")]), rec(2, [sa, sa]), rec(3, [sa])],
        "logogram named like a sign": [rec(1, [W("NI"), N(1), Lg("NI"), N(2), Lg("NI", "KI"), N(3), ku, N(6), W("KI"), N(1)])],
        "long words": [rec(1, [W(*["A", "RE", "TE", "NE", "I", "U", "WA", "DU", "TU", "WE", "KU", "RO"]), W(*["DU"] * 12), W(*["TA", "DA"] * 6)], site="Khania")],
        "faces of one object": [rec("9b", [ku, N(6)], doc="ZZ9"), rec("9a", [W("A", "DU"), N(1), W("DA", "RE"), N(2), W("KI"), N(1), W("PA", "TE"), N(2)], doc="ZZ9")],
        "formula words mixed up": [rec(1, [W("SI", "RU", "TE"), W("I", "PI", "NA", "MA"), W("U", "NA", "KA", "NA"), W("JA", "SA", "SA", "RA"), W("A", "TA", "I", "*301")],
                                       cls="stone vessel", site="Iouktas")] * 3,
        "many stems with the five endings": [rec(1, [W(a, b, e) for a in ("QA", "QE", "QI") for b in ("ZA", "ZE", "ZO") for e in ("RA", "RE", "RO", "TE", "TI")], site="Khania")],
        "D and T words outside Haghia Triada": [rec(1, [W("DA", "DE"), W("TA", "TE"), W("DI", "TO", "DU"), W("TI", "TI")], site="Khania")],
    }
    return cases


def run_case(name, op, lock):
    try:
        c, results = S.run(op, lock, 0.01, 1)
        lines = S.report(c, results, [name])
        verdicts = Counter(S.verdict(r) for _, _, _, r in results)
        bad = [k for k, _, _, r in results if not (0.0 <= r["p"] <= 1.0) or r["size"] < 0 or r["stat"] < 0]
        return True, f"{len(lines)} lines, {dict(verdicts)}" + (f", odd values in {bad}" if bad else ""), results
    except Exception:
        return False, traceback.format_exc().strip().splitlines()[-1] + " | " + " / ".join(
            x.strip() for x in traceback.format_exc().strip().splitlines()[-4:-1]), None


def part_made():
    op = C.load("open")
    fails = 0
    for name, lock in made_cases(op).items():
        for label, o in (("open split", op), ("no open records", [])):
            ok, msg, results = run_case(name, o, lock)
            fails += not ok
            print(f"{'ok  ' if ok else 'STOP'} {name} | {label}: {msg}")
            if ok and label == "open split":
                show = {k: (r["size"], r["stat"], round(r["p"], 4), S.verdict(r)) for k, _, _, r in results if r["size"] or r["stat"]}
                print(f"      tests with a size: {show}")
    print(f"cases that stopped the script: {fails}")


def part_fuzz(n):
    op = C.load("open")
    rng = random.Random(7)
    fails, seen = 0, Counter()
    by_site, by_cls = defaultdict(list), defaultdict(list)
    for r in op:
        by_site[r["site"]].append(r)
        by_cls[r["cls"]].append(r)
    for i in range(n):
        kind = rng.choice(["few", "site", "cls", "cut", "swap", "dup", "nowords", "same"])
        if kind == "few":
            lock = rng.sample(op, rng.randint(1, 6))
            o = op
        elif kind == "site":
            lock = by_site[rng.choice(sorted(by_site))]
            o = [r for r in op if r not in lock] if rng.random() < 0.5 else op
        elif kind == "cls":
            lock = by_cls[rng.choice(sorted(by_cls))]
            o = op
        elif kind == "cut":  # token lists cut short at a random place
            lock = [dict(r, tokens=r["tokens"][:rng.randint(0, len(r["tokens"]))]) for r in rng.sample(op, 150)]
            o = op
        elif kind == "swap":  # a small open part and a large unseen part
            o, lock = S.split(op, 1000 + i)
            o, lock = lock, o
        elif kind == "dup":  # the same records twice under one document
            lock = rng.sample(op, 40)
            lock = lock + [dict(r, id=r["id"] + "z") for r in lock]
            o = op
        elif kind == "nowords":
            lock = [dict(r, tokens=[t for t in r["tokens"] if t["t"] != "W"]) for r in rng.sample(op, 200)]
            o = op
        else:  # unseen part is a part of the open part: no new word at all
            lock = rng.sample(op, 300)
            o = op
        ok, msg, _ = run_case(kind, o, lock)
        seen[kind] += 1
        if not ok:
            fails += 1
            print(f"STOP {kind} {i}: {msg}")
    print(f"{n} odd cuts ({dict(seen)}): stopped the script in {fails}")


def E_rec(i, toks):
    return rec(i, toks, site="Khania")


def part_deal():
    """The rejection loop of H0043 gives up after 100,000 deals. Share of deals that are valid."""
    op = C.load("open")
    rng = random.Random(3)

    def rate(o, l, tries=4000):
        c = S.Ctx(o, l, 0.01, 1)
        lock3 = {w for w in c.lock2 if len(w) >= 3}
        by = defaultdict(set)
        for w in c.open3 | lock3:
            by[w[:-1]].add(w[-1])
        stems = sorted(s for s, e in by.items() if len(e) >= 2 and s not in S.SIX and any(s + (x,) not in c.open3 for x in e))
        pool = [x for s in stems for x in sorted(by[s])]
        sizes = [len(by[s]) for s in stems]
        if not stems:
            return 0, 1.0
        ok = 0
        for _ in range(tries):
            rng.shuffle(pool)
            k, good = 0, True
            for n in sizes:
                e = pool[k:k + n]
                k += n
                if len(set(e)) < n:
                    good = False
                    break
            ok += good
        return len(stems), ok / tries

    print(f"whole open split as unseen part: stems and share of valid deals {rate([], op)}")
    rates = []
    for seed in range(1, 201):
        o, l = S.split(op, seed)
        rates.append(rate(o, l, 1000))
    print(f"200 parts: stems {min(r[0] for r in rates)} to {max(r[0] for r in rates)}; share of valid deals lowest {min(r[1] for r in rates):.3f}, "
          f"median {sorted(r[1] for r in rates)[100]:.3f}")
    # the lead true to a growing degree: k made-up stems, each with m of the five endings, added to part 1
    o, l = S.split(op, 1)
    five = sorted(S.FIVE)
    for k, m in ((2, 2), (3, 2), (2, 3), (4, 3), (8, 3), (12, 3), (16, 3), (6, 4), (10, 4), (5, 5), (9, 5)):
        plant = [E_rec(900 + i, [W("QA", f"Z{'AEIOU'[i % 5]}", f"Q{'AEIOU'[i // 5 % 5]}", e) for e in rng.sample(five, m)]) for i in range(k)]
        n, share = rate(o, l + plant, 200000)
        line = f"part 1 with {k} planted stems of {m} of the five endings each: stems {n}, share of valid deals {share:.5f}"
        if share >= 0.002:
            r = L.score(o, l + plant, ("H0043",), 0.1)["H0043"]
            line += f"; the test: pairs inside the set {r[1]}, null mean {r[2]:.2f}, p {r[3]:.4f}, {r[4]}"
        print(line)
    lb = C.load("lb")
    cut = lab.lb_cut(lb, 1, target=3000)
    print(f"Linear B, 3000 words as unseen part against nothing: stems and share of valid deals {rate([], cut, 20000)}")
    cut = lab.lb_cut(lb, 1, target=810)
    print(f"Linear B, 810 words as unseen part against nothing: stems and share of valid deals {rate([], cut, 20000)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--n", type=int, default=300)
    a = ap.parse_args()
    if a.part == "made":
        part_made()
    elif a.part == "fuzz":
        part_fuzz(a.n)
    else:
        part_deal()


if __name__ == "__main__":
    main()

"""Adversary batch 7: statements of locked/scoring.md about the open split, recounted.

  order   faces joined in id order against the order of the opaque ids (H0013, H0014, H0047)
  marks   the "L:" mark on goods signs: does it change a count on the open split
  sizes   the sizes "from which a miss counts" against the per-part results of a power run
  h0040   the order test of H0040 with the open split on both sides, and what its pairs are
  h0053   where the uses of I and TE are

Usage: .venv/bin/python -I tools/adversary/b7_plan.py --part order|marks|sizes|h0040|h0053 [--dump FILE]
"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402

import acct_columns as AC  # noqa: E402
import acct_common as A  # noqa: E402


def marked(records, mark=True):
    if not mark:
        return records
    return [dict(r, tokens=[dict(t, v="L:" + t["v"]) if t["t"] == "L" else t for t in r["tokens"]]) for r in records]


def acct_counts(records, order=None, mark=True):
    """Class tally of the KU-RO entries and the KI / KI-RO counts, with the faces of a document in a given order."""
    recs = marked(records, mark)
    if order:  # rename ids so that the sort inside acct_common follows another order
        recs = [dict(r, id=order[r["id"]]) for r in recs]
    docs = A.documents(recs, S.TOTAL)
    used = [e for e in docs.values() if any(x["is_total"] and x["has"] for x in e)]
    tally = AC.tally(used)
    pool = {("KI", "RO"), ("KI",)}
    hits = testable = 0
    for ents in docs.values():
        qs = [A.qty(e) for e in ents]
        for k, e in enumerate(ents):
            if e["has"] and pool & set(e["words"]):
                if k >= 2 and qs[k] is not None and qs[k - 1] is not None and qs[k - 2] is not None:
                    testable += 1
                    hits += qs[k] != 0 and abs(qs[k - 1] - qs[k - 2]) == qs[k]
    return dict(tally), hits, testable


def part_order():
    recs = C.load("open")
    key = json.loads((C.CORPUS_DIR / "anon_key.json").read_text(encoding="utf-8"))["record"]
    groups = defaultdict(list)
    for r in recs:
        groups[r["doc"]].append(r["id"])
    multi = {d: ids for d, ids in groups.items() if len(ids) >= 2}
    other = sum(sorted(ids) != sorted(ids, key=lambda i: key[i]) for ids in multi.values())
    print(f"objects with 2+ records: {len(multi)}; joined in another order by the opaque ids: {other}")
    print(f"faces in id order:        {acct_counts(recs)}")
    print(f"faces in opaque id order: {acct_counts(recs, order=key)}")
    anon = C.load("open_anon")
    docs = A.documents(anon, A.TOTAL_ANON)
    used = [e for e in docs.values() if any(x["is_total"] and x["has"] for x in e)]
    print(f"anonymised file as registered: {dict(AC.tally(used))}")
    # how far does the order of the faces move the counts: all orders of the faces of every object, sampled
    rng = random.Random(1)
    seen = Counter()
    for _ in range(300):
        order = {}
        for d, ids in groups.items():
            ids2 = ids[:]
            rng.shuffle(ids2)
            for n, i in enumerate(ids2):
                order[i] = f"{n:03d}"
        t, hits, testable = acct_counts(recs, order=order)
        seen[(t.get("exact", 0), t.get("exact_column", 0), t.get("off_by_one", 0), hits, testable)] += 1
    print("300 random orders of the faces: (exact, exact_column, off_by_one, KI hits, KI testable): count")
    for k, n in seen.most_common(12):
        print(f"   {k}: {n}")
    ids_sorted = sum(sorted(ids) == sorted(ids, key=natural) for ids in multi.values())
    print(f"objects whose plain string order of ids equals the order by face letter: {ids_sorted} of {len(multi)}")
    odd = [len(ids) for ids in multi.values() if len(ids) > 2]
    print(f"objects with more than 2 records: {len(odd)} (sizes {sorted(odd)})")


def natural(i):
    return (i[:-1], i[-1])


def part_marks():
    recs = C.load("open")
    print(f"with the mark:    {acct_counts(recs, mark=True)}")
    print(f"without the mark: {acct_counts(recs, mark=False)}")
    n = 0
    for seed in range(1, 201):
        o, l = S.split(recs, seed)
        n += acct_counts(l, mark=True) != acct_counts(l, mark=False)
    print(f"parts of the open split (seeds 1 to 200) in which the mark changes a count: {n}")


def part_sizes(dump):
    rows = json.loads(Path(dump).read_text(encoding="utf-8"))
    keys = [x[0] for x in rows[0]]
    print(f"{dump}: {len(rows)} parts")
    for j, key in enumerate(keys):
        need = S.NEED.get(key)
        if need is None or need == S.INF:
            continue
        col = [r[j] for r in rows]
        by = defaultdict(lambda: [0, 0])
        for _, size, p, v in col:
            by[size][1] += 1
            by[size][0] += v == "PASS"
        sizes = sorted(by)
        rule = next((s for s in sizes if all(by[t][0] / by[t][1] >= 0.8 for t in sizes if t >= s)), None)
        at = sum(by[t][1] for t in sizes if t >= need)
        fails = sum(by[t][1] - by[t][0] for t in sizes if t >= need)
        gap = [t for t in sizes if rule is not None and rule <= t < need]
        print(f"   {key:7s} size in the script {need}; smallest size from which every size has 80 percent passes: {rule}; "
              f"parts at or above {need}: {at}, of them not passed: {fails}; parts between the two sizes: "
              f"{sum(by[t][1] for t in gap)}, not passed {sum(by[t][1] - by[t][0] for t in gap)}; largest size seen {sizes[-1]}")
        if gap:
            print("           passes by size: " + ", ".join(f"{t}: {by[t][0]} of {by[t][1]}" for t in gap + [need]))
    # other readings of the rule: share, "at least" or "more than", fewest parts at the first size, PASS or p under 0.05
    plan = {k: v for k, v in S.NEED.items() if v != S.INF and k not in ("H0024", "H0040")}
    tried, best = 0, (0, None)
    for thr in (0.75, 0.8, 0.85, 0.9, 0.95, 1.0):
        for strict in (False, True):
            for least in (1, 3, 5, 10):
                for use_p in (False, True):
                    got = {}
                    for key in plan:
                        by = defaultdict(lambda: [0, 0])
                        for _, size, pv, v in (r[keys.index(key)] for r in rows):
                            by[size][1] += 1
                            by[size][0] += (pv < 0.05) if use_p else (v == "PASS")
                        sizes = sorted(by)
                        ok = (lambda t: by[t][0] / by[t][1] > thr) if strict else (lambda t: by[t][0] / by[t][1] >= thr)
                        got[key] = next((x for x in sizes if by[x][1] >= least and all(ok(t) for t in sizes if t >= x)), None)
                    tried += 1
                    n = sum(got[k] == plan[k] for k in plan)
                    if n > best[0]:
                        best = (n, (thr, "more than" if strict else "at least", least, "p" if use_p else "PASS", got))
    print(f"readings of the rule tried: {tried}; the one nearest to the plan gives {best[0]} of its {len(plan)} sizes: {best[1]}")


def part_h0040():
    recs = C.load("open")
    c = S.Ctx(recs, recs, 0.01, 1)
    r = L.FNS["H0040"](c)
    print(f"open split on both sides: size {r['size']}, in the commoner order {r['stat']}, p {r['p']:.2e}; {r['extra'][:2]}")
    pairs, single = S._fractions(recs)
    kinds = Counter(tuple(sorted(p)) for p in pairs)
    print(f"pairs {len(pairs)}, kinds {len(kinds)}, kinds seen more than once: {sum(1 for n in kinds.values() if n > 1)} "
          f"({sorted(kinds.values(), reverse=True)[:8]})")
    comp = Counter()
    where = defaultdict(set)
    for rec in recs:
        for t in rec["tokens"]:
            if t["t"] == "F" and len(t.get("g") or "") >= 2:
                comp[t["g"]] += 1
                where[t["g"]].add(rec["doc"])
    print(f"compound tokens {sum(comp.values())}, different compounds {len(comp)}; uses and documents of the commonest: "
          + ", ".join(f"{n} in {len(where[g])}" for g, n in comp.most_common(6)))
    # in parts: pairs that count, their kinds, and the p with each kind once
    tot = defaultdict(int)
    for seed in range(1, 401):
        o, l = S.split(recs, seed)
        op, _ = S._fractions(o)
        order = Counter(op)
        lp, _ = S._fractions(l)
        seen = [(x, y) for x, y in lp if order[(x, y)] != order[(y, x)]]
        good = sum(order[(x, y)] > order[(y, x)] for x, y in seen)
        k = {tuple(sorted(p)) for p in seen}
        goodk = len({tuple(sorted(p)) for p in seen if order[p] > order[p[::-1]]})
        p_pairs = S.binom_tail(good, len(seen))
        p_kinds = S.binom_tail(goodk, len(k))
        tot["parts"] += 1
        tot["pass"] += p_pairs < 0.05
        tot["pass, kinds once"] += p_kinds < 0.05
        tot["5+ pairs"] += len(seen) >= 5
        tot["5+ kinds"] += len(k) >= 5
        tot["8+ pairs"] += len(seen) >= 8
    print("400 parts: " + ", ".join(f"{a} {b}" for a, b in tot.items()))


def part_h0053():
    recs = C.load("open")
    per = defaultdict(lambda: [0, 0])
    allp = defaultdict(lambda: [0, 0])
    for r in recs:
        slots = S.word_slots(r, 1)
        if len(slots) < 2:
            continue
        for w, g in slots:
            if len(w) == 1:
                allp[r["id"]][0] += 1
                allp[r["id"]][1] += g
                if w[0] in ("I", "TE"):
                    per[r["id"]][0] += 1
                    per[r["id"]][1] += g
    print(f"texts with I or TE as a single-sign word: {len(per)}; uses and uses before goods per text: "
          + ", ".join(f"{a}/{b}" for a, b in sorted(per.values(), reverse=True)))
    goods_texts = [k for k, v in allp.items() if v[1]]
    print(f"texts with a single-sign word: {len(allp)}; with one before a goods sign: {len(goods_texts)}; "
          f"single-sign words before goods per such text: {sorted((allp[k][1] for k in goods_texts), reverse=True)}")
    sites = Counter(r["site"] for r in recs if r["id"] in per)
    print("sites of the texts with I or TE: " + ", ".join(f"{s} {n}" for s, n in sites.most_common()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--dump", default="out/locked/power-400.json")
    a = ap.parse_args()
    {"order": part_order, "marks": part_marks, "h0040": part_h0040, "h0053": part_h0053}.get(a.part, lambda: part_sizes(a.dump))()


if __name__ == "__main__":
    main()

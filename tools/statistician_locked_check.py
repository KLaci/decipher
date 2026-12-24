"""Checks of locked/scoring.md and tools/score_locked.py before the one run. Open split and saved
power results only; never reads the locked documents.

Usage: .venv/bin/python -I tools/statistician_locked_check.py [--dump FILE] [--rerun FILE]
       .venv/bin/python -I tools/statistician_locked_check.py --second [--rerun FILE]
(first pass: commit 1ec7896; --second: commit db7f896)
"""
import argparse
import itertools
import json
import math
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import binom, hypergeom

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import score_locked as S  # noqa: E402

PRO = [i for i, t in enumerate(S.TESTS) if t[1] == "promote"]
KEYS = [t[0] for t in S.TESTS]


def tails():
    print("== tails against scipy and brute force (max absolute difference) ==")
    worst, n = 0.0, 0
    for N in list(range(0, 31)) + [200, 1000]:
        step = 1 if N <= 30 else N // 10
        for K in range(0, N + 1, step):
            for m in range(0, N + 1, step):
                for k in sorted({0, 1, min(K, m) // 2, min(K, m), min(K, m) + 1, m}):
                    ref = float(hypergeom.sf(k - 1, N, K, m)) if N else float(k <= 0)
                    worst, n = max(worst, abs(S.hyper_sf(k, N, K, m) - ref)), n + 1
    print(f"hyper_sf: {n} cases, {worst:.1e}; empty population p={S.hyper_sf(0, 0, 0, 0)}, "
          f"k above max p={S.hyper_sf(4, 10, 3, 5)}")
    worst, n = 0.0, 0
    for N in range(0, 201):
        for k in range(0, N + 1):
            worst, n = max(worst, abs(S.binom_tail(k, N) - float(binom.sf(k - 1, N, 0.5)))), n + 1
    print(f"binom_tail: {n} cases, {worst:.1e}; n=0 k=0 p={S.binom_tail(0, 0)}")
    rng = random.Random(1)
    worst, n = 0.0, 0
    for _ in range(400):
        ps = [rng.choice([0.0, 1.0, rng.random()]) for _ in range(rng.randint(0, 10))]
        dist = Counter()
        for bits in itertools.product((0, 1), repeat=len(ps)):
            dist[sum(bits)] += math.prod(p if b else 1 - p for p, b in zip(ps, bits))
        for k in range(len(ps) + 2):
            worst, n = max(worst, abs(S.pb_tail(ps, k) - sum(v for x, v in dist.items() if x >= k))), n + 1
    print(f"pb_tail vs enumeration: {n} cases, {worst:.1e}; empty k=0 p={S.pb_tail([], 0)}")
    worst, n = 0.0, 0
    for m in range(0, 60):
        for p in (0.0, 0.1, 1 / 3, 0.5, 1.0):
            for k in range(m + 1):
                worst, n = max(worst, abs(S.pb_tail([p] * m, k) - float(binom.sf(k - 1, m, p)))), n + 1
    print(f"pb_tail vs binom (equal p): {n} cases, {worst:.1e}")
    worst, n = 0.0, 0
    for _ in range(400):
        pmfs = []
        for _ in range(rng.randint(0, 6)):
            w = [rng.random() for _ in range(rng.randint(1, 4))]
            pmfs.append([x / sum(w) for x in w])
        dist = Counter()
        for c in itertools.product(*[range(len(p)) for p in pmfs]):
            dist[sum(c)] += math.prod(p[i] for p, i in zip(pmfs, c))
        for k in range(sum(len(p) - 1 for p in pmfs) + 2):
            worst, n = max(worst, abs(S.conv_tail(pmfs, k) - sum(v for x, v in dist.items() if x >= k))), n + 1
    print(f"conv_tail vs enumeration: {n} cases, {worst:.1e}")


def ref_holm(ps):
    """Adjusted p of H_i: max over the hypotheses not after it in sorted order of (m - rank) * p."""
    m = len(ps)
    s = sorted((p, i) for i, p in enumerate(ps))
    out = [0.0] * m
    for r, (_, i) in enumerate(s):
        out[i] = min(1.0, max((m - q) * s[q][0] for q in range(r + 1)))
    return out


def holm_mc():
    print("== holm and mc_p ==")
    ps = [0.01, 0.04, 0.03, 0.005]
    print(f"hand example {ps}: by hand [0.03, 0.06, 0.06, 0.02], holm "
          f"{[round(x, 6) for x in S.holm(ps)]}")
    rng, worst, bad = random.Random(2), 0.0, 0
    for _ in range(20000):
        ps = [rng.choice([0.0, 1.0, 0.01, rng.random(), rng.random() / 50]) for _ in range(rng.randint(0, 12))]
        a, b = S.holm(ps), ref_holm(ps)
        worst = max([worst] + [abs(x - y) for x, y in zip(a, b)])
        alpha, rej = 0.05, set()
        for r, i in enumerate(sorted(range(len(ps)), key=lambda i: ps[i])):
            if ps[i] * (len(ps) - r) >= alpha:
                break
            rej.add(i)
        bad += rej != {i for i, x in enumerate(a) if x < alpha}
    print(f"holm vs reference: 20000 vectors, max diff {worst:.1e}, step-down decisions differing {bad}")
    print(f"mc_p(3,[1,3,5,0])={S.mc_p(3, [1, 3, 5, 0])} (hand (1+2)/5=0.6); mc_p(9,[])={S.mc_p(9, [])}; "
          f"mc_p(0,[0]*9)={S.mc_p(0, [0] * 9)}")
    print("smallest p with Monte Carlo nulls against 0.05/9={:.5f}: H0043 {:.5f}, H0047 {:.6f}, H0054 {:.5f}, "
          "H0033 {:.5f}".format(0.05 / 9, 1 / 5001, 1 / 20001, 1 / 2001, 1 / 5001))


def power(path):
    rows = json.loads(Path(path).read_text())
    print(f"== power dump: {len(rows)} parts, {len(rows[0])} tests, keys in script order: "
          f"{all([x[0] for x in r] == KEYS for r in rows)} ==")
    print("test\tPASS\tp<.05\tFAILdump\tp10\tp50\tp90\tNEED_cumulative\tNEED_every_exact\tNEED_first_exact\tNEED_script")
    for j, k in enumerate(KEYS):
        col = [r[j] for r in rows]
        sizes = sorted(x[1] for x in col)
        ok = [(x[1], x[3] == "PASS") for x in col]
        vals = sorted({s for s, _ in ok})

        def share(f):
            v = [p for s, p in ok if f(s)]
            return sum(v) / len(v)

        cum = next((s for s in vals if share(lambda x: x >= s) >= 0.8), None)
        every = next((s for s in vals if all(share(lambda x: x == t) >= 0.8 for t in vals if t >= s)), None)
        first = next((s for s in vals if share(lambda x: x == s) >= 0.8), None)
        print(f"{k}\t{share(lambda x: True):.2f}\t{sum(x[2] < 0.05 for x in col) / len(col):.2f}\t"
              f"{sum(x[3] == 'FAIL' for x in col) / len(col):.2f}\t{sizes[len(sizes) // 10]}\t{sizes[len(sizes) // 2]}\t"
              f"{sizes[len(sizes) * 9 // 10]}\t{cum}\t{every}\t{first}\t{S.NEED.get(k, 'lead')}")
    print("== per exact size, passed/parts, near the NEED size ==")
    for k in ("H0028", "H0005a", "H0005b", "H0006", "H0007", "H0013", "H0024", "H0040"):
        j = KEYS.index(k)
        need = S.NEED[k]
        cells = []
        for s in sorted({r[j][1] for r in rows}):
            if need - 5 <= s <= need + 6:
                v = [r[j][3] == "PASS" for r in rows if r[j][1] == s]
                cells.append(f"{s}:{sum(v)}/{len(v)}")
        print(k, " ".join(cells))
    print("== never tests: best exact size (20+ parts) and best cumulative share (20+ parts) ==")
    for k, need in S.NEED.items():
        if need != S.INF:
            continue
        j = KEYS.index(k)
        ex, cu = [], []
        for s in sorted({r[j][1] for r in rows}):
            v = [r[j][3] == "PASS" for r in rows if r[j][1] == s]
            w = [r[j][3] == "PASS" for r in rows if r[j][1] >= s]
            if len(v) >= 20:
                ex.append((sum(v) / len(v), s, len(v)))
            if len(w) >= 20:
                cu.append((sum(w) / len(w), s, len(w)))
        small = [(s, r_) for r_, s, n in [(a, b, c) for a, b, c in ex] if r_ >= 0.8]
        anyc = [(s, sum(v) , len(v)) for s in sorted({r[j][1] for r in rows})
                for v in [[r[j][3] == "PASS" for r in rows if r[j][1] >= s]] if sum(v) / len(v) >= 0.8]
        best = ["none with 20+ parts" if not x else "{:.2f} at {} (n={})".format(*max(x)) for x in (ex, cu)]
        print(f"{k}: best exact {best[0]}; best cumulative {best[1]}; exact sizes with 20+ parts at 0.8: {small}; "
              f"smallest cumulative size at 0.8, any n: {anyc[0] if anyc else None}")
    print("== false kill: parts at or above NEED that did not pass ==")
    anyfail = [0] * len(rows)
    for k, need in S.NEED.items():
        if need == S.INF:
            continue
        j = KEYS.index(k)
        v = [(n, r[j][3] == "PASS") for n, r in enumerate(rows) if r[j][1] >= need]
        miss = [n for n, p in v if not p]
        for n in miss:
            anyfail[n] = 1
        rate = f"{len(miss) / len(v):.3f}" if v else "undefined (no part that large)"
        print(f"{k}: need {need}, parts at or above {len(v)}, not passed {len(miss)} = {rate} "
              f"of those, {len(miss) / len(rows):.3f} of all parts")
    print(f"parts with at least one false FAIL among the eight confirm tests: {sum(anyfail) / len(rows):.3f}")
    j5 = [KEYS.index("H0005a"), KEYS.index("H0005b")]
    both = sum(all(r[j][1] >= S.NEED[KEYS[j]] and r[j][3] != "PASS" for j in j5) for r in rows)
    print(f"H0005 row steps down (both halves FAIL): {both}/{len(rows)}")
    print("== leads: FAIL rate in the dump ==")
    for k in ("H0043", "H0044", "H0047", "H0048", "H0053", "H0054"):
        j = KEYS.index(k)
        dec = [r[j][3] for r in rows if r[j][3] != "NO VERDICT"]
        print(f"{k}: FAIL {dec.count('FAIL') / len(rows):.3f} of all parts, {dec.count('FAIL')}/{len(dec)} of parts with a verdict")
    print("== promote family: PASS before and after Holm over the 9 (p of the dump, scale 0.25) ==")
    cnt, cnt2 = Counter(), Counter()
    for r in rows:
        adj = S.holm([r[i][2] for i in PRO])
        for i, a in zip(PRO, adj):
            cnt[KEYS[i]] += r[i][3] == "PASS"
            cnt2[KEYS[i]] += r[i][3] == "PASS" and a < 0.05
    for i in PRO:
        print(f"{KEYS[i]}: PASS {cnt[KEYS[i]] / len(rows):.2f}, Probable (PASS and Holm) {cnt2[KEYS[i]] / len(rows):.2f}")


def logic():
    print("== status rules: every verdict pair of H0005 ==")
    v = ("PASS", "FAIL", "NO VERDICT")
    for a in v:
        for b in v:
            if a == b == "FAIL":
                out = "one step down"
            elif "FAIL" in (a, b):
                out = "status kept, claim cut to the half that held" + ("" if "PASS" in (a, b) else " <- the other half did not hold, it has no verdict")
            elif a == b == "PASS":
                out = "confirmed"
            elif a == b:
                out = "unchanged"
            else:
                out = "unchanged <- plan does not say whether the row reads confirmed"
            print(f"{a} / {b}: {out}")
    print("== cases in script logic where p<0.05 and the verdict is not PASS ==")
    print(f"H0043 3 stems, 1 pair inside, p 0.03: passed={3 >= 3 and 1 >= 2 and 0.03 < 0.05}, killed={3 >= 3 and 0.03 >= 0.05}"
          " -> NO VERDICT although there are 3 stems")
    r = S.plain("H0013", 13, "u", 1, 0.0, 0.03, ok=False)
    print(f"H0013 13 entries, 1 hit, p 0.03 -> {S.verdict(r)}")
    r = S.plain("H0024", 8, "u", 8, 0.0, 0.03, ok=True)
    print(f"H0024 8 pairs, p 0.03 -> {S.verdict(r)}")
    print("== promote tests: can one hit give PASS and Holm < 0.05? (exact nulls) ==")
    print(f"H0042, 1 use, text of 200 words with 1 goods-followed place: p={S.hyper_pmf(1, 200, 1, 1):.4f} "
          f"(Holm x9 = {9 * S.hyper_pmf(1, 200, 1, 1):.3f})")
    print(f"H0040, 8 of 8 pairs: p={S.binom_tail(8, 8):.4f} (x9={9 * S.binom_tail(8, 8):.4f}); 7 of 7: x9={9 * S.binom_tail(7, 7):.4f}")


def fractions_open():
    """H0040 treats every occurrence as its own coin; count how many are repeats of one kind."""
    print("== H0040: occurrences against distinct kinds in the parts of the power run (open split) ==")
    op = S.C.load("open")
    occ, kinds, shown = [], [], 0
    for seed in range(1, 401):
        o, l = S.split(op, seed)
        order = Counter(S._fractions(o)[0])
        seen = [(x, y) for x, y in S._fractions(l)[0] if order[(x, y)] != order[(y, x)]]
        occ.append(len(seen))
        kinds.append(len({frozenset(p) for p in seen}))
    both = [(a, b) for a, b in zip(occ, kinds) if a >= 8]
    print(f"parts with 8+ pairs: {len(both)}; kinds in them: {sorted(Counter(b for _, b in both).items())}")
    print(f"median occurrences {int(np.median(occ))}, median kinds {int(np.median(kinds))}; "
          f"parts where the two differ: {sum(a != b for a, b in zip(occ, kinds))}/400")
    pairs = Counter(S._fractions(op)[0])
    print(f"open split: {sum(pairs.values())} pairs, {len(pairs)} ordered kinds, commonest counts {sorted(pairs.values())[::-1][:6]}")
    m = 8
    print(f"8 repeats of one kind: binomial p={S.binom_tail(m, m):.4f}; one coin per kind p=0.5")

# ---- second pass (commit db7f896) ------------------------------------------------------------

FIRST = "1ec7896"
LEDGER_STEP = {"Solid": "Probable", "Probable": "Open", "Open": "Dead"}


def rules(row, status, outcome):
    """Rules 1 to 8 of the plan as written: list of (rule, new status). outcome maps test key to
    (verdict, Holm p below 0.05, p inside texts below 0.05)."""
    out = []
    if row == "H0005":
        v = [outcome["H0005a"][0], outcome["H0005b"][0]]
        if v == ["PASS", "PASS"]:
            out.append((6, status))
        if sorted(v) == ["NO VERDICT", "PASS"]:
            out.append((6, status))
        if v.count("FAIL") == 1:
            out.append((6, status))
        if v == ["FAIL", "FAIL"]:
            out.append((6, LEDGER_STEP[status]))
        if v == ["NO VERDICT", "NO VERDICT"]:
            out.append((6, status))
        return out
    verdict, holm_ok, inside_ok = outcome[row]
    if row in [KEYS[i] for i in PRO]:
        if row == "H0053" and verdict == "PASS" and not inside_ok:
            return [(3, status)]  # rule 3 is the more specific text
        if verdict == "PASS":
            out.append((1, "Probable" if row in ("H0033", "H0042") else status) if holm_ok else (2, status))
        else:
            out.append((2, "Dead" if verdict == "FAIL" else status))
    else:
        out.append((4, {"PASS": status, "FAIL": LEDGER_STEP[status], "NO VERDICT": status}[verdict]))
    return out


def status_rules():
    print("== rules 1 to 9: every outcome of every row ==")
    status = {}
    for line in (ROOT / "ledger" / "ledger.md").read_text(encoding="utf-8").split("\n"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 4 and c[1].startswith("H0") and "," not in c[1]:
            status[c[1]] = c[3]
    rows = sorted({k.rstrip("ab") for k in KEYS})
    live = [r for r, st in status.items() if st != "Dead"]
    print(f"live rows {len(live)}, scored {len(rows)}, live and not scored {sorted(set(live) - set(rows))}, "
          f"scored but not live {sorted(set(rows) - set(live))}")
    verdicts, total, bad, moves = ("PASS", "FAIL", "NO VERDICT"), 0, [], Counter()
    for row in rows:
        keys = [k for k in KEYS if k.rstrip("ab") == row]
        cells = list(itertools.product(verdicts, (True, False), (True, False)))
        for combo in itertools.product(cells, repeat=len(keys)):
            got = rules(row, status[row], dict(zip(keys, combo)))
            total += 1
            if len(got) != 1:
                bad.append((row, combo, got))
            elif got[0][1] != status[row]:
                moves[row, status[row], got[0][1]] += 1
    print(f"outcomes enumerated {total}, without exactly one action: {len(bad)}")
    print("status changes that are possible: " + "; ".join(f"{r} {a}->{b}" for r, a, b in sorted(moves)))
    never = [k for k, v in S.NEED.items() if v == S.INF]
    print(f"tests that cannot FAIL (NEED never): {never}")


def plan_table():
    print("== 'A miss counts from' of the plan's test table against NEED ==")
    text = (ROOT / "locked" / "scoring.md").read_text(encoding="utf-8")
    seen, bad = 0, []
    for line in text.split("## The tests")[1].split("## Where")[0].split("\n"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 7 and c[1] in S.NEED:
            seen += 1
            want = "never" if S.NEED[c[1]] == S.INF else str(S.NEED[c[1]])
            if c[6].split(" ")[0] != want:
                bad.append((c[1], c[6], want))
    print(f"{seen} rows compared, differences: {bad or 'none'}")
    for name, h in S.PINNED.items():
        print(f"data/corpus/{name}.json matches the pinned hash: {S.sha(S.C.CORPUS_DIR / (name + '.json')) == h}; "
              f"hash in plan: {h in text}")


def h0040():
    print("== H0040: kind of pair as the unit ==")
    rng = random.Random(3)
    glyph = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    def rec(pairs):
        return [{"tokens": [{"t": "F", "g": x + y, "v": None} for x, y in pairs]}]

    worst, n, sizes_bad = 0.0, 0, 0
    levels = []
    for trial in range(600):
        k = rng.randint(1, 9)
        kinds = [(glyph[2 * i], glyph[2 * i + 1]) for i in range(k)]
        counts = [(rng.randint(1, 9), rng.choice([0, 0, rng.randint(0, 3)])) for _ in kinds]
        opened = rec(kinds)

        def locked(flips):
            pairs = []
            for (x, y), (a, b), f in zip(kinds, counts, flips):
                pairs += [(y, x) if f else (x, y)] * a + [(x, y) if f else (y, x)] * b
            return rec(pairs)

        goods = [sum((b if f else a) for (a, b), f in zip(counts, fl)) for fl in itertools.product((0, 1), repeat=k)]
        ref = {g: sum(h >= g for h in goods) / len(goods) for g in set(goods)}
        # the script's own function on every orientation of one in twenty configurations
        flips = list(itertools.product((0, 1), repeat=k)) if trial % 20 == 0 else [tuple(rng.randint(0, 1) for _ in kinds)]
        for fl in flips:
            ctx = type("Ctx", (), {"open": opened, "lock": locked(fl)})()
            r = S.t_h0040(ctx)
            worst, n = max(worst, abs(r["p"] - ref[r["stat"]])), n + 1
            sizes_bad += r["size"] != k
        for alpha in (0.05, 0.05 / 9, 0.01, 0.1):
            rate = sum(ref[g] < alpha - 1e-12 for g in goods) / len(goods)
            levels.append(rate - alpha)
    print(f"t_h0040 p against enumeration of all turnings: {n} cases, largest difference {worst:.1e}, wrong sizes {sizes_bad}")
    print(f"600 configurations, level at 0.05, 0.05/9, 0.01, 0.1: largest (rate minus alpha) {max(levels):.4f}")
    mixed = [(5, 0)] * 5 + [(1, 0)]
    pm = []
    for a, b in mixed:
        v = [0.0] * (max(a, b) + 1)
        v[a] += 0.5
        v[b] += 0.5
        pm.append(v)
    print(f"six kinds, the one-pair kind against the open order: p={S.conv_tail(pm, 25):.4f} "
          "(a pass without all kinds in the open order)")
    print(f"four kinds all in order: p={0.5 ** 4}, five: {0.5 ** 5}")
    long = Counter(len(t["g"]) for r in S.C.load("open") for t in r["tokens"] if t["t"] == "F" and len(t.get("g") or "") > 1)
    print(f"compound tokens of the open split by number of glyphs: {dict(sorted(long.items()))}")


def my_need(col):
    """The rule of the plan, written independently of need_from."""
    sizes = sorted({x[1] for x in col})
    for s in sizes:
        tail = [t for t in sizes if t >= s]
        if (sum(x[1] >= s for x in col) >= 20
                and all(sum(x[1] == t and x[3] == "PASS" for x in col) >= 0.8 * sum(x[1] == t for x in col) for t in tail)):
            return s
    return None


def need_and_power(path):
    rows = json.loads(Path(path).read_text())
    print(f"== {Path(path).name}: {len(rows)} parts; need_from, own version, NEED ==")
    for j, k in enumerate(KEYS):
        col = [r[j] for r in rows]
        if k in S.NEED:
            print(f"{k}\t{S.need_from(col)}\t{my_need(col)}\t{S.NEED[k] if S.NEED[k] < S.INF else 'never'}")
    print("== false FAIL: parts at or above the size in force that did not pass ==")
    anyf = set()
    for k in ("H0028", "H0005a", "H0005b", "H0006", "H0007", "H0024"):
        j = KEYS.index(k)
        v = [(n, r[j]) for n, r in enumerate(rows) if r[j][1] >= S.NEED[k]]
        miss = [n for n, x in v if x[3] != "PASS"]
        fails = {n for n, r in enumerate(rows) if r[j][3] == "FAIL"}
        anyf |= fails
        print(f"{k}: {len(miss)} of {len(v)} ({100 * len(miss) / len(v):.1f} percent); FAIL verdicts in the dump: "
              f"{len(fails)}, same parts: {fails == set(miss)}")
    print(f"parts with at least one FAIL: {len(anyf)} of {len(rows)}; one in {len(rows) / len(anyf):.1f}")
    print("== plan power table against the dump ==")
    text = (ROOT / "locked" / "scoring.md").read_text(encoding="utf-8").split("## Power")[1].split("Size is the unit")[0]
    bad, seen = [], 0
    for line in text.split("\n"):
        c = [x.strip() for x in line.split("|")]
        if len(c) < 10 or c[1] not in KEYS:
            continue
        col = [r[KEYS.index(c[1])] for r in rows]
        v = Counter(x[3] for x in col)
        dec = v["PASS"] + v["FAIL"]
        s = sorted(x[1] for x in col)
        want = [f"{v['PASS'] / len(col):.2f}", f"{v['FAIL'] / len(col):.2f}", f"{v['FAIL'] / dec if dec else 0:.2f}",
                str(s[len(s) // 10]), str(s[len(s) // 2]), str(s[len(s) * 9 // 10])]
        seen += 1
        if c[2:8] != want:
            bad.append((c[1], c[2:8], want))
    print(f"{seen} rows, differences: {bad or 'none'}")
    j = KEYS.index("H0040")
    col = [r[j] for r in rows]
    print(f"H0040: parts with 5+ kinds {sum(x[1] >= 5 for x in col)}, of these PASS {sum(x[3] == 'PASS' for x in col)}, "
          f"sizes {min(x[1] for x in col)} to {max(x[1] for x in col)}")


def h0053_and_below():
    print("== H0053: the two p values inside the texts, against own shuffles ==")
    op = S.C.load("open")
    parts = [("whole open split", [], op)] + [(f"part {i}", *S.split(op, i)) for i in (1, 2, 3)]
    for name, o, l in parts:
        r = S.t_h0053(type("Ctx", (), {"open": o, "lock": l})())
        texts = [S.word_slots(x, 1) for x in l]
        texts = [t for t in texts if len(t) >= 2]
        target = lambda w: len(w) == 1 and w[0] in ("I", "TE")
        k = sum(g for t in texts for w, g in t if target(w))
        rng = random.Random(7)
        use = [t for t in texts if any(target(w) for w, _ in t)]
        hits = [0, 0]
        reps = 100000
        for _ in range(reps):
            a = b = 0
            for t in use:
                m = sum(target(w) for w, _ in t)
                a += sum(rng.sample([g for _, g in t], m))
                b += sum(rng.sample([g for w, g in t if len(w) == 1], m))
            hits[0] += a >= k
            hits[1] += b >= k
        lines = [x for x in r["extra"] if x.startswith("inside")]
        print(f"{name}: stat {r['stat']}={k}; script: {lines[0].split(': ')[1].split(' (')[0]} | "
              f"{lines[1].split(': ')[1].split(' (')[0]}; own {reps} shuffles: {hits[0] / reps:.5f} | {hits[1] / reps:.5f}")
    print("== below() and holm ==")
    tail = S.pb_tail([0.5, 0.1], 2)
    xs = [0.05, 1 / 20, 0.049999999999999996, 1000 / 20000, 0.0499, 0.0501, 999 / 20000]
    print("below: " + ", ".join(f"{x!r}={S.below(x)}" for x in xs))
    print(f"fmt_p of 0.04996: {S.fmt_p(0.04996)} (below {S.below(0.04996)}); of 0.05: {S.fmt_p(0.05)}")

    def body(src, name):
        a = src.index(f"\ndef {name}(")
        return src[a:src.index("\n\n\n", a + 1)]

    old, cur = [subprocess.run(["git", "show", f"{c}:tools/score_locked.py"], capture_output=True, text=True,
                               cwd=ROOT, check=True).stdout for c in (FIRST, "db7f896")]
    for name in ("holm", "conv_tail", "pb_tail", "hyper_pmf", "hyper_sf", "binom_tail", "mc_p", "verdict"):
        print(f"{name} unchanged since {FIRST}: {body(old, name) == body(cur, name)}")
    left = [x.strip() for x in cur.split("\n") if "< ALPHA" in x or ">= ALPHA" in x]
    print(f"lines of the script that still compare with ALPHA: {left}")


def deals():
    print("== H0043 _deals: exact uniform target against both paths ==")
    cases = {"three stems": [["RA", "RE"], ["RA", "TI"], ["DA", "RE", "TI"]],
             "five stems": [["RA", "RE", "RO"], ["RA", "TE"], ["DA", "NA"], ["RE", "TE", "TI"], ["DA", "RA"]],
             "crowded": [["RA", "RE", "RO", "TE"], ["RA", "RE", "RO", "TE"], ["RA", "RE", "TI"], ["RO", "TI"], ["DA", "RA"]]}
    five = S.FIVE

    def inside(d):
        return sum(1 for e in d for x, y in itertools.combinations(sorted(e), 2) if x in five and y in five)

    for name, ends in cases.items():
        pool = Counter(x for e in ends for x in e)
        exact = Counter()

        def fill(i, left, acc, weight):
            if i == len(ends):
                exact[tuple(acc)] += 1
                return
            for c in itertools.combinations(sorted(x for x in left if left[x]), len(ends[i])):
                fill(i + 1, left - Counter(c), acc + [c], weight)

        fill(0, pool, [], 1)
        states = len(exact)
        total = sum(exact.values())
        dist = Counter()
        for d, m in exact.items():
            dist[inside(d)] += m / total
        for tries, label in ((1000, "shuffle"), (0, "swaps")):
            n = 100000
            draws = S._deals([sorted(e) for e in ends], n, random.Random(11), tries=tries)
            seen = Counter(tuple(tuple(sorted(e)) for e in d) for d in draws)
            valid = all(k in exact for k in seen)
            margins = all(Counter(x for e in k for x in e) == pool for k in seen)
            emp = Counter(inside(d) for d in draws)
            tv = sum(abs(emp[x] / n - dist[x]) for x in set(emp) | set(dist)) / 2
            tvs = sum(abs(seen[k] / n - 1 / states) for k in exact) / 2
            obs = inside(ends)
            p_ex = sum(v for x, v in dist.items() if x >= obs)
            p_mc = (1 + sum(v for x, v in emp.items() if x >= obs)) / (n + 1)
            print(f"{name}, {label}: {states} valid deals, all valid {valid and margins}, states reached {len(seen)}, "
                  f"distance from uniform {tvs:.4f}, of the statistic {tv:.4f}, p of the observed {p_mc:.4f} (exact {p_ex:.4f})")
        # level: the observed deal drawn from the null, p from a chain started at it
        rng = random.Random(5)
        keys = list(exact)
        for tries, label in ((1000, "shuffle"), (0, "swaps")):
            rej, reps = 0, 1000
            for _ in range(reps):
                start = rng.choice(keys)
                obs = inside(start)
                null = [inside(d) for d in S._deals([sorted(e) for e in start], 199, rng, tries=tries)]
                rej += S.below(S.mc_p(obs, null))
            exact_level = 0.0
            for x in sorted(dist, reverse=True):
                if exact_level + dist[x] < 0.05:
                    exact_level += dist[x]
                else:
                    break
            print(f"{name}, {label}: rejection rate at 0.05 under the null {rej / reps:.3f} (exact test {exact_level:.3f})")
    mixed = S._deals([sorted(e) for e in cases["crowded"]], 2000, random.Random(2), tries=2)
    print(f"mixed path (tries=2): {len(mixed)} deals, all without a repeat: "
          f"{all(len(set(e)) == len(e) for d in mixed for e in d)}; zero stems: {S._deals([], 0, random.Random(1))}")


def rerun_final(saved, again):
    x, y = json.loads(Path(saved).read_text()), json.loads(Path(again).read_text())
    old = json.loads((ROOT / "out" / "locked" / "power-400.json").read_text())
    print(f"== final power run rerun from a clean export of db7f896: identical to {Path(saved).name}: {x == y} ==")
    diff = Counter(u[0] for r, s in zip(old, y) for u, w in zip(r, s) if u[1:3] != w[1:3])
    print(f"tests whose size or p changed since the first run: {dict(diff)}")


def second(rerun):
    final = ROOT / "out" / "locked" / "power-400-final.json"
    status_rules()
    plan_table()
    need_and_power(final)
    h0040()
    h0053_and_below()
    deals()
    if rerun:
        rerun_final(final, rerun)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", default=str(ROOT / "out" / "locked" / "power-400.json"))
    ap.add_argument("--rerun")
    ap.add_argument("--second", action="store_true", help="checks of the second pass only")
    a = ap.parse_args()
    if a.second:
        return second(a.rerun)
    tails()
    holm_mc()
    power(a.dump)
    logic()
    fractions_open()
    if a.rerun:
        x, y = json.loads(Path(a.dump).read_text()), json.loads(Path(a.rerun).read_text())
        diff = Counter()
        for r, s in zip(x, y):
            for u, w in zip(r, s):
                if u[:3] != w[:3]:
                    diff[u[0], "size or p"] += 1
                elif u[3] != w[3]:
                    diff[u[0], f"verdict {u[3]} -> {w[3]}"] += 1
        print(f"== rerun from a clean export: {len(y)} parts; differences from the saved dump ==")
        print(dict(diff) if diff else "none")


if __name__ == "__main__":
    main()

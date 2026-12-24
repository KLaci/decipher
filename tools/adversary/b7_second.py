"""Adversary batch 7, second pass (commit db7f896): the repairs to tools/score_locked.py.
Open split, Linear B and made-up text only; never the locked run.

  h0053   the two within-text lines of H0053 against a deal by hand, and how often the lead comes
          out passed under status rule 3 of the plan where its claim is false
  sizes   need_from on the plan's dump against NEED, the Power table and the false-FAIL figures of
          the plan from the dump, the dump against a rerun, and what moved since the first version
  deals   _deals of H0043: no stop, and uniform over valid deals by enumeration on the three paths
  dealsrep  the swap path again with other seeds and more calls
  h0040doc  H0040 when all compounds of a document, or of a site, are turned as one
  print53   how often the printed word-place p of H0053 does not show its side of 0.05
  lbsize    H0033 and H0042 of the script on Linear B at Linear A size and at a fifth of it
  h0053b    rule 3 of H0053 when single signs are dealt inside a site, a kind of support, or texts as rich in goods
  h0040   H0040 with the kind of pair as unit, where compounds are turned or renamed
  hits    H0033 and H0042 with one hit, and other tests that can pass on one hit
  needboot  need_from on resamples of the 400 parts
  planted   the null of H0043 on planted parts: as in the run, shuffles only, swaps only (about 4 minutes)
  audit   hashes, ids, the round trip of open.json, and where the modules of a run print, stop or raise

Usage: .venv/bin/python -I tools/adversary/b7_second.py --part h0053 [--n 3000] [--procs 7]
"""
import argparse
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_edge as E  # noqa: E402
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402

PAIR = ("I", "TE")
RE_IN = re.compile(r"expected ([0-9.]+), exact p (\S+)")


# ---- H0053 ----------------------------------------------------------------------------------

def _h53(recs, pair=PAIR):
    """Registered counts, and per text with a sign of the pair the flags of its word places and of its single-sign places."""
    n_all = n_goods = n = k = 0
    words, singles = [], []
    for r in recs:
        slots = S.word_slots(r, 1)
        if len(slots) < 2:
            continue
        one = [g for w, g in slots if len(w) == 1]
        mine = [g for w, g in slots if len(w) == 1 and w[0] in pair]
        n_all += len(one)
        n_goods += sum(one)
        n += len(mine)
        k += sum(mine)
        if mine:
            words.append(([g for _, g in slots], len(mine)))
            singles.append((one, len(mine)))
    return n_all, n_goods, n, k, words, singles


def _exact(rows, k):
    pm = [[S.hyper_pmf(x, len(f), sum(f), m) for x in range(m + 1)] for f, m in rows]
    return sum(sum(x * q for x, q in enumerate(p)) for p in pm), S.conv_tail(pm, k)


def _by_hand(rows, k, rng, n):
    tot = hits = 0
    for _ in range(n):
        x = sum(sum(rng.sample(f, m)) for f, m in rows)
        tot += x
        hits += x >= k
    return tot / n, hits / n


def t_other_pair(recs, rng):
    """The names I and TE change places with two other single signs of the part (2+ uses each)."""
    uses = Counter(t["signs"][0] for r in recs if len(S.word_slots(r, 1)) >= 2
                   for t in r["tokens"] if t["t"] == "W" and L.single(t))
    pool = sorted(s for s, v in uses.items() if s not in PAIR and v >= 2)
    if len(pool) < 2:
        return recs
    x, y = rng.sample(pool, 2)
    m = {x: "I", y: "TE", "I": x, "TE": y}
    return [dict(r, tokens=[dict(t, signs=[m.get(t["signs"][0], t["signs"][0])]) if t["t"] == "W" and L.single(t) else t
                            for t in r["tokens"]]) for r in recs]


def t_singles_by(recs, rng, key):
    """Clean single-sign words dealt again among the places of single-sign words of one stratum (site, kind of support)."""
    groups = defaultdict(list)
    for k, r in enumerate(recs):
        for i, t in enumerate(r["tokens"]):
            if t["t"] == "W" and L.single(t):
                groups[key(r)].append((k, i))
    out = [dict(r, tokens=list(r["tokens"])) for r in recs]
    for g in sorted(groups):
        place = groups[g]
        ws = [recs[k]["tokens"][i] for k, i in place]
        rng.shuffle(ws)
        for (k, i), w in zip(place, ws):
            out[k]["tokens"][i] = w
    return out


def _goods_class(r):
    """Texts of 2+ words by the share of their single-sign places that stand before a goods sign: none, some, half or more."""
    slots = S.word_slots(r, 1)
    one = [g for w, g in slots if len(w) == 1]
    if len(slots) < 2 or not one:
        return "x"
    return "0" if not sum(one) else "1" if 2 * sum(one) < len(one) else "2"


def _rich_class(r, cuts=(0.25, 0.5)):
    """Texts of 2+ words by the share of all their word places that stand before a goods sign."""
    slots = S.word_slots(r, 1)
    if len(slots) < 2:
        return "x"
    share = sum(g for _, g in slots) / len(slots)
    return "0" if not share else str(1 + sum(share > c for c in cuts))


def _rich_fine(r):
    return _rich_class(r, (0.1, 0.2, 0.3, 0.4, 0.5, 0.75))


CASES53B = (("single signs dealt among texts as rich in goods places over all their words (none, to a quarter, to a half, more)",
             lambda x, g: t_singles_by(x, g, _rich_class)),
            ("the same in eight classes (none, to 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, more)", lambda x, g: t_singles_by(x, g, _rich_fine)),
            ("single signs dealt inside each site", lambda x, g: t_singles_by(x, g, lambda r: r["site"])),
            ("single signs dealt inside each kind of support", lambda x, g: t_singles_by(x, g, lambda r: r["cls"])),
            ("single signs dealt inside site and kind of support", lambda x, g: t_singles_by(x, g, lambda r: (r["site"], r["cls"]))),
            ("single signs dealt among texts with the same share of goods places (none, under half, half or more)",
             lambda x, g: t_singles_by(x, g, _goods_class)))


def _h53b_job(seed):
    o, l = S.split(C.load("open"), seed)
    out = {}
    for name, fn in CASES53B:
        ll = fn(l, random.Random(f"p2:h53b:{name}:{seed}"))
        c = S.Ctx([], [], 0.01, 1)
        c.lock = ll
        r = L.FNS["H0053"](c)
        _, _, _, k, words, singles = _h53(ll)
        out[name] = (r["size"], bool(r["passed"]), _exact(words, k)[1], _exact(singles, k)[1])
    return out


def part_h0053b(n, procs):
    """Rule 3 where I and TE are like the other single signs of their site, of their kind of support, or of texts as rich in goods."""
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h53b_job, range(1, n + 1), chunksize=20))
    for name, _ in CASES53B:
        col = [x[name] for x in res]
        big = [x for x in col if x[0] >= 5]
        reg = sum(x[1] for x in col)
        r3 = sum(x[1] and S.below(x[2]) for x in col)
        r3s = sum(x[1] and S.below(x[2]) and S.below(x[3]) for x in col)
        lo, hi = _wilson(r3, len(big))
        print(f"   {name}: parts with 5+ uses {len(big)}; registered PASS {reg} ({reg / max(1, len(big)):.3f}); passed under rule 3: {r3} "
              f"({r3 / max(1, len(big)):.3f} of them, 95 percent interval {lo:.3f} to {hi:.3f}; {r3 / n:.4f} of all parts); "
              f"with the single-sign-place p under 0.05 as well: {r3s} ({r3s / max(1, len(big)):.3f})")


CASES53 = (("nothing changed", None),
           ("all words dealt inside each text", L.t_shufwords),
           ("clean words dealt inside each text", lambda x, g: L.t_shufwords(x, g, L.clean_any)),
           ("single signs dealt over the whole part", L.t_singles_pool),
           ("single signs dealt among the single-sign places of each text", lambda x, g: L.t_shufwords(x, g, L.single)),
           ("the names I and TE given to two other single signs", t_other_pair))


def _h53_job(seed):
    o, l = S.split(C.load("open"), seed)
    out = {}
    for name, fn in CASES53:
        ll = fn(l, random.Random(f"p2:h53:{name}:{seed}")) if fn else l
        c = S.Ctx([], [], 0.01, 1)
        c.lock = ll
        r = L.FNS["H0053"](c)
        _, _, _, k, words, singles = _h53(ll)
        pw, ps = _exact(words, k)[1], _exact(singles, k)[1]
        printed = [float(RE_IN.search(x).group(2)) for x in r["extra"][1:3]]
        out[name] = (r["size"], bool(r["passed"]), pw, printed[0], S.verdict(r), ps, printed[1], r["p"])
    return out


def part_h0053(n, procs):
    op = C.load("open")
    c = S.Ctx([], op, 0.01, 1)
    r = L.FNS["H0053"](c)
    print("whole open split as unseen part, the lines of the script:")
    for x in r["extra"][1:3]:
        print("   " + x)
    n_all, n_goods, m, k, words, singles = _h53(op)
    rng = random.Random(1)
    for label, rows in (("words dealt among the word places of each text", words), ("single signs dealt among the single-sign places", singles)):
        e, p = _exact(rows, k)
        he, hp = _by_hand(rows, k, rng, 400000)
        print(f"   {label}: exact expected {e:.3f}, p {p:.3e}; 400,000 deals by hand: mean {he:.3f}, share at or above {k}: {hp:.3e} "
              f"(standard error {(p * (1 - p) / 400000) ** 0.5:.1e})")
    # every other single sign in the place of the pair, whole open split
    uses = Counter(w[0] for r_ in op for w, _ in (S.word_slots(r_, 1) if len(S.word_slots(r_, 1)) >= 2 else []) if len(w) == 1)
    rows = []
    for s, v in sorted(uses.items()):
        a, g, mm, kk, ws, ss = _h53(op, (s,))
        rows.append((s, mm, kk, S.hyper_sf(kk, a, g, mm), _exact(ws, kk)[1]))
    big = [x for x in rows if x[1] >= 5]
    reg = [x for x in big if S.below(x[3])]
    both = [x for x in reg if S.below(x[4])]
    print(f"each single sign alone in the place of the pair, whole open split: {len(rows)} signs, {len(big)} with 5+ uses; "
          f"registered p under 0.05 for {len(reg)}; with the word-place p under 0.05 as well for {len(both)}")
    for s, mm, kk, p1, p2 in sorted(reg, key=lambda x: x[3]):
        print(f"      {s}: {kk} of {mm} before goods, registered p {p1:.2e}, word-place p {p2:.2e}")
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h53_job, range(1, n + 1), chunksize=20))
    print(f"{n} parts. Rule 3: registered PASS (5+ uses, p under 0.05) and the word-place p under 0.05.")
    for name, _ in CASES53:
        col = [x[name] for x in res]
        big = [x for x in col if x[0] >= 5]
        reg = sum(x[1] for x in col)
        rule3 = sum(x[1] and S.below(x[2]) for x in col)
        rule3_print = sum(x[1] and x[3] < 0.05 for x in col)
        odd = sum(S.below(x[2]) != (x[3] < 0.05 - 1e-12) for x in col)  # the side below() takes against the side of the 4 printed decimals
        dif = max(abs(x[2] - x[3]) for x in col)
        dif2 = max(abs(x[5] - x[6]) for x in col)
        holm = sum(x[1] and S.below(x[2]) and x[7] < 0.05 / 9 for x in col)
        print(f"   {name}: parts with 5+ uses {len(big)}; registered PASS {reg} ({reg / max(1, len(big)):.3f} of them, {reg / n:.3f} of all); "
              f"passed under rule 3: {rule3} ({rule3 / max(1, len(big)):.3f} of them, {rule3 / n:.4f} of all); "
              f"with the registered p under 0.0056 as well: {holm}; word-place p under 0.05 alone: {sum(S.below(x[2]) for x in big)}; "
              f"rule 3 read off the printed p: {rule3_print}; parts where the printed p reads on another side of 0.05 than below() takes: {odd}; "
              f"largest difference printed to mine {dif:.1e} (words), {dif2:.1e} (single signs); FAIL {sum(x[4] == 'FAIL' for x in col)}")


# ---- sizes and the power table --------------------------------------------------------------

def _rule_sentence(col):
    """The sentence of the plan, written out without the shortcut of need_from."""
    by = defaultdict(lambda: [0, 0])
    for _, size, _, v in col:
        by[size][1] += 1
        by[size][0] += v == "PASS"
    sizes = sorted(by)
    for s in sizes:
        up = [t for t in sizes if t >= s]
        if sum(by[t][1] for t in up) >= 20 and all(by[t][0] * 5 >= by[t][1] * 4 for t in up):
            return s
    return None


def part_sizes(plan_dump, my_dump, old_dump):
    rows = json.loads(Path(plan_dump).read_text(encoding="utf-8"))
    keys = [x[0] for x in rows[0]]
    n = len(rows)
    print(f"{plan_dump}: {n} parts, {len(keys)} tests")
    table = {}
    for line in (C.ROOT / "locked" / "scoring.md").read_text(encoding="utf-8").split("\n"):
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) == 9 and cells[0] in keys:
            table[cells[0]] = cells[1:]
    bad = 0
    for j, key in enumerate(keys):
        col = [r[j] for r in rows]
        sizes = sorted(x[1] for x in col)
        v = Counter(x[3] for x in col)
        decided = v["PASS"] + v["FAIL"]
        rule = (S.need_from(col) or "never") if key in S.NEED else "-"
        mine = (_rule_sentence(col) or "never") if key in S.NEED else "-"
        force = ((S.NEED[key] if S.NEED[key] < S.INF else "never") if key in S.NEED else "as its file")
        got = [f"{v['PASS'] / n:.2f}", f"{v['FAIL'] / n:.2f}", f"{v['FAIL'] / decided if decided else 0:.2f}",
               str(sizes[n // 10]), str(sizes[n // 2]), str(sizes[n * 9 // 10]), str(rule), str(force)]
        same = got == table.get(key)
        bad += not same or rule != mine
        print(f"   {key:7s} from the dump: {' | '.join(got)}; row of the plan equal: {same}; the sentence written out gives {mine}"
              + ("" if key not in S.NEED or key == "H0024" or rule == force else "  RULE AND NEED DIFFER"))
    print(f"rows of the Power table that differ from the dump, or where need_from differs from the sentence: {bad}")
    six = ("H0028", "H0005a", "H0005b", "H0006", "H0007", "H0024")
    anyfail = 0
    for key in six:
        col = [r[keys.index(key)] for r in rows]
        at = [x for x in col if x[1] >= S.NEED[key]]
        print(f"   {key}: parts at or above {S.NEED[key]}: {len(at)}, not passed {sum(x[3] != 'PASS' for x in at)} "
              f"({100 * sum(x[3] != 'PASS' for x in at) / len(at):.1f} percent), of them FAIL {sum(x[3] == 'FAIL' for x in at)}")
    anyfail = sum(any(r[keys.index(k)][3] == "FAIL" for k in six) for r in rows)
    print(f"parts in which at least one of the six gives FAIL: {anyfail} of {n} ({100 * anyfail / n:.1f} percent, one in {n / anyfail:.1f})")
    col = [r[keys.index("H0040")] for r in rows]
    print(f"H0040: kinds per part {min(x[1] for x in col)} to {max(x[1] for x in col)}; parts with 5+ kinds {sum(x[1] >= 5 for x in col)}; "
          f"PASS {sum(x[3] == 'PASS' for x in col)}; PASS with fewer than 5 kinds {sum(x[3] == 'PASS' and x[1] < 5 for x in col)}")
    col = [r[keys.index("H0043")] for r in rows]
    print(f"H0043: FAIL in {sum(x[3] == 'FAIL' for x in col)} of {n}, PASS {sum(x[3] == 'PASS' for x in col)}")
    if my_dump and Path(my_dump).exists():
        mine = json.loads(Path(my_dump).read_text(encoding="utf-8"))
        diff = sum(tuple(a) != tuple(b) for ra, rb in zip(rows, mine) for a, b in zip(ra, rb))
        print(f"my rerun of the plan's command ({my_dump}): cells that differ in size, p or verdict: {diff} of {n * len(keys)}")
    if old_dump and Path(old_dump).exists():
        old = json.loads(Path(old_dump).read_text(encoding="utf-8"))
        okeys = [x[0] for x in old[0]]
        print(f"against the dump of the first version ({old_dump}):")
        for key in keys:
            a = [r[keys.index(key)] for r in rows]
            b = [r[okeys.index(key)] for r in old]
            ds = sum(x[1] != y[1] for x, y in zip(a, b))
            dp = sum(x[2] != y[2] for x, y in zip(a, b))
            dv = Counter((y[3], x[3]) for x, y in zip(a, b) if x[3] != y[3])
            if ds or dp or dv:
                print(f"   {key}: size differs in {ds} parts, p in {dp}, verdict in {sum(dv.values())} {dict(dv)}")
        print("   all other tests: size, p and verdict equal in every part")


# ---- _deals ---------------------------------------------------------------------------------

def _all_deals(ends):
    """Every deal with the same stem sizes and the same number of each ending, no ending twice on a stem."""
    endings = sorted({x for e in ends for x in e})
    left = Counter(x for e in ends for x in e)
    sizes, out = [len(e) for e in ends], []

    def go(i, acc):
        if i == len(sizes):
            if not any(left.values()):
                out.append(tuple(acc))
            return
        for comb in combinations([x for x in endings if left[x]], sizes[i]):
            for x in comb:
                left[x] -= 1
            go(i + 1, acc + [comb])
            for x in comb:
                left[x] += 1

    go(0, [])
    return out


def _inside(deal):
    return sum(1 for e in deal for x, y in combinations(sorted(e), 2) if x in S.FIVE and y in S.FIVE)


def _chi(counts, total, cells):
    from scipy.stats import chi2
    exp = total / cells
    x = sum((counts.get(d, 0) - exp) ** 2 / exp for d in range(cells))
    return x, chi2.sf(x, cells - 1)


def _key(deal):
    return tuple(tuple(sorted(e)) for e in deal)


def _swap_call(args):
    ends, seed, tries, sweeps, n = args
    return [_key(d) for d in S._deals(ends, n, random.Random(f"d:{seed}"), tries=tries, sweeps=sweeps)]


def _swap_calls(args):
    return [_swap_call(a) for a in args]


def part_deals(procs):
    small = {"3 stems": [["RA", "RE"], ["RA", "TE"], ["RE", "TE"]],
             "4 stems, 2 to 3 endings": [["RA", "RE", "RO"], ["RA", "RE"], ["TE", "TI"], ["NA", "RA", "TI"]],
             "5 stems, one ending on four": [["RA", "RE"], ["RA", "RO"], ["RA", "TE"], ["RA", "TI", "NA"], ["RE", "TE", "TI"]],
             "6 stems of 3 of four endings": [["RA", "RE", "RO"], ["RA", "RE", "TE"], ["RA", "RO", "TE"], ["RE", "RO", "TE"],
                                              ["RA", "RE", "RO"], ["RA", "RE", "TE"]]}
    print("uniform over valid deals? chi-square against the full list of deals; a p under 0.001 would be a fault")
    for name, ends in small.items():
        full = _all_deals(ends)
        idx = {d: i for i, d in enumerate(full)}
        assert _key(ends) in idx
        m = min(400 * len(full), 40000)
        line = f"   {name}: {len(full)} valid deals;"
        # the rejection path, one call
        got = Counter(idx[_key(d)] for d in S._deals(ends, m, random.Random(1)))
        line += f" shuffles: chi-square p {_chi(got, m, len(full))[1]:.3f};"
        # the swap path, one deal per call, each call starts from the deal as given
        with ProcessPoolExecutor(procs) as ex:
            res = list(ex.map(_swap_call, [(ends, s, 0, 5, 1) for s in range(m)], chunksize=500))
        got = Counter(idx[r[0]] for r in res)
        line += f" swaps, first deal of {m} calls: p {_chi(got, m, len(full))[1]:.3f};"
        # one long call on the swap path (deals of one call are not independent, so the share of each deal is compared)
        long = Counter(idx[_key(d)] for d in S._deals(ends, 5 * m, random.Random(2), tries=0))
        line += (f" swaps, one call of {5 * m}: {len(long)} of {len(full)} deals seen, share of a deal {min(long.values()) / (5 * m) * len(full):.2f} "
                 f"to {max(long.values()) / (5 * m) * len(full):.2f} of 1/{len(full)};")
        # the mixed case: one shuffle is tried per deal, so the switch to swaps comes after a few deals
        with ProcessPoolExecutor(procs) as ex:
            res = list(ex.map(_swap_call, [(ends, s, 1, 5, 8) for s in range(m)], chunksize=500))
        ps = [_chi(Counter(idx[r[j]] for r in res), m, len(full))[1] for j in (0, 1, 3, 7)]
        line += " mixed (1 shuffle tried), deals 1, 2, 4 and 8 of a call: p " + ", ".join(f"{p:.3f}" for p in ps)
        print(line)
    # cases where shuffling finds nothing: no stop, time, and has the chain left the deal it starts from?
    five = sorted(S.FIVE)
    rng = random.Random(5)
    others = [["NA", "TA"], ["JA", "NE", "TA"], ["RA", "NA"], ["TE", "SI"], ["DA", "RE", "TI"], ["MA", "RO"]]
    hard = {"9 stems with all five endings (one valid deal for them alone)": [five[:] for _ in range(9)] + others,
            "10 stems with 4 of the five": [sorted(rng.sample(five, 4)) for _ in range(10)] + others,
            "16 stems with 3 of the five": [sorted(rng.sample(five, 3)) for _ in range(16)] + others,
            "12 stems with 3 of the five": [sorted(rng.sample(five, 3)) for _ in range(12)] + others,
            "8 stems with 3 of the five": [sorted(rng.sample(five, 3)) for _ in range(8)] + others,
            "40 stems with 4 of the five": [sorted(rng.sample(five, 4)) for _ in range(40)] + others,
            "one stem": [["RA", "RE"]], "two stems that share both endings": [["RA", "RE"], ["RA", "RE"]]}
    print("where shuffles find few valid deals or none: 5,000 deals as in the run")
    for name, ends in hard.items():
        t = time.time()
        deals = S._deals(ends, 5000, random.Random(3))
        dt = time.time() - t
        ok = all(len(set(e)) == len(e) for d in deals for e in d) and all(
            Counter(x for e in d for x in e) == Counter(x for e in ends for x in e) and [len(e) for e in d] == [len(e) for e in ends] for d in deals)
        obs = _inside(ends)
        null = [_inside(d) for d in deals]
        line = (f"   {name}: {len(deals)} deals in {dt:.1f} s, all valid: {ok}; pairs inside the set {obs}, null mean {S.mean(null):.2f}, "
                f"p {S.mc_p(obs, null):.4f}; different deals {len({_key(d) for d in deals})}")
        # the first deal of the swap path against a deal after 400 sweeps, and against shuffles where they can be had
        with ProcessPoolExecutor(procs) as ex:
            first = [_inside(r[0]) for r in ex.map(_swap_call, [(ends, s, 0, 5, 1) for s in range(2000)], chunksize=100)]
            late = [_inside(r[0]) for r in ex.map(_swap_call, [(ends, s, 0, 300, 1) for s in range(400)], chunksize=20)]
        line += (f"; mean of the first swap deal {S.mean(first):.2f} (se {_se(first):.2f}), of a deal after 300 sweeps {S.mean(late):.2f} (se {_se(late):.2f})"
                 f"; share at or above the count: {S.mean([x >= obs for x in first]):.4f} and {S.mean([x >= obs for x in late]):.4f}")
        print(line)
    for name in ("12 stems with 3 of the five", "8 stems with 3 of the five"):
        ends = hard[name]
        sh = [_inside(d) for d in S._deals(ends, 3000, random.Random(7), tries=10 ** 7)]
        sw = [_inside(d) for d in S._deals(ends, 3000, random.Random(7), tries=0)]
        print(f"   {name}: 3,000 deals by shuffles only: mean {S.mean(sh):.2f} (se {_se(sh):.2f}), share at or above the count {S.mean([x >= _inside(ends) for x in sh]):.4f}; "
              f"by swaps only: mean {S.mean(sw):.2f}, share {S.mean([x >= _inside(ends) for x in sw]):.4f}")
    # through the test itself: the planted parts of the first pass that stopped the old script
    op = C.load("open")
    o, l = S.split(op, 1)
    prng = random.Random(3)
    for k, m in ((2, 2), (8, 3), (12, 3), (16, 3), (10, 4), (9, 5)):
        plant = [E.E_rec(900 + i, [E.W("QA", f"Z{'AEIOU'[i % 5]}", f"Q{'AEIOU'[i // 5 % 5]}", e) for e in prng.sample(five, m)]) for i in range(k)]
        t = time.time()
        c = S.Ctx(o, l + plant, 1.0, 1)
        r = L.FNS["H0043"](c)
        print(f"   part 1 with {k} planted stems of {m} of the five endings, full scale: stems {r['size']}, pairs inside the set {r['stat']}, "
              f"null mean {r['exp']:.2f}, p {r['p']:.4f}, {S.verdict(r)}, {time.time() - t:.1f} s")
    lb = C.load("lb")
    t = time.time()
    c = S.Ctx([], lab.lb_cut(lb, 1, target=3000), 1.0, 1)
    r = L.FNS["H0043"](c)
    print(f"   Linear B, 3000 words as unseen part against nothing: stems {r['size']}, pairs {r['stat']}, null mean {r['exp']:.2f}, p {r['p']:.4f}, "
          f"{S.verdict(r)}, {time.time() - t:.1f} s")


def part_dealsrep(procs):
    """The swap path again with other seeds: is its first deal uniform, and does it agree with shuffles on a hard case?"""
    cases = {"4 stems, 2 to 3 endings": [["RA", "RE", "RO"], ["RA", "RE"], ["TE", "TI"], ["NA", "RA", "TI"]],
             "5 stems, one ending on four": [["RA", "RE"], ["RA", "RO"], ["RA", "TE"], ["RA", "TI", "NA"], ["RE", "TE", "TI"]]}
    for name, ends in cases.items():
        full = _all_deals(ends)
        idx = {d: i for i, d in enumerate(full)}
        m, ps, pool = 40000, [], Counter()
        for rep_ in range(1, 6):
            with ProcessPoolExecutor(procs) as ex:
                res = list(ex.map(_swap_call, [(ends, f"r{rep_}:{s}", 0, 5, 1) for s in range(m)], chunksize=1000))
            got = Counter(idx[r[0]] for r in res)
            pool.update(got)
            ps.append(_chi(got, m, len(full))[1])
        print(f"   {name}: {len(full)} valid deals; first deal of the swap path, 5 runs of {m} calls with new seeds: chi-square p "
              + ", ".join(f"{x:.3f}" for x in ps) + f"; all {5 * m} calls together: p {_chi(pool, 5 * m, len(full))[1]:.3f}")
        with ProcessPoolExecutor(procs) as ex:
            res = list(ex.map(_swap_call, [(ends, f"m:{s}", 1, 5, 2) for s in range(5 * m)], chunksize=1000))
        print(f"      mixed (1 shuffle tried), {5 * m} calls: deal 1 p {_chi(Counter(idx[r[0]] for r in res), 5 * m, len(full))[1]:.3f}, "
              f"deal 2 p {_chi(Counter(idx[r[1]] for r in res), 5 * m, len(full))[1]:.3f}")
    five = sorted(S.FIVE)
    rng = random.Random(5)
    others = [["NA", "TA"], ["JA", "NE", "TA"], ["RA", "NA"], ["TE", "SI"], ["DA", "RE", "TI"], ["MA", "RO"]]
    for _ in range(26):  # the same draws as part_deals, to reach its case of 8 stems
        last = sorted(rng.sample(five, 4 if _ < 10 else 3))
    rng = random.Random(5)
    [rng.sample(five, 4) for _ in range(10)], [rng.sample(five, 3) for _ in range(28)]
    ends = [sorted(rng.sample(five, 3)) for _ in range(8)] + others
    obs = _inside(ends)
    sh = [_inside(d) for d in S._deals(ends, 30000, random.Random(11), tries=10 ** 7)]
    with ProcessPoolExecutor(procs) as ex:
        first = [_inside(r[0]) for r in ex.map(_swap_call, [(ends, f"h:{s}", 0, 5, 1) for s in range(30000)], chunksize=1000)]
    run = [_inside(d) for d in S._deals(ends, 30000, random.Random(12), tries=0)]
    print(f"   8 stems with 3 of the five and 6 others, pairs inside the set {obs}: 30,000 deals each. Shuffles: mean {S.mean(sh):.3f} (se {_se(sh):.3f}), "
          f"at or above {obs}: {sum(x >= obs for x in sh)}, at or above {obs - 4}: {sum(x >= obs - 4 for x in sh)}. First deal of the swap path: mean {S.mean(first):.3f} "
          f"(se {_se(first):.3f}), {sum(x >= obs for x in first)} and {sum(x >= obs - 4 for x in first)}. One call of the swap path: mean {S.mean(run):.3f}, "
          f"{sum(x >= obs for x in run)} and {sum(x >= obs - 4 for x in run)}")


def _se(xs):
    m = S.mean(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) ** 0.5 if len(xs) > 1 else 0.0


# ---- H0040 ----------------------------------------------------------------------------------

def t_rename(recs, rng, glyphs):
    """Fraction signs renamed by a random permutation, in compounds only."""
    perm = dict(zip(glyphs, rng.sample(glyphs, len(glyphs))))
    return [dict(r, tokens=[dict(t, g="".join(perm.get(ch, ch) for ch in t["g"])) if t["t"] == "F" and len(t.get("g") or "") >= 2 else t
                            for t in r["tokens"]]) for r in recs]


def _brute40(o, ll):
    """p of H0040 by going through every way to turn the kinds."""
    order = Counter(S._fractions(o)[0])
    kinds = defaultdict(lambda: [0, 0])
    for x, y in S._fractions(ll)[0]:
        if order[(x, y)] != order[(y, x)]:
            kinds[tuple(sorted((x, y)))][order[(x, y)] < order[(y, x)]] += 1
    ks = list(kinds.values())
    good = sum(a for a, _ in ks)
    hit = sum(sum(k[c] for k, c in zip(ks, coins)) >= good for coins in product((0, 1), repeat=len(ks)))
    return hit / 2 ** len(ks), len(ks), sum(a > b for a, b in ks), sum(a < b for a, b in ks)


def _h40_job(seed):
    op = C.load("open")
    o, l = S.split(op, seed)
    glyphs = sorted({ch for r in op for t in r["tokens"] if t["t"] == "F" for ch in (t.get("g") or "")})
    out = {}
    for name in ("nothing changed", "every compound turned on its own", "every kind of compound turned as one",
                 "every compound turned", "fraction signs renamed at random"):
        rng = random.Random(f"p2:h40:{name}:{seed}")
        if name == "nothing changed":
            ll = l
        elif name == "every compound turned on its own":
            ll = L.t_fracflip(l, rng, "token")
        elif name == "every kind of compound turned as one":
            ll = L.t_fracflip(l, rng, "kind")
        elif name == "every compound turned":
            ll = [dict(r, tokens=[dict(t, g=t["g"][::-1]) if t["t"] == "F" and len(t.get("g") or "") >= 2 else t for t in r["tokens"]]) for r in l]
        else:
            ll = t_rename(l, rng, glyphs)
        c = S.Ctx([], [], 0.01, 1)
        c.open, c.lock = o, ll
        r = L.FNS["H0040"](c)
        bp, nk, maj, mino = _brute40(o, ll)
        out[name] = (r["size"], bool(r["passed"]), S.verdict(r), r["p"], bp, nk, maj, mino)
    return out


def part_h0040(n, procs):
    op = C.load("open")
    c = S.Ctx(op, op, 0.01, 1)
    r = L.FNS["H0040"](c)
    print(f"open split on both sides: kinds {r['size']}, pairs in the open order {r['stat']}, expected {r['exp']:.1f}, p {r['p']:.2e}; {r['extra'][0]}")
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h40_job, range(1, n + 1), chunksize=50))
    for name in res[0]:
        col = [x[name] for x in res]
        big = [x for x in col if x[0] >= 5]
        ps = sum(x[1] for x in col)
        print(f"{n} parts, {name}: PASS {ps} ({ps / n:.4f}); parts with 5+ kinds {len(big)}, PASS {sum(x[1] for x in big)} "
              f"({sum(x[1] for x in big) / max(1, len(big)):.3f}); PASS with a kind that is not mostly in the open order: "
              f"{sum(x[1] and x[7] > 0 for x in col)}; FAIL {sum(x[2] == 'FAIL' for x in col)}; kinds per part {min(x[0] for x in col)} to {max(x[0] for x in col)}; "
              f"largest difference of p to the count over all coins {max(abs(x[3] - x[4]) for x in col):.1e}; size differs from the kinds counted here in {sum(x[0] != x[5] for x in col)}")


def _turn_by(recs, rng, key):
    """All compounds of one document, or of one site, turned round together with probability one half."""
    coin = {}
    out = []
    for r in recs:
        if r[key] not in coin:
            coin[r[key]] = rng.random() < 0.5
        flip = coin[r[key]]
        out.append(dict(r, tokens=[dict(t, g=t["g"][::-1]) if flip and t["t"] == "F" and len(t.get("g") or "") >= 2 else t
                                   for t in r["tokens"]]))
    return out


def _h40doc_job(seed):
    o, l = S.split(C.load("open"), seed)
    order = Counter(S._fractions(o)[0])
    docs, kinds_of = set(), defaultdict(set)
    for r in l:
        for x, y in S._fractions([r])[0]:
            if order[(x, y)] != order[(y, x)]:
                docs.add(r["doc"])
                kinds_of[r["doc"]].add(tuple(sorted((x, y))))
    out = {"docs": len(docs), "most": max((len(v) for v in kinds_of.values()), default=0)}
    for name, key in (("nothing changed", None), ("all compounds of a document turned as one", "doc"), ("all compounds of a site turned as one", "site")):
        ll = _turn_by(l, random.Random(f"p2:h40d:{name}:{seed}"), key) if key else l
        c = S.Ctx([], [], 0.01, 1)
        c.open, c.lock = o, ll
        r = L.FNS["H0040"](c)
        out[name] = (r["size"], bool(r["passed"]), r["p"])
    return out


def part_h0040doc(n, procs):
    """The kinds are not independent when one document, or one site, holds several of them."""
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h40doc_job, range(1, n + 1), chunksize=50))
    big = [x for x in res if x["nothing changed"][0] >= 5]
    print(f"{n} parts; {len(big)} with 5+ kinds as they stand. In these: documents that hold the counted pairs "
          f"{min(x['docs'] for x in big)} to {max(x['docs'] for x in big)} (median {sorted(x['docs'] for x in big)[len(big) // 2]}); "
          f"most kinds in one document {min(x['most'] for x in big)} to {max(x['most'] for x in big)} "
          f"(median {sorted(x['most'] for x in big)[len(big) // 2]}); parts where one document holds 2+ of the kinds: {sum(x['most'] >= 2 for x in big)}")
    for name in ("nothing changed", "all compounds of a document turned as one", "all compounds of a site turned as one"):
        col = [x[name] for x in res]
        can = [x for x in col if x[0] >= 5]
        ps = sum(x[1] for x in col)
        lo, hi = _wilson(sum(x[1] for x in can), len(can))
        print(f"   {name}: PASS {ps} of {n} ({ps / n:.4f}); parts with 5+ kinds {len(can)}, PASS {sum(x[1] for x in can)} "
              f"({sum(x[1] for x in can) / max(1, len(can)):.3f}, 95 percent interval {lo:.3f} to {hi:.3f})")


def _wilson(k, n, z=1.96):
    if not n:
        return 0.0, 1.0
    ph = k / n
    d = 1 + z * z / n
    mid = (ph + z * z / (2 * n)) / d
    half = z * ((ph * (1 - ph) / n + z * z / (4 * n * n)) ** 0.5) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def part_print53(n, procs):
    """How often the printed 4 decimals of the word-place p of H0053 do not show the side of 0.05 that below() takes."""
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h53_job, range(1, n + 1), chunksize=20))
    for name, _ in CASES53[:3]:
        col = [x[name] for x in res]
        reg = [x for x in col if x[1]]
        wrong = [x for x in reg if S.below(x[2]) != (x[3] < 0.05 - 1e-12)]
        at = [x for x in reg if f"{x[3]:.4f}" == "0.0500"]
        exact = [x for x in at if abs(x[2] - 0.05) < 1e-9]
        print(f"   {name}: registered PASS {len(reg)}; word-place p printed as 0.0500 in {len(at)} of them ({len(exact)} are 0.05 to nine decimals); "
              f"printed side differs from below() in {len(wrong)}" + (f" (true values {sorted(round(x[2], 6) for x in wrong)})" if wrong else ""))


# ---- rule 1: the two tests that can rise, on Linear B at the size of the locked set ----------

def _lbsize_job(seed):
    lb = C.load("lb")
    cut = lab.lb_cut(lb, seed)
    ids = {r["id"] for r in cut}
    rest3 = set(lab.word_types([r for r in lb if r["id"] not in ids], min_len=3))
    o, l = S.split(cut, seed)
    out = {}
    # H0033: the Linear B list is the rest of Linear B, so a word of the cut has no exact match there by being itself
    for name, oo, ll in (("fifth", o, l), ("whole", [], cut)):
        S._LB.clear()
        S._LB[3] = rest3
        c = S.Ctx(oo, ll, 0.2, 1)
        r = L.FNS["H0033"](c)
        out[f"H0033 {name}"] = (r["size"], r["stat"], r["exp"], r["p"], S.verdict(r))
    # H0042: PE-MO, the word the registered control found before the grain sign, takes the name SA-RA2
    def ren(recs):
        return [dict(r, tokens=[dict(t, signs=["SA", "RA2"]) if t["t"] == "W" and t["signs"] == ["PE", "MO"] else t for t in r["tokens"]]) for r in recs]
    for name, oo, ll in (("fifth", o, l), ("whole", [], cut)):
        c = S.Ctx(ren(oo), ren(ll), 0.2, 1)
        r = L.FNS["H0042"](c)
        out[f"H0042 {name}"] = (r["size"], r["stat"], r["exp"], r["p"], S.verdict(r))
    return out


def part_lbsize(n, procs):
    """Known answers on Linear B: a cut of Linear A size, and its fifth split off as the locked set is."""
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_lbsize_job, range(1, n + 1), chunksize=2))
    for key in res[0]:
        col = [x[key] for x in res]
        v = Counter(x[4] for x in col)
        sizes = sorted(x[0] for x in col)
        print(f"   {key}: {n} cuts; size {sizes[0]} to {sizes[-1]} (median {sizes[len(sizes) // 2]}); count, mean {S.mean([x[1] for x in col]):.2f} against "
              f"{S.mean([x[2] for x in col]):.2f} expected; p under 0.05 in {sum(S.below(x[3]) for x in col)}; PASS {v['PASS']}, FAIL {v['FAIL']}, "
              f"NO VERDICT {v['NO VERDICT']}; cuts with 2+ hits {sum(x[1] >= 2 for x in col)}")


# ---- one hit ---------------------------------------------------------------------------------

def part_hits():
    Wd, Lg, rec = E.W, E.Lg, E.rec
    filler = [Wd("QA", f"Q{i}") for i in range(24)]

    def show(key, label, lock, open_=()):
        c = S.Ctx(list(open_), lock, 1.0, 1)
        r = L.FNS[key](c)
        print(f"   {key} {label}: size {r['size']}, count {r['stat']}, p {r['p']:.4f}, {S.verdict(r)}")

    print("H0042 and H0033 with one hit and with two:")
    one = rec(1, filler + [Wd("SA", "RA2"), Lg("GRA")])
    show("H0042", "one text of 25 words, SA-RA2 before the only goods sign", [one])
    show("H0042", "two such texts", [one, rec(2, filler + [Wd("SA", "RA2"), Lg("GRA")])])
    lbw = sorted(w for w in S.lb_types(3) if lab.cv(w[-1]) and lab.cv(w[-1])[0])
    from names_common import twins
    made, used = [], set()
    for w in lbw:
        for v in "AEIOU":
            t = w[:-1] + (lab.cv(w[-1])[0] + v,)
            if t != w and t not in S.lb_types(3) and w in twins(t) and t[:-1] not in used:
                made.append(t)
                used.add(t[:-1])
                break
        if len(made) == 2:
            break
    noise = [Wd("QA", f"Q{i}", f"X{i}") for i in range(80)]
    show("H0033", "one new word with a Linear B twin among 80 words of unknown signs", [rec(3, [Wd(*made[0])] + noise)])
    show("H0033", "two such words", [rec(4, [Wd(*made[0]), Wd(*made[1])] + noise)])
    print("tests that pass on one hit (rule 5 of the plan names H0010 and H0054):")
    show("H0028", "one text of 24 words with KU-RO last", [rec(5, filler[:23] + [Wd("KU", "RO")])])
    grid = [("PA", "TA"), ("TA", "KA"), ("KA", "SA"), ("SA", "NA"), ("NA", "MA"), ("MA", "RA"), ("RA", "DA"), ("DA", "PA")]
    plain_words = [Wd(a, b, f"Q{i}") for i, (a, b) in enumerate(grid * 20)]
    wwords = [Wd("PA", "WA", "Q900"), Wd("TA", "WE", "Q901"), Wd("KA", "WI", "Q902"), Wd("SA", "WA", "Q903"), Wd("KU", "WA", "Q904")]
    show("H0044", "five W signs, one after the only U sign, 165 pairs", [rec(6, plain_words + wwords)])
    singles = [x for i in range(130) for x in (Wd(f"Q{i}"), Wd("QA", f"Q{i}"))]
    te = [Wd("TE"), Wd("QA", "QE")] * 4 + [Wd("I"), Lg("GRA")]
    r53 = rec(7, singles + te)
    show("H0053", "five uses of I and TE, one before the only goods sign that follows a single sign", [r53])
    c = S.Ctx([], [r53], 1.0, 1)
    for x in L.FNS["H0053"](c)["extra"][1:3]:
        print("      " + x)


# ---- smaller checks -------------------------------------------------------------------------

def part_needboot(plan_dump, n=2000):
    """How firm is the output of need_from? The 400 parts drawn again with replacement."""
    rows = json.loads(Path(plan_dump).read_text(encoding="utf-8"))
    keys = [k for k, _, _, _ in S.TESTS]
    rng = random.Random(1)
    print(f"need_from on {n} resamples of the {len(rows)} parts (drawn with replacement): the size it gives, and how often")
    for key in ("H0028", "H0013", "H0005a", "H0005b", "H0006", "H0007", "H0024"):
        j = keys.index(key)
        got = Counter()
        for _ in range(n):
            samp = [rows[rng.randrange(len(rows))] for _ in range(len(rows))]
            got[S.need_from([r[j] for r in samp]) or "never"] += 1
        nums = sorted(k for k in got if k != "never")
        print(f"   {key}: rule on the {len(rows)} parts {S.need_from([r[j] for r in rows]) or 'never'}, in force "
              f"{S.NEED[key] if S.NEED[key] < S.INF else 'never'}; resamples: " + ", ".join(f"{k}: {v / n:.2f}" for k, v in got.most_common(6))
              + f"; range {nums[0] if nums else '-'} to {nums[-1] if nums else '-'}")
    # the two numbers of the rule set to their neighbours (exact fractions, so a share of exactly 4 in 5 is not a rounding matter)
    from fractions import Fraction

    def need(col, share, least):
        by = defaultdict(list)
        for _, size, _, v in col:
            by[size].append(v == "PASS")
        best = None
        for size in sorted(by, reverse=True):
            if Fraction(sum(by[size]), len(by[size])) < share:
                break
            best = size
        return None if best is None or sum(len(v) for x, v in by.items() if x >= best) < least else best

    same = all(need([r[j] for r in rows], Fraction(4, 5), 20) == S.need_from([r[j] for r in rows]) for j in range(len(keys)))
    print(f"the rule with exact fractions gives the sizes of need_from for all {len(keys)} tests: {same}")
    print("the rule with other numbers (share of PASS asked at every single size; parts asked at or above the size):")
    for key in ("H0028", "H0013", "H0005a", "H0005b", "H0006", "H0007", "H0024"):
        j = keys.index(key)
        col = [r[j] for r in rows]
        print(f"   {key}: " + "; ".join(f"{sh} and {least}: {need(col, Fraction(sh), least) or 'never'}"
                                      for sh, least in (("0.7", 20), ("0.75", 20), ("0.8", 10), ("0.8", 20), ("0.8", 40), ("0.85", 20), ("0.9", 20))))
    for key in ("H0028", "H0005a", "H0005b", "H0006", "H0007", "H0024"):
        j = keys.index(key)
        by = defaultdict(list)
        for r in rows:
            by[r[j][1]].append(r[j][3] == "PASS")
        m = S.NEED[key]
        print(f"   {key}, parts and share of PASS at the single sizes {m - 3} to {m + 3}: "
              + "; ".join(f"{x}: {len(by[x])} parts {S.mean(by[x]):.2f}" for x in range(m - 3, m + 4) if x in by))


def part_planted():
    """The null of H0043 on planted parts: as in the run, by shuffles only and by swaps only. Slow: about 4 minutes."""
    o, l = S.split(C.load("open"), 1)
    five = sorted(S.FIVE)
    prng = random.Random(3)
    for k, m in ((2, 2), (8, 3), (12, 3), (16, 3)):
        plant = [E.E_rec(900 + i, [E.W("QA", f"Z{'AEIOU'[i % 5]}", f"Q{'AEIOU'[i // 5 % 5]}", e) for e in prng.sample(five, m)]) for i in range(k)]
        c = S.Ctx(o, l + plant, 1.0, 1)
        by = defaultdict(set)
        for w in c.open3 | {w for w in c.lock2 if len(w) >= 3}:
            by[w[:-1]].add(w[-1])
        stems = sorted(x for x, e in by.items() if len(e) >= 2 and x not in S.SIX and any(x + (y,) not in c.open3 for y in e))
        ends = [sorted(by[x]) for x in stems]
        obs = _inside(ends)
        rng = random.Random(9)
        pool, sizes, ok = [x for e in ends for x in e], [len(e) for e in ends], 0
        for _ in range(100000):
            rng.shuffle(pool)
            i, good = 0, True
            for z in sizes:
                if len(set(pool[i:i + z])) != z:
                    good = False
                    break
                i += z
            ok += good
        res = []
        for name, tries in (("as in the run", 1000), ("shuffles only", 10 ** 8), ("swaps only", 0)):
            null = [_inside(d) for d in S._deals(ends, 5000, random.Random(21), tries=tries)]
            res.append(f"{name}: null mean {S.mean(null):.2f}, p {S.mc_p(obs, null):.4f}")
        print(f"   part 1 with {k} planted stems of {m} endings: stems {len(stems)}, pairs inside the set {obs}, "
              f"share of shuffles that are valid {ok / 100000:.5f}; " + "; ".join(res))


def part_audit():
    """Things a script can decide about the run and the build without the locked texts."""
    import ast
    import hashlib
    import sysconfig
    import lock
    plan = (C.ROOT / "locked" / "scoring.md").read_text(encoding="utf-8")
    hs = re.findall(r"\b[0-9a-f]{64}\b", plan)
    real = {x: hashlib.sha256((C.CORPUS_DIR / f"{x}.json").read_bytes()).hexdigest() for x in S.PINNED}
    print(f"hashes in the plan: {len(hs)}; equal to PINNED of the script: {hs == [S.PINNED['open'], S.PINNED['lb']]}; PINNED equal to the files on disk: {real == S.PINNED}")
    ids = [x for x in (C.ROOT / "locked" / "ids.txt").read_text(encoding="utf-8").split("\n") if x]
    op = C.load("open")
    print(f"locked/ids.txt: {len(ids)} ids, {len(set(ids))} different, with white space {sum(x != x.strip() for x in ids)}, in the open split "
          f"{len(set(ids) & {r['id'] for r in op})}; tools/lock.py says locked for all of them: {all(lock.is_locked(x) for x in ids)}, "
          f"for an open record: {sum(lock.is_locked(r['id']) for r in op)}")
    a = {r["id"] for r in op if r["site"] != S.HT}
    b = {r["id"] for r in op if not r["id"].startswith("HT")}
    print(f"H0054 on the open split: records not from Haghia Triada {len(a)}, ids that do not begin with HT {len(b)}, the same records: {a == b}")
    # the rebuild check of main_locked compares json.dumps(sort_keys=True) of built records with that of the loaded file
    raw = (C.CORPUS_DIR / "open.json").read_text(encoding="utf-8")
    d = json.loads(raw)
    keys = set()

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                keys.add(k)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d["records"])
    odd = sorted(k for k in keys if not k.isidentifier() or k in ("true", "false", "null"))
    print(f"data/corpus/open.json: writing the loaded records again as the build does gives the bytes of the file: "
          f"{json.dumps({'meta': d['meta'], 'records': d['records']}, ensure_ascii=False) == raw}; {len(keys)} different dict keys, "
          f"of them not plain names (their order could change between a built and a loaded record): {odd}")
    # what a run loads, and where these modules print, stop or raise
    with ProcessPoolExecutor(1) as ex:
        mods, other, ver = ex.submit(_loaded).result()
    print(f"python {ver}; modules of tools/ loaded by a run: {', '.join(Path(m).name for m in mods)}; from site-packages: {', '.join(other) or 'none'}")
    for m in mods:
        tree = ast.parse(Path(m).read_text(encoding="utf-8"))
        parent = {ch: node for node in ast.walk(tree) for ch in ast.iter_child_nodes(node)}

        def fn_of(x):
            while x in parent:
                x = parent[x]
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    return x.name
            return "<module>"
        hits = defaultdict(list)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
                base = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
                if name in ("print", "pprint") or (base, name) in (("sys", "exit"), ("warnings", "warn")) or base == "logging" or \
                        (name == "write" and base in ("stdout", "stderr")):
                    hits[fn_of(node)].append(f"{name} {node.lineno}")
            elif isinstance(node, ast.Raise) and node.exc is not None:
                hits[fn_of(node)].append(f"raise {node.lineno}")
            elif isinstance(node, ast.Assert):
                hits[fn_of(node)].append(f"assert {node.lineno}")
        print(f"   {Path(m).name}: " + ("; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(hits.items())) or "nothing"))


def _loaded():
    o, l = S.split(C.load("open"), 1)
    S.run(o, l, 0.01, 1)
    root = str((C.ROOT / "tools").resolve())
    mods = sorted({str(Path(m.__file__).resolve()) for m in list(sys.modules.values())
                   if getattr(m, "__file__", None) and str(Path(m.__file__).resolve()).startswith(root) and "adversary" not in str(m.__file__)})
    other = sorted({m.__name__.split(".")[0] for m in list(sys.modules.values()) if getattr(m, "__file__", None) and "site-packages" in str(m.__file__)})
    return mods, other, sys.version.split()[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--procs", type=int, default=7)
    ap.add_argument("--plan-dump", default="out/locked/power-400-final.json")
    ap.add_argument("--my-dump", default="out/adversary/b7/pass2/power-400-mine.json")
    ap.add_argument("--old-dump", default="out/locked/power-400.json")
    a = ap.parse_args()
    if a.part == "h0053":
        part_h0053(a.n, a.procs)
    elif a.part == "sizes":
        part_sizes(a.plan_dump, a.my_dump, a.old_dump)
    elif a.part == "deals":
        part_deals(a.procs)
    elif a.part == "dealsrep":
        part_dealsrep(a.procs)
    elif a.part == "h0053b":
        part_h0053b(a.n, a.procs)
    elif a.part == "lbsize":
        part_lbsize(a.n, a.procs)
    elif a.part == "h0040doc":
        part_h0040doc(a.n, a.procs)
    elif a.part == "print53":
        part_print53(a.n, a.procs)
    elif a.part == "h0040":
        part_h0040(a.n, a.procs)
    elif a.part == "hits":
        part_hits()
    elif a.part == "needboot":
        part_needboot(a.plan_dump)
    elif a.part == "planted":
        part_planted()
    elif a.part == "audit":
        part_audit()
    else:
        sys.exit("--part takes h0053, h0053b, print53, sizes, needboot, deals, dealsrep, planted, h0040, h0040doc, hits, lbsize, audit")


if __name__ == "__main__":
    main()

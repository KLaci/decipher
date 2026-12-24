"""The one scoring of the surviving hypotheses on the locked documents (docs/protocol.md).

Every test, its null and its pass line are fixed in locked/scoring.md, pushed before the run.
Prints counts, expected values and p values only: no word, id or text of a locked document.
A "new" word type is a clean word type of the locked documents that the open split does not hold.

  --data locked        the run itself. Reads locked/texts/locked.json (tools/build_corpus.py --locked),
                       writes ledger/reports/locked-score.txt and refuses to run when that file exists.
                       The file is created before the first test. If the run stops, it prints the
                       kind of error and its place in the code, never the message, and the file stays.
  --data split:<seed>  plumbing: a random part of the open split, by document and of the size of the
                       locked set, stands in for the locked documents, and the rest for the open split
  --power <n>          pass rate of every test over n such parts. The claims were found on these
                       texts, so this is an upper bound of the power of the real run.

Usage: .venv/bin/python -I tools/score_locked.py --data split:1 [--scale 1.0] [--seed 1]
       .venv/bin/python -I tools/score_locked.py --power 400 [--scale 0.25] [--procs 6] [--dump FILE]
"""
import argparse
import hashlib
import json
import math
import random
import subprocess
import sys
import traceback
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acct_columns as AC  # noqa: E402
import acct_common as A  # noqa: E402
import acct_totals as AT  # noqa: E402
import corpus as C  # noqa: E402
import formula as FO  # noqa: E402
import lab  # noqa: E402
import series_shift as SH  # noqa: E402
import stem_share as SS  # noqa: E402
from names_common import twins  # noqa: E402

LOCKED_FILE = C.ROOT / "locked" / "texts" / "locked.json"
REPORT = C.ROOT / "ledger" / "reports" / "locked-score.txt"
FRAC = 328 / 1391  # locked records over open records
ALPHA = 0.05
# the two built files that the run reads beside the locked records; neither is in git
PINNED = {"open": "4821521e300be3f1e3762d88a3947fc48c768d6d4b39a1e2b82ac6a5a6fa555c",
          "lb": "0a59a7d583d4c91dcd2974d671432c3d8237fcb907e74d690015d213868206b6"}
TOTAL = ("KU", "RO")
HT = "Haghia Triada"
INF = math.inf

# A miss of a claim that is not a lead counts as a failed replication only at this size or above
# (unit: the "size" line of the test). The sizes are those of need_from() on the --power run of
# locked/scoring.md, but H0024, where the rule gives 5 and 8 is set, so that one pair out of
# order cannot fail it. INF: a miss on a fifth of the corpus says nothing. The leads carry their
# own registered kill conditions.
NEED = {"H0001": INF, "H0005a": 7, "H0005b": 14, "H0006": 31, "H0007": 10, "H0010": INF,
        "H0013": INF, "H0014": INF, "H0024": 8, "H0028": 8, "H0033": INF, "H0039": INF,
        "H0040": INF, "H0042": INF}

TESTS = []
_LB = {}


def test(key, family, title):
    def deco(fn):
        TESTS.append((key, family, title, fn))
        return fn
    return deco


def lb_types(min_len):
    if min_len not in _LB:
        _LB[min_len] = set(lab.word_types(C.load("lb"), min_len=min_len))
    return _LB[min_len]


class Ctx:
    def __init__(self, open_recs, lock_recs, scale=1.0, seed=1):
        self.open, self.lock, self.scale, self.seed = open_recs, lock_recs, scale, seed
        self.open2 = set(lab.word_types(open_recs, min_len=2))
        self.open3 = {w for w in self.open2 if len(w) >= 3}
        self.lock2 = set(lab.word_types(lock_recs, min_len=2))
        self.new2 = sorted(self.lock2 - self.open2)
        self.new3 = [w for w in self.new2 if len(w) >= 3]
        self.cache = {}

    def perms(self, n):
        return max(200, int(n * self.scale))

    def rng(self, key):
        return random.Random(f"{self.seed}:{key}")


# ---- exact tails and shared pieces -----------------------------------------------------------

def conv_tail(pmfs, k):
    """P(X >= k) for a sum of independent variables given by their pmfs on 0, 1, 2, ..."""
    dist = [1.0]
    for pm in pmfs:
        nxt = [0.0] * (len(dist) + len(pm) - 1)
        for i, d in enumerate(dist):
            for j, q in enumerate(pm):
                nxt[i + j] += d * q
        dist = nxt
    return min(1.0, sum(dist[k:]))


def pb_tail(ps, k):
    return conv_tail([[1 - p, p] for p in ps], k)


def hyper_pmf(x, n_all, n_marked, n_drawn):
    return math.comb(n_marked, x) * math.comb(n_all - n_marked, n_drawn - x) / math.comb(n_all, n_drawn)


def hyper_sf(k, n_all, n_marked, n_drawn):
    """P(X >= k): n_drawn of n_all drawn without replacement, n_marked of them marked."""
    return min(1.0, sum(hyper_pmf(x, n_all, n_marked, n_drawn) for x in range(k, min(n_marked, n_drawn) + 1)))


def binom_tail(k, n):
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def below(p):
    """p below 0.05; a tail that is exactly 1/20 can come out a hair under it in floating point."""
    return p < ALPHA - 1e-12


def mc_p(obs, null):
    return (1 + sum(x >= obs for x in null)) / (1 + len(null))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def word_slots(r, min_len):
    """Clean words of min_len or more signs, each with the flag "the next token, dividers and line
    breaks aside, is a logogram" (as tools/word_before.py)."""
    toks, out = r["tokens"], []
    for i, t in enumerate(toks):
        if t["t"] != "W" or not t["clean"] or len(t["signs"]) < min_len:
            continue
        j = i + 1
        while j < len(toks) and toks[j]["t"] in ("D", "B"):
            j += 1
        out.append((tuple(t["signs"]), j < len(toks) and toks[j]["t"] == "L"))
    return out


def acct_docs(records):
    """Documents as entry lists (acct_common). Goods signs get a prefix, so that the label of a goods
    sign never equals that of a single sign: the tests were registered on anonymised signs, where
    the two have separate ids."""
    recs = [dict(r, tokens=[dict(t, v="L:" + t["v"]) if t["t"] == "L" else t for t in r["tokens"]]) for r in records]
    return A.documents(recs, TOTAL)


def nonsense(types, rng, taboo=(), sweeps=8):
    """stem_share.nonsense with one addition: a word of the taboo set is never produced."""
    words = [list(w) for w in types]
    seen = {tuple(w) for w in words} | set(taboo)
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
        if i == j or words[i][k] == words[j][k]:
            continue
        a, b = list(words[i]), list(words[j])
        a[k], b[k] = b[k], a[k]
        ta, tb = tuple(a), tuple(b)
        if ta in seen or tb in seen:
            continue
        seen.discard(tuple(words[i]))
        seen.discard(tuple(words[j]))
        seen.update((ta, tb))
        words[i], words[j] = a, b
    return [tuple(w) for w in words]


def plain(key, size, unit, stat, exp, p, ok=True, extra=()):
    """Result of a claim that is not a lead: pass at ALPHA, a miss counts from NEED[key] on."""
    passed = below(p) and ok
    need = f"a miss counts from size {NEED[key]} on" if NEED[key] < INF else "a miss does not count at this size of corpus"
    return dict(size=size, unit=unit, stat=stat, exp=exp, p=p, passed=passed,
                killed=not passed and size >= NEED[key], extra=list(extra) + [need])


# ---- claims of the ledger --------------------------------------------------------------------

@test("H0028", "confirm", "KU-RO is the last word of its text")
def t_h0028(c):
    ps, obs, ht = [], 0, 0
    for r in c.lock:
        ws = [w for w, _ in word_slots(r, 2)]
        if len(ws) < 3 or TOTAL not in ws:
            continue
        ps.append(ws.count(TOTAL) / len(ws))  # a shuffle puts a uniformly chosen word last
        obs += ws[-1] == TOTAL
        ht += r["site"] == HT
    return plain("H0028", len(ps), "texts of 3+ words that hold the word", obs, sum(ps), pb_tail(ps, obs),
                 extra=[f"{ht} of these texts are from Haghia Triada"])


@test("H0001", "confirm", "the number after KU-RO is the sum of the entries above")
def t_h0001(c):
    used = []
    for ents in AT.doc_entries(c.lock, False):
        ks = [k for k, (ws, q) in enumerate(ents) if q is not None and TOTAL in ws]
        if ks:
            used.append(([q for _, q in ents], ks))

    def hits(qs, ks):
        h = AT.sum_hits(qs)
        return sum(k in h for k in ks)

    obs = sum(hits(qs, ks) for qs, ks in used)
    rng, null = c.rng("H0001"), []
    for _ in range(c.perms(20000)):
        tot = 0
        for qs, ks in used:
            idx = [i for i, x in enumerate(qs) if x is not None]
            vals = [qs[i] for i in idx]
            rng.shuffle(vals)
            p = list(qs)
            for i, v in zip(idx, vals):
                p[i] = v
            tot += hits(p, ks)
        null.append(tot)
    return plain("H0001", sum(len(ks) for _, ks in used), "KU-RO entries with an exact number, in texts of 3+ exact numbers",
                 obs, mean(null), mc_p(obs, null), ok=obs >= 2, extra=["a pass needs 2 or more hits"])


def _columns(c):
    if "columns" not in c.cache:
        used = [e for e in acct_docs(c.lock).values() if any(x["is_total"] and x["has"] for x in e)]
        rng = c.rng("columns")
        c.cache["columns"] = (AC.tally(used), [AC.tally([A.shuffled(e, rng) for e in used])
                                               for _ in range(c.perms(10000))])
    return c.cache["columns"]


@test("H0013", "confirm", "KU-RO entries are exact sums, over all entries or over one goods column")
def t_h0013(c):
    real, null = _columns(c)
    obs = real["exact"] + real["exact_column"]
    ns = [x["exact"] + x["exact_column"] for x in null]
    col = [x["exact_column"] for x in null]
    return plain("H0013", sum(real.values()), "KU-RO entries with a number", obs, mean(ns), mc_p(obs, ns), ok=obs >= 2,
                 extra=["a pass needs 2 or more hits",
                        f"of these exact only over a goods column: {real['exact_column']}, shuffled mean {mean(col):.2f}, "
                        f"p {fmt_p(mc_p(real['exact_column'], col))} (reported, no verdict)"])


@test("H0014", "confirm", "KU-RO entries that miss the sum by exactly one")
def t_h0014(c):
    real, null = _columns(c)
    ns = [x["off_by_one"] for x in null]
    return plain("H0014", sum(real.values()), "KU-RO entries with a number", real["off_by_one"], mean(ns),
                 mc_p(real["off_by_one"], ns), ok=real["off_by_one"] >= 2, extra=["a pass needs 2 or more hits"])


def _position(key, types, member, first, unit):
    """Types that hold a sign of the set: how many have it first (or last), against a uniformly
    chosen sign of the word standing there, which is what a shuffle inside the word gives."""
    ps, obs = [], 0
    for w in types:
        n = sum(1 for s in w if member(s))
        if n:
            ps.append(n / len(w))
            obs += member(w[0] if first else w[-1])
    return plain(key, len(ps), unit, obs, sum(ps), pb_tail(ps, obs))


@test("H0005a", "confirm", "A stands first, in new words of 3+ signs")
def t_h0005a(c):
    return _position("H0005a", c.new3, lambda s: s == "A", True, "new word types of 3+ signs that hold A")


@test("H0005b", "confirm", "RE and TE stand last, in new words of 3+ signs")
def t_h0005b(c):
    return _position("H0005b", c.new3, lambda s: s in ("RE", "TE"), False, "new word types of 3+ signs that hold RE or TE")


@test("H0006", "confirm", "signs with the vowel E stand last, in new words of 3+ signs")
def t_h0006(c):
    return _position("H0006", c.new3, lambda s: bool(lab.cv(s)) and lab.cv(s)[1] == "E", False,
                     "new word types of 3+ signs that hold a sign with E")


@test("H0007", "confirm", "NE, RE and TE stand last, in new words of 3+ signs")
def t_h0007(c):
    return _position("H0007", c.new3, lambda s: s in ("NE", "RE", "TE"), False,
                     "new word types of 3+ signs that hold NE, RE or TE")


@test("H0010", "confirm", "new words of 3+ signs that are Linear B words")
def t_h0010(c):
    lb = lb_types(3)
    obs = sum(w in lb for w in c.new3)
    rng = c.rng("H0010")
    null = [sum(w in lb for w in nonsense(c.new3, rng, taboo=c.open3)) for _ in range(c.perms(5000))]
    order = []
    for _ in range(c.perms(5000)):
        n = 0
        for w in c.new3:
            s = list(w)
            for _try in range(10):
                rng.shuffle(s)
                if tuple(s) != w or len(set(w)) == 1:
                    break
            n += tuple(s) in lb
        order.append(n)
    return plain("H0010", len(c.new3), "new word types of 3+ signs", obs, mean(null), mc_p(obs, null),
                 extra=[f"registered order null (signs shuffled inside each word): mean {mean(order):.2f}, "
                        f"p {fmt_p(mc_p(obs, order))} (reported, no verdict)"])


@test("H0024", "confirm", "formula words in the order learned on the open split")
def t_h0024(c):
    seqs = []
    for r in c.lock:
        if r.get("cls") in FO.ADMIN:
            continue
        seq = [FO.slot(t["signs"]) for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) >= 2]
        if any(seq):
            seqs.append(seq)
    multi = [s for s in seqs if len({x for x in s if x}) >= 2]
    good = sum(FO.concordant(s)[0] for s in multi)
    total = sum(FO.concordant(s)[1] for s in multi)
    rng, null = c.rng("H0024"), []
    for _ in range(c.perms(20000) if total else 0):
        g = 0
        for s in multi:
            t = s[:]
            rng.shuffle(t)
            g += FO.concordant(t)[0]
        null.append(g)
    return plain("H0024", total, "slot pairs", good, mean(null), mc_p(good, null) if total else 1.0, ok=total >= 4,
                 extra=[f"inscriptions off the administrative supports with a formula word: {len(seqs)}, "
                        f"with two or more slots: {len(multi)}", "a pass needs 4 or more slot pairs"])


@test("H0039", "confirm", "new words share a stem with another word")
def t_h0039(c):
    base = SS.stats(c.open2)[0]
    obs = SS.stats(c.open2 | set(c.new2))[0] - base
    rng = c.rng("H0039")
    null = [SS.stats(c.open2 | set(nonsense(c.new2, rng, taboo=c.open2)))[0] - base for _ in range(c.perms(5000))]
    return plain("H0039", len(c.new2), "new word types of 2+ signs", obs, mean(null), mc_p(obs, null))


@test("H0033", "promote", "new words with a Linear B twin that differs in the last vowel")
def t_h0033(c):
    lb = lb_types(3)
    words = [w for w in c.new3 if w not in lb]

    def count(ws):
        return sum(w not in lb and any(t in lb for t in twins(w)) for w in ws)

    obs = count(words)
    rng, finals, null = c.rng("H0033"), [w[-1] for w in words], []
    for _ in range(c.perms(5000)):
        rng.shuffle(finals)
        null.append(count([w[:-1] + (f,) for w, f in zip(words, finals)]))
    return plain("H0033", len(words), "new word types of 3+ signs without an exact match", obs, mean(null), mc_p(obs, null),
                 ok=obs >= 2, extra=["a pass needs 2 or more hits"])


def _fractions(records):
    """Neighbouring pairs of different glyphs inside compound fractions, and the values of single glyphs."""
    pairs, single = [], {}
    for r in records:
        for t in r["tokens"]:
            if t["t"] != "F":
                continue
            g = t.get("g") or ""
            if len(g) == 1 and t["v"] is not None:
                single.setdefault(g, Counter())[t["v"]] += 1
            elif len(g) >= 2:
                pairs += [(x, y) for x, y in zip(g, g[1:]) if x != y]
    return pairs, single


@test("H0040", "promote", "compound fractions keep the sign order of the open split")
def t_h0040(c):
    from fractions import Fraction
    op, single = _fractions(c.open)
    order = Counter(op)
    value = {g: Fraction(n.most_common(1)[0][0]) for g, n in single.items()}
    lp, _ = _fractions(c.lock)
    kinds = defaultdict(lambda: [0, 0])  # per kind of pair: tokens in the open order, tokens against it
    for x, y in lp:
        if order[(x, y)] != order[(y, x)]:
            kinds[tuple(sorted((x, y)))][order[(x, y)] < order[(y, x)]] += 1
    good = sum(a for a, _ in kinds.values())
    n = sum(a + b for a, b in kinds.values())
    pmfs = []
    for a, b in kinds.values():  # one coin turns all pairs of a kind together
        pm = [0.0] * (max(a, b) + 1)
        pm[a] += 0.5
        pm[b] += 0.5
        pmfs.append(pm)
    known = [(x, y) for x, y in lp if x in value and y in value and value[x] != value[y]]
    desc = sum(value[x] > value[y] for x, y in known)
    return plain("H0040", len(kinds), "kinds of pair of fraction signs with a commoner order in the open split",
                 good, n / 2, conv_tail(pmfs, good),
                 extra=[f"pairs of these kinds: {n}, in the open order: {good}; with a coin for every pair: "
                        f"binomial p {fmt_p(binom_tail(good, n))} (reported, no verdict)",
                        f"all pairs of different fraction signs in compounds: {len(lp)}",
                        f"larger value first: {desc} of {len(known)} pairs with both values known, "
                        f"binomial p {fmt_p(binom_tail(desc, len(known)))} (reported, no verdict)"])


@test("H0042", "promote", "SA-RA2 stands directly before a goods sign")
def t_h0042(c):
    word, pmfs, obs, uses = ("SA", "RA2"), [], 0, 0
    for r in c.lock:
        slots = word_slots(r, 2)
        k = sum(w == word for w, _ in slots)
        if len(slots) < 2 or not k:
            continue
        goods = sum(g for _, g in slots)
        obs += sum(g for w, g in slots if w == word)
        uses += k
        pmfs.append([hyper_pmf(x, len(slots), goods, k) for x in range(k + 1)])  # words dealt among the places
    exp = sum(sum(x * q for x, q in enumerate(pm)) for pm in pmfs)
    return plain("H0042", uses, "uses of the word in texts of 2+ words", obs, exp, conv_tail(pmfs, obs),
                 ok=obs >= 2, extra=["a pass needs 2 or more hits"])


# ---- leads, as their files register them -----------------------------------------------------

def _deals(ends, n, rng, tries=1000, sweeps=5):
    """n deals of the endings among their stems, no ending twice on a stem, uniform over such deals.
    A shuffled pool is dealt out and drawn again when a stem holds an ending twice. When a deal is
    not found in `tries` shuffles, the rest is drawn by swaps of two endings between two stems
    (as swap_samples of tools/adversary/b3_n2b.py), which cannot fail and has the same target."""
    pool, sizes, out = [x for e in ends for x in e], [len(e) for e in ends], []
    while len(out) < n:
        for _try in range(tries):
            rng.shuffle(pool)
            deal, k = [], 0
            for m in sizes:
                deal.append(pool[k:k + m])
                k += m
            if all(len(set(e)) == len(e) for e in deal):
                break
        else:
            break
        out.append(deal)
    if len(out) < n:
        edges = [(i, x) for i, e in enumerate(ends) for x in e]
        sets = [set(e) for e in ends]

        def sweep(k):
            for _ in range(k * len(edges)):
                a, b = rng.randrange(len(edges)), rng.randrange(len(edges))
                (s1, e1), (s2, e2) = edges[a], edges[b]
                if s1 == s2 or e1 == e2 or e2 in sets[s1] or e1 in sets[s2]:
                    continue
                sets[s1].remove(e1)
                sets[s1].add(e2)
                sets[s2].remove(e2)
                sets[s2].add(e1)
                edges[a], edges[b] = (s1, e2), (s2, e1)

        sweep(20)
        while len(out) < n:
            sweep(sweeps)
            out.append([sorted(e) for e in sets])
    return out


FIVE = {"RA", "RE", "RO", "TE", "TI"}
SIX = {("SI", "DA"), ("A", "DA"), ("DA", "TA"), ("TA", "NA"), ("MA", "TE"), ("SA", "MA")}


@test("H0043", "promote", "new stems take their endings from RA, RE, RO, TE, TI")
def t_h0043(c):
    lock3 = {w for w in c.lock2 if len(w) >= 3}
    by = defaultdict(set)
    for w in c.open3 | lock3:
        by[w[:-1]].add(w[-1])
    stems = sorted(s for s, e in by.items() if len(e) >= 2 and s not in SIX and any(s + (x,) not in c.open3 for x in e))

    def inside(ends):
        return sum(1 for e in ends for x, y in combinations(sorted(e), 2) if x in FIVE and y in FIVE)

    obs = inside([by[s] for s in stems])
    rng = c.rng("H0043")
    null = [inside(d) for d in _deals([sorted(by[s]) for s in stems], c.perms(5000) if stems else 0, rng)]
    p = mc_p(obs, null) if stems else 1.0
    enough = len(stems) >= 3
    return dict(size=len(stems), unit="stems with 2+ endings and a new word, the six known stems left out",
                stat=obs, exp=mean(null), p=p, passed=enough and obs >= 2 and below(p), killed=enough and not below(p),
                extra=["a verdict needs 3 or more stems, a pass 2 or more pairs inside the set"])


@test("H0044", "promote", "a W sign follows a sign with the vowel U, in new words")
def t_h0044(c):
    n_all = n_u = n_w = k = 0
    for w in c.new2:
        for x, y in zip(w, w[1:]):
            cx, cy = lab.cv(x), lab.cv(y)
            if x == y or not cx or not cy:
                continue
            n_all += 1
            n_u += cx[1] == "U"
            n_w += cy[0] == "W"
            k += cx[1] == "U" and cy[0] == "W"
    p = hyper_sf(k, n_all, n_u, n_w)
    return dict(size=n_w, unit="W signs with a grid sign before them", stat=k,
                exp=n_w * n_u / n_all if n_all else 0.0, p=p, passed=n_w >= 5 and below(p), killed=n_w >= 5 and not below(p),
                extra=[f"neighbouring pairs of grid signs: {n_all}, with a U sign first: {n_u}", "a verdict needs 5 or more W signs"])


@test("H0047", "promote", "the number after KI-RO or KI is the difference of the two numbers above")
def t_h0047(c):
    pool, used = {("KI", "RO"), ("KI",)}, []
    for ents in acct_docs(c.lock).values():
        ks = [k for k, e in enumerate(ents) if e["has"] and pool & set(e["words"])]
        if ks:
            used.append((ents, ks))

    def exact3(qs, k):
        return k >= 2 and qs[k] is not None and qs[k - 1] is not None and qs[k - 2] is not None

    def hits(ents, ks):
        qs = [A.qty(e) for e in ents]
        return sum(1 for k in ks if exact3(qs, k) and qs[k] != 0 and abs(qs[k - 1] - qs[k - 2]) == qs[k])

    obs = sum(hits(e, ks) for e, ks in used)
    testable = sum(1 for e, ks in used for k in ks if exact3([A.qty(x) for x in e], k))
    rng = c.rng("H0047")
    null = [sum(hits(A.shuffled(e, rng), ks) for e, ks in used) for _ in range(c.perms(20000))]
    p = mc_p(obs, null)
    enough = testable >= 5
    return dict(size=testable, unit="entries of KI-RO or KI with an exact number and two exact numbers directly above",
                stat=obs, exp=mean(null), p=p, passed=enough and obs >= 2 and below(p),
                killed=enough and (not below(p) or obs < 2),
                extra=[f"entries of KI-RO or KI with a number: {sum(len(ks) for _, ks in used)}",
                       "a verdict needs 5 or more testable entries, a pass 2 or more hits"])


@test("H0048", "promote", "I and U stand first, in new words of 2+ signs")
def t_h0048(c):
    n_all = n_first = n = k = 0
    for w in c.new2:
        for i, s in enumerate(w):
            if s == "A":
                continue
            n_all += 1
            n_first += i == 0
            if s in ("I", "U"):
                n += 1
                k += i == 0
    p = hyper_sf(k, n_all, n_first, n)
    return dict(size=n, unit="uses of I and U in new word types of 2+ signs", stat=k,
                exp=n * n_first / n_all if n_all else 0.0, p=p, passed=n >= 15 and below(p), killed=n >= 15 and not below(p),
                extra=[f"uses of all signs but A: {n_all}, first in the word: {n_first}", "a verdict needs 15 or more uses"])


@test("H0053", "promote", "the single signs I and TE stand directly before a goods sign")
def t_h0053(c):
    n_all = n_goods = n = k = 0
    words, singles = [], []  # per text with I or TE: its hits when the words, or the single signs, are dealt inside it
    for r in c.lock:
        slots = word_slots(r, 1)
        if len(slots) < 2:
            continue
        one = [g for w, g in slots if len(w) == 1]
        mine = [g for w, g in slots if len(w) == 1 and w[0] in ("I", "TE")]
        n_all += len(one)
        n_goods += sum(one)
        n += len(mine)
        k += sum(mine)
        if mine:
            words.append([hyper_pmf(x, len(slots), sum(g for _, g in slots), len(mine)) for x in range(len(mine) + 1)])
            singles.append([hyper_pmf(x, len(one), sum(one), len(mine)) for x in range(len(mine) + 1)])
    p = hyper_sf(k, n_all, n_goods, n)

    def inside(pmfs):
        return f"expected {sum(sum(x * q for x, q in enumerate(pm)) for pm in pmfs):.2f}, exact p {fmt_p(conv_tail(pmfs, k))}"

    return dict(size=n, unit="uses of I and TE as single-sign words, in texts of 2+ words", stat=k,
                exp=n * n_goods / n_all if n_all else 0.0, p=p, passed=n >= 5 and below(p), killed=n >= 5 and not below(p),
                extra=[f"single-sign words: {n_all}, directly before a goods sign: {n_goods}",
                       f"inside the texts, all words of a text dealt among its word places: {inside(words)} "
                       "(reported; the ledger row needs it under 0.05 too)",
                       f"inside the texts, single signs dealt among the single-sign places: {inside(singles)} (reported, no verdict)",
                       "a verdict needs 5 or more uses"])


@test("H0054", "promote", "D for T: new words outside Haghia Triada that become Linear B words")
def t_h0054(c):
    recs = [r for r in c.lock if r["site"] != HT]
    types = sorted(set(lab.word_types(recs, min_len=2)) - c.open2)
    lb = lb_types(2)

    def count(ws):
        return sum(1 for w in ws if any(v is not None and v in lb for v in (SH.shifted(w, "T", "D"), SH.shifted(w, "D", "T"))))

    obs = count(types)
    rng = c.rng("H0054")
    null = [count(SS.nonsense(types, rng)) for _ in range(c.perms(2000))]
    p = mc_p(obs, null)
    return dict(size=len(types), unit="new word types of 2+ signs from sites other than Haghia Triada", stat=obs,
                exp=mean(null), p=p, passed=below(p), killed=len(types) >= 300 and not below(p),
                extra=[f"records used: {len(recs)} of {len(c.lock)} are not from Haghia Triada; "
                       f"{sum(1 for r in c.lock if not r['id'].startswith('HT'))} have an id that does not begin with HT",
                       "a miss counts only from 300 types on"])


# ---- running and reporting -------------------------------------------------------------------

def fmt_p(p):
    return f"{p:.4f}" if p >= 0.0001 else f"{p:.1e}"


def verdict(r):
    return "PASS" if r["passed"] else "FAIL" if r["killed"] else "NO VERDICT"


def holm(ps):
    """Holm step-down adjusted p values, in the order given."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def split(recs, seed):
    def part(r):
        h = hashlib.sha256(f"score-split-{seed}:{r['doc']}".encode("utf-8")).digest()
        return int.from_bytes(h[:8], "big") / 2 ** 64 < FRAC
    return [r for r in recs if not part(r)], [r for r in recs if part(r)]


def run(open_recs, lock_recs, scale, seed):
    c = Ctx(open_recs, lock_recs, scale, seed)
    return c, [(key, family, title, fn(c)) for key, family, title, fn in TESTS]


def report(c, results, head):
    out = list(head)
    words = sum(1 for _ in C.words(c.lock, clean=True, min_len=2))
    out.append(f"unseen part: {len(c.lock)} records, {len({r['doc'] for r in c.lock})} documents, {words} clean words of 2+ signs, "
               f"{len(c.lock2)} word types, {len(c.new2)} of them new ({len(c.new3)} of 3+ signs)")
    out.append(f"open part: {len(c.open)} records, {len(c.open2)} word types of 2+ signs")
    out.append("")
    for key, family, title, r in results:
        out.append(f"{key}  {title}")
        out.append(f"   size {r['size']} ({r['unit']})")
        out.append(f"   statistic {r['stat']}, expected under the null {r['exp']:.2f}, p {fmt_p(r['p'])}")
        out += [f"   {x}" for x in r["extra"]]
        out.append(f"   verdict: {verdict(r)}")
    out.append("")
    out.append("test\tfamily\tsize\tstatistic\texpected\tp\tHolm p\tverdict")
    pro = [i for i, x in enumerate(results) if x[1] == "promote"]
    adj = dict(zip(pro, holm([results[i][3]["p"] for i in pro])))
    for i, (key, family, _, r) in enumerate(results):
        h = fmt_p(adj[i]) if i in adj else "-"
        out.append(f"{key}\t{family}\t{r['size']}\t{r['stat']}\t{r['exp']:.2f}\t{fmt_p(r['p'])}\t{h}\t{verdict(r)}")
    out.append("")
    out.append(f"Holm p: over the {len(pro)} tests of the family promote, the Open claims and leads.")
    return out


def _power_job(args):
    seed, scale = args
    o, l = split(C.load("open"), seed)
    _, results = run(o, l, scale, 1)
    return [(key, r["size"], r["p"], verdict(r)) for key, _, _, r in results]


def need_from(col):
    """The size from which a miss counts, by the rule of the plan: the smallest size s with 20 or
    more parts at s or above, such that at every single size from s on at least 80 percent of the
    parts of that size passed. None: no such size."""
    by = defaultdict(list)
    for _, size, _, v in col:
        by[size].append(v == "PASS")
    best = None
    for size in sorted(by, reverse=True):
        if mean(by[size]) < 0.8:
            break
        best = size
    if best is None or sum(len(v) for size, v in by.items() if size >= best) < 20:
        return None
    return best


def power(n, scale, procs, dump=None):
    with ProcessPoolExecutor(procs) as ex:
        rows = list(ex.map(_power_job, [(s, scale) for s in range(1, n + 1)]))
    if dump:
        Path(dump).write_text(json.dumps(rows), encoding="utf-8")
    print(f"{n} random parts of the open split, each of the size of the locked set; permutations scaled by {scale}")
    print("test\tPASS\tFAIL\tFAIL among parts with a verdict\tsize: 10th pct\tmedian\t90th pct\ta miss counts from (rule)\t(set)")
    for j, (key, _, _, _) in enumerate(TESTS):
        col = [row[j] for row in rows]
        sizes = sorted(x[1] for x in col)
        v = Counter(x[3] for x in col)
        decided = v["PASS"] + v["FAIL"]
        rule = (need_from(col) or "never") if key in NEED else "-"
        print(f"{key}\t{v['PASS'] / n:.2f}\t{v['FAIL'] / n:.2f}\t{v['FAIL'] / decided if decided else 0:.2f}\t"
              f"{sizes[len(sizes) // 10]}\t{sizes[len(sizes) // 2]}\t{sizes[(len(sizes) * 9) // 10]}\t{rule}\t"
              f"{(NEED[key] if NEED[key] < INF else 'never') if key in NEED else 'as its file'}")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=C.ROOT, check=True).stdout.strip()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def locked_run(open_recs):
    """The one run. Every test is computed before anything is printed. The report file is created
    first: when the run stops it stays, and a second start is refused."""
    if REPORT.exists():
        sys.exit(f"the locked set has been scored, or a run was started: {REPORT.relative_to(C.ROOT)} exists")
    if git("status", "--porcelain", "--", "tools", "locked/scoring.md"):
        sys.exit("uncommitted changes in tools/ or locked/scoring.md: commit and push before the run")
    commit = git("rev-parse", "HEAD")
    git("fetch", "-q", "origin", "main")
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], cwd=C.ROOT).returncode:
        sys.exit("the commit of the plan and the script is not on origin/main")
    built = {name: sha(C.CORPUS_DIR / f"{name}.json") for name in PINNED}
    if built != PINNED:
        sys.exit("data/corpus/open.json or lb.json is not the file the plan was made on")
    if not LOCKED_FILE.exists():
        sys.exit("no locked/texts/locked.json: run tools/build_corpus.py --locked first")
    with REPORT.open("x", encoding="utf-8") as f:
        f.write(f"Run started at commit {commit} and not finished.\n")
    try:
        raw = LOCKED_FILE.read_bytes()
        head = ["Scoring of the locked documents. Counts and p values only.", f"commit {commit}",
                f"sha256 of locked/texts/locked.json {hashlib.sha256(raw).hexdigest()}",
                f"sha256 of data/corpus/open.json {built['open']}", f"sha256 of data/corpus/lb.json {built['lb']}", ""]
        c, results = run(open_recs, json.loads(raw.decode("utf-8"))["records"], 1.0, 1)
        lines = report(c, results, head)
    except Exception as e:  # the message of an error can quote the text, so only its kind and place are given
        tb = traceback.extract_tb(e.__traceback__)[-1]
        sys.exit(f"the run stopped: {type(e).__name__} in {tb.name}, {Path(tb.filename).name} line {tb.lineno}. "
                 f"Nothing was printed. {REPORT.relative_to(C.ROOT)} stays as the mark of a started run.")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="split:1")
    ap.add_argument("--power", type=int, default=0)
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies the number of permutations (plumbing only)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--dump", help="with --power: write size, p and verdict of every test and part to this file")
    a = ap.parse_args()
    if a.power:
        return power(a.power, a.scale, a.procs, a.dump)
    open_recs = C.load("open")
    if a.data == "locked":
        if a.scale != 1.0 or a.seed != 1:
            sys.exit("the run on the locked set takes no options")
        lines = locked_run(open_recs)
    else:
        name, _, arg = a.data.partition(":")
        if name != "split":
            sys.exit("--data takes locked or split:<seed>")
        open_recs, lock_recs = split(open_recs, int(arg or 1))
        head = [f"PLUMBING RUN, not a score: part {arg or 1} of the open split stands in for the locked documents.", ""]
        c, results = run(open_recs, lock_recs, a.scale, a.seed)
        lines = report(c, results, head)
    print("\n".join(lines))


if __name__ == "__main__":
    main()

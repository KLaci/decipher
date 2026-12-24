"""Adversary batch 7, shared pieces: ways to make an unseen part in which a claim is false by
construction, and a runner that scores chosen tests of tools/score_locked.py on many such parts.
Open split, Linear B and made-up text only.
"""
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import score_locked as S  # noqa: E402
import stem_share as SS  # noqa: E402

FNS = {key: fn for key, _, _, fn in S.TESTS}
WORDLIST = ("H0005a", "H0005b", "H0006", "H0007", "H0010", "H0039", "H0033", "H0043", "H0044", "H0048", "H0054")


def types_of(recs, min_len=2):
    return sorted(lab.word_types(recs, min_len=min_len))


def map_types(recs, mapping):
    """Every clean word of 2+ signs replaced through the mapping (type to type)."""
    out = []
    for r in recs:
        toks = []
        for t in r["tokens"]:
            if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 2:
                w = tuple(t["signs"])
                if w in mapping:
                    t = dict(t, signs=list(mapping[w]))
            toks.append(t)
        out.append(dict(r, tokens=toks))
    return out


def t_shufsigns(recs, rng):
    """Signs shuffled inside every word type."""
    m = {}
    for w in types_of(recs):
        s = list(w)
        rng.shuffle(s)
        m[w] = tuple(s)
    return map_types(recs, m)


def t_shufother(recs, rng):
    """Signs of every word type put in another order than the one it has (where it has two different signs)."""
    m = {}
    for w in types_of(recs):
        s = list(w)
        for _ in range(50):
            rng.shuffle(s)
            if tuple(s) != w or len(set(w)) == 1:
                break
        m[w] = tuple(s)
    return map_types(recs, m)


def t_reverse(recs, rng):
    """Every word type written backwards."""
    return map_types(recs, {w: w[::-1] for w in types_of(recs)})


def t_nonsense(recs, rng):
    """Word types replaced by a nonsense list (signs change places between types of one length at one position)."""
    ts = types_of(recs)
    return map_types(recs, dict(zip(ts, SS.nonsense(ts, rng, sweeps=20))))


def t_mix(recs, rng):
    """All signs of the word types dealt again over the types (lengths kept)."""
    ts = types_of(recs)
    pool = [s for w in ts for s in w]
    rng.shuffle(pool)
    it = iter(pool)
    return map_types(recs, {w: tuple(next(it) for _ in w) for w in ts})


def t_finals(recs, rng, same_len=False):
    """Last signs of the word types of 3+ signs dealt again among them."""
    ts = [w for w in types_of(recs) if len(w) >= 3]
    m = {}
    groups = defaultdict(list)
    for w in ts:
        groups[len(w) if same_len else 0].append(w)
    for ws in groups.values():
        fin = [w[-1] for w in ws]
        rng.shuffle(fin)
        for w, f in zip(ws, fin):
            m[w] = w[:-1] + (f,)
    return map_types(recs, m)


def t_firsts(recs, rng):
    """First signs of the word types of 2+ signs dealt again among the types of the same length."""
    groups = defaultdict(list)
    for w in types_of(recs):
        groups[len(w)].append(w)
    m = {}
    for ws in groups.values():
        first = [w[0] for w in ws]
        rng.shuffle(first)
        for w, f in zip(ws, first):
            m[w] = (f,) + w[1:]
    return map_types(recs, m)


def t_shufwords(recs, rng, which=lambda t: True):
    """Word tokens of each record dealt again among the places of such tokens."""
    out = []
    for r in recs:
        toks = list(r["tokens"])
        idx = [i for i, t in enumerate(toks) if t["t"] == "W" and which(t)]
        ws = [toks[i] for i in idx]
        rng.shuffle(ws)
        for i, w in zip(idx, ws):
            toks[i] = w
        out.append(dict(r, tokens=toks))
    return out


def clean2(t):
    return t["clean"] and len(t["signs"]) >= 2


def clean_any(t):
    return t["clean"]


def single(t):
    return t["clean"] and len(t["signs"]) == 1


def t_singles_pool(recs, rng):
    """Clean single-sign words dealt again among the places of single-sign words of the whole part."""
    place = [(k, i) for k, r in enumerate(recs) for i, t in enumerate(r["tokens"]) if t["t"] == "W" and single(t)]
    ws = [recs[k]["tokens"][i] for k, i in place]
    rng.shuffle(ws)
    out = [dict(r, tokens=list(r["tokens"])) for r in recs]
    for (k, i), w in zip(place, ws):
        out[k]["tokens"][i] = w
    return out


def _runs(toks):
    """(start, end, exact) of every quantity of a token list, as corpus.entries reads them."""
    out, i = [], 0
    while i < len(toks):
        if toks[i]["t"] in ("N", "F"):
            q, exact, j = C.quantity(toks, i)
            out.append((i, j, bool(exact)))
            i = j
        else:
            i += 1
    return out


def t_shufnum(recs, rng, by="doc"):
    """Exact quantities dealt again among the entries of the document (or of the record)."""
    groups = defaultdict(list)
    for r in recs:
        groups[r["doc"] if by == "doc" else r["id"]].append(r)
    new = {}
    for g in groups.values():
        g = sorted(g, key=lambda r: r["id"])
        runs = [(r["id"], a, b) for r in g for a, b, exact in _runs(r["tokens"]) if exact]
        byid = {r["id"]: r for r in g}
        pay = [byid[rid]["tokens"][a:b] for rid, a, b in runs]
        rng.shuffle(pay)
        put = defaultdict(dict)
        for (rid, a, b), p in zip(runs, pay):
            put[rid][a] = (b, p)
        for r in g:
            toks, i, out = r["tokens"], 0, []
            while i < len(toks):
                if i in put[r["id"]]:
                    b, p = put[r["id"]][i]
                    out.extend(p)
                    i = b
                else:
                    out.append(toks[i])
                    i += 1
            new[r["id"]] = dict(r, tokens=out)
    return [new[r["id"]] for r in recs]


def t_fracflip(recs, rng, unit="token"):
    """Glyph order of compound fractions turned round with probability one half: every token on its own,
    or every kind of compound as one."""
    kinds = {}
    out = []
    for r in recs:
        toks = []
        for t in r["tokens"]:
            if t["t"] == "F" and len(t.get("g") or "") >= 2:
                if unit == "token":
                    flip = rng.random() < 0.5
                else:
                    k = "".join(sorted(t["g"]))
                    if k not in kinds:
                        kinds[k] = rng.random() < 0.5
                    flip = kinds[k]
                if flip:
                    t = dict(t, g=t["g"][::-1])
            toks.append(t)
        out.append(dict(r, tokens=toks))
    return out


def synth_words(recs, rng, markov=False, flat=False):
    """Every word type of 2+ signs replaced by a made-up word of the same length: syllables drawn
    independently with Zipfian weights (a language without grammar), all types different.
    A word that exists is drawn again, one word after another: with unequal weights this is not
    uniform given the sign counts (common signs meet in one word a little more often)."""
    sylls = [c + v for c in C.CONSONANTS for v in "AEIOU"]
    rng.shuffle(sylls)
    weights = [1.0 if flat else 1 / (i + 1) ** 0.8 for i in range(len(sylls))]
    seen, m = set(), {}
    for w in types_of(recs):
        while True:
            v = tuple(rng.choices(sylls, weights, k=len(w)))
            if v not in seen:
                break
        seen.add(v)
        m[w] = v
    return map_types(recs, m)


def score(open_recs, lock_recs, keys, scale=0.1, seed=1):
    c = S.Ctx(open_recs, lock_recs, scale, seed)
    out = {}
    for k in keys:
        r = FNS[k](c)
        out[k] = (r["size"], r["stat"], r["exp"], r["p"], S.verdict(r))
    return out


def pmap(fn, jobs, procs=7):
    with ProcessPoolExecutor(procs) as ex:
        return list(ex.map(fn, jobs, chunksize=1))


def summary(label, rows, keys, minsize=None):
    """rows: list of dicts key -> (size, stat, exp, p, verdict)."""
    print(f"== {label}: {len(rows)} parts")
    for k in keys:
        col = [r[k] for r in rows if k in r]
        if not col:
            continue
        n = len(col)
        ps = sum(x[4] == "PASS" for x in col)
        fl = sum(x[4] == "FAIL" for x in col)
        lo = sum(x[3] < 0.05 for x in col)
        sizes = sorted(x[0] for x in col)
        line = (f"   {k:7s} PASS {ps:3d} ({ps / n:.3f})  p<0.05 {lo:3d} ({lo / n:.3f})  FAIL {fl:3d} ({fl / n:.3f})  "
                f"size median {sizes[n // 2]} (10th {sizes[n // 10]}, 90th {sizes[(9 * n) // 10]})  mean stat {sum(x[1] for x in col) / n:.2f} "
                f"mean expected {sum(x[2] for x in col) / n:.2f}")
        if minsize and k in minsize:
            sub = [x for x in col if x[0] >= minsize[k]]
            if sub:
                line += f"  | size {minsize[k]}+: PASS {sum(x[4] == 'PASS' for x in sub)} of {len(sub)}"
        print(line)

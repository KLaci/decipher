"""Shared helpers for the analysis scripts: corpus selection (Linear A open split, Linear B cut
to Linear A size, shuffled and synthetic controls), the sign grid, and word-type tables.

Corpus selectors, accepted by every script as --corpus:
  la            the whole open split           la-explore / la-confirm   one half of it
  lb            all of Linear B (DAMOS)        lb-cut:<seed>             Linear B cut to Linear A size
  shuf:<seed>   open split with the signs of every word shuffled inside the word
  mix:<seed>    open split with all word signs redealt across the corpus (word lengths kept)
  syn:<seed>    a synthetic CV language of Linear A size with no grammar
  syn-total:<seed>  the same, with a planted total word on 30 percent of the documents
  lbm           Linear B with each measured quantity (units and sub-units) joined into one number
  lbm-docs:<n>:<seed>   n random documents of lbm that hold 3+ exact quantities
  cun:<n>:<seed>        n random cuneiform accounts with 3+ exact counts (tools/build_cdli.py)
  cun-entries:<n>:<seed> / lbm-entries:<n>:<seed>   such documents until they hold n quantities
  lb-single:<n>:<seed>  Linear B documents with a single sign written as a word, until they hold n of them
A selector may end in "@anon" to run on the anonymised files.
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402

LA_SIZE_WORDS = 810  # clean multi-sign word tokens in the open split, the size every control is cut to


def cv(sign):
    """(consonant, vowel) of a plain grid sign, else None."""
    if sign in C.BASIC:
        return (sign[:-1], sign[-1])
    return None


def n_clean_words(records, min_len=2):
    return sum(1 for _ in C.words(records, clean=True, min_len=min_len))


def lb_cut(lb, seed, target=LA_SIZE_WORDS, sites=None):
    """Random Linear B documents until they hold `target` clean multi-sign word tokens."""
    rng = random.Random(seed)
    pool = [r for r in lb if (sites is None or r["site"] in sites)]
    rng.shuffle(pool)
    out, n = [], 0
    for r in pool:
        k = sum(1 for t in r["tokens"] if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 2)
        if k == 0:
            continue
        out.append(r)
        n += k
        if n >= target:
            break
    return out


# Linear B metrology as in the handbooks: dry unit = 10 T, liquid unit = 3 S, T = S = 6 V, V = 4 Z;
# L = 30 M, M = 4 N, N = 12 P; one unit of wool = 3 M. Volumes are counted in Z, weights in P.
LB_VOL = {"T": 24, "S": 24, "V": 4, "Z": 1}
LB_WGT = {"L": 1440, "M": 48, "N": 12, "P": 1}
LB_MEAS = set(LB_VOL) | set(LB_WGT) | {"Q"}
LB_LIQUID = ("OLE", "VIN", "ME\u00b1RI")
LB_DRY = ("GRA", "HORD", "OLIV", "FAR", "NI", "CYP", "PYC", "AROM")


def _lb_value(whole, parts, logo):
    """Value of one measured quantity in its smallest unit, or None when it cannot be combined."""
    logo = logo or ""
    vol = [u for u in parts if u in LB_VOL]
    wgt = [u for u in parts if u in LB_WGT]
    if "Q" in parts or (vol and wgt) or ("S" in parts and "T" in parts):
        return None
    liquid = logo.startswith(LB_LIQUID)
    if vol:
        unit = 72 if ("S" in parts or (liquid and "T" not in parts)) else 240
        return (whole or 0) * unit + sum(LB_VOL[u] * n for u, n in parts.items())
    if wgt:
        if whole is not None and logo != "LANA":
            return None
        return (whole or 0) * 144 + sum(LB_WGT[u] * n for u, n in parts.items())
    unit = 72 if liquid else 240 if logo.startswith(LB_DRY) else 144 if logo == "LANA" else 1
    return whole * unit


def lb_measures(records):
    """Join a number and the sub-unit numbers after it into one quantity token."""
    out = []
    for r in records:
        toks, new, i, logo = r["tokens"], [], 0, None
        while i < len(toks):
            t = toks[i]
            is_meas = t["t"] == "L" and t["v"] in LB_MEAS and not t.get("mods")
            if t["t"] == "L" and not is_meas:
                logo = t["v"]
            starts = t["t"] == "N" or (is_meas and i + 1 < len(toks) and toks[i + 1]["t"] == "N")
            if not starts:
                new.append(t)
                i += 1
                continue
            whole, ok, parts, j = None, True, {}, i
            if t["t"] == "N":
                whole, ok, j = t["v"], t["ok"], i + 1
            while j + 1 < len(toks) and toks[j]["t"] == "L" and toks[j]["v"] in LB_MEAS \
                    and not toks[j].get("mods") and toks[j + 1]["t"] == "N":
                parts[toks[j]["v"]] = parts.get(toks[j]["v"], 0) + toks[j + 1]["v"]
                ok = ok and toks[j + 1]["ok"] and toks[j].get("ok", True)
                j += 2
            v = _lb_value(whole, parts, logo)
            new.append({"t": "N", "v": v if v is not None else 0, "ok": bool(ok and v is not None), "raw": ""})
            i = j
        out.append(dict(r, tokens=new))
    return out


def acct_docs(records, n, seed, entries=0):
    """n random records that hold three or more exact quantities; with entries > 0, records are
    taken until they hold that many quantities instead."""
    rng = random.Random(seed)
    pool = [r for r in records if sum(1 for t in r["tokens"] if t["t"] == "N" and t["ok"]) >= 3]
    rng.shuffle(pool)
    if not entries:
        return pool[:n]
    out, k = [], 0
    for r in pool:
        out.append(r)
        k += sum(1 for t in r["tokens"] if t["t"] == "N")
        if k >= entries:
            break
    return out


def single_sign_docs(records, n, seed):
    """Random records with two or more clean words, one of them a single sign, until they hold n single signs."""
    rng = random.Random(seed)
    pool = []
    for r in records:
        ws = [t["signs"] for t in r["tokens"] if t["t"] == "W" and t["clean"]]
        k = sum(1 for w in ws if len(w) == 1)
        if len(ws) >= 2 and k:
            pool.append((r, k))
    rng.shuffle(pool)
    out, got = [], 0
    for r, k in pool:
        out.append(r)
        got += k
        if got >= n:
            break
    return out


def _map_words(records, fn):
    out = []
    for r in records:
        toks = []
        for t in r["tokens"]:
            if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 2:
                t = dict(t, signs=fn(t["signs"]))
            toks.append(t)
        out.append(dict(r, tokens=toks))
    return out


def shuffled_within(records, seed):
    rng = random.Random(seed)

    def fn(signs):
        s = list(signs)
        rng.shuffle(s)
        return s
    return _map_words(records, fn)


def redealt(records, seed):
    rng = random.Random(seed)
    pool = [s for _, _, w in C.words(records, clean=True, min_len=2) for s in w]
    rng.shuffle(pool)
    it = iter(pool)
    return _map_words(records, lambda signs: [next(it) for _ in signs])


def synthetic(seed, n_words=LA_SIZE_WORDS, n_types=600, planted_total=0.0):
    """A grammarless CV language: Zipfian syllables, Zipfian lexicon, lengths like Linear A.
    With planted_total > 0, that share of documents ends in the word TO-TA plus the true sum."""
    rng = random.Random(seed)
    cons = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
    sylls = [c + v for c in cons for v in "AEIOU"]
    rng.shuffle(sylls)
    weights = [1 / (i + 1) ** 0.8 for i in range(len(sylls))]
    lengths, lw = [2, 3, 4, 5, 6], [40, 33, 17, 7, 3]
    lex = set()
    while len(lex) < n_types:
        n = rng.choices(lengths, lw)[0]
        lex.add(tuple(rng.choices(sylls, weights, k=n)))
    lex = sorted(lex)
    rng.shuffle(lex)
    zipf = [1 / (i + 1) for i in range(len(lex))]
    recs, i = [], 0
    while i < n_words:
        k = rng.randint(2, 12)
        toks = []
        for _ in range(k):
            w = rng.choices(lex, zipf)[0]
            toks.append({"t": "W", "signs": list(w), "clean": True, "dotted": False, "lb": False,
                         "rb": False, "restored": False, "raw": "-".join(w)})
            toks.append({"t": "N", "v": rng.choice([1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10, 12, 20, 30]),
                         "ok": True, "raw": ""})
            toks.append({"t": "B"})
            i += 1
        if planted_total and k >= 3 and rng.random() < planted_total:
            total = sum(t["v"] for t in toks if t["t"] == "N")
            toks += [{"t": "W", "signs": ["TO", "TA"], "clean": True, "dotted": False, "lb": False,
                      "rb": False, "restored": False, "raw": "TO-TA"},
                     {"t": "N", "v": total, "ok": True, "raw": ""}, {"t": "B"}]
        recs.append({"id": f"SYN{len(recs)}", "doc": f"SYN{len(recs)}", "site": f"site{rng.randint(1, 5)}",
                     "support": "Tablet", "cls": "tablet", "scribe": "", "context": "", "findspot": "",
                     "half": "explore", "tokens": toks})
    return recs


def select(spec):
    anon = spec.endswith("@anon")
    spec = spec[:-5] if anon else spec
    name, _, arg = spec.partition(":")
    la_file, lb_file = ("open_anon", "lb_anon") if anon else ("open", "lb")
    if name == "la":
        return C.load(la_file)
    if name in ("la-explore", "la-confirm"):
        return [r for r in C.load(la_file) if r["half"] == name[3:]]
    if name == "lb":
        return C.load(lb_file)
    if name == "lb-cut":
        return lb_cut(C.load(lb_file), int(arg or 0))
    if name == "lb-size":  # lb-size:<clean word tokens>:<seed>
        n, _, seed = arg.partition(":")
        return lb_cut(C.load(lb_file), int(seed or 0), target=int(n))
    if name == "lbm":
        return lb_measures(C.load(lb_file))
    if name == "lbm-docs":
        n, _, seed = arg.partition(":")
        return acct_docs(lb_measures(C.load(lb_file)), int(n), int(seed or 0))
    if name == "cun":
        n, _, seed = arg.partition(":")
        return acct_docs(C.load("cun"), int(n), int(seed or 0))
    if name in ("cun-entries", "lbm-entries"):  # records until they hold n quantities
        n, _, seed = arg.partition(":")
        recs = C.load("cun") if name == "cun-entries" else lb_measures(C.load(lb_file))
        return acct_docs(recs, 0, int(seed or 0), entries=int(n))
    if name == "lb-single":  # lb-single:<single-sign words>:<seed>
        n, _, seed = arg.partition(":")
        return single_sign_docs(C.load(lb_file), int(n), int(seed or 0))
    if name == "lb-kn":
        return [r for r in C.load(lb_file) if r["site"] == "Knossos"]
    if name == "shuf":
        return shuffled_within(C.load(la_file), int(arg or 0))
    if name == "mix":
        return redealt(C.load(la_file), int(arg or 0))
    if name == "syn":
        return synthetic(int(arg or 0))
    if name == "syn-total":
        return synthetic(int(arg or 0), planted_total=0.3)
    raise SystemExit(f"unknown corpus selector {spec}")


def familywise(real, null):
    """Pointwise and family-wise p of every test (larger value = more extreme). The data row is
    ranked among the shuffles, so a value above all shuffles cannot fall under what a shuffle can reach."""
    import numpy as np
    rows = np.vstack([np.asarray(real)[None, :], np.asarray(null)])
    n = rows.shape[0]
    p = np.empty(rows.shape)
    for j in range(rows.shape[1]):
        p[:, j] = (n - np.searchsorted(np.sort(rows[:, j]), rows[:, j], side="left")) / n
    mins = np.sort(p.min(axis=1))
    return p[0], np.searchsorted(mins, p[0], side="right") / n


def word_types(records, min_len=2, strict=False):
    return Counter(w for _, _, w in C.words(records, clean=True, min_len=min_len, strict=strict))


def fmt(word):
    return "-".join(word)

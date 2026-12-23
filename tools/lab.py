"""Shared helpers for the analysis scripts: corpus selection (Linear A open split, Linear B cut
to Linear A size, shuffled and synthetic controls), the sign grid, and word-type tables.

Corpus selectors, accepted by every script as --corpus:
  la            the whole open split           la-explore / la-confirm   one half of it
  lb            all of Linear B (DAMOS)        lb-cut:<seed>             Linear B cut to Linear A size
  shuf:<seed>   open split with the signs of every word shuffled inside the word
  mix:<seed>    open split with all word signs redealt across the corpus (word lengths kept)
  syn:<seed>    a synthetic CV language of Linear A size with no grammar
  syn-total:<seed>  the same, with a planted total word on 30 percent of the documents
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


def word_types(records, min_len=2, strict=False):
    return Counter(w for _, _, w in C.words(records, clean=True, min_len=min_len, strict=strict))


def fmt(word):
    return "-".join(word)

"""Shared code for the adversary checks of H0002 and H0003: the registered statistics rebuilt on
count matrices (so that many nulls run fast), harder label nulls, and text nulls that keep sign
frequencies or positional sign frequencies but no words.
"""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import corpus as C  # noqa: E402
import lab  # noqa: E402

EXT = {"PA3": ("P", "A"), "RA2": ("R", "A"), "TA2": ("T", "A"), "PU2": ("P", "U"),
       "NWA": ("NW", "A"), "AU": ("", "AU")}
POS = ("initial", "medial", "final")


def cv(sign, grid="plain"):
    """grid plain: the registered grid. ext: the six extra signs get a row and a column.
    novowelrow: the five pure vowels do not count as sharing a consonant.
    novowels: the five pure vowels are left out."""
    if sign in C.BASIC:
        c, v = sign[:-1], sign[-1]
        if c == "" and grid == "novowels":
            return None
        if c == "" and grid == "novowelrow":
            return ("_" + v, v)
        return (c, v)
    if grid == "ext" and sign in EXT:
        return EXT[sign]
    return None


def type_counts(records, min_len=2, strict=False):
    return lab.word_types(records, min_len=min_len, strict=strict)


def filter_records(records, site=None, not_site=None, cls=None, not_cls=None):
    out = []
    for r in records:
        if site and r["site"] != site:
            continue
        if not_site and r["site"] == not_site:
            continue
        if cls and r["cls"] != cls:
            continue
        if not_cls and r["cls"] == not_cls:
            continue
        out.append(r)
    return out


def minimal_pairs(types, weights=None):
    """(sign a, sign b, position class, weight) for each pair of types differing in one position.
    weights: None for types, or a dict type -> token count (pair weight is the product)."""
    buckets = defaultdict(Counter)
    for w in types:
        for i in range(len(w)):
            buckets[(len(w), i, w[:i], w[i + 1:])][w[i]] += weights[w] if weights else 1
    out = []
    for (n, i, _, _), signs in buckets.items():
        ss = sorted(signs)
        pos = "initial" if i == 0 else "final" if i == n - 1 else "medial"
        for x in range(len(ss)):
            for y in range(x + 1, len(ss)):
                out.append((ss[x], ss[y], pos, signs[ss[x]] * signs[ss[y]] if weights else 1))
    return out


def neighbours(types, weights=None):
    return [(a, b, weights[w] if weights else 1) for w in types for a, b in zip(w, w[1:]) if a != b]


class Grid:
    """The grid signs of a corpus with their labels as integer arrays."""

    def __init__(self, types, grid="plain", signs=None):
        self.signs = signs if signs is not None else sorted({s for w in types for s in w if cv(s, grid)})
        self.ix = {s: i for i, s in enumerate(self.signs)}
        cn = sorted({cv(s, grid)[0] for s in self.signs})
        vn = sorted({cv(s, grid)[1] for s in self.signs})
        self.cnames, self.vnames = cn, vn
        self.cons = np.array([cn.index(cv(s, grid)[0]) for s in self.signs])
        self.vow = np.array([vn.index(cv(s, grid)[1]) for s in self.signs])
        self.n = len(self.signs)


def mp_matrix(types, g, weights=None):
    """Matrices of minimal-pair counts between grid signs: all, and per position class."""
    m = {p: np.zeros((g.n, g.n)) for p in POS}
    for x, y, p, wt in minimal_pairs(types, weights):
        if x in g.ix and y in g.ix:
            m[p][g.ix[x], g.ix[y]] += wt
    m["all"] = m["initial"] + m["medial"] + m["final"]
    return m


def nb_matrix(types, g, weights=None):
    m = np.zeros((g.n, g.n))
    for x, y, wt in neighbours(types, weights):
        if x in g.ix and y in g.ix:
            m[g.ix[x], g.ix[y]] += wt
    return m


def stat3(m, cons, vow):
    """same consonant, same vowel, either, for one count matrix and one labelling."""
    sc = cons[:, None] == cons[None, :]
    sv = vow[:, None] == vow[None, :]
    return np.array([m[sc].sum(), m[sv].sum(), m[sc | sv].sum()])


def stat3_many(m, cons_p, vow_p):
    """The same for a stack of labellings (P x n). Returns P x 3."""
    sc = cons_p[:, :, None] == cons_p[:, None, :]
    sv = vow_p[:, :, None] == vow_p[:, None, :]
    return np.stack([(sc * m).sum(axis=(1, 2)), (sv * m).sum(axis=(1, 2)), ((sc | sv) * m).sum(axis=(1, 2))], axis=1)


def label_perms(g, n_perms, rng, strata=None):
    """Index permutations of the labels. strata: list of index arrays; labels move only inside
    a stratum. None: the registered uniform permutation."""
    out = np.empty((n_perms, g.n), dtype=int)
    for k in range(n_perms):
        if strata is None:
            out[k] = rng.permutation(g.n)
        else:
            p = np.arange(g.n)
            for s in strata:
                p[s] = rng.permutation(s)
            out[k] = p
    return out


def label_null(m, g, n_perms, rng, strata=None, chunk=500):
    """Null distribution (P x 3) of stat3 under label permutation."""
    res = []
    done = 0
    while done < n_perms:
        k = min(chunk, n_perms - done)
        perms = label_perms(g, k, rng, strata)
        res.append(stat3_many(m, g.cons[perms], g.vow[perms]))
        done += k
    return np.concatenate(res)


def zp(real, null):
    null = np.asarray(null, dtype=float)
    sd = null.std(ddof=1)
    z = (real - null.mean()) / sd if sd > 0 else float("nan")
    p = (1 + int((null >= real).sum())) / (1 + len(null))
    return z, p, null.mean()


def sign_profile(types, g):
    """Per grid sign: uses in types, uses in first position, uses in last position."""
    tot, first, last = np.zeros(g.n), np.zeros(g.n), np.zeros(g.n)
    for w in types:
        for i, s in enumerate(w):
            if s in g.ix:
                tot[g.ix[s]] += 1
                if i == 0:
                    first[g.ix[s]] += 1
                if i == len(w) - 1:
                    last[g.ix[s]] += 1
    return tot, first, last


def strata_by(key, size):
    """Cut the signs, sorted by key, into consecutive strata of `size` (the last may be longer)."""
    order = np.argsort(-np.asarray(key), kind="stable")
    cuts = [order[i:i + size] for i in range(0, len(order), size)]
    if len(cuts) > 1 and len(cuts[-1]) < max(2, size // 2 + 1):
        cuts[-2] = np.concatenate([cuts[-2], cuts[-1]])
        cuts.pop()
    return cuts


def strata_freq_pos(tot, first, last, bands=3, size=4):
    """Frequency bands, and inside each band strata of signs with a similar final-minus-initial share."""
    order = np.argsort(-tot, kind="stable")
    out = []
    for b in np.array_split(order, bands):
        lean = (last[b] - first[b]) / np.maximum(tot[b], 1)
        bo = b[np.argsort(-lean, kind="stable")]
        cuts = [bo[i:i + size] for i in range(0, len(bo), size)]
        if len(cuts) > 1 and len(cuts[-1]) < 3:
            cuts[-2] = np.concatenate([cuts[-2], cuts[-1]])
            cuts.pop()
        out.extend(cuts)
    return out


def redeal(types, rng, mode="pos-len", sweeps=20):
    """Nonsense word types from the real ones by swapping signs between slots of one class,
    keeping every type distinct.
      mix      any slot with any slot: only the sign frequencies and the word lengths survive
      pos      first with first, last with last, middle with middle, across all lengths
      pos-len  the same, but only between words of the same length
      col-len  the same position index, between words of the same length
    """
    words = [list(w) for w in types]
    have = set(map(tuple, words))
    groups = defaultdict(list)
    for wi, w in enumerate(words):
        n = len(w)
        for i in range(n):
            cls = "i" if i == 0 else "f" if i == n - 1 else "m"
            if mode == "mix":
                key = 0
            elif mode == "pos":
                key = cls
            elif mode == "pos-len":
                key = (n, cls)
            else:
                key = (n, i)
            groups[key].append((wi, i))
    slot_groups = [gp for gp in groups.values() if len(gp) >= 2]
    sizes = [len(gp) for gp in slot_groups]
    for _ in range(sweeps * sum(sizes)):
        gp = rng.choices(slot_groups, sizes)[0]
        (w1, i1), (w2, i2) = rng.sample(gp, 2)
        a, b = words[w1][i1], words[w2][i2]
        if a == b:
            continue
        if w1 == w2:
            new = words[w1][:]
            new[i1], new[i2] = b, a
            t = tuple(new)
            if t in have:
                continue
            have.discard(tuple(words[w1]))
            words[w1] = new
            have.add(t)
            continue
        n1, n2 = words[w1][:], words[w2][:]
        n1[i1], n2[i2] = b, a
        t1, t2 = tuple(n1), tuple(n2)
        if t1 in have or t2 in have or t1 == t2:
            continue
        have.discard(tuple(words[w1]))
        have.discard(tuple(words[w2]))
        words[w1], words[w2] = n1, n2
        have.add(t1)
        have.add(t2)
    return [tuple(w) for w in words]


def within_word_shuffle(types, rng):
    out, have = [], set()
    for w in types:
        s = list(w)
        for _ in range(20):
            rng.shuffle(s)
            if tuple(s) not in have:
                break
        have.add(tuple(s))
        out.append(tuple(s))
    return sorted(set(out))

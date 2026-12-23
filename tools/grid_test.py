"""Does the sign grid (which signs share a consonant, which share a vowel) show up in the texts?

Three statistics on word types, all on plain grid signs only:
  A. Minimal pairs: two word types of equal length that differ in one position. Count the pairs
     whose two differing signs share a consonant, share a vowel, or either.
  B. Neighbours: adjacent different signs inside a word that share a vowel, or a consonant.
  C. Glides: a sign with vowel I followed by a J sign, or vowel U followed by a W sign.

Null 1 (labels): the (consonant, vowel) labels are permuted among the signs that occur, so the
grid keeps its shape and the text is untouched. This asks whether THIS assignment of values is
special. Null 2 (order, for B and C): the signs of each word are shuffled inside the word.

Usage: python3 -I tools/grid_test.py --corpus la [--perms 5000] [--seed 1] [--min-len 2]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402


def minimal_pairs(types):
    """(sign a, sign b, position class) for each pair of types differing in one position."""
    buckets = defaultdict(list)
    for w in types:
        for i in range(len(w)):
            buckets[(len(w), i, w[:i], w[i + 1:])].append(w[i])
    out = []
    for (n, i, _, _), signs in buckets.items():
        signs = sorted(set(signs))
        pos = "initial" if i == 0 else "final" if i == n - 1 else "medial"
        for x in range(len(signs)):
            for y in range(x + 1, len(signs)):
                out.append((signs[x], signs[y], pos))
    return out


def neighbours(types):
    return [(a, b) for w in types for a, b in zip(w, w[1:]) if a != b]


def stats(pairs_ix, cons, vow):
    a, b = pairs_ix[:, 0], pairs_ix[:, 1]
    sc = cons[a] == cons[b]
    sv = vow[a] == vow[b]
    return int(sc.sum()), int(sv.sum()), int((sc | sv).sum())


def glides(pairs_ix, cons, vow, ci, cj, cu, cw):
    a, b = pairs_ix[:, 0], pairs_ix[:, 1]
    return int(((vow[a] == ci) & (cons[b] == cj)).sum() + ((vow[a] == cu) & (cons[b] == cw)).sum())


def pval(real, null):
    null = np.asarray(null)
    return (1 + int((null >= real).sum())) / (1 + len(null))


def z(real, null):
    null = np.asarray(null, dtype=float)
    sd = null.std(ddof=1)
    return (real - null.mean()) / sd if sd > 0 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-len", type=int, default=2)
    a = ap.parse_args()
    types = [w for w in lab.word_types(lab.select(a.corpus), min_len=a.min_len)]
    grid = sorted({s for w in types for s in w if lab.cv(s)})
    ix = {s: i for i, s in enumerate(grid)}
    cnames = sorted({lab.cv(s)[0] for s in grid})
    vnames = sorted({lab.cv(s)[1] for s in grid})
    cons = np.array([cnames.index(lab.cv(s)[0]) for s in grid])
    vow = np.array([vnames.index(lab.cv(s)[1]) for s in grid])
    ci, cu = (vnames.index(v) if v in vnames else -1 for v in ("I", "U"))
    cj, cw = (cnames.index(c) if c in cnames else -1 for c in ("J", "W"))

    mp = [(x, y, p) for x, y, p in minimal_pairs(types) if x in ix and y in ix]
    nb = [(x, y) for x, y in neighbours(types) if x in ix and y in ix]
    mp_ix = np.array([(ix[x], ix[y]) for x, y, _ in mp]).reshape(-1, 2)
    nb_ix = np.array([(ix[x], ix[y]) for x, y in nb]).reshape(-1, 2)
    pos = np.array([p for _, _, p in mp])
    print(f"corpus {a.corpus}: {len(types)} word types, {len(grid)} grid signs, "
          f"{len(mp)} minimal pairs, {len(nb)} neighbour pairs")

    rng = np.random.default_rng(a.seed)
    real = {"mp": stats(mp_ix, cons, vow), "nb": stats(nb_ix, cons, vow),
            "gl": glides(nb_ix, cons, vow, ci, cj, cu, cw)}
    for p in ("initial", "medial", "final"):
        real["mp_" + p] = stats(mp_ix[pos == p], cons, vow)
    null = defaultdict(list)
    for _ in range(a.perms):
        perm = rng.permutation(len(grid))
        c2, v2 = cons[perm], vow[perm]
        null["mp"].append(stats(mp_ix, c2, v2))
        null["nb"].append(stats(nb_ix, c2, v2))
        null["gl"].append(glides(nb_ix, c2, v2, ci, cj, cu, cw))
        for p in ("initial", "medial", "final"):
            null["mp_" + p].append(stats(mp_ix[pos == p], c2, v2))

    def row(label, key, n):
        r, nl = real[key], np.array(null[key])
        cells = []
        for k, name in enumerate(("same consonant", "same vowel", "either")):
            cells.append(f"{name} {r[k]} (null {nl[:, k].mean():.1f}, z {z(r[k], nl[:, k]):+.2f}, "
                         f"p {pval(r[k], nl[:, k]):.4f})")
        print(f"{label} [n={n}]: " + "; ".join(cells))

    print("-- label-permutation null")
    row("A minimal pairs, all", "mp", len(mp))
    for p in ("initial", "medial", "final"):
        row(f"A minimal pairs, {p}", "mp_" + p, int((pos == p).sum()))
    row("B neighbours", "nb", len(nb))
    g = np.array(null["gl"])
    print(f"C glides I+J, U+W: {real['gl']} (null {g.mean():.1f}, z {z(real['gl'], g):+.2f}, p {pval(real['gl'], g):.4f})")

    # order null for B and C: shuffle signs inside each word
    r2 = random.Random(a.seed)
    o_nb, o_gl = [], []
    for _ in range(min(a.perms, 2000)):
        sh = []
        for w in types:
            s = list(w)
            r2.shuffle(s)
            sh.append(s)
        n2 = np.array([(ix[x], ix[y]) for x, y in neighbours(sh) if x in ix and y in ix]).reshape(-1, 2)
        o_nb.append(stats(n2, cons, vow))
        o_gl.append(glides(n2, cons, vow, ci, cj, cu, cw))
    o_nb = np.array(o_nb)
    print("-- order null (signs shuffled inside each word)")
    print(f"B neighbours: same consonant {real['nb'][0]} (null {o_nb[:, 0].mean():.1f}, z {z(real['nb'][0], o_nb[:, 0]):+.2f}, "
          f"p {pval(real['nb'][0], o_nb[:, 0]):.4f}); same vowel {real['nb'][1]} (null {o_nb[:, 1].mean():.1f}, "
          f"z {z(real['nb'][1], o_nb[:, 1]):+.2f}, p {pval(real['nb'][1], o_nb[:, 1]):.4f})")
    print(f"C glides: {real['gl']} (null {np.mean(o_gl):.1f}, z {z(real['gl'], o_gl):+.2f}, p {pval(real['gl'], o_gl):.4f})")

    top = Counter((x, y, p) for x, y, p in mp)
    by_pair = Counter()
    for (x, y, p), n in top.items():
        by_pair[(x, y, p)] += n
    print("most frequent alternations:", ", ".join(f"{x}/{y}@{p}x{n}" for (x, y, p), n in by_pair.most_common(15)))


if __name__ == "__main__":
    main()

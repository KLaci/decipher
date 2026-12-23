"""Positional statistics of signs and affix behaviour, on word types of 3+ signs by default.

  1. Positional outliers: which signs stand first, or last, more often than their overall
     frequency predicts. Null: the signs of each word are shuffled inside the word.
  2. Vowel by position: share of E and O signs in the last two positions against elsewhere.
  3. Final classes: share of N R S T consonants, and of E O vowels, in final position.
  4. Attachment: for each sign X, how many types "stem + X" (or "X + stem") have their stem
     attested as a word of its own. Null: final (or initial) signs are redealt among the types of
     the same length, so stems and sign frequencies stay and only the pairing is random.
  5. Paradigms: pairs of endings that alternate on two or more stems. Null: endings are redealt
     among the stems that carry more than one ending.

Usage: python3 -I tools/affix_stats.py --corpus la [--perms 2000] [--seed 1] [--min-len 3]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402


def pos_counts(types):
    first, last, total, lasttwo = Counter(), Counter(), Counter(), Counter()
    for w in types:
        first[w[0]] += 1
        last[w[-1]] += 1
        for s in w:
            total[s] += 1
        for s in w[-2:]:
            lasttwo[s] += 1
    return first, last, total, lasttwo


def shuffle_types(types, rng):
    out = []
    for w in types:
        s = list(w)
        rng.shuffle(s)
        out.append(tuple(s))
    return out


def attach(types, typeset, side):
    c = Counter()
    for w in types:
        if len(w) < 3:
            continue
        stem, x = (w[:-1], w[-1]) if side == "final" else (w[1:], w[0])
        if stem in typeset:
            c[x] += 1
    return c


def redeal(types, rng, side):
    """Redeal final (or initial) signs among types of the same length."""
    by_len = defaultdict(list)
    for w in types:
        by_len[len(w)].append(w)
    out = []
    for n, ws in by_len.items():
        xs = [w[-1] if side == "final" else w[0] for w in ws]
        rng.shuffle(xs)
        for w, x in zip(ws, xs):
            out.append(w[:-1] + (x,) if side == "final" else (x,) + w[1:])
    return out


def paradigm_stat(stem_endings):
    pair = Counter()
    for ends in stem_endings:
        e = sorted(set(ends))
        for i in range(len(e)):
            for j in range(i + 1, len(e)):
                pair[(e[i], e[j])] += 1
    recurrent = sum(1 for n in pair.values() if n >= 2)
    weight = sum(n * (n - 1) // 2 for n in pair.values())
    return recurrent, weight, pair


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-len", type=int, default=3)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    all_types = list(lab.word_types(recs, min_len=2))
    types = [w for w in all_types if len(w) >= a.min_len]
    typeset = set(all_types)
    rng = random.Random(a.seed)
    print(f"corpus {a.corpus}: {len(all_types)} word types of 2+ signs, {len(types)} of {a.min_len}+ signs")

    # 1 positional outliers
    first, last, total, lasttwo = pos_counts(types)
    signs = [s for s, n in total.items() if n >= 5]
    nf, nl = defaultdict(list), defaultdict(list)
    n_eo2, n_fin_cons, n_fin_vow = [], [], []

    def eo2(lt):
        return sum(n for s, n in lt.items() if lab.cv(s) and lab.cv(s)[1] in "EO")

    def fin_cons(ls):
        return sum(n for s, n in ls.items() if lab.cv(s) and lab.cv(s)[0] in ("N", "R", "S", "T"))

    def fin_vow(ls):
        return sum(n for s, n in ls.items() if lab.cv(s) and lab.cv(s)[1] in "EO")

    for _ in range(a.perms):
        f2, l2, _, lt2 = pos_counts(shuffle_types(types, rng))
        for s in signs:
            nf[s].append(f2[s])
            nl[s].append(l2[s])
        n_eo2.append(eo2(lt2))
        n_fin_cons.append(fin_cons(l2))
        n_fin_vow.append(fin_vow(l2))

    def table(real, null, label):
        rows = []
        for s in signs:
            arr = np.array(null[s], dtype=float)
            sd = arr.std(ddof=1)
            zz = (real[s] - arr.mean()) / sd if sd > 0 else 0.0
            p = (1 + int((arr >= real[s]).sum())) / (1 + len(arr))
            rows.append((zz, s, real[s], total[s], arr.mean(), p))
        rows.sort(reverse=True)
        print(f"-- {label}: sign, count there, count anywhere, shuffled mean, z, p (top 10 of {len(signs)} signs with 5+ uses)")
        for zz, s, r, t, m, p in rows[:10]:
            print(f"   {s}\t{r}\t{t}\t{m:.1f}\t{zz:+.2f}\t{p:.4f}")
        return [s for _, s, *_ in rows]

    rank_first = table(first, nf, "word-initial")
    rank_last = table(last, nl, "word-final")
    print("rank order initial:", " ".join(rank_first[:20]))
    print("rank order final:", " ".join(rank_last[:20]))

    def line(label, real, null):
        arr = np.array(null, dtype=float)
        sd = arr.std(ddof=1)
        print(f"{label}: {real} (shuffled mean {arr.mean():.1f}, z {(real - arr.mean()) / sd if sd else 0:+.2f}, "
              f"p {(1 + int((arr >= real).sum())) / (1 + len(arr)):.4f})")

    print("-- vowels and consonant classes by position")
    line("2 E/O signs in the last two positions", eo2(lasttwo), n_eo2)
    line("3a N/R/S/T signs in final position", fin_cons(last), n_fin_cons)
    line("3b E/O signs in final position", fin_vow(last), n_fin_vow)

    # 4 attachment
    for side in ("final", "initial"):
        real = attach(all_types, typeset, side)
        null = defaultdict(list)
        tot_null = []
        for _ in range(a.perms):
            sh = redeal(all_types, rng, side)
            c = attach(sh, typeset, side)
            tot_null.append(sum(c.values()))
            for s in real:
                null[s].append(c[s])
        print(f"-- attachment, {side} sign on an attested stem: total {sum(real.values())} "
              f"(redealt mean {np.mean(tot_null):.1f}, p {(1 + sum(1 for x in tot_null if x >= sum(real.values()))) / (1 + a.perms):.4f})")
        rows = []
        for s, n in real.items():
            arr = np.array(null[s], dtype=float)
            p = (1 + int((arr >= n).sum())) / (1 + len(arr))
            rows.append((p, -n, s, arr.mean()))
        for p, negn, s, m in sorted(rows)[:8]:
            print(f"   {s}\t{-negn}\tredealt mean {m:.2f}\tp {p:.4f}")

    # 5 paradigms
    by_stem = defaultdict(set)
    for w in all_types:
        if len(w) >= 3:
            by_stem[w[:-1]].add(w[-1])
    multi = [sorted(e) for e in by_stem.values() if len(e) >= 2]
    rec, wt, pair = paradigm_stat(multi)
    pool = [x for e in multi for x in e]
    sizes = [len(e) for e in multi]
    nr, nw = [], []
    for _ in range(a.perms):
        for _try in range(50):
            rng.shuffle(pool)
            dealt, k, ok = [], 0, True
            for n in sizes:
                e = pool[k:k + n]
                k += n
                if len(set(e)) < n:
                    ok = False
                    break
                dealt.append(e)
            if ok:
                break
        r2, w2, _ = paradigm_stat(dealt)
        nr.append(r2)
        nw.append(w2)
    print(f"-- paradigms: {len(multi)} stems with 2+ endings, {sum(len(e) * (len(e) - 1) // 2 for e in multi)} ending pairs")
    line("5a ending pairs recurring on 2+ stems", rec, nr)
    line("5b weighted recurrence", wt, nw)
    print("   most recurrent:", ", ".join(f"{x}/{y} x{n}" for (x, y), n in pair.most_common(10)))


if __name__ == "__main__":
    main()

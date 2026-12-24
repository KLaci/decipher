"""Do the words of a corpus come in families, and do signs repeat inside words?

Word types of 2+ signs. Statistics:
  suffix side   pairs of types of equal length (3+ signs) that differ only in the last sign, plus
                pairs where one type (2+ signs) is the other without its last sign
  prefix side   the same at the first sign
  doubled       adjacent identical signs inside a type
Null: nonsense word lists. Signs are swapped between two types of the same length at the same
position, many times, while all types stay distinct; this keeps every sign's frequency at every
position of every word length.

Usage: python3 -I tools/stem_share.py --corpus la [--perms 1000] [--seed 1] [--list]
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402


def stats(types):
    ts = set(types)
    suf = pre = dbl = 0
    by_stem, by_tail = defaultdict(int), defaultdict(int)
    for w in ts:
        if len(w) >= 3:
            by_stem[w[:-1]] += 1
            by_tail[w[1:]] += 1
        if len(w) >= 3 and w[:-1] in ts:
            suf += 1
        if len(w) >= 3 and w[1:] in ts:
            pre += 1
        dbl += sum(1 for a, b in zip(w, w[1:]) if a == b)
    suf += sum(n * (n - 1) // 2 for n in by_stem.values())
    pre += sum(n * (n - 1) // 2 for n in by_tail.values())
    return suf, pre, dbl


def nonsense(types, rng, sweeps=8):
    words = [list(w) for w in types]
    seen = {tuple(w) for w in words}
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    types = sorted(lab.word_types(lab.select(a.corpus), min_len=2))
    real = stats(types)
    null = [stats(nonsense(types, rng)) for _ in range(a.perms)]
    print(f"corpus {a.corpus}: {len(types)} word types of 2+ signs")
    for k, name in enumerate(("suffix side", "prefix side", "doubled signs")):
        xs = [n[k] for n in null]
        mean = sum(xs) / len(xs)
        sd = (sum((x - mean) ** 2 for x in xs) / len(xs)) ** 0.5
        p = (1 + sum(x >= real[k] for x in xs)) / (1 + len(xs))
        print(f"   {name:13s} {real[k]:4d}  nonsense mean {mean:6.1f}  SD {sd:5.2f}  z {(real[k] - mean) / max(sd, 0.5):+.2f}  p {p:.4f}")
    if a.list:
        ts = set(types)
        fam = defaultdict(list)
        for w in ts:
            if len(w) >= 3:
                fam[w[:-1]].append(w)
        for stem, ws in sorted(fam.items()):
            if len(ws) >= 2 or stem in ts:
                print("   " + lab.fmt(stem) + ": " + ", ".join(sorted(lab.fmt(w) for w in ws)) + (" (stem attested)" if stem in ts else ""))


if __name__ == "__main__":
    main()

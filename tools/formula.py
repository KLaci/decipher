"""The formula on stone vessels: do its words recur, and do they keep one order?

Slots are defined by sign patterns read off one half of the open split:
  S1  a word holding *301 right after I or TI
  S2  a word holding SA-SA-RA
  S3  a word of 4+ signs opening with U-NA
  S4  a word opening with I-PI-NA
  S5  a word opening with SI-RU
Damaged words count when the defining signs can be read. Only inscriptions that are not on
tablets, nodules, roundels, sealings or bars are searched.
Statistic: over inscriptions with two or more different slots, the number of slot pairs standing
in the order S1 < S2 < S3 < S4 < S5. Null: the words of each inscription in random order.

Usage: python3 -I tools/formula.py --corpus la-confirm [--perms 20000] [--seed 1] [--list]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

ADMIN = {"tablet", "nodule", "roundel", "sealing", "bar"}


def slot(signs):
    s = [x or "?" for x in signs]
    for i in range(1, len(s)):
        if s[i] == "*301" and s[i - 1] in ("I", "TI"):
            return 1
    for i in range(len(s) - 2):
        if s[i:i + 3] == ["SA", "SA", "RA"]:
            return 2
    if len(s) >= 4 and s[:2] == ["U", "NA"]:
        return 3
    if s[:3] == ["I", "PI", "NA"]:
        return 4
    if s[:2] == ["SI", "RU"]:
        return 5
    return 0


def concordant(seq):
    """Pairs of different slots in rising order, and all pairs of different slots."""
    good = total = 0
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] and seq[j] and seq[i] != seq[j]:
                total += 1
                good += seq[i] < seq[j]
    return good, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la-confirm")
    ap.add_argument("--perms", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    recs = [r for r in lab.select(a.corpus) if r.get("cls") not in ADMIN]
    seqs, per_slot, sites = [], Counter(), {}
    for r in recs:
        seq = [slot(t["signs"]) for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) >= 2]
        found = [x for x in seq if x]
        for x in set(found):
            per_slot[x] += 1
            sites.setdefault(x, set()).add(r.get("site"))
        if found:
            seqs.append((r["id"], seq))
            if a.list:
                print(f"   {r['id']}: slots in order {found}")
    multi = [s for _, s in seqs if len({x for x in s if x}) >= 2]
    good = sum(concordant(s)[0] for s in multi)
    total = sum(concordant(s)[1] for s in multi)
    print(f"corpus {a.corpus}: {len(recs)} inscriptions off the administrative supports, {len(seqs)} with a formula word, "
          f"{len(multi)} with two or more slots")
    for k in range(1, 6):
        print(f"   slot S{k}: {per_slot[k]} inscriptions, {len(sites.get(k, ()))} sites")
    if not total:
        print("no slot pairs to test")
        return
    hits = 0
    for _ in range(a.perms):
        g = 0
        for s in multi:
            t = s[:]
            rng.shuffle(t)
            g += concordant(t)[0]
        hits += g >= good
    print(f"slot pairs in formula order: {good} of {total}; shuffled word order p {(hits + 1) / (a.perms + 1):.5f}")


if __name__ == "__main__":
    main()

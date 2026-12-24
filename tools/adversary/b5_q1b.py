"""Adversary batch 5, Q1 follow-up: where the shared stems sit (types used once against types used
more often), in Linear A and in Linear B cuts, and the false alarm rate of the swap null on a
synthetic word list of Linear A size.

Usage: python3 -I tools/adversary/b5_q1b.py [--procs 8]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402
import stem_share as SS  # noqa: E402
import b5_q1 as Q1  # noqa: E402

KEYS = ("suf_oo", "suf_or", "suf_rr", "pre_oo", "pre_or", "pre_rr")


def split(words, rec):
    """Both statistics split by the use of the two types: o = used once, r = used 2+ times."""
    idx = {w: i for i, w in enumerate(words)}
    o = Counter()
    for side, cut in (("suf", lambda w: w[:-1]), ("pre", lambda w: w[1:])):
        fam = defaultdict(list)
        for w, i in idx.items():
            if len(w) < 3:
                continue
            fam[cut(w)].append(i)
            j = idx.get(cut(w))
            if j is not None:
                o[side + "_" + "".join(sorted("r" if rec[x] else "o" for x in (i, j)))] += 1
        for members in fam.values():
            for a in range(len(members)):
                for b in range(a + 1, len(members)):
                    o[side + "_" + "".join(sorted("r" if rec[x] else "o" for x in (members[a], members[b])))] += 1
    return o


def freq_job(arg):
    label, cnt_items, perms, seed = arg
    cnt = dict(cnt_items)
    types = sorted(cnt)
    rec = [cnt[w] >= 2 for w in types]
    rng = random.Random(seed)
    real = split(types, rec)
    null = [split(SS.nonsense(types, rng), rec) for _ in range(perms)]
    out = f"{label:12s} types {len(types)}, used once {rec.count(False)}, used 2+ times {rec.count(True)}"
    for k in KEYS:
        xs = [n[k] for n in null]
        mean = sum(xs) / len(xs)
        sd = (sum((x - mean) ** 2 for x in xs) / len(xs)) ** 0.5
        p = (1 + sum(x >= real[k] for x in xs)) / (1 + len(xs))
        out += f"\n      {k}: {real[k]:3d} vs {mean:5.1f}  z {(real[k] - mean) / max(sd, 0.5):+5.2f}  p {p:.3f}"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    fj = [("la", sorted(lab.word_types(lab.select("la"), min_len=2).items()), 1000, 1)]
    fj += [(f"lb-cut:{s}", sorted(lab.word_types(lab.select(f"lb-cut:{s}"), min_len=2).items()), 300, 50 + s)
           for s in range(1, 7)]
    cal = [(f"s8|{s}", Q1.synlex(s, 584), 200, 3000 + s, 8, "plain") for s in range(1001, 1241)]
    cal += [(f"s40|{s}", Q1.synlex(s, 584), 200, 4000 + s, 40, "plain") for s in range(1001, 1061)]
    with Pool(a.procs) as pool:
        freq = pool.map(freq_job, fj, chunksize=1)
        res = pool.map(Q1.job, cal, chunksize=2)
    print("== shared stems by the use of the two types (oo both used once, or one of each, rr both used 2+ times)")
    for line in freq:
        print(line)
    print("== false alarms of the swap null on synthetic lists of 584 types (200 lists each; nominal 5 and 1 percent)")
    for g, name in (("s8", "8 sweeps, 240 seeds"), ("s40", "40 sweeps, 60 seeds")):
        rows = [r for r in res if r[0].startswith(g + "|")]
        for k in ("suf", "pre"):
            ps = [r[2][k][4] for r in rows]
            zs = [r[2][k][3] for r in rows]
            print(f"   {name:22s} {k}: p<0.05 in {sum(p < 0.05 for p in ps):3d} of {len(rows)} ({sum(p < 0.05 for p in ps) / len(rows):.1%}), "
                  f"p<0.01 in {sum(p < 0.01 for p in ps):3d} ({sum(p < 0.01 for p in ps) / len(rows):.1%}), "
                  f"z above 4 in {sum(z > 4 for z in zs)}, largest z {max(zs):+.2f}")


if __name__ == "__main__":
    main()

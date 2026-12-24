"""Adversary batch 3, claim N4 (lexical half).

Mode 1 (default): the registered tools/lang_match.py pipeline, unchanged, on disjoint Linear B
chunks. Adds the selector lb-part:<n>:<seed>:<k>, the k-th disjoint run of n clean multi-sign
words in the document order of lab.lb_cut for that seed (k = 0 is lb-size:<n>:<seed> itself).

Mode 2 (--scale): lexical z of single lexica as a function of lexicon size and of the seed of the
lexicon cut, with the same statistic, chain null and z formula as lang_match.py.

Usage:
  python3 -I tools/adversary/b3_n4_lang.py --corpus lb-part:1600:1:0 --nelex F [lang_match options]
  python3 -I tools/adversary/b3_n4_lang.py --scale --nelex F --cog G --corpora lb-size:810:1,... \
      --names nelex:ell,nelex:vep --sizes 200,400,800,0 --reps 5 [--kaphtor DIR] [--perms 200] [--convention lbg]
"""
import argparse
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lang_match as LM  # noqa: E402
import lexica  # noqa: E402


def lb_part(lb, n, seed, k):
    rng = random.Random(seed)
    pool = list(lb)
    rng.shuffle(pool)
    out, cnt, part = [], 0, 0
    for r in pool:
        w = sum(1 for t in r["tokens"] if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 2)
        if w == 0:
            continue
        if part == k:
            out.append(r)
        cnt += w
        if cnt >= n:
            if part == k:
                return out
            part, cnt = part + 1, 0
    raise SystemExit(f"not enough text for part {k} of {n} words")


_orig_select = lab.select


def select(spec):
    if spec.startswith("lb-part:"):
        n, seed, k = (int(x) for x in spec.split(":")[1:4])
        return lb_part(C.load("lb"), n, seed, k)
    return _orig_select(spec)


lab.select = select


def scale():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", action="store_true")
    ap.add_argument("--nelex")
    ap.add_argument("--cog")
    ap.add_argument("--kaphtor")
    ap.add_argument("--corpora", required=True)
    ap.add_argument("--names", default="nelex:ell")
    ap.add_argument("--sizes", default="200,400,800,0")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--perms", type=int, default=200)
    ap.add_argument("--convention", default="lbg")
    a = ap.parse_args()
    lex = lexica.load_all(a.nelex, a.kaphtor, a.cog)
    sizes = [int(x) for x in a.sizes.split(",")]
    print("lexical z (first three signs against the chain null), by corpus, lexicon, lexicon size; "
          f"cut seeds 1..{a.reps}, {a.perms} pseudo lexica, convention {a.convention}")
    for spec in a.corpora.split(","):
        words = sorted(w for w in lab.word_types(lab.select(spec), min_len=2) if all(s in C.BASIC for s in w))
        w3 = [w for w in words if len(w) >= 3]
        for name in a.names.split(","):
            forms = lex[name]
            for size in sizes:
                rows = []
                for seed in range(1, a.reps + 1):
                    lrng = random.Random(f"{seed}:{name}")
                    sub = lrng.sample(forms, size) if size and len(forms) > size else forms
                    full, _ = LM.spelled(sub, a.convention, False)
                    prefixes = {f[:3] for f in full if len(f) >= 3}
                    real = sum(1 for w in w3 if w[:3] in prefixes)
                    chain, flist = LM.Chain(sorted(full)), len(full)
                    pp = []
                    for _ in range(a.perms):
                        pseudo = set(chain.draw(lrng, flist))
                        ppre = {f[:3] for f in pseudo if len(f) >= 3}
                        pp.append(sum(1 for w in w3 if w[:3] in ppre))
                    rows.append((LM.zscore(real, pp), real, statistics.fmean(pp), statistics.pstdev(pp)))
                zs = [r[0] for r in rows]
                print(f"{spec:16s} {name:14s} size {len(sub):5d}  z by cut seed "
                      + " ".join(f"{z:+5.2f}" for z in zs)
                      + f"  mean {statistics.fmean(zs):+5.2f}  seed1: real {rows[0][1]} null {rows[0][2]:.1f} sd {rows[0][3]:.2f}"
                      + f"  (3+ types {len(w3)})")


if __name__ == "__main__":
    if "--scale" in sys.argv:
        scale()
    else:
        LM.main()

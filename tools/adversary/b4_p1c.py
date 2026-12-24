"""Adversary batch 4, P1 follow-up: how much of the twin count of bigram nonsense reuses the stems of the
real matches, and the twin test in each half of the open split.

Usage: .venv/bin/python -I tools/adversary/b4_p1c.py [--n 2000] [--seed 4]
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
from b4_p1 import Model, any_list, near, near_list, redeal, twins_at  # noqa: E402
from names_common import pval  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    la = lab.select("la")
    words = sorted(lab.word_types(la, min_len=3))
    ref = {w for _, _, w in C.words(C.load("lb"), clean=True, min_len=3)}
    is_tw = lambda w: w not in ref and any(t in ref for t in twins_at(w))  # noqa: E731
    hit_stems = {w[:-1] for w in words if is_tw(w) or w in ref}
    la_stems = {w[:-1] for w in words}
    lengths = [len(w) for w in words]
    model = Model(words)
    print(f"seed {a.seed}, n {a.n}; real twins {near(words, ref)}; stems of the real twins and exact matches {len(hit_stems)}; Linear A stems {len(la_stems)}")
    for kind, label in (("pos", "positional frequencies"), ("bi", "bigram chain")):
        tot = reuse = real_stem = novel = 0
        for _ in range(a.n):
            ws = model.sample(rng, lengths, kind, set(words))
            tw = [w for w in ws if is_tw(w)]
            tot += len(tw)
            reuse += sum(w[:-1] in hit_stems for w in tw)
            real_stem += sum(w[:-1] in la_stems and w[:-1] not in hit_stems for w in tw)
            novel += sum(w[:-1] not in la_stems for w in tw)
        print(f"  {label}, real words barred: twins per list {tot / a.n:.2f} = on a stem of a real match {reuse / a.n:.2f} "
              f"+ on another real Linear A stem {real_stem / a.n:.2f} + on a stem no Linear A word has {novel / a.n:.2f}")
        barred = set(words)
        vals = []
        for _ in range(a.n):
            ws = [w for w in model.sample(rng, lengths, kind, barred) if w[:-1] not in hit_stems]
            vals.append(near(ws, ref))
        real_rest = near([w for w in words], ref)
        print(f"     with every word on a stem of a real match thrown out of the nonsense list: mean {sum(vals) / len(vals):.2f}, "
              f"max {max(vals)}, lists reaching {real_rest}: {pval(real_rest, vals):.4f}")

    print("halves of the open split (types of each half; redeal 5000, seed 1)")
    for half in ("explore", "confirm"):
        ws = sorted(lab.word_types([r for r in la if r["half"] == half], min_len=3))
        ne = [w for w in ws if w not in ref]
        n1, _ = redeal(ne, lambda x: near_list(x, ref), 5000, random.Random(1))
        n2, _ = redeal(ne, lambda x: any_list(x, ref), 5000, random.Random(1))
        print(f"  {half}: {len(ws)} types, twins {near(ws, ref)}: redeal mean {sum(n1) / len(n1):.2f}, p {pval(near_list(ne, ref), n1):.4f}; "
              f"exact or twin mean {sum(n2) / len(n2):.2f}, p {pval(any_list(ne, ref), n2):.4f}")
    only = {}
    for half in ("explore", "confirm"):
        only[half] = set(lab.word_types([r for r in la if r["half"] == half], min_len=3))
    tw = [w for w in words if is_tw(w)]
    print(f"  the {len(tw)} twins: explore only {sum(w in only['explore'] and w not in only['confirm'] for w in tw)}, "
          f"confirm only {sum(w in only['confirm'] and w not in only['explore'] for w in tw)}, both {sum(w in only['explore'] and w in only['confirm'] for w in tw)}")


if __name__ == "__main__":
    main()

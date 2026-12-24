"""Adversary batch 4, P3 follow-up: with the six real labels, how many matches would it take to pass the bar?
Tail of the registered null for each count of matched labels.

Usage: .venv/bin/python -I tools/adversary/b4_p3b.py --kaphtor DIR [--draws 20000] [--seed 4]
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402
import vessel_names as VN  # noqa: E402
from b4_p3 import BAR, labels_of  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--draws", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    labels = labels_of(lab.select("la"))
    print(f"seed {a.seed}, draws {a.draws}, bar {BAR}; share of random draws matching k or more of the six real labels")
    for name, entries in VN.load(a.kaphtor).items():
        n = sum(1 for _, v in entries if v)
        pool = [sk for sk, _ in entries]
        real = VN.score(labels, {sk for sk, v in entries if v})
        dist = [Counter(), Counter()]
        for _ in range(a.draws):
            sc = VN.score(labels, set(rng.sample(pool, n)))
            dist[0][sc[0]] += 1
            dist[1][sc[1]] += 1
        for i, rule in enumerate(("strict", "lenient")):
            tail = {k: sum(c for v, c in dist[i].items() if v >= k) / a.draws for k in range(1, 7)}
            need = next((k for k in range(1, 7) if tail[k] < BAR), None)
            print(f"   {name:14s} {rule:7s} real {real[i]}: " + " ".join(f"{k}:{tail[k]:.4f}" for k in range(1, 7))
                  + f"; matches needed to pass the bar: {need}")


if __name__ == "__main__":
    main()

"""H0033: final-vowel twins against a null that redeals the final signs among the target words.

Usage: .venv/bin/python -I tools/names_stem.py --corpus lb-cut:1 [--perms 5000] [--seed 1]
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names_common import lab, lb_types, pval, twins  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--perms", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    words = sorted(lab.word_types(recs, min_len=3))
    skip = {r["id"] for r in recs} if a.corpus.startswith("lb") else set()
    ref = set(lb_types(skip=skip))

    # words with an exact match are removed first, or their stems would be eligible only in the null
    words = [w for w in words if w not in ref]

    def count(ws):
        return sum(w not in ref and any(t in ref for t in twins(w)) for w in ws)

    rng = random.Random(a.seed)
    finals = [w[-1] for w in words]
    real, null = count(words), []
    for _ in range(a.perms):
        rng.shuffle(finals)
        null.append(count([w[:-1] + (f,) for w, f in zip(words, finals)]))
    mean = sum(null) / len(null)
    print(f"corpus {a.corpus}: {len(words)} types without exact match; final-vowel twins {real}; final-sign redeal mean {mean:.2f}, "
          f"max {max(null)}, p {pval(real, null):.4f}")


if __name__ == "__main__":
    main()

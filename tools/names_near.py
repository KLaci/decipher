"""H0031: target words with a final-vowel twin in Linear B, against relabel and order nulls.

Usage: .venv/bin/python -I tools/names_near.py --corpus lb-cut:1 [--perms 2000] [--seed 1]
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
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    words = sorted(lab.word_types(recs, min_len=3))
    skip = {r["id"] for r in recs} if a.corpus.startswith("lb") else set()
    ref = set(lb_types(skip=skip))

    def count(ws, rule):
        return sum(w not in ref and any(t in ref for t in twins(w, rule)) for w in set(ws))

    signs = sorted({s for w in words for s in w})
    rng = random.Random(a.seed)
    nulls = {"relabel": [], "order": []}
    for _ in range(a.perms):
        perm = signs[:]
        rng.shuffle(perm)
        m = dict(zip(signs, perm))
        nulls["relabel"].append([tuple(m[s] for s in w) for w in words])
        nulls["order"].append([tuple(rng.sample(w, len(w))) for w in words])
    print(f"corpus {a.corpus}: {len(words)} types of 3+ signs; Linear B reference types {len(ref)}")
    for rule in ("vowel", "consonant"):
        real = count(words, rule)
        print(f"  final {rule} differs, no exact match: {real}")
        for name, sets in nulls.items():
            vals = [count(s, rule) for s in sets]
            mean = sum(vals) / len(vals)
            print(f"     null {name}: mean {mean:.2f}, max {max(vals)}, p {pval(real, vals):.4f}, ratio {real / max(mean, 1e-9):.1f}")
    print("  vowel-rule matches:", ", ".join(
        f"{lab.fmt(w)}>{'/'.join(lab.fmt(t) for t in twins(w) if t in ref)}"
        for w in words if w not in ref and any(t in ref for t in twins(w))) if not a.corpus.startswith("lb") else "(control, not listed)")


if __name__ == "__main__":
    main()

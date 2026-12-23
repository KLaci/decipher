"""Post hoc check on H0033: the null may make exact matches, which its statistic drops. Count them too."""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names_common import lab, lb_types, pval, twins  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", required=True)
a = ap.parse_args()
recs = lab.select(a.corpus)
ref = set(lb_types(skip={r["id"] for r in recs} if a.corpus.startswith("lb") else set()))
words = [w for w in sorted(lab.word_types(recs, min_len=3)) if w not in ref]


def count(ws):
    return sum(w in ref or any(t in ref for t in twins(w)) for w in ws)


rng = random.Random(1)
finals = [w[-1] for w in words]
null = []
for _ in range(5000):
    rng.shuffle(finals)
    null.append(count([w[:-1] + (f,) for w, f in zip(words, finals)]))
print(f"corpus {a.corpus}: real {count(words)}; exact-or-twin redeal mean {sum(null) / len(null):.2f}, "
      f"max {max(null)}, p {pval(count(words), null):.4f}")

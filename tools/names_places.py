"""H0030: do Linear B place names of Crete match target words more often than other Knossos words?

Usage: .venv/bin/python -I tools/names_places.py --corpus lb-cut:1 [--perms 10000] [--seed 1]
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names_common import C, PLACES, PLACES_2, lab, lb_types, parse, pval, twins  # noqa: E402


def band(n):
    return 1 if n == 1 else 2 if n == 2 else 3 if n <= 5 else 4 if n <= 15 else 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--perms", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    target = set(lab.word_types(recs, min_len=2))
    skip = {r["id"] for r in recs} if a.corpus.startswith("lb") else set()
    freq = lb_types(skip=skip, site="Knossos", min_len=2)
    listed = set(parse(PLACES)) | set(parse(PLACES_2))
    places = [w for w in parse(PLACES) if w in freq]
    pool = defaultdict(list)
    for w in sorted(freq):
        if w not in listed:
            pool[(min(len(w), 5), band(freq[w]))].append(w)
    need = defaultdict(int)
    for w in places:
        need[(min(len(w), 5), band(freq[w]))] += 1
    for k, n in need.items():
        # thin strata borrow from the neighbouring frequency band
        for d in (-1, 1, -2, 2, -3):
            if len(pool[k]) >= 5 * n:
                break
            pool[k] = pool[k] + pool.get((k[0], k[1] + d), [])

    def exact(w):
        return w in target

    def near(w):
        return w not in target and any(t in target for t in twins(w))

    rng = random.Random(a.seed)
    decoys = [[w for k, n in sorted(need.items()) for w in rng.sample(pool[k], n)] for _ in range(a.perms)]
    print(f"corpus {a.corpus}: {len(target)} target types; list entries found at Knossos {len(places)} "
          f"of {len(parse(PLACES))}; strata (length, frequency band): {dict(need)}")
    for name, rule in (("near (final vowel differs, no exact)", near), ("exact", exact),
                       ("exact or near", lambda w: exact(w) or near(w))):
        real = sum(map(rule, places))
        null = [sum(map(rule, d)) for d in decoys]
        print(f"  {name}: places {real} of {len(places)} ({real / len(places):.3f}); decoy lists mean "
              f"{sum(null) / len(null):.2f} ({sum(null) / len(null) / len(places):.3f}), max {max(null)}, p {pval(real, null):.4f}")
        crit = next(k for k in range(len(places) + 2) if pval(k, null) < 0.05)
        print(f"     smallest count with p < 0.05: {crit}")
        hit = [w for w in places if rule(w)]
        print("     matched:", ", ".join(
            f"{lab.fmt(w)}[{'=' if w in target else '/'.join(lab.fmt(t) for t in twins(w) if t in target)}]" for w in hit))
    two = [w for w in parse(PLACES_2) if w in freq]
    print(f"  2-sign list (reported only): exact {[lab.fmt(w) for w in two if exact(w)]}, "
          f"near {[lab.fmt(w) for w in two if near(w)]}, of {len(two)}")


if __name__ == "__main__":
    main()

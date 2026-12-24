"""Adversary batch 4, P1 follow-up: do the registered twin tests (relabel, order, final-sign redeal) fire
on decoy languages and on nonsense lists? Decoy lists are matched to the Linear A types written with
plain grid signs only.

Usage: .venv/bin/python -I tools/adversary/b4_p1b.py --kaphtor DIR [--draws 100] [--seed 4]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402
from b4_p1 import Model, exact, near  # noqa: E402
from names_common import pval  # noqa: E402

TW = {c + v: frozenset(c + x for x in "AEIOU" if x != v) for c in C.CONSONANTS for v in "AEIOU"}
NONE = frozenset()


class Fast:
    """The twin and exact tests through an index of the reference by stem (all signs but the last)."""

    def __init__(self, ref):
        self.by_stem = defaultdict(set)
        for w in ref:
            self.by_stem[w[:-1]].add(w[-1])

    def flags(self, stem, f):
        fin = self.by_stem.get(stem)
        if not fin:
            return False, False
        return f in fin, not fin.isdisjoint(TW.get(f, NONE))

    def near(self, ws):
        n = 0
        for w in set(ws):
            ex, tw = self.flags(w[:-1], w[-1])
            n += tw and not ex
        return n

    def redeal(self, ws, perms, rng):
        """p of the two statistics (twin and no exact; exact or twin) under a redeal of final signs."""
        stems = [self.by_stem.get(w[:-1]) for w in ws]
        finals = [w[-1] for w in ws]

        def count(fs):
            a = b = 0
            for fin, f in zip(stems, fs):
                if fin:
                    ex = f in fin
                    tw = not fin.isdisjoint(TW.get(f, NONE))
                    a += tw and not ex
                    b += tw or ex
            return a, b
        real = count(finals)
        na, nb = [], []
        fs = finals[:]
        for _ in range(perms):
            rng.shuffle(fs)
            x, y = count(fs)
            na.append(x)
            nb.append(y)
        return pval(real[0], na), pval(real[1], nb), sum(na) / perms, sum(nb) / perms


def registered(ws, ref, fast, rng, n_small=200, n_redeal=1000):
    ws = sorted(set(ws))
    real = fast.near(ws)
    signs = sorted({s for w in ws for s in w})
    rel, order = [], []
    for _ in range(n_small):
        perm = signs[:]
        rng.shuffle(perm)
        m = dict(zip(signs, perm))
        rel.append(fast.near([tuple(m[s] for s in w) for w in ws]))
        order.append(fast.near([tuple(rng.sample(w, len(w))) for w in ws]))
    ne = [w for w in ws if w not in ref]
    p1, p2, m1, m2 = fast.redeal(ne, n_redeal, rng)
    return real, exact(ws, ref), pval(real, rel), pval(real, order), p1, p2, m1, m2


def report(label, rows, real_near):
    n = len(rows)
    tw = [r[0] for r in rows]
    share = lambda i: sum(r[i] < 0.05 for r in rows) / n  # noqa: E731
    both = sum(r[2] < 0.05 and r[3] < 0.05 and r[4] < 0.05 for r in rows) / n
    print(f"  {label}: twins mean {sum(tw) / n:.2f}, max {max(tw)}, lists with {real_near} or more {sum(t >= real_near for t in tw) / n:.2f}; "
          f"exact mean {sum(r[1] for r in rows) / n:.2f}; redeal mean {sum(r[6] for r in rows) / n:.2f}")
    print(f"     share of lists with p < 0.05: relabel {share(2):.2f}, order {share(3):.2f}, redeal (twin, no exact) {share(4):.2f}, "
          f"redeal (exact or twin) {share(5):.2f}; relabel and order and redeal together {both:.2f}", flush=True)
    h31 = sum(r[2] < 0.05 and r[3] < 0.05 for r in rows) / n
    la1 = sum(r[4] <= 0.0122 for r in rows) / n
    la2 = sum(r[5] <= 0.0562 for r in rows) / n
    print(f"     relabel and order together (the H0031 rule) {h31:.2f}; lists with a redeal p at or under that of the plain Linear A types: "
          f"twin, no exact (0.0122) {la1:.2f}, exact or twin (0.0562) {la2:.2f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    la = lab.select("la")
    words = sorted(lab.word_types(la, min_len=3))
    ref = {w for _, _, w in C.words(C.load("lb"), clean=True, min_len=3)}
    fast = Fast(ref)
    basic = [w for w in words if all(s in C.BASIC for s in w)]
    lengths = [len(w) for w in basic]
    real_near = near(words, ref)
    assert fast.near(words) == real_near
    print(f"seed {a.seed}, draws {a.draws}")
    print(f"Linear A types of 3+ signs {len(words)}, of them in plain grid signs {len(basic)} "
          f"(lengths {dict(sorted(Counter(lengths).items()))}); twins among all {real_near}, among plain {near(basic, ref)}; "
          f"exact among plain {exact(basic, ref)}")
    for label, ws in (("Linear A itself", words), ("Linear A, plain types only", basic)):
        r = registered(ws, ref, fast, random.Random(a.seed), 1000, 5000)
        print(f"{label}: twins {r[0]}, exact {r[1]}, p relabel {r[2]:.4f}, order {r[3]:.4f}, redeal {r[4]:.4f} (mean {r[6]:.2f}), "
              f"redeal exact or twin {r[5]:.4f} (mean {r[7]:.2f})", flush=True)

    print("decoy languages (Linear B spelling rules), lists of the size and lengths of the plain Linear A types")
    lex = lexica.kaphtor(a.kaphtor)
    want = Counter(lengths)
    for name in ("akkadian", "hebrew", "hittite", "hittite-1936", "luwian", "greek-substrate-words"):
        types = sorted({s for s in (S.spell(ph, "lb") for ph in lex[name]) if s and len(s) >= 3})
        by_len = defaultdict(list)
        for t in types:
            by_len[len(t)].append(t)
        rows = []
        for _ in range(a.draws):
            ws = []
            for n, k in sorted(want.items()):
                ws += rng.sample(by_len[n], min(k, len(by_len[n])))
            if len(ws) < len(basic):
                ws += rng.sample(sorted(set(types) - set(ws)), len(basic) - len(ws))
            rows.append(registered(ws, ref, fast, rng))
        report(f"{name} ({len(types)} types)", rows, real_near)

    print("nonsense lists from Linear A sign statistics, size and lengths of all Linear A types")
    model = Model(words)
    all_len = [len(w) for w in words]
    for kind, label in (("pos", "positional frequencies"), ("bi", "bigram chain, real Linear A words barred")):
        rows = [registered(model.sample(rng, all_len, kind, set(words) if kind == "bi" else frozenset()), ref, fast, rng)
                for _ in range(a.draws)]
        report(label, rows, real_near)

    print("Linear B cut to Linear A size (seeds 1 to 20), its own documents left out of the reference")
    lb = C.load("lb")
    rows = []
    for sd in range(1, 21):
        cut = lab.lb_cut(lb, sd)
        skip = {r["id"] for r in cut}
        rf = {w for r, _, w in C.words(lb, clean=True, min_len=3) if r["id"] not in skip}
        ws = sorted(lab.word_types(cut, min_len=3))
        rows.append(registered(ws, rf, Fast(rf), rng))
    report("Linear B cuts", rows, real_near)


if __name__ == "__main__":
    main()

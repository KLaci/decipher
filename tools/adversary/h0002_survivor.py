"""The part of H0002 that survives (same-consonant minimal pairs) under its free choices,
tested with the frequency-fair label nulls instead of the registered one.

Usage: python3 -I tools/adversary/h0002_survivor.py [--corpus la] [--perms 5000] [--seed 1]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="la")
ap.add_argument("--perms", type=int, default=5000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
recs = lab.select(a.corpus)
rng = np.random.default_rng(a.seed)


def run(label, types, grid="plain", weights=None):
    g = G.Grid(types, grid)
    m = G.mp_matrix(types, g, weights)
    tot, first, last = G.sign_profile(types, g)
    nulls = (("registered", None), ("strata of 5", G.strata_by(tot, 5)), ("strata of 10", G.strata_by(tot, 10)),
             ("bands x lean", G.strata_freq_pos(tot, first, last, 3, 4)))
    out = []
    for key in ("all", "final"):
        real = G.stat3(m[key], g.cons, g.vow)
        cells = []
        for name, st in nulls:
            null = G.label_null(m[key], g, a.perms, rng, st)
            z, p, mean = G.zp(real[0], null[:, 0])
            cells.append(f"{name} p {p:.4f}")
        out.append(f"{key} [n={m[key].sum():.0f}] same consonant {real[0]:.0f}: " + ", ".join(cells))
    print(f"{label} [{len(types)} types, {g.n} signs] | " + " | ".join(out))


full = G.type_counts(recs, min_len=2)
run("registered setting", sorted(full))
run("undotted only", sorted(G.type_counts(recs, min_len=2, strict=True)))
run("extended grid", sorted(full), grid="ext")
run("pure vowels not one series", sorted(full), grid="novowelrow")
run("tokens", sorted(full), weights=full)
run("two-sign types only", sorted(w for w in full if len(w) == 2))
run("types of 3+ signs", sorted(w for w in full if len(w) >= 3))
for label, kw in (("Haghia Triada only", {"site": "Haghia Triada"}), ("without Haghia Triada", {"not_site": "Haghia Triada"}),
                  ("tablets only", {"cls": "tablet"}), ("without tablets", {"not_cls": "tablet"})):
    run(label, sorted(G.type_counts(G.filter_records(recs, **kw), min_len=2)))
for half in ("explore", "confirm"):
    run("half " + half, sorted(G.type_counts([r for r in recs if r.get("half") == half], min_len=2)))

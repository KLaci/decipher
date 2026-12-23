"""Reads saved outputs of tools/grid_test.py and tabulates, per control family, the p-values of
statistic A (same consonant, same vowel, either) and statistic B (same vowel, both nulls).

Usage: python3 -I tools/adversary/summarise_grid_runs.py <dir> <family> [<family> ...]
Files are expected as <dir>/grid_<family>_<seed>.txt
"""
import re
import sys
from pathlib import Path

d = Path(sys.argv[1])
for fam in sys.argv[2:]:
    rows = []
    for f in sorted(d.glob(f"grid_{fam}_*.txt"), key=lambda p: int(p.stem.split("_")[-1])):
        txt = f.read_text()
        a = re.search(r"^A minimal pairs, all \[n=(\d+)\]: same consonant \d+ \(null [\d.]+, z ([+-][\d.]+), p ([\d.]+)\); same vowel \d+ \(null [\d.]+, z ([+-][\d.]+), p ([\d.]+)\); either \d+ \(null [\d.]+, z ([+-][\d.]+), p ([\d.]+)\)", txt, re.M)
        b = re.search(r"^B neighbours \[n=\d+\]: .*?same vowel \d+ \(null [\d.]+, z ([+-][\d.]+), p ([\d.]+)\)", txt, re.M)
        o = re.search(r"^B neighbours: .*?same vowel \d+ \(null [\d.]+, z ([+-][\d.]+), p ([\d.]+)\)", txt, re.M)
        rows.append([float(x) for x in a.groups()] + [float(x) for x in b.groups()] + [float(x) for x in o.groups()])
    n = len(rows)

    def col(i):
        return [r[i] for r in rows]

    def line(name, zi, pi):
        z, p = col(zi), col(pi)
        return (f"{name}: z {min(z):+.2f} to {max(z):+.2f} (mean {sum(z) / n:+.2f}); p<0.01 in {sum(1 for x in p if x < 0.01)} of {n}, "
                f"p<0.05 in {sum(1 for x in p if x < 0.05)} of {n}")
    print(f"== {fam} ({n} seeds), minimal pairs {min(col(0)):.0f} to {max(col(0)):.0f}")
    print("   A " + line("same consonant", 1, 2))
    print("   A " + line("same vowel", 3, 4))
    print("   A " + line("either", 5, 6))
    print("   B " + line("same vowel, label null", 7, 8))
    print("   B " + line("same vowel, order null", 9, 10))

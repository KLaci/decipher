"""Reads saved outputs of tools/affix_stats.py and checks the registered H0005 prediction on each:
A first or second at the start with p below 0.01, and two of RE, RO, TE in the top six at the end
with p below 0.05. Also the largest z of any sign in either table.

Usage: python3 -I tools/adversary/summarise_affix_runs.py <dir> <family> [<family> ...]
Files are expected as <dir>/affix_<family>_<seed>.txt
"""
import re
import sys
from pathlib import Path

d = Path(sys.argv[1])
for fam in sys.argv[2:]:
    met = 0
    a_ok = 0
    zmax = []
    n = 0
    for f in sorted(d.glob(f"affix_{fam}_*.txt"), key=lambda p: int(p.stem.split("_")[-1])):
        n += 1
        txt = f.read_text()
        ini, fin = txt.split("-- word-initial")[1].split("-- word-final")
        fin = fin.split("rank order initial")[0]

        def rows(block):
            out = []
            for line in block.splitlines()[1:]:
                parts = line.split("\t")
                if len(parts) == 6:
                    out.append((parts[0].strip(), float(parts[4]), float(parts[5])))
            return out
        ri, rf = rows(ini), rows(fin)
        a = any(s == "A" and p < 0.01 for s, z, p in ri[:2])
        k = sum(1 for s, z, p in rf[:6] if s in ("RE", "RO", "TE") and p < 0.05)
        a_ok += a
        met += a and k >= 2
        zmax.append(max(z for _, z, _ in ri + rf))
    print(f"{fam}: {n} seeds; A first or second with p<0.01 in {a_ok}; whole prediction met in {met}; largest z of any sign {min(zmax):+.2f} to {max(zmax):+.2f}")

"""Tabulates saved outputs of `h0002_checks.py battery` across corpora.

Usage: python3 -I tools/adversary/summarise_battery.py <file> [<file> ...]
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

txt = "\n".join(Path(f).read_text() for f in sys.argv[1:])
blocks = re.split(r"^corpus ", txt, flags=re.M)[1:]
lab_p = defaultdict(list)
non = defaultdict(list)
for b in blocks:
    for m in re.finditer(r"label null, (.+?): (.+)$", b, re.M):
        for stat, z, p in re.findall(r"(A same consonant|A same vowel|A either|B same vowel) z ([+-][\d.]+) p ([\d.]+)", m.group(2)):
            lab_p[(m.group(1), stat)].append((float(z), float(p)))
    for m in re.finditer(r"registered test on \d+ nonsense texts \((.+?)\): (.+)$", b, re.M):
        for stat, zm, pas, reach in re.findall(r"(A same consonant|A same vowel|A either|B same vowel): nonsense z mean ([+-][\d.]+), passes p<0.01 in (\d+)%, reaches the real z in ([\d.]+)%", m.group(2)):
            non[(m.group(1), stat)].append((float(zm), float(pas), float(reach)))
print(f"{len(blocks)} corpora")
for (null, stat), v in lab_p.items():
    ps = [p for _, p in v]
    zs = [z for z, _ in v]
    print(f"label null {null} | {stat}: z {min(zs):+.2f} to {max(zs):+.2f}; p<0.01 in {sum(1 for p in ps if p < 0.01)} of {len(ps)}, "
          f"p<0.05 in {sum(1 for p in ps if p < 0.05)} of {len(ps)}; largest p {max(ps):.4f}")
for (mode, stat), v in non.items():
    pas = [x[1] for x in v]
    reach = [x[2] for x in v]
    print(f"nonsense {mode} | {stat}: registered test passes in {min(pas):.0f}% to {max(pas):.0f}% of nonsense texts; "
          f"nonsense reaches the real z in {min(reach):.1f}% to {max(reach):.1f}% (below 1% in {sum(1 for r in reach if r < 1)} of {len(reach)} corpora, "
          f"below 5% in {sum(1 for r in reach if r < 5)})")

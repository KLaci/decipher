"""Descriptive catalogue of the Linear A words with an exact or final-vowel match in Linear B."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names_common import C, PLACES, lab, parse, twins  # noqa: E402
from names_context import classes  # noqa: E402

la = lab.select("la")
lb = defaultdict(Counter)
for r, _, w in C.words(C.load("lb"), clean=True, min_len=3):
    lb[w][r["site"]] += 1
occ = defaultdict(list)
for r, _, w in C.words(la, clean=True, min_len=3):
    occ[w].append(r)
qty = defaultdict(list)
for r in la:
    for e in C.entries(r):
        if e["qty"] is not None and e["words"] and e["words"][-1][1]:
            qty[e["words"][-1][0]].append(str(e["qty"]))
cl, places = classes(la), set(parse(PLACES))


def sites(c):
    return ", ".join(f"{s} {n}" for s, n in c.most_common())


for kind in ("exact", "vowel"):
    print(f"| Linear A | Linear B | LA sites (tokens) | LA support | number after it in LA | LB sites (tokens) | place list |\n|---|---|---|---|---|---|---|")
    for w in sorted(occ):
        hits = [w] if w in lb else [t for t in twins(w) if t in lb]
        if not hits or (kind == "exact") != (w in lb):
            continue
        print(f"| {lab.fmt(w)} | {'; '.join(lab.fmt(t) for t in hits)} | {sites(Counter(r['site'] for r in occ[w]))} | "
              f"{', '.join(sorted({r['cls'] for r in occ[w]}))} | {' '.join(qty[w]) or '-'} | "
              f"{'; '.join(sites(lb[t]) for t in hits)} | {'yes' if set(hits) & places else ''} |")
    print()

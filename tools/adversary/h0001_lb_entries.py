"""Why the total-word method has no footing on Linear B: how the entry splitter cuts Linear B
quantities. Counts entries that consist of one logogram and no word, and the logograms that do it.

Usage: python3 -I tools/adversary/h0001_lb_entries.py
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gridlib import C  # noqa: E402

for name in ("lb", "open"):
    recs = C.load(name)
    n = bare = nowords = 0
    which = Counter()
    for r in recs:
        for e in C.entries(r):
            if e["qty"] is None:
                continue
            n += 1
            if not e["words"]:
                nowords += 1
                if len(e["logos"]) == 1:
                    bare += 1
                    which[e["logos"][0]] += 1
    print(f"{name}: {n} entries with a quantity; without any word {nowords} ({nowords / n:.1%}); "
          f"one logogram and no word {bare} ({bare / n:.1%}); most frequent such logograms {which.most_common(10)}")

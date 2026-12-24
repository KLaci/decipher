"""Adversary batch 7: can the tokeniser stop on a record it has never seen? The locked records were
never passed through tools/corpus.py (build_la skips them before it tokenises). Raw strings of the
open split are changed at random and classified again; every exception is counted by its kind.

Usage: .venv/bin/python -I tools/adversary/b7_tok.py [--n 300000]
"""
import argparse
import random
import sys
import traceback
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300000)
    a = ap.parse_args()
    recs = C.load("open")
    raws = sorted({t["raw"] for r in recs for t in r["tokens"] if t.get("raw")})
    glyphs = sorted({t.get("g") or "" for r in recs for t in r["tokens"] if t["t"] == "F"})
    alphabet = sorted({ch for s in raws for ch in s}) + list("[]?()<>*+-/|") + list("\u2080\u2081\u2082\u00b9\u00b2\u00b3\u2044\u2248\u2026\u0323") + [C.LACUNA, " ", "\n"]
    rng = random.Random(7)
    errs, kinds = Counter(), Counter()
    first = {}
    for _ in range(a.n):
        s = list(rng.choice(raws))
        for _k in range(rng.randint(1, 3)):
            op = rng.random()
            pos = rng.randrange(len(s) + 1)
            if op < 0.4:
                s.insert(pos, rng.choice(alphabet))
            elif op < 0.7 and s:
                s.pop(min(pos, len(s) - 1))
            elif s:
                s[min(pos, len(s) - 1)] = rng.choice(alphabet)
        raw = "".join(s)
        g = rng.choice(glyphs) if rng.random() < 0.3 else ""
        try:
            res = C.classify(raw, g)
            for tok in res if isinstance(res, list) else [res]:
                kinds[tok["t"]] += 1
        except Exception as e:  # noqa: BLE001
            key = f"{type(e).__name__} at {traceback.extract_tb(e.__traceback__)[-1].name}"
            errs[key] += 1
            first.setdefault(key, repr(e)[:80])
    print(f"{a.n} changed raw strings classified; token kinds {dict(sorted(kinds.items()))}")
    print(f"exceptions: {sum(errs.values())}")
    for k, n in errs.most_common():
        print(f"   {n} x {k}: {first[k]}")
    # hand-made strings for the one conversion that can stop: int() of a digit that is not 0 to 9
    for raw in ("\u2081\u2044\u2082", "\u00b9\u2044\u00b2", "1\u20442", "\u00b9\u2044\u2082", "\u2460\u2044\u2082", "\u0661\u2044\u0662"):
        try:
            print(f"   fraction written {[hex(ord(c)) for c in raw]}: {C.classify(raw)['v']}")
        except Exception as e:  # noqa: BLE001
            print(f"   fraction written {[hex(ord(c)) for c in raw]}: {type(e).__name__}")
    with_slash = [s for s in raws if "\u2044" in s]
    print(f"raw strings of the open split with a fraction slash: {len(with_slash)} of {len(raws)}; "
          f"numerator characters {sorted({hex(ord(c)) for s in with_slash for c in s.split(chr(0x2044))[0] if not c.isspace()})[:12]}")


if __name__ == "__main__":
    main()

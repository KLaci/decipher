"""Adversary batch 5, Q5 follow-up: why the entries above a cuneiform total line cannot be summed.

Re-reads the texts of data/corpus/cun.json from the CDLI dump with the rules of tools/build_cdli.py
and keeps, for every numeral that is not an exact count, the reason: damaged, a numeral outside the
count series or a fraction, or a count followed by a unit of measure. The re-read numbers are
checked against cun.json.

Usage: python3 -I tools/adversary/b5_q5b.py sources/controls/cdli/cdliatf_unblocked.atf
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_totals as AT  # noqa: E402
import build_cdli as B  # noqa: E402
import corpus as C  # noqa: E402
from b5_q5 import TOT, key, line_reader  # noqa: E402


def parse_line(text):
    """tools/build_cdli.py parse_line, with the reason a quantity is not exact."""
    kinds = []
    for tok in text.split():
        bare = tok.replace("[", "").replace("]", "").translate(B.FLAGS)
        damaged = any(c in tok for c in "[]#?")
        m = B.NUM.match(bare)
        if m:
            unit = m.group(3).split("@")[0]
            frac = m.group(2) is not None
            val = int(m.group(1)) * B.COUNT[unit] if unit in B.COUNT and not frac else None
            kinds.append(("n", val, damaged))
        elif B.UNKNOWN_NUM.match(bare):
            kinds.append(("n", None, True))
        elif bare == "la2":
            kinds.append(("la2", bare, damaged))
        else:
            kinds.append(("w", bare, damaged or bare in ("x", "...", "") or "x" in bare.split("-")))
    out, i = [], 0
    while i < len(kinds):
        kind, val, dmg = kinds[i]
        if kind != "n":
            if val:
                out.append({"t": "W", "signs": val.split("-"), "clean": not dmg})
            i += 1
            continue
        j, total, why = i, 0, set()
        ks = []
        while j < len(kinds) and kinds[j][0] == "n":
            ks.append(kinds[j])
            j += 1
        if j + 1 < len(kinds) and kinds[j][0] == "la2" and kinds[j + 1][0] == "n":
            k = j + 1
            while k < len(kinds) and kinds[k][0] == "n":
                ks.append((kinds[k][0], -kinds[k][1] if kinds[k][1] is not None else None, kinds[k][2]))
                k += 1
            j = k
        for _, v, d in ks:
            if d:
                why.add("damaged")
            elif v is None:
                why.add("other numeral")
            total += v or 0
        prev = kinds[i - 1][1] if i > 0 and kinds[i - 1][0] == "w" else None
        nxt = kinds[j][1] if j < len(kinds) and kinds[j][0] == "w" else None
        if nxt in B.UNITS:
            why.add("unit of measure")
        if total <= 0 and not why:
            why.add("other numeral")
        if prev not in B.DATES:
            out.append({"t": "N", "v": max(total, 0), "ok": not why, "why": sorted(why)})
        i = j
    out.append({"t": "B"})
    return out


def main():
    want = {r["id"]: r for r in C.load("cun")}
    recs, cur = {}, None
    for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("&P"):
            pid = line.split()[0][1:]
            cur = {"id": pid, "doc": pid, "tokens": []} if pid in want and pid not in recs else None
            if cur:
                recs[pid] = cur
        elif cur is not None:
            m = B.LINE.match(line)
            if m:
                cur["tokens"].extend(parse_line(m.group(1)))
    same = sum([(t["v"], t["ok"]) for t in recs[i]["tokens"] if t["t"] == "N"] ==
               [(t["v"], t["ok"]) for t in want[i]["tokens"] if t["t"] == "N"] for i in recs)
    print(f"texts re-read {len(recs)} of {len(want)}; numbers identical to cun.json in {same}")
    allwhy = Counter()
    for r in recs.values():
        for t in r["tokens"]:
            if t["t"] == "N":
                allwhy["exact count" if t["ok"] else "+".join(t["why"])] += 1
    print("all numerals: " + ", ".join(f"{k} {v}" for k, v in allwhy.most_common()))
    out = Counter()
    for r in recs.values():
        f1 = line_reader(r)
        toks = f1["tokens"]
        ents = [e for e in C.entries(f1) if e["qty"] is not None]
        q = [e["qty"] if e["exact"] else None for e in ents]
        if sum(x is not None for x in q) < 3:
            continue
        is_tot = [any(clean and key(w) in TOT for w, clean in e["words"]) for e in ents]
        hits = AT.sum_hits(q)
        for k in range(len(q)):
            if not is_tot[k] or not q[k]:
                continue
            j = k - 1
            while j >= 0 and is_tot[j]:
                j -= 1
            items = []
            while j >= 0 and not is_tot[j]:
                items.append(j)
                j -= 1
            if len(items) < 2:
                out["fewer than two entries above"] += 1
                continue
            whys = set()
            for i in items:
                if q[i] is None:
                    whys.update(toks[ents[i]["at"]].get("why", ["?"]))
            if not whys:
                out["every entry above is an exact count"] += 1
                out["   of these, the total is the sum of the run directly above (the statistic)"] += k in hits
                out["   of these, the total is the sum of all entries above"] += sum(q[i] for i in items) == q[k]
            elif "damaged" in whys:
                out["a damaged number above"] += 1
            else:
                out["no damage, but a measured quantity or a numeral the reader does not count"] += 1
                out["   statistic hit all the same"] += k in hits
    print("total lines with an exact count, in texts with 3+ exact counts:")
    for k, v in out.items():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()

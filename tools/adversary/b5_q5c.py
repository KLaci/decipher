"""Adversary batch 5, Q5 follow-up: the cuneiform control with the damage rule of the Linear A reader.

tools/corpus.py keeps a dotted (damaged but read) Linear A number as exact. tools/build_cdli.py
drops every cuneiform number that carries the flag # (damaged but read). Here the dump is read
again with # allowed on numbers (brackets and ? still make a number inexact), same one-in-eight
hash, same rule of three exact counts, and the unchanged statistic is run on 20 + 20 draws with
the corpus as built and with the line reader of b5_q5.py.

Usage: python3 -I tools/adversary/b5_q5c.py sources/controls/cdli/cdliatf_unblocked.atf [--perms 2000] [--procs 8]
"""
import argparse
import hashlib
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_cdli as B  # noqa: E402
import corpus as C  # noqa: E402
import lab  # noqa: E402
from b5_q5 import TOT, analyse, cun_head, line_reader, oracle, show_oracle  # noqa: E402


def parse_line(text, hash_ok):
    kinds = []
    for tok in text.split():
        bare = tok.replace("[", "").replace("]", "").translate(B.FLAGS)
        damaged = any(c in tok for c in "[]#?")
        m = B.NUM.match(bare)
        if m:
            unit = m.group(3).split("@")[0]
            frac = m.group(2) is not None
            val = int(m.group(1)) * B.COUNT[unit] if unit in B.COUNT and not frac else None
            kinds.append(("n", val, any(c in tok for c in "[]?") if hash_ok else damaged))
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
        j, total, exact = i, 0, True
        while j < len(kinds) and kinds[j][0] == "n":
            exact = exact and kinds[j][1] is not None and not kinds[j][2]
            total += kinds[j][1] or 0
            j += 1
        if j + 1 < len(kinds) and kinds[j][0] == "la2" and kinds[j + 1][0] == "n":
            k = j + 1
            while k < len(kinds) and kinds[k][0] == "n":
                exact = exact and kinds[k][1] is not None and not kinds[k][2]
                total -= kinds[k][1] or 0
                k += 1
            j = k
        prev = kinds[i - 1][1] if i > 0 and kinds[i - 1][0] == "w" else None
        nxt = kinds[j][1] if j < len(kinds) and kinds[j][0] == "w" else None
        if prev not in B.DATES:
            out.append({"t": "N", "v": max(total, 0), "ok": bool(exact and nxt not in B.UNITS and total > 0)})
        i = j
    out.append({"t": "B"})
    return out


def build(src, hash_ok):
    recs, cur, lang = [], None, ""

    def close():
        if cur and lang == "sux" and sum(1 for t in cur["tokens"] if t["t"] == "N" and t["ok"]) >= 3:
            recs.append(cur)

    for line in open(src, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("&P"):
            close()
            pid = line.split()[0][1:]
            keep = int(hashlib.sha1(pid.encode()).hexdigest(), 16) % 8 == 0
            cur, lang = ({"id": pid, "doc": pid, "site": "", "support": "Tablet", "cls": "tablet", "tokens": []}
                         if keep else None), ""
        elif cur is None:
            continue
        elif line.startswith("#atf: lang"):
            lang = line.split("lang", 1)[1].strip()
        else:
            m = B.LINE.match(line)
            if m:
                cur["tokens"].extend(parse_line(m.group(1), hash_ok))
    close()
    return recs


def draw(arg):
    label, recs, perms = arg
    f1 = [line_reader(r) for r in recs]
    return label, analyse({"as built": (recs, None), "line reader": (f1, None)}, perms, 1, TOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    strict = build(a.src, False)
    cun = C.load("cun")
    print(f"check: the rules of build_cdli.py give {len(strict)} texts; cun.json has {len(cun)}; same ids "
          f"{[r['id'] for r in strict] == [r['id'] for r in cun]}; same tokens "
          f"{all(x['tokens'] == y['tokens'] for x, y in zip(strict, cun))}")
    fair = build(a.src, True)
    n_ok = lambda rs: sum(1 for r in rs for t in r["tokens"] if t["t"] == "N" and t["ok"])  # noqa: E731
    n_all = lambda rs: sum(1 for r in rs for t in r["tokens"] if t["t"] == "N")  # noqa: E731
    print(f"with # allowed on numbers: {len(fair)} texts; exact counts {n_ok(fair)} of {n_all(fair)} numbers "
          f"(as built: {n_ok(strict)} of {n_all(strict)})")
    jobs = [(f"entries:970:{s}", lab.acct_docs(fair, 0, s, entries=970), a.perms) for s in range(1, 21)]
    jobs += [(f"docs:144:{s}", lab.acct_docs(fair, 144, s), a.perms) for s in range(1, 21)]
    with Pool(a.procs) as pool:
        out = pool.map(draw, jobs, chunksize=1)
    for fam in ("entries:970", "docs:144"):
        rows = [r for s, r in out if s.startswith(fam)]
        print(f"== {fam}, {len(rows)} draws, {a.perms} shuffles each, # allowed on numbers")
        for n in ("as built", "line reader"):
            first = both = fw01 = fw05 = pw01 = other = 0
            others, rates = Counter(), []
            for r in rows:
                x = r["readers"][n]
                tw = x["tot"]
                best = min(tw, key=lambda t: (t[4], t[5])) if tw else None
                first += bool(best) and best[5] == 1 and best[1] > 0
                both += bool(best) and best[5] == 1 and best[4] < 0.01
                fw01 += bool(best) and best[4] < 0.01
                fw05 += bool(best) and best[4] < 0.05
                pw01 += any(t[3] < 0.01 for t in tw)
                rates += [f"{t[1]}/{t[2]}" for t in tw if t[0] == "szunigin"]
                non = [w for w, _, _ in x["sig"] if w not in TOT]
                other += bool(non)
                others.update(non)
            print(f"   {n}: total word most hit in {first}; most hit and family-wise < 0.01 in {both}; family-wise < 0.01 in {fw01}, "
                  f"< 0.05 in {fw05}; pointwise < 0.01 in {pw01}; another word family-wise < 0.01 in {other}: "
                  + ", ".join(f"{w} x{c}" for w, c in others.most_common(6)))
            print(f"      szunigin hits/entries per draw: {' '.join(rates)}")
    real, null = oracle([line_reader(r) for r in fair], TOT, cun_head, 20, 7)
    show_oracle(f"== oracle, {len(fair)} texts with # allowed on numbers, line reader", real, null)


if __name__ == "__main__":
    main()

"""Adversary batch 5, Q5 (H0035): would a fair reader have found the total word of the solved accounts?

The statistic is that of tools/acct_totals.py (doc_entries and sum_hits are imported, the quantity
shuffle is the same and uses the same random draws). Readers compared on the same documents:
  F0   the corpus as built (words run up to the next number, across lines)
  F1   line reader: the words of a line belong to the number on that line; lines without a number
       and inline ATF comments are left out
  F1m  F1 with the three spellings of the total word counted as one word
The oracle part counts how many total lines are sums at all, under wider definitions of a sum.

Usage: python3 -I tools/adversary/b5_q5.py [--perms 2000] [--procs 6] [--draws 20]
"""
import argparse
import random
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_totals as AT  # noqa: E402
import corpus as C  # noqa: E402
import lab  # noqa: E402

TOT = frozenset({"szunigin", "szu-nigin2", "szu-nigin"})
LBTOT = frozenset({"TO-SO", "TO-SA", "TO-SO-DE", "TO-SA-DE", "TO-SO-PA"})


def key(w):
    return "-".join(x or "?" for x in w)


def line_reader(rec):
    out, line, skipping = [], [], False

    def flush():
        ns = [i for i, t in enumerate(line) if t["t"] == "N"]
        for a, i in enumerate(ns):
            end = ns[a + 1] if a + 1 < len(ns) else len(line)
            lo = 0 if a == 0 else i + 1
            out.extend(t for t in line[lo:end] if t["t"] == "W")
            out.append(line[i])
        out.append({"t": "B"})
        line.clear()

    for t in rec["tokens"]:
        if t["t"] == "B":
            flush()
            skipping = False
            continue
        if t["t"] == "W":
            k = key(t["signs"])
            if k == "($":
                skipping = True
                continue
            if k == "$)":
                skipping = False
                continue
            if skipping:
                continue
        line.append(t)
    if line:
        flush()
    return dict(rec, tokens=out)


def analyse(readers, perms, seed, total):
    """readers: {name: (records, merge set or None)}; all hold the same quantities."""
    names = list(readers)
    docs = {n: AT.doc_entries(r, False) for n, (r, _) in readers.items()}
    base = docs[names[0]]
    keys = {}
    for n in names:
        assert len(docs[n]) == len(base), (n, len(docs[n]), len(base))
        merge = readers[n][1]
        keys[n] = []
        for a, b in zip(base, docs[n]):
            qa, qb = [q for _, q in a], [q for _, q in b]
            assert qa[:len(qb)] == qb and all(x is None for x in qa[len(qb):]), n
            keys[n].append([frozenset(("TOTAL" if merge and key(w) in merge else key(w)) for w in ws) for ws, _ in b])
    real_q = [[q for _, q in ents] for ents in base]

    def tally(qlists):
        cnt, n_hit = {n: Counter() for n in names}, 0
        for d, q in enumerate(qlists):
            hits = AT.sum_hits(q)
            n_hit += len(hits)
            for k in hits:
                for n in names:
                    ks = keys[n][d]
                    if k < len(ks):
                        cnt[n].update(ks[k])
        return cnt, n_hit

    real, n_hit = tally(real_q)
    occ = {n: Counter(w for d, ents in enumerate(docs[n]) for k, (_, q) in enumerate(ents) if q is not None
                      for w in keys[n][d][k]) for n in names}
    rng = random.Random(seed)
    null_max, null_ge, null_tot = {n: [] for n in names}, {n: Counter() for n in names}, []
    for _ in range(perms):
        perm_q = []
        for q in real_q:
            idx = [i for i, x in enumerate(q) if x is not None]
            vals = [q[i] for i in idx]
            rng.shuffle(vals)
            p = list(q)
            for i, v in zip(idx, vals):
                p[i] = v
            perm_q.append(p)
        cnt, t = tally(perm_q)
        null_tot.append(t)
        for n in names:
            null_max[n].append(max(cnt[n].values()) if cnt[n] else 0)
            for w, c in real[n].items():
                if cnt[n].get(w, 0) >= c:
                    null_ge[n][w] += 1
    res = {"docs": len(base), "entries": sum(len(e) for e in base), "hits": n_hit,
           "null_hits": sum(null_tot) / len(null_tot), "readers": {}}
    for n in names:
        def fw(c, n=n):
            return (1 + sum(1 for x in null_max[n] if x >= c)) / (1 + perms)

        top = real[n].most_common(1)[0] if real[n] else ("", 0)
        tw = []
        for w in sorted(total | {"TOTAL"}):
            if occ[n].get(w):
                c = real[n].get(w, 0)
                rank = 1 + sum(1 for v in real[n].values() if v > c)
                tw.append((w, c, occ[n][w], (1 + null_ge[n][w]) / (1 + perms) if c else 1.0, fw(c) if c else 1.0, rank))
        sig = [(w, c, occ[n][w]) for w, c in real[n].most_common(40) if fw(c) < 0.01]
        res["readers"][n] = {"top": (top[0], top[1], occ[n].get(top[0], 0), fw(top[1]) if top[1] else 1.0), "tot": tw,
                             "sig": sig, "null_max": sum(null_max[n]) / perms}
    return res


def draw(arg):
    spec, perms = arg
    recs = lab.select(spec)
    f1 = [line_reader(r) for r in recs]
    return spec, analyse({"F0": (recs, None), "F1": (f1, None), "F1m": (f1, TOT)}, perms, 1, TOT)


def oracle(records, total, head_of, shuffles, seed, min_exact=3):
    """Counts over total lines with an exact quantity, in the real order and with quantities shuffled."""
    rng = random.Random(seed)
    real, null = Counter(), Counter()
    for r in records:
        ents = [e for e in C.entries(r) if e["qty"] is not None]
        q = [e["qty"] if e["exact"] else None for e in ents]
        if sum(x is not None for x in q) < min_exact:
            continue
        is_tot = [any(clean and key(w) in total for w, clean in e["words"]) for e in ents]
        heads = [head_of(e, total) for e in ents]
        if not any(is_tot):
            continue

        def score(q, out):
            hits = AT.sum_hits(q)
            for k in range(len(q)):
                if not is_tot[k] or q[k] is None or q[k] == 0:
                    continue
                out["total lines"] += 1
                stat = k in hits
                j = k - 1
                while j >= 0 and is_tot[j]:
                    j -= 1
                items = []
                while j >= 0 and not is_tot[j]:
                    items.append(j)
                    j -= 1
                out["with 2+ entries above"] += len(items) >= 2
                sect = len(items) >= 2 and all(q[i] is not None for i in items) and sum(q[i] for i in items) == q[k]
                col = [i for i in items if heads[i] is not None and heads[i] == heads[k]]
                colsum = len(col) >= 2 and all(q[i] is not None for i in col) and sum(q[i] for i in col) == q[k]
                out["damaged or measured entry above"] += len(items) >= 2 and any(q[i] is None for i in items)
                out["statistic (run directly above)"] += stat
                out["all entries since the last total"] += sect
                out["entries with the same goods since the last total"] += colsum
                out["any of the three"] += stat or sect or colsum

        score(q, real)
        idx = [i for i, x in enumerate(q) if x is not None]
        for _ in range(shuffles):
            vals = [q[i] for i in idx]
            rng.shuffle(vals)
            p = list(q)
            for i, v in zip(idx, vals):
                p[i] = v
            score(p, null)
    return real, {k: v / shuffles for k, v in null.items()}


def cun_head(e, total):
    ws = [key(w) for w, _ in e["words"] if key(w) not in total]
    return ws[0] if ws else None


def lb_head(e, total):
    return e["logos"][-1] if e["logos"] else None


def show_oracle(title, real, null):
    print(title)
    for k in ("total lines", "with 2+ entries above", "damaged or measured entry above", "statistic (run directly above)",
              "all entries since the last total", "entries with the same goods since the last total", "any of the three"):
        print(f"   {k:50s} {real.get(k, 0):5d}   with quantities shuffled {null.get(k, 0):7.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--draws", type=int, default=20)
    a = ap.parse_args()
    specs = [(f"cun-entries:970:{s}", a.perms) for s in range(1, a.draws + 1)] + \
            [(f"cun:144:{s}", a.perms) for s in range(1, a.draws + 1)]
    with Pool(a.procs) as pool:
        out = pool.map(draw, specs, chunksize=1)
    for fam in ("cun-entries:970", "cun:144"):
        rows = [(s, r) for s, r in out if s.startswith(fam + ":")]
        print(f"== {fam}, {len(rows)} draws, {a.perms} shuffles each")
        for s, r in rows:
            print(f"   {s}: {r['docs']} documents, {r['entries']} entries, sum hits {r['hits']} (shuffled {r['null_hits']:.1f})")
            for n, x in r["readers"].items():
                t = x["top"]
                print(f"      {n:3s} null max {x['null_max']:5.2f} | top {t[0]} {t[1]}/{t[2]} fw {t[3]:.4f} | total word: "
                      + ("; ".join(f"{w} {c}/{o} p {pw:.4f} fw {pf:.4f} rank {rk}" for w, c, o, pw, pf, rk in x["tot"]) or "absent")
                      + " | fw<0.01: " + (", ".join(f"{w} {c}/{o}" for w, c, o in x["sig"][:6]) or "none"))
        for n in ("F0", "F1", "F1m"):
            first = both = fw01 = fw05 = pw01 = present = other = 0
            others = Counter()
            for _, r in rows:
                x = r["readers"][n]
                tw = x["tot"]
                present += bool(tw)
                best = min(tw, key=lambda t: (t[4], t[5])) if tw else None
                first += bool(best) and best[5] == 1 and best[1] > 0
                both += bool(best) and best[5] == 1 and best[4] < 0.01
                fw01 += bool(best) and best[4] < 0.01
                fw05 += bool(best) and best[4] < 0.05
                pw01 += any(t[3] < 0.01 for t in tw)
                non = [w for w, _, _ in x["sig"] if w not in TOT and w != "TOTAL"]
                other += bool(non)
                others.update(non)
            print(f"   reader {n}: total word present in {present}; most hit in {first}; most hit and family-wise < 0.01 in {both} "
                  f"(registered criterion); family-wise < 0.01 in {fw01}, < 0.05 in {fw05}; pointwise < 0.01 in {pw01}; "
                  f"some other word family-wise < 0.01 in {other}: " + ", ".join(f"{w} x{c}" for w, c in others.most_common(8)))
    cun = C.load("cun")
    f1 = [line_reader(r) for r in cun]
    real, null = oracle(f1, TOT, cun_head, 20, 7)
    show_oracle(f"== oracle, all {len(cun)} cuneiform accounts, line reader: lines with a total word and an exact count", real, null)
    bare = dated = n_hits = 0
    for r0, r1 in zip(cun, f1):
        e0 = [e for e in C.entries(r0) if e["qty"] is not None]
        e1 = [e for e in C.entries(r1) if e["qty"] is not None]
        q = [e["qty"] if e["exact"] else None for e in e1]
        if sum(x is not None for x in q) < 3:
            continue
        for k in AT.sum_hits(q):
            n_hits += 1
            bare += not e1[k]["words"]
            dated += bool({key(w) for w, _ in e0[k]["words"]} & {"mu", "iti", "u4"})
    print(f"   sum hits in all accounts: {n_hits}; on a line with no word (bare number) {bare}; "
          f"with a date word in the entry as built {dated}")
    la = AT.doc_entries(lab.select("la"), False)
    sizes, hit_sizes = Counter(), Counter()
    for ents in la:
        hits = AT.sum_hits([q for _, q in ents])
        for k, (ws, q) in enumerate(ents):
            if ("KU", "RO") in ws and q is not None:
                sizes[len(ws)] += 1
                if k in hits:
                    hit_sizes[len(ws)] += 1
    print(f"== Linear A: clean words in the entries of KU-RO {dict(sizes)}; in its sum-hit entries {dict(hit_sizes)}")
    lbm = lab.select("lbm")
    real, null = oracle(lbm, LBTOT, lb_head, 20, 8)
    show_oracle("== oracle, Linear B with measures joined: entries with a form of the total word and an exact quantity", real, null)
    r = analyse({"lbm": (lbm, None), "lbm, forms of the total word as one": (lbm, LBTOT)}, min(a.perms, 1000), 1, LBTOT)
    print(f"== Linear B, measures joined: {r['docs']} documents, {r['entries']} entries, sum hits {r['hits']} (shuffled {r['null_hits']:.1f})")
    for n, x in r["readers"].items():
        t = x["top"]
        print(f"   {n}: null max {x['null_max']:.2f} | top {t[0]} {t[1]}/{t[2]} fw {t[3]:.4f} | "
              + "; ".join(f"{w} {c}/{o} p {pw:.4f} fw {pf:.4f} rank {rk}" for w, c, o, pw, pf, rk in x["tot"]))


if __name__ == "__main__":
    main()

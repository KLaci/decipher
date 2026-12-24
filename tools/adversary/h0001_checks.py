"""Adversary checks for H0001 (total word from arithmetic). Imports the registered code and
varies the free choices and the null around it.

Usage: python3 -I tools/adversary/h0001_checks.py <part> [--corpus la] [--perms 2000] [--seed 1]
Parts: hits, variants, grid, nulls, decoy, loo, halves, seeds, bigperm, maxhit, plant, more
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import acct_totals as AT  # noqa: E402


def doc_entries(records, by_doc=False, exact_only=True, credit="all", keep_meta=False):
    groups = defaultdict(list)
    for r in records:
        groups[r["doc"] if by_doc else r["id"]].append(r)
    docs, meta = [], []
    for key in sorted(groups):
        ents = []
        for r in sorted(groups[key], key=lambda r: r["id"]):
            for e in C.entries(r):
                ws = [w for w, clean in e["words"] if clean]
                if credit == "last":
                    ws = ws[-1:]
                elif credit == "first":
                    ws = ws[:1]
                elif credit == "multi":
                    ws = [w for w in ws if len(w) >= 2]
                ok = e["qty"] is not None and (e["exact"] or not exact_only)
                ents.append((ws, e["qty"] if ok else None))
        if sum(1 for _, q in ents if q is not None) >= 3:
            docs.append(ents)
            meta.append((key, groups[key][0]["site"], groups[key][0].get("half")))
    return (docs, meta) if keep_meta else docs


def sum_hits(qtys, min_run=2, mode="any"):
    """mode any: registered rule. mode all: the run must reach back to the document start or to
    the nearest entry without a usable quantity. mode start: the run must reach the document start."""
    hits = {}
    for k in range(2, len(qtys)):
        if qtys[k] is None or qtys[k] == 0:
            continue
        total, n = 0, 0
        for j in range(k - 1, -1, -1):
            if qtys[j] is None:
                break
            total += qtys[j]
            n += 1
            at_edge = j == 0 or qtys[j - 1] is None
            full = (mode == "any") or (mode == "all" and at_edge) or (mode == "start" and j == 0)
            if n >= min_run and total == qtys[k] and full:
                hits[k] = n
                break
            if total > qtys[k]:
                break
    return hits


def score(docs, qty_lists, min_run=2, mode="any"):
    hit_count = Counter()
    for ents, qtys in zip(docs, qty_lists):
        for k in sum_hits(qtys, min_run, mode):
            for w in set(ents[k][0]):
                hit_count[w] += 1
    return hit_count


def shuffle_q(real_q, rng):
    out = []
    for q in real_q:
        idx = [i for i, x in enumerate(q) if x is not None]
        vals = [q[i] for i in idx]
        rng.shuffle(vals)
        p = list(q)
        for i, v in zip(idx, vals):
            p[i] = v
        out.append(p)
    return out


def familywise(docs, perms, seed, min_run=2, mode="any"):
    real_q = [[q for _, q in ents] for ents in docs]
    hits = score(docs, real_q, min_run, mode)
    occ = Counter(w for ents in docs for ws, q in ents if q is not None for w in set(ws))
    rng = random.Random(seed)
    null_max, top_word = [], Counter()
    for _ in range(perms):
        h = score(docs, shuffle_q(real_q, rng), min_run, mode)
        m = max(h.values()) if h else 0
        null_max.append(m)
        tops = [w for w, c in h.items() if c == m] if m else []
        if len(tops) == 1:
            top_word[tops[0]] += 1
    rows = []
    for w, c in hits.most_common(3):
        p_f = (1 + sum(1 for x in null_max if x >= c)) / (1 + perms)
        rows.append((lab.fmt(w), c, occ[w], p_f))
    return rows, null_max, top_word, hits, occ


def show(label, rows, null_max):
    nm = sorted(null_max)
    top = "; ".join(f"{w} {c}/{o} fw-p {p:.4f}" for w, c, o, p in rows) or "no hits"
    print(f"{label}: {top} | null max mean {sum(nm) / len(nm):.2f}, 95th {nm[int(0.95 * len(nm))]}, max {nm[-1]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    recs = lab.select(a.corpus)

    if a.part == "hits":
        docs, meta = doc_entries(recs, keep_meta=True)
        real_q = [[q for _, q in ents] for ents in docs]
        hits = score(docs, real_q)
        top = hits.most_common(1)[0][0]
        print("top word", lab.fmt(top), hits[top])
        n_docs_with, last_count = 0, 0
        for (key, site, half), ents, qtys in zip(meta, docs, real_q):
            ks = [k for k, (ws, q) in enumerate(ents) if top in ws]
            if not ks:
                continue
            n_docs_with += 1
            h = sum_hits(qtys)
            lastq = max(i for i, q in enumerate(qtys) if q is not None)
            for k in ks:
                run_to_edge = None
                if k in h:
                    j = k - h[k]
                    run_to_edge = j == 0 or qtys[j - 1] is None
                print(f"  {key}\t{site}\t{half}\tentry {k + 1} of {len(ents)}\tqty {qtys[k]}\t"
                      f"{'HIT run ' + str(h[k]) + (' (whole list above)' if run_to_edge else ' (part of the list above)') if k in h else 'no hit' if qtys[k] is not None else 'no exact qty'}"
                      f"\t{'last quantified entry' if k == lastq else ''}")
        print("documents carrying the top word:", n_docs_with)
        sites = Counter(site for (key, site, half), ents in zip(meta, docs) if any(top in ws for ws, _ in ents))
        print("by site:", sites.most_common())
        print("all documents by site:", Counter(m[1] for m in meta).most_common(8))

    elif a.part == "variants":
        for label, kw_doc, kw_stat in [
            ("registered (run 2+, faces apart, exact only, all words)", {}, {}),
            ("min run 3", {}, {"min_run": 3}),
            ("all preceding entries back to a break", {}, {"mode": "all"}),
            ("all preceding entries back to the document start", {}, {"mode": "start"}),
            ("faces joined", {"by_doc": True}, {}),
            ("faces joined, min run 3", {"by_doc": True}, {"min_run": 3}),
            ("faces joined, all preceding back to a break", {"by_doc": True}, {"mode": "all"}),
            ("inexact quantities used", {"exact_only": False}, {}),
            ("inexact quantities used, faces joined", {"exact_only": False, "by_doc": True}, {}),
            ("credit last word of the entry only [unlisted]", {"credit": "last"}, {}),
            ("credit first word of the entry only [unlisted]", {"credit": "first"}, {}),
            ("multi-sign words only [unlisted]", {"credit": "multi"}, {}),
            ("min run 3 and all preceding back to a break", {}, {"min_run": 3, "mode": "all"}),
        ]:
            docs = doc_entries(recs, **kw_doc)
            rows, null_max, _, _, _ = familywise(docs, a.perms, a.seed, **kw_stat)
            show(f"{label} [{len(docs)} docs]", rows, null_max)

    elif a.part == "seeds":
        docs = doc_entries(recs)
        for seed in range(1, 11):
            rows, null_max, _, _, _ = familywise(docs, a.perms, seed)
            show(f"seed {seed}", rows[:1], null_max)

    elif a.part == "nulls":
        docs, meta = doc_entries(recs, keep_meta=True)
        real_q = [[q for _, q in ents] for ents in docs]
        hits = score(docs, real_q)
        top = hits.most_common(1)[0][0]
        slots = [(d, k) for d, ents in enumerate(docs) for k, (ws, q) in enumerate(ents) if top in ws and q is not None]
        rng = random.Random(a.seed)
        # null X: the top word keeps its place and its own set of quantities, but they are permuted
        # among its entries across documents; every other quantity stays where it is
        vals = [real_q[d][k] for d, k in slots]
        cnt = []
        for _ in range(a.perms):
            v = vals[:]
            rng.shuffle(v)
            q2 = [list(q) for q in real_q]
            for (d, k), x in zip(slots, v):
                q2[d][k] = x
            cnt.append(score(docs, q2)[top])
        print(f"null X (top word's quantities permuted across its own entries): real {hits[top]}, "
              f"null mean {sum(cnt) / len(cnt):.2f}, max {max(cnt)}, p {(1 + sum(1 for c in cnt if c >= hits[top])) / (1 + a.perms):.4f}")
        # null Y: the top word's quantities stay; the other quantities of each document are replaced
        # by draws from the pooled quantities of all other entries of the corpus
        pool = [q for d, qs in enumerate(real_q) for k, q in enumerate(qs) if q is not None and (d, k) not in set(slots)]
        sl = set(slots)
        cnt = []
        for _ in range(a.perms):
            q2 = [[(q if (q is None or (d, k) in sl) else rng.choice(pool)) for k, q in enumerate(qs)] for d, qs in enumerate(real_q)]
            cnt.append(score(docs, q2)[top])
        print(f"null Y (other quantities redrawn from the corpus pool): real {hits[top]}, "
              f"null mean {sum(cnt) / len(cnt):.2f}, max {max(cnt)}, p {(1 + sum(1 for c in cnt if c >= hits[top])) / (1 + a.perms):.4f}")
        # null Z: quantities shuffled within the document but the top word's entries keep theirs
        cnt = []
        for _ in range(a.perms):
            q2 = []
            for d, qs in enumerate(real_q):
                idx = [i for i, x in enumerate(qs) if x is not None and (d, i) not in sl]
                v = [qs[i] for i in idx]
                rng.shuffle(v)
                p = list(qs)
                for i, x in zip(idx, v):
                    p[i] = x
                q2.append(p)
            cnt.append(score(docs, q2)[top])
        print(f"null Z (top word keeps its quantities, the rest of each document is shuffled): real {hits[top]}, "
              f"null mean {sum(cnt) / len(cnt):.2f}, max {max(cnt)}")

    elif a.part == "decoy":
        # position-only decoys: a label on the last quantified entry, and on the largest quantity
        docs, meta = doc_entries(recs, keep_meta=True)
        real_q = [[q for _, q in ents] for ents in docs]
        hits = score(docs, real_q)
        top = hits.most_common(1)[0][0]
        for name in ("LAST", "LAST-without-top", "MAX", "MAX-without-top"):
            d2 = []
            for ents, qs in zip(docs, real_q):
                idx = [i for i, q in enumerate(qs) if q is not None]
                k = idx[-1] if name.startswith("LAST") else max(idx, key=lambda i: (qs[i], i))
                e2 = [(list(ws), q) for ws, q in ents]
                if not (name.endswith("without-top") and top in ents[k][0]):
                    e2[k] = (e2[k][0] + [(name,)], e2[k][1])
                d2.append(e2)
            rows, null_max, _, h, occ = familywise(d2, a.perms, a.seed)
            print(f"decoy label {name}: {h[(name,)]} hits in {occ[(name,)]} entries; "
                  f"fw-p {(1 + sum(1 for x in null_max if x >= h[(name,)])) / (1 + a.perms):.4f}")
        # how often is the top word's entry the last one, or the largest one
        n = last = big = 0
        for ents, qs in zip(docs, real_q):
            idx = [i for i, q in enumerate(qs) if q is not None]
            for k in idx:
                if top in ents[k][0]:
                    n += 1
                    last += k == idx[-1]
                    big += qs[k] == max(qs[i] for i in idx)
        print(f"top word entries with a quantity: {n}; last quantified entry of the document: {last}; largest quantity of the document: {big}")
        # remove the top word's entries: does anything else come out
        d3 = [[(([w for w in ws if w != top]), q) for ws, q in ents] for ents in docs]
        rows, null_max, _, _, _ = familywise(d3, a.perms, a.seed)
        show("top word removed", rows, null_max)

    elif a.part == "loo":
        docs, meta = doc_entries(recs, keep_meta=True)
        real_q = [[q for _, q in ents] for ents in docs]
        hits = score(docs, real_q)
        top = hits.most_common(1)[0][0]
        hit_docs = [d for d, (ents, qs) in enumerate(zip(docs, real_q)) if any(top in ents[k][0] for k in sum_hits(qs))]
        for d in hit_docs:
            sub = [e for i, e in enumerate(docs) if i != d]
            rows, null_max, _, _, _ = familywise(sub, a.perms, a.seed)
            show(f"without {meta[d][0]}", rows[:1], null_max)
        top_site = Counter(meta[d][1] for d in hit_docs).most_common(1)[0][0]
        sub = [e for e, m in zip(docs, meta) if m[1] != top_site]
        rows, null_max, _, _, _ = familywise(sub, a.perms, a.seed)
        show(f"without site {top_site} [{len(sub)} docs]", rows, null_max)
        sub = [e for e, m in zip(docs, meta) if m[1] == top_site]
        rows, null_max, _, _, _ = familywise(sub, a.perms, a.seed)
        show(f"only site {top_site} [{len(sub)} docs]", rows, null_max)

    elif a.part == "halves":
        # how often is the most frequent word the unique top word in both halves under the shuffle
        docs, meta = doc_entries(recs, keep_meta=True)
        res = {}
        for half in ("explore", "confirm"):
            sub = [e for e, m in zip(docs, meta) if m[2] == half]
            rows, null_max, top_word, hits, occ = familywise(sub, a.perms, a.seed)
            show(half, rows[:2], null_max)
            mf = occ.most_common(3)
            print(f"   most frequent words with a quantity: {[(lab.fmt(w), n) for w, n in mf]}")
            tw = top_word.most_common(3)
            print(f"   unique top word in the shuffles: {[(lab.fmt(w), round(n / a.perms, 3)) for w, n in tw]}; "
                  f"no unique top in {1 - sum(top_word.values()) / a.perms:.3f}")
            res[half] = top_word[hits.most_common(1)[0][0]] / a.perms
        print(f"chance that the real top word is the unique top word of both halves under the shuffle: "
              f"{res['explore'] * res['confirm']:.4f} (explore {res['explore']:.3f}, confirm {res['confirm']:.3f})")

    elif a.part == "grid":
        # every cell of the listed free choices: run rule x faces x exactness
        for by_doc in (False, True):
            for exact_only in (True, False):
                docs = doc_entries(recs, by_doc=by_doc, exact_only=exact_only)
                for label, kw in (("run 2+", {}), ("run 3+", {"min_run": 3}), ("all preceding", {"mode": "all"})):
                    rows, null_max, _, _, _ = familywise(docs, a.perms, a.seed, **kw)
                    show(f"faces {'joined' if by_doc else 'apart'}, {'exact only' if exact_only else 'inexact used'}, {label}", rows[:2], null_max)

    elif a.part == "bigperm":
        docs = doc_entries(recs)
        rows, null_max, _, _, _ = familywise(docs, a.perms, a.seed)
        show(f"{a.perms} shuffles", rows[:1], null_max)
        print("null max distribution:", sorted(Counter(null_max).items()))

    elif a.part == "maxhit":
        # in how many documents is the largest quantity a sum hit, real against the shuffle
        docs = doc_entries(recs)
        real_q = [[q for _, q in ents] for ents in docs]

        def stat(qlists):
            n = 0
            for qs in qlists:
                idx = [i for i, q in enumerate(qs) if q is not None]
                k = max(idx, key=lambda i: qs[i])
                n += k in sum_hits(qs)
            return n
        hits = score(docs, real_q)
        top = hits.most_common(1)[0][0]
        no_top = [[(None if top in ents[k][0] else q) for k, q in enumerate(qs)] for ents, qs in zip(docs, real_q)]
        rng = random.Random(a.seed)
        for label, base in (("all entries", real_q), ("top word's entries blanked", no_top)):
            keep = [qs for qs in base if sum(1 for q in qs if q is not None) >= 3]
            r = stat(keep)
            null = [stat(shuffle_q(keep, rng)) for _ in range(a.perms)]
            print(f"largest quantity is a sum hit, {label}: {r} of {len(keep)} documents; shuffled mean {sum(null) / len(null):.2f}, "
                  f"max {max(null)}, p {(1 + sum(1 for x in null if x >= r)) / (1 + a.perms):.4f}")

    elif a.part == "plant":
        # the synthetic positive control at lower planting rates: how many true totals does it take
        for rate in (0.3, 0.15, 0.1, 0.07, 0.05):
            out = []
            for seed in range(1, 9):
                docs = doc_entries(lab.synthetic(seed, planted_total=rate))
                rows, null_max, _, hits, occ = familywise(docs, a.perms, a.seed)
                t = ("TO", "TA")
                p_f = (1 + sum(1 for x in null_max if x >= hits[t])) / (1 + a.perms)
                out.append((hits[t], occ[t], p_f, rows[0][0] == "TO-TA"))
            print(f"planting rate {rate}: hits/entries of the planted word and fw-p per seed: "
                  + ", ".join(f"{h}/{o} p {p:.3f}{'' if top else ' (not top)'}" for h, o, p, top in out)
                  + f" | detected at 0.01 in {sum(1 for h, o, p, top in out if p < 0.01 and top)} of {len(out)}")

    elif a.part == "more":
        # unlisted choices on the quantities themselves
        base = doc_entries(recs)

        def remap(docs, fn):
            out = []
            for ents in docs:
                e2 = [(ws, fn(q) if q is not None else None) for ws, q in ents]
                if sum(1 for _, q in e2 if q is not None) >= 3:
                    out.append(e2)
            return out
        for label, fn in (("entries with a fraction are unusable", lambda q: q if q.denominator == 1 else None),
                          ("fractions dropped, whole part kept", lambda q: Fraction(int(q)) if int(q) > 0 else None)):
            docs = remap(base, fn)
            rows, null_max, _, _, _ = familywise(docs, a.perms, a.seed)
            show(f"{label} [{len(docs)} docs]", rows[:2], null_max)
        # only totals of a minimum size count as hits, in the real data and in every shuffle
        real_q = [[q for _, q in ents] for ents in base]
        for floor in (3, 10, 20, 50):
            def sc(qlists):
                h = Counter()
                for ents, qs in zip(base, qlists):
                    for k in sum_hits(qs):
                        if qs[k] >= floor:
                            for w in set(ents[k][0]):
                                h[w] += 1
                return h
            hits = sc(real_q)
            rng = random.Random(a.seed)
            null_max = []
            for _ in range(a.perms):
                h = sc(shuffle_q(real_q, rng))
                null_max.append(max(h.values()) if h else 0)
            top = hits.most_common(2)
            print(f"only sums of {floor} or more count: " + "; ".join(
                f"{lab.fmt(w)} {c} fw-p {(1 + sum(1 for x in null_max if x >= c)) / (1 + a.perms):.4f}" for w, c in top)
                + f" | null max mean {sum(null_max) / len(null_max):.2f}, max {max(null_max)}")


if __name__ == "__main__":
    main()

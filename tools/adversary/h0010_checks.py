"""Adversary checks for H0010 (Linear A words that recur in Linear B).

Usage: python3 -I tools/adversary/h0010_checks.py <part> [--corpus la] [--perms 2000] [--seed 1] [--min-len 3]
Parts:
  nulls     the registered nulls next to harder ones: relabelling among shared signs only and
            inside frequency strata, nonsense words that keep positional sign frequencies,
            a bigram model, and nonsense Linear B lexicons of the same size
  choices   listed and unlisted free choices
  words     the matched words: where they stand on both sides and how common their signs are
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridlib as G  # noqa: E402
from gridlib import lab, C  # noqa: E402

MAINLAND = {"Pylos", "Thebes", "Mycenae", "Tiryns", "Midea", "Hagios Vasileios", "Volos", "Iklaina",
            "Medeon", "Dimini"}


def lb_types(lb, min_len, sites="registered", clean=True, skip=()):
    out = Counter()
    for r, _, w in C.words(lb, clean=clean, min_len=min_len):
        if r["id"] in skip or any(s is None for s in w):
            continue
        if sites == "registered" and not (r["site"] == "Knossos" or r["site"] in MAINLAND):
            continue
        if sites == "knossos" and r["site"] != "Knossos":
            continue
        if sites == "mainland" and r["site"] not in MAINLAND:
            continue
        out[w] += 1
    return out


def la_types(recs, min_len, strict=False, clean=True):
    out = Counter()
    for r, _, w in C.words(recs, clean=clean, min_len=min_len, strict=strict):
        if any(s is None for s in w):
            continue
        out[w] += 1
    return out


def pv(real, null):
    null = np.asarray(null)
    return (1 + int((null >= real).sum())) / (1 + len(null))


def summary(label, real, null):
    null = np.asarray(null, dtype=float)
    print(f"   {label}: real {real}; null mean {null.mean():.2f}, sd {null.std(ddof=1):.2f}, 95th pct {np.percentile(null, 95):.0f}, "
          f"max {null.max():.0f}, p {pv(real, null):.4f}")


def bigram_words(types, rng, n_samples):
    """Nonsense words from a first-order model of the real types: same lengths, first sign from the
    first-sign distribution, each next sign from the signs that follow the previous one, and the last
    step from the signs that end a word after it when there are any."""
    first = [w[0] for w in types]
    follow, follow_end = defaultdict(list), defaultdict(list)
    for w in types:
        for i in range(len(w) - 1):
            (follow_end if i == len(w) - 2 else follow)[w[i]].append(w[i + 1])
    allsigns = [s for w in types for s in w]
    for _ in range(n_samples):
        out = set()
        for w in types:
            s = [rng.choice(first)]
            for i in range(1, len(w)):
                pool = (follow_end if i == len(w) - 1 else follow).get(s[-1]) or follow.get(s[-1]) or follow_end.get(s[-1]) or allsigns
                s.append(rng.choice(pool))
            out.add(tuple(s))
        yield out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-len", type=int, default=3)
    ap.add_argument("--exclude-target-docs", action="store_true")
    a = ap.parse_args()
    recs = lab.select(a.corpus)
    lb = C.load("lb")
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    skip = {r["id"] for r in recs} if a.exclude_target_docs else set()

    if a.part == "nulls":
        la = sorted(la_types(recs, a.min_len))
        lbt = set(lb_types(lb, a.min_len, skip=skip))
        real = len(set(la) & lbt)
        lb_signs = {s for w in lbt for s in w}
        la_signs = sorted({s for w in la for s in w})
        shared = [s for s in la_signs if s in lb_signs]
        freq = Counter(s for w in la for s in w)
        print(f"corpus {a.corpus}: {len(la)} types of {a.min_len}+ signs, {len(lbt)} Linear B types; exact matches {real}")
        print(f"   Linear A signs in these words: {len(la_signs)}, of which {len(shared)} also occur in the Linear B words; "
              f"share of sign uses that are shared signs: {sum(freq[s] for s in shared) / sum(freq.values()):.3f}; "
              f"types made of shared signs only: {sum(1 for w in la if all(s in lb_signs for s in w))}")

        def relabel(pool_groups):
            m = {s: s for s in la_signs}
            for grp in pool_groups:
                p = grp[:]
                rng.shuffle(p)
                m.update(zip(grp, p))
            return len({tuple(m[s] for s in w) for w in la} & lbt)

        summary("registered relabel (names permuted among all Linear A signs)", real, [relabel([la_signs]) for _ in range(a.perms)])
        summary("relabel among the shared signs only", real, [relabel([shared]) for _ in range(a.perms)])
        by_freq = sorted(shared, key=lambda s: -freq[s])
        for size in (5, 10):
            groups = [by_freq[i:i + size] for i in range(0, len(by_freq), size)]
            summary(f"relabel among shared signs inside frequency strata of {size}", real, [relabel(groups) for _ in range(a.perms)])
        # position-lean strata: initial-heavy, final-heavy, the rest, inside two frequency bands
        first = Counter(w[0] for w in la)
        last = Counter(w[-1] for w in la)
        half = len(by_freq) // 2
        groups = []
        for band in (by_freq[:half], by_freq[half:]):
            b = sorted(band, key=lambda s: -(last[s] - first[s]) / freq[s])
            groups += [b[i:i + 5] for i in range(0, len(b), 5)]
        summary("relabel among shared signs inside frequency x position-lean strata of 5", real, [relabel(groups) for _ in range(a.perms)])

        def order():
            out = set()
            for w in la:
                s = list(w)
                for _ in range(10):
                    rng.shuffle(s)
                    if tuple(s) != w or len(set(w)) == 1:
                        break
                out.add(tuple(s))
            return len(out & lbt)
        summary("registered order null (signs shuffled inside each word)", real, [order() for _ in range(a.perms)])
        for mode, label in (("mix", "nonsense words, sign frequencies kept"), ("pos", "nonsense words, first/middle/last frequencies kept"),
                            ("pos-len", "nonsense words, first/middle/last frequencies kept per word length"),
                            ("col-len", "nonsense words, frequencies kept per position and word length")):
            summary(label, real, [len(set(G.redeal(la, rng, mode, sweeps=12)) & lbt) for _ in range(a.perms)])
        summary("nonsense words from a bigram model of the Linear A types", real, [len(x & lbt) for x in bigram_words(la, rng, a.perms)])
        # the other side: nonsense Linear B lexicons of the same size
        lbl = sorted(lbt)
        las = set(la)
        n = max(200, a.perms // 5)
        for mode, label in (("pos-len", "nonsense Linear B lexicon, first/middle/last frequencies kept per word length"),
                            ("col-len", "nonsense Linear B lexicon, frequencies kept per position and word length")):
            summary(f"{label} ({n} lexicons)", real, [len(set(G.redeal(lbl, rng, mode, sweeps=6)) & las) for _ in range(n)])

    elif a.part == "choices":
        def run(label, la, lbt):
            la = sorted(la)
            lbt = set(lbt)
            real = len(set(la) & lbt)
            lb_signs = {s for w in lbt for s in w}
            shared = [s for s in sorted({s for w in la for s in w}) if s in lb_signs]
            n_o, n_p, n_r = [], [], []
            for _ in range(a.perms):
                out = set()
                for w in la:
                    s = list(w)
                    for _t in range(10):
                        rng.shuffle(s)
                        if tuple(s) != w or len(set(w)) == 1:
                            break
                    out.add(tuple(s))
                n_o.append(len(out & lbt))
                n_p.append(len(set(G.redeal(la, rng, "pos-len", sweeps=8)) & lbt))
                p = shared[:]
                rng.shuffle(p)
                m = dict(zip(shared, p))
                n_r.append(len({tuple(m.get(s, s) for s in w) for w in la} & lbt))
            print(f"{label}: {len(la)} Linear A types, {len(lbt)} Linear B types, matches {real}; "
                  f"order null mean {np.mean(n_o):.2f} p {pv(real, n_o):.4f}; relabel among shared signs mean {np.mean(n_r):.2f} p {pv(real, n_r):.4f}; "
                  f"positional nonsense mean {np.mean(n_p):.2f}, max {max(n_p)}, p {pv(real, n_p):.4f}")
            return sorted(set(la) & lbt)

        for ml in (2, 3, 4):
            hits = run(f"min-len {ml}", la_types(recs, ml), lb_types(lb, ml, skip=skip))
            if ml == 3:
                base = hits
        la2 = Counter(w for w in la_types(recs, 2) if len(w) == 2)
        lb2 = Counter(w for w in lb_types(lb, 2, skip=skip) if len(w) == 2)
        run("two-sign words only", la2, lb2)
        la3 = Counter(w for w in la_types(recs, 3) if len(w) == 3)
        lb3 = Counter(w for w in lb_types(lb, 3, skip=skip) if len(w) == 3)
        run("three-sign words only", la3, lb3)
        run("Linear A undotted only", la_types(recs, 3, strict=True), lb_types(lb, 3, skip=skip))
        run("damaged words kept on both sides", la_types(recs, 3, clean=False), lb_types(lb, 3, clean=False, skip=skip))
        run("every Linear B site, vases included [unlisted]", la_types(recs, 3), lb_types(lb, 3, sites="all", skip=skip))
        run("Knossos only", la_types(recs, 3), lb_types(lb, 3, sites="knossos", skip=skip))
        run("mainland only", la_types(recs, 3), lb_types(lb, 3, sites="mainland", skip=skip))
        run("Linear B words written twice or more [unlisted]", la_types(recs, 3), [w for w, n in lb_types(lb, 3, skip=skip).items() if n >= 2])
        for label, kw in (("Linear A from Haghia Triada only [unlisted]", {"site": "Haghia Triada"}),
                          ("Linear A without Haghia Triada [unlisted]", {"not_site": "Haghia Triada"}),
                          ("Linear A tablets only [unlisted]", {"cls": "tablet"}), ("Linear A without tablets [unlisted]", {"not_cls": "tablet"})):
            run(label, la_types(G.filter_records(recs, **kw), 3), lb_types(lb, 3, skip=skip))
        for half in ("explore", "confirm"):
            run(f"half {half}", la_types([r for r in recs if r.get("half") == half], 3), lb_types(lb, 3, skip=skip))

    elif a.part == "words":
        la = la_types(recs, a.min_len)
        lbc = lb_types(lb, a.min_len)
        where_la, where_lb = defaultdict(list), defaultdict(Counter)
        for r, _, w in C.words(recs, clean=True, min_len=a.min_len):
            where_la[w].append((r["id"], r["site"]))
        for r, _, w in C.words(lb, clean=True, min_len=a.min_len):
            where_lb[w][r["site"]] += 1
        freq = Counter(s for w in la for s in w)
        rank = {s: i for i, (s, _) in enumerate(freq.most_common(), 1)}
        for w in sorted(set(la) & set(lbc)):
            print(f"{lab.fmt(w)}: Linear A x{la[w]} {where_la[w]}; Linear B x{lbc[w]} {dict(where_lb[w])}; "
                  f"frequency ranks of its signs among Linear A signs: {[rank[s] for s in w]}")
        docs = Counter(d for w in set(la) & set(lbc) for d, _ in where_la[w])
        print("Linear A documents carrying a matched word:", docs.most_common())


if __name__ == "__main__":
    main()

"""Adversary batch 6, R1 (H0049, H0052): single signs that stand before a number.

Re-implements the statistic and the null of tools/word_before.py (same draws at the same seed for
the registered settings) and adds: a survey of what the single signs are in the token stream,
nulls that keep the class of a place (single sign or longer word), an exact pointwise p, the
alternatives of the free choices, the false alarm rate on dealt texts, and the Linear B draws.

Usage: python3 -I tools/adversary/b6_r1.py --part survey|nulls|choices|damaged|dealt|classsim|lb|lbdoc|lbclass|lbdealt|lbupper [--procs 6]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from math import comb
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402

NI, S304, KA = ("NI",), ("*304",), ("KA",)
SEVEN = {"MI", "PE", "PA", "O", "KI", "KU", "NE"}


def retoken(records, logos_as_words=False, upper=None):
    """Variants of the token stream. logos_as_words: every logogram without ligatured parts becomes a
    one-sign word named L:<name>. upper: a set of sign names; a logogram with one of these names and
    no parts becomes a one-sign word of that name (what the Linear A reader does with NI)."""
    if not logos_as_words and upper is None:
        return records
    out = []
    for r in records:
        toks = []
        for t in r["tokens"]:
            if t["t"] == "L" and not t.get("mods") and t.get("ok", True):
                if upper is not None and t["v"] in upper:
                    t = {"t": "W", "signs": [t["v"] + "^"], "clean": True, "was_logo": True}
                elif logos_as_words:
                    t = {"t": "W", "signs": ["L:" + t["v"]], "clean": True, "was_logo": True}
            toks.append(t)
        out.append(dict(r, tokens=toks))
    return out


def build(records, min_len=1, skip=("D", "B"), damaged="kept"):
    """One text per record: words, flags (before goods, before a number), record, token indices.
    damaged: kept (not a place, stays in the stream, as registered), dropped (out of the stream) or place."""
    texts = []
    for r in records:
        toks = r["tokens"]
        ws, goods, nums, at = [], [], [], []
        for i, t in enumerate(toks):
            if t["t"] != "W" or len(t["signs"]) < min_len or (not t["clean"] and damaged != "place"):
                continue
            j = i + 1
            while j < len(toks) and (toks[j]["t"] in skip or (damaged == "dropped" and toks[j]["t"] == "W" and not toks[j]["clean"])):
                j += 1
            nxt = toks[j]["t"] if j < len(toks) else ""
            ws.append(tuple(x or "?" for x in t["signs"]) if damaged == "place" else tuple(t["signs"]))
            goods.append(nxt == "L")
            nums.append(nxt in ("N", "F"))
            at.append(i)
        if len(ws) >= 2:
            texts.append((ws, goods, nums, r, at))
    return texts


def deal(ws, mode, rng):
    """One deal of the words of a text. all: the registered null. first: the first word stays.
    class: single signs are dealt among the places of single signs, longer words among theirs."""
    if mode == "all":
        out = ws[:]
        rng.shuffle(out)
        return out
    if mode == "first":
        rest = ws[1:]
        rng.shuffle(rest)
        return ws[:1] + rest
    one = [w for w in ws if len(w) == 1]
    rng.shuffle(one)
    it = iter(one)
    return [next(it) if len(w) == 1 else w for w in ws]


def test(texts, col, perms, seed, min_uses=4, max_len=1, mode="all"):
    rng = random.Random(seed)
    uses = Counter(w for t in texts for w in t[0])
    types = sorted(w for w, n in uses.items() if n >= min_uses and (not max_len or len(w) <= max_len))
    idx = {w: i for i, w in enumerate(types)}
    if not types:
        return []
    real = np.zeros(len(types), dtype=int)
    for t in texts:
        for w, flag in zip(t[0], t[col]):
            if flag and w in idx:
                real[idx[w]] += 1
    null = np.zeros((perms, len(types)), dtype=int)
    for k in range(perms):
        for t in texts:
            for w, flag in zip(deal(t[0], mode, rng), t[col]):
                if flag and w in idx:
                    null[k, idx[w]] += 1
    p_real, p_fw = lab.familywise(real, null)
    out = [(types[j], int(real[j]), uses[types[j]], float(null[:, j].mean()), float(p_real[j]), float(p_fw[j]))
           for j in range(len(types))]
    return sorted(out, key=lambda r: (r[4], r[5]))


def test_pool(texts, col, perms, seed, min_uses=4, by_site=False):
    """Single signs dealt among the places of single signs of the whole corpus (or of each site)."""
    rng = np.random.default_rng(seed)
    uses = Counter(w for t in texts for w in t[0])
    types = sorted(w for w, n in uses.items() if n >= min_uses and len(w) == 1)
    idx = {w: i for i, w in enumerate(types)}
    groups = defaultdict(lambda: ([], []))
    for t in texts:
        g = groups[t[3]["site"] if by_site else ""]
        for w, flag in zip(t[0], t[col]):
            if len(w) == 1:
                g[0].append(idx.get(w, len(types)))
                g[1].append(flag)
    real = np.zeros(len(types) + 1, dtype=int)
    null = np.zeros((perms, len(types) + 1), dtype=int)
    for ids, flags in groups.values():
        ids, flags = np.array(ids, dtype=int), np.array(flags, dtype=bool)
        real += np.bincount(ids[flags], minlength=len(types) + 1)
        for k in range(perms):
            null[k] += np.bincount(rng.permutation(ids)[flags], minlength=len(types) + 1)
    real, null = real[:-1], null[:, :-1]
    p_real, p_fw = lab.familywise(real, null)
    out = [(types[j], int(real[j]), uses[types[j]], float(null[:, j].mean()), float(p_real[j]), float(p_fw[j]))
           for j in range(len(types))]
    return sorted(out, key=lambda r: (r[4], r[5]))


def exact_p(texts, col, w, mode="all"):
    """Exact pointwise p of one type under a within-text deal: hypergeometric per text, convolved."""
    dist, real = {0: 1.0}, 0
    for t in texts:
        ws, flags = list(t[0]), list(t[col])
        if mode == "first":
            if ws[0] == w and flags[0]:
                real += 1
                dist = {k + 1: p for k, p in dist.items()}
            ws, flags = ws[1:], flags[1:]
        elif mode == "class":
            keep = [i for i, x in enumerate(ws) if len(x) == 1]
            ws, flags = [ws[i] for i in keep], [flags[i] for i in keep]
        n, m, g = len(ws), ws.count(w), sum(flags)
        if not m:
            continue
        real += sum(1 for x, f in zip(ws, flags) if x == w and f)
        pmf = {k: comb(g, k) * comb(n - g, m - k) / comb(n, m) for k in range(max(0, m - (n - g)), min(m, g) + 1)}
        new = defaultdict(float)
        for k0, p0 in dist.items():
            for k1, p1 in pmf.items():
                new[k0 + k1] += p0 * p1
        dist = dict(new)
    return real, sum(k * p for k, p in dist.items()), sum(p for k, p in dist.items() if k >= real)


def row(res, w):
    for r in res:
        if r[0] == w:
            return f"{lab.fmt(w)} {r[1]}/{r[2]} exp {r[3]:.2f} p {r[4]:.4f} fw {r[5]:.4f}"
    return f"{lab.fmt(w)} not tested"


def passers(res, bar=0.025):
    return "; ".join(f"{lab.fmt(r[0])} {r[1]}/{r[2]} exp {r[3]:.1f} fw {r[5]:.4f}" for r in res if r[5] < bar) or "none"


def part_survey():
    la = lab.select("la")
    texts = build(la)
    n1 = sum(1 for t in texts for w in t[0] if len(w) == 1)
    n2 = sum(1 for t in texts for w in t[0] if len(w) >= 2)
    print(f"open split: {len(texts)} texts of 2+ words; {n1} single-sign words, {n2} longer words")
    for name, sel in (("single signs", lambda w: len(w) == 1), ("longer words", lambda w: len(w) >= 2)):
        tot = sum(1 for t in texts for w in t[0] if sel(w))
        g = sum(1 for t in texts for w, f in zip(t[0], t[1]) if sel(w) and f)
        n = sum(1 for t in texts for w, f in zip(t[0], t[2]) if sel(w) and f)
        print(f"   {name}: {tot} places, {n} before a number ({n / tot:.0%}), {g} before a goods sign ({g / tot:.0%})")
    rest = [(w, f) for t in texts for w, f in zip(t[0], t[2]) if len(w) == 1 and w not in (NI, S304, KA)]
    print(f"   single signs other than NI, *304 and KA: {len(rest)} places, {sum(f for _, f in rest)} before a number "
          f"({sum(f for _, f in rest) / len(rest):.0%})")
    # the same two shares for the tokens the reader calls logograms
    lg = ln = lt = 0
    for r in la:
        toks = r["tokens"]
        for i, t in enumerate(toks):
            if t["t"] != "L":
                continue
            j = i + 1
            while j < len(toks) and toks[j]["t"] in ("D", "B"):
                j += 1
            nxt = toks[j]["t"] if j < len(toks) else ""
            lt += 1
            ln += nxt in ("N", "F")
            lg += nxt == "L"
    print(f"   logogram tokens (all records): {lt}, {ln} before a number ({ln / lt:.0%}), {lg} before another logogram")
    # is a tested sign also the name or a part of a logogram token
    logo_v, logo_m = Counter(), Counter()
    for r in la:
        for t in r["tokens"]:
            if t["t"] == "L":
                logo_v[t["v"]] += 1
                logo_m.update(t.get("mods") or [])
    uses = Counter(w for t in texts for w in t[0] if len(w) == 1)
    print("== single signs with 4+ uses: uses, before number, before goods, before a word, other; texts, sites, share of the top site;"
          " explore/confirm uses; first word of the text; after a longer word; as logogram name, as logogram part")
    for w, n in sorted(uses.items(), key=lambda kv: -kv[1]):
        if n < 4:
            continue
        bn = bg = bw = first = after_w = 0
        recs, sites, halves = set(), Counter(), Counter()
        for ws, goods, nums, r, at in texts:
            toks = r["tokens"]
            for k, x in enumerate(ws):
                if x != w:
                    continue
                recs.add(r["id"])
                sites[r["site"]] += 1
                halves[r["half"]] += 1
                bn += nums[k]
                bg += goods[k]
                j = at[k] + 1
                while j < len(toks) and toks[j]["t"] in ("D", "B"):
                    j += 1
                bw += j < len(toks) and toks[j]["t"] == "W"
                first += k == 0
                i = at[k] - 1
                while i >= 0 and toks[i]["t"] in ("D", "B"):
                    i -= 1
                after_w += i >= 0 and toks[i]["t"] == "W" and len(toks[i]["signs"]) >= 2
        top = sites.most_common(1)[0]
        print(f"   {w[0]:6s} {n:3d} uses: number {bn:2d}, goods {bg:2d}, word {bw:2d}, other {n - bn - bg - bw:2d} | "
              f"{len(recs):2d} texts, {len(sites)} sites, {top[0][:14]} {top[1] / n:.0%} | "
              f"explore {halves['explore']:2d} confirm {halves['confirm']:2d} | first {first:2d} | after a word {after_w:2d} | "
              f"logogram name {logo_v[w[0]]:2d}, part {logo_m[w[0]]:2d}")
    tested = [w for w, n in uses.items() if n >= 4]
    star = [w for w in tested if w[0].startswith("*")]
    print(f"== of the {len(tested)} single signs tested, {len(star)} are star-numbered signs without a sound value; they are "
          f"{sum(uses[w] for w in star)} of the {sum(uses[w] for w in tested)} uses tested; of all {n1} single-sign words "
          f"{sum(n for w, n in uses.items() if w[0].startswith('*'))} are star-numbered")
    for w in (NI, S304, KA):
        per = Counter()
        hit = Counter()
        for ws, goods, nums, r, at in texts:
            for k, x in enumerate(ws):
                if x == w:
                    per[r["id"]] += 1
                    hit[r["id"]] += nums[k]
        print(f"== {w[0]}: uses per text " + ", ".join(f"{rid} {hit[rid]}/{n}" for rid, n in per.most_common()))


def part_nulls(perms):
    la = lab.select("la")
    texts = build(la)
    print("== exact pointwise p, role before a number")
    for w in (NI, S304, KA):
        for mode, label in (("all", "registered null"), ("first", "first word of each text kept"),
                            ("class", "single signs dealt among the places of single signs")):
            real, exp, p = exact_p(texts, 2, w, mode)
            print(f"   {w[0]:5s} {label:52s} {real} in the role, expected {exp:.2f}, exact p {p:.6f}")
    for mode, label in (("all", "registered null"), ("first", "first word of each text kept"),
                        ("class", "single signs dealt among the places of single signs")):
        for col, role in ((1, "before goods"), (2, "before a number")):
            res = test(texts, col, perms, 1, mode=mode)
            print(f"== {label}, role {role}, {perms} deals: passers at 0.025: {passers(res)}")
            for r in res[:6]:
                print(f"      {lab.fmt(r[0]):6s} {r[1]:2d} of {r[2]:2d}  expected {r[3]:5.2f}  p {r[4]:.4f}  family-wise {r[5]:.4f}")
    for w in (NI, S304, KA):
        free = sum(t[0].count(w) for t in texts
                   if len({x for x in t[0] if len(x) == 1}) >= 2 and len({f for x, f in zip(t[0], t[2]) if len(x) == 1}) == 2)
        print(f"   {w[0]}: uses in texts where the class null can move it to a place of the other kind: {free} of {sum(t[0].count(w) for t in texts)}")
    for by_site, label in ((False, "whole corpus"), (True, "each site")):
        for col, role in ((1, "before goods"), (2, "before a number")):
            res = test_pool(texts, col, perms, 1, by_site=by_site)
            print(f"== single signs dealt among the places of single signs of the {label}, role {role}: passers at 0.025: {passers(res)}")
            for r in res[:6]:
                print(f"      {lab.fmt(r[0]):6s} {r[1]:2d} of {r[2]:2d}  expected {r[3]:5.2f}  p {r[4]:.4f}  family-wise {r[5]:.4f}")
    # what the registered test says about the tokens the reader calls logograms
    lw = build(retoken(la, logos_as_words=True))
    res = test(lw, 2, max(perms // 4, 2000), 1)
    logos = [r for r in res if r[0][0].startswith("L:")]
    print(f"== logograms read as one-sign words (registered null, role before a number): {len(lw)} texts, {len(res)} types tested, "
          f"{len(logos)} of them logograms; logograms under family-wise 0.025: {sum(r[5] < 0.025 for r in logos)}")
    for r in res[:14]:
        print(f"      {lab.fmt(r[0]):10s} {r[1]:3d} of {r[2]:3d}  expected {r[3]:6.2f}  p {r[4]:.4f}  family-wise {r[5]:.4f}")
    # single signs and logograms as one class of places
    res = test(lw, 2, max(perms // 4, 2000), 1, mode="class")
    print("== the same, one-sign words and logograms dealt among their own places only: passers at 0.025: " + passers(res))
    for r in res[:8]:
        print(f"      {lab.fmt(r[0]):10s} {r[1]:3d} of {r[2]:3d}  expected {r[3]:6.2f}  p {r[4]:.4f}  family-wise {r[5]:.4f}")


def part_choices(perms):
    la = lab.select("la")
    variants = [
        ("registered", la, dict()),
        ("min uses 3", la, dict(min_uses=3)), ("min uses 6", la, dict(min_uses=6)),
        ("min uses 8", la, dict(min_uses=8)), ("min uses 10", la, dict(min_uses=10)),
        ("a line break ends the search", la, dict(skip=("D",))),
        ("damaged places skipped too", la, dict(skip=("D", "B", "X"))),
        ("first word of each text kept", la, dict(mode="first")),
        ("class null", la, dict(mode="class")),
        ("Haghia Triada only", [r for r in la if r["site"] == "Haghia Triada"], dict()),
        ("without Haghia Triada", [r for r in la if r["site"] != "Haghia Triada"], dict()),
        ("tablets only", [r for r in la if r["cls"] == "tablet"], dict()),
        ("explore half", [r for r in la if r["half"] == "explore"], dict()),
        ("confirm half", [r for r in la if r["half"] == "confirm"], dict()),
        ("explore half, class null", [r for r in la if r["half"] == "explore"], dict(mode="class")),
        ("confirm half, class null", [r for r in la if r["half"] == "confirm"], dict(mode="class")),
        ("Haghia Triada only, class null", [r for r in la if r["site"] == "Haghia Triada"], dict(mode="class")),
    ]
    print(f"== free choices, role before a number, {perms} deals, seed 1")
    for name, recs, kw in variants:
        kw = dict(kw)
        skip = kw.pop("skip", ("D", "B"))
        texts = build(recs, skip=skip)
        res = test(texts, 2, perms, 1, **kw)
        print(f"   {name:32s} {len(texts):3d} texts, {len(res):2d} signs | {row(res, NI)} | {row(res, S304)} | {row(res, KA)}")
        print(f"   {'':32s} passers: {passers(res)}")
    # texts as the unit: leave out the texts that hold most uses
    texts = build(la)
    for w in (NI, S304, KA):
        per = Counter()
        for t in texts:
            per[t[3]["id"]] += t[0].count(w)
        top = [rid for rid, n in per.most_common(3) if n]
        for k in (1, 2, 3):
            sub = [t for t in texts if t[3]["id"] not in top[:k]]
            real, exp, p = exact_p(sub, 2, w)
            real2, exp2, p2 = exact_p(sub, 2, w, "class")
            print(f"   {w[0]:5s} without its {k} fullest texts: {real} of {sum(t[0].count(w) for t in sub)}, expected {exp:.2f}, exact p {p:.5f}; "
                  f"class null expected {exp2:.2f}, exact p {p2:.5f}")
    # seeds of the registered run
    for w in (KA,):
        fws = [next(r[5] for r in test(texts, 2, 5000, s) if r[0] == w) for s in range(1, 11)]
        print(f"   {w[0]} family-wise p at 5,000 deals, seeds 1 to 10: " + " ".join(f"{x:.4f}" for x in fws))


def part_damaged(perms):
    """The registered free choice on damaged words, set to its alternatives."""
    la = lab.select("la")
    print(f"== damaged words, role before a number, {perms} deals, seed 1")
    for name, mode in (("kept in the stream, not a place (registered)", "kept"), ("taken out of the stream", "dropped"),
                       ("counted as places", "place")):
        texts = build(la, damaged=mode)
        res = [r for r in test(texts, 2, perms, 1) if "?" not in r[0]]
        print(f"   {name:44s} {len(texts):3d} texts, {len(res):2d} signs | {row(res, NI)} | {row(res, S304)} | {row(res, KA)}")
        print(f"   {'':44s} passers: {passers(res)}")


def _dealt_job(args):
    spec, seed, perms, mode = args
    texts = build(lab.select(spec))
    d = random.Random(seed)
    texts = [(t[0][:], t[1], t[2], t[3], t[4]) for t in texts]
    if mode == "pool":  # single signs redealt among the single-sign places of the whole corpus
        one = [w for t in texts for w in t[0] if len(w) == 1]
        d.shuffle(one)
        it = iter(one)
        for t in texts:
            t[0][:] = [next(it) if len(w) == 1 else w for w in t[0]]
    for t in texts:
        if mode == "all":
            d.shuffle(t[0])
        elif mode == "class":
            t[0][:] = deal(t[0], "class", d)
    out = []
    for col in (1, 2):
        res = test(texts, col, perms, 1)
        out.append(min((r[5] for r in res), default=1.0))
    if mode != "all":
        out.append([(r[0][0], r[2]) for r in res if r[5] < 0.025])
    return out


def part_dealt(perms, seeds, procs):
    for spec in ("la",):
        with Pool(procs) as pool:
            lows = pool.map(_dealt_job, [(spec, s, perms, "all") for s in range(1, seeds + 1)], chunksize=1)
        g, n = [x[0] for x in lows], [x[1] for x in lows]
        either = [min(x) for x in lows]
        print(f"== {spec}, words of each text dealt once first, {seeds} seeds, {perms} deals each: smallest family-wise p under 0.025: "
              f"before goods {sum(x < 0.025 for x in g)}, before a number {sum(x < 0.025 for x in n)}, either role {sum(x < 0.025 for x in either)}; "
              f"under 0.05: {sum(x < 0.05 for x in g)}, {sum(x < 0.05 for x in n)}, {sum(x < 0.05 for x in either)}; "
              f"under 0.0125 in either role {sum(x < 0.0125 for x in either)}")


def part_classsim(perms, seeds, procs):
    """Texts in which no single sign has a place of its own, only the class has: does the registered test pass them?"""
    for spec in ("la",):
        for mode, label in (("class", "single signs dealt once among the single-sign places of their text"),
                            ("pool", "single signs dealt once among the single-sign places of the whole corpus")):
            with Pool(procs) as pool:
                lows = pool.map(_dealt_job, [(spec, s, perms, mode) for s in range(1, seeds + 1)], chunksize=1)
            n = [x[1] for x in lows]
            who = Counter(s for x in lows for s, _ in x[2])
            most = Counter()
            for x in lows:
                if x[2]:
                    most[max(u for _, u in x[2])] += 1
            print(f"== {spec}, {label}, then the registered test, role before a number, {seeds} seeds, {perms} deals: "
                  f"some sign under family-wise 0.025 in {sum(v < 0.025 for v in n)} of {seeds}; signs that pass most often: "
                  + ", ".join(f"{s} {k}" for s, k in who.most_common(6)))


def _lb_job(args):
    seed, perms = args
    recs = lab.select(f"lb-single:336:{seed}")
    texts = build(recs)
    res_g = test(texts, 1, perms, 1)
    res_n = test(texts, 2, perms, 1)
    ids = {r["id"] for r in recs}
    return seed, len(texts), ids, res_g, res_n


def part_lb(perms, procs, first, last):
    lb = lab.select("lb")
    pool_docs = []
    for r in lb:
        ws = [t["signs"] for t in r["tokens"] if t["t"] == "W" and t["clean"]]
        k = sum(1 for w in ws if len(w) == 1)
        if len(ws) >= 2 and k:
            pool_docs.append((r, k))
    tot = sum(k for _, k in pool_docs)
    print(f"== Linear B pool of the selector: {len(pool_docs)} documents with {tot} single-sign words; a draw of 336 is {336 / tot:.0%} of it")
    ser = Counter()
    for r, k in pool_docs:
        ser[(r["site"], (r.get("series") or "")[:1])] += k
    print("   single signs by site and series letter: " + ", ".join(f"{a} {b} {n}" for (a, b), n in ser.most_common(12)))
    with Pool(procs) as pool:
        out = pool.map(_lb_job, [(s, perms) for s in range(first, last + 1)], chunksize=1)
    seen_g, seen_n, outside = Counter(), Counter(), 0
    for seed, n, ids, rg, rn in out:
        pg = [r for r in rg if r[5] < 0.025]
        pn = [r for r in rn if r[5] < 0.025]
        seen_g.update(r[0][0] for r in pg)
        seen_n.update(r[0][0] for r in pn)
        outside += any(r[0][0] not in SEVEN for r in pg)
        print(f"   seed {seed:2d}: {n} texts | goods: " + " ".join(f"{r[0][0]} {r[1]}/{r[2]}" for r in pg)
              + " | number: " + " ".join(f"{r[0][0]} {r[1]}/{r[2]}" for r in pn))
    k = last - first + 1
    print(f"   over {k} draws, before goods: " + ", ".join(f"{s} {n}" for s, n in seen_g.most_common()))
    print(f"   over {k} draws, before a number: " + ", ".join(f"{s} {n}" for s, n in seen_n.most_common()))
    print(f"   draws with a passer outside the registered seven: {outside} of {k}")
    ov = []
    for i in range(len(out)):
        for j in range(i + 1, len(out)):
            a, b = out[i][2], out[j][2]
            ov.append(len(a & b) / min(len(a), len(b)))
    print(f"   documents shared by two draws: mean {np.mean(ov):.0%} of the smaller draw (range {min(ov):.0%} to {max(ov):.0%})")
    # where the uses of the two signs outside the seven are, and of the signs that pass before a number
    texts = build(lb)
    for s in ("E", "MA", "MI", "DI", "O", "PA", "KI", "KU", "PE", "NE"):
        per = defaultdict(lambda: [0, 0, 0])
        for ws, goods, nums, r, at in texts:
            for k2, x in enumerate(ws):
                if x == (s,):
                    c = per[(r["id"], r.get("series") or "", r["site"][:3])]
                    c[0] += 1
                    c[1] += goods[k2]
                    c[2] += nums[k2]
        n_use = sum(c[0] for c in per.values())
        ser2 = Counter()
        for (rid, sr, site), c in per.items():
            ser2[site + " " + sr] += c[0]
        line = f"   {s:3s} {n_use:3d} uses in {len(per):3d} documents; by series: " + ", ".join(f"{a} {n}" for a, n in ser2.most_common(6))
        if s in ("E", "MA", "MI"):
            line += " | per document (uses, before goods, before number): " + ", ".join(
                f"{rid} {c[0]},{c[1]},{c[2]}" for (rid, sr, site), c in sorted(per.items(), key=lambda kv: -kv[1][0]))
        print(line)


def _lbdoc_job(args):
    seed, perms = args
    recs = lab.select(f"lb-single:336:{seed}")
    ids = {r["id"] for r in recs}
    res = test(build(recs), 1, perms, 1)
    return seed, "LB1547" in ids, "LB1395" in ids, {r[0][0] for r in res if r[5] < 0.025}


def part_lbdoc(perms, procs):
    """E and MA against the two documents that hold their uses."""
    with Pool(procs) as pool:
        out = pool.map(_lbdoc_job, [(s, perms) for s in range(1, 41)], chunksize=1)
    tab = Counter()
    for seed, a, b, ok in out:
        tab[(a, b, "E" in ok, "MA" in ok)] += 1
    for (a, b, e, m), n in sorted(tab.items(), reverse=True):
        print(f"   LB1547 {'in' if a else 'out'}, LB1395 {'in' if b else 'out'}: {n} draws; E passes {'yes' if e else 'no'}, MA passes {'yes' if m else 'no'}")
    print(f"   over 40 draws: E passes in {sum('E' in o[3] for o in out)}, MA in {sum('MA' in o[3] for o in out)}; "
          f"E passes outside the case LB1547 in and LB1395 out: {sum('E' in o[3] and not (o[1] and not o[2]) for o in out)}; "
          f"MA passes without LB1547: {sum('MA' in o[3] and not o[1] for o in out)}")


def _lbclass_job(args):
    seed, perms = args
    texts = build(lab.select(f"lb-single:336:{seed}"))
    n1 = sum(1 for t in texts for w in t[0] if len(w) == 1)
    g1 = sum(1 for t in texts for w, f in zip(t[0], t[1]) if len(w) == 1 and f)
    n2 = sum(1 for t in texts for w in t[0] if len(w) >= 2)
    g2 = sum(1 for t in texts for w, f in zip(t[0], t[1]) if len(w) >= 2 and f)
    return seed, (n1, g1, n2, g2), test(texts, 1, perms, 1, mode="class"), test_pool(texts, 1, perms, 1), \
        test(texts, 1, perms, 1, mode="first")


def part_lbclass(perms, procs):
    with Pool(procs) as pool:
        out = pool.map(_lbclass_job, [(s, perms) for s in range(1, 11)], chunksize=1)
    seen = [Counter(), Counter(), Counter()]
    for seed, (n1, g1, n2, g2), rc, rp, rf in out:
        for c, res in zip(seen, (rc, rp, rf)):
            c.update(r[0][0] for r in res if r[5] < 0.025)
        print(f"   seed {seed:2d}: single signs before goods {g1}/{n1} ({g1 / n1:.0%}), longer words {g2}/{n2} ({g2 / n2:.0%}) | "
              f"class null in the text: {passers(rc)} | class null over the draw: {passers(rp)}")
    for c, label in zip(seen, ("single signs dealt among single-sign places of the text", "of the whole draw", "first word of each text kept")):
        print(f"   before goods, {label}: " + (", ".join(f"{s} {n}" for s, n in c.most_common()) or "none"))


def _lbdealt_job(args):
    seed, dseed, perms = args
    return _dealt_job((f"lb-single:336:{seed}", dseed, perms, "all"))


def part_lbdealt(perms, procs):
    jobs = [(s, d, perms) for s in range(1, 11) for d in range(1, 11)]
    with Pool(procs) as pool:
        lows = pool.map(_lbdealt_job, jobs, chunksize=1)
    g, n = [x[0] for x in lows], [x[1] for x in lows]
    either = [min(x) for x in lows]
    print(f"== Linear B draws 1 to 10, words dealt once first with 10 seeds each, {perms} deals: of {len(jobs)} runs, smallest family-wise p "
          f"under 0.025: before goods {sum(x < 0.025 for x in g)}, before a number {sum(x < 0.025 for x in n)}, either {sum(x < 0.025 for x in either)}; "
          f"under 0.05: {sum(x < 0.05 for x in g)}, {sum(x < 0.05 for x in n)}, {sum(x < 0.05 for x in either)}")


def _upper_job(args):
    seed, perms, upper = args
    lb = retoken(lab.select("lb"), upper=upper)
    recs = lab.single_sign_docs(lb, 336, seed)
    texts = build(recs)
    return seed, len(texts), test(texts, 1, perms, 1), test(texts, 2, perms, 1)


def part_lbupper(perms, procs):
    """Linear B read the way the Linear A reader reads: a sign of the syllabary that stands alone as a
    logogram becomes a one-sign word (marked ^)."""
    import build_corpus as B
    upper = set(B.LB_SYLL)
    lb = lab.select("lb")
    cnt = Counter()
    for r in lb:
        for t in r["tokens"]:
            if t["t"] == "L" and not t.get("mods") and t["v"] in upper:
                cnt[t["v"]] += 1
    print(f"== Linear B logogram tokens named by a sign of the syllabary, no ligature: {sum(cnt.values())} tokens, {len(cnt)} names: "
          + ", ".join(f"{s} {n}" for s, n in cnt.most_common(30)))
    with Pool(procs) as pool:
        out = pool.map(_upper_job, [(s, perms, upper) for s in range(1, 11)], chunksize=1)
    seen_g, seen_n = Counter(), Counter()
    for seed, n, rg, rn in out:
        pg = [r for r in rg if r[5] < 0.025]
        pn = [r for r in rn if r[5] < 0.025]
        seen_g.update(r[0][0] for r in pg)
        seen_n.update(r[0][0] for r in pn)
        tested = sorted(r[0][0] for r in rn if r[0][0].endswith("^"))
        print(f"   seed {seed:2d}: {n} texts | goods: " + " ".join(f"{r[0][0]} {r[1]}/{r[2]}" for r in pg)
              + " | number: " + " ".join(f"{r[0][0]} {r[1]}/{r[2]}" for r in pn) + f" | logogram signs tested: {' '.join(tested)}")
    print("   over 10 draws, before goods: " + ", ".join(f"{s} {n}" for s, n in seen_g.most_common()))
    print("   over 10 draws, before a number: " + ", ".join(f"{s} {n}" for s, n in seen_n.most_common()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--perms", type=int, default=20000)
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--first", type=int, default=1)
    ap.add_argument("--last", type=int, default=10)
    a = ap.parse_args()
    if a.part == "survey":
        part_survey()
    elif a.part == "nulls":
        part_nulls(a.perms)
    elif a.part == "choices":
        part_choices(a.perms)
    elif a.part == "damaged":
        part_damaged(a.perms)
    elif a.part == "dealt":
        part_dealt(a.perms, a.seeds, a.procs)
    elif a.part == "classsim":
        part_classsim(a.perms, a.seeds, a.procs)
    elif a.part == "lb":
        part_lb(a.perms, a.procs, a.first, a.last)
    elif a.part == "lbdoc":
        part_lbdoc(a.perms, a.procs)
    elif a.part == "lbclass":
        part_lbclass(a.perms, a.procs)
    elif a.part == "lbdealt":
        part_lbdealt(a.perms, a.procs)
    elif a.part == "lbupper":
        part_lbupper(a.perms, a.procs)


if __name__ == "__main__":
    main()

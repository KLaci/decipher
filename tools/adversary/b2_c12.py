"""Adversary batch 2, claims C1 (formula order) and C2 (closing word). Checks only.

Usage: python3 -I tools/adversary/b2_c12.py --part c1|c2 [--perms 1000] [--shuffles 200] [--seed 1]
"""
import argparse
import itertools
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import formula as F  # noqa: E402
import lab  # noqa: E402


# ---- C1 ------------------------------------------------------------------------------------

def slot_v(signs, s1_any=False, s3_any=False):
    """tools/formula.py slot(), with two of its unlisted choices opened."""
    s = [x or "?" for x in signs]
    if s1_any and "*301" in s:
        return 1
    for i in range(1, len(s)):
        if s[i] == "*301" and s[i - 1] in ("I", "TI"):
            return 1
    for i in range(len(s) - 2):
        if s[i:i + 3] == ["SA", "SA", "RA"]:
            return 2
    if (s3_any or len(s) >= 4) and s[:2] == ["U", "NA"]:
        return 3
    if s[:3] == ["I", "PI", "NA"]:
        return 4
    if s[:2] == ["SI", "RU"]:
        return 5
    return 0


def slot_words(r, clean_only=False, **kw):
    out, line = [], 0
    for t in r["tokens"]:
        if t["t"] == "B":
            line += 1
        if t["t"] == "W" and len(t["signs"]) >= 2:
            s = slot_v(t["signs"], **kw)
            if clean_only and not t["clean"]:
                s = 0
            out.append((s, t["signs"], t["clean"], line))
    return out


def multi_seqs(recs, by_doc=False, **kw):
    out = {}
    for r in recs:
        key = r.get("doc") if by_doc else r["id"]
        out.setdefault(key, []).extend(x[0] for x in slot_words(r, **kw) if x[0])
    return {k: v for k, v in out.items() if len(set(v)) >= 2}


def plain(seq):
    return F.concordant(seq)[0]


def best_rot(seq):
    """Best count over starting points: an editor may choose where a text on a rim begins."""
    return max(F.concordant(seq[i:] + seq[:i])[0] for i in range(len(seq)))


_cache = {}


def dist(nz, stat):
    key = (tuple(sorted(nz)), stat.__name__)
    if key not in _cache:
        d = Counter(stat(list(p)) for p in itertools.permutations(nz))
        n = sum(d.values())
        _cache[key] = {k: v / n for k, v in d.items()}
    return _cache[key]


def tail(dists, observed):
    tot = {0: 1.0}
    for d in dists:
        new = defaultdict(float)
        for x, px in tot.items():
            for y, py in d.items():
                new[x + y] += px * py
        tot = new
    return sum(p for g, p in tot.items() if g >= observed)


def exact(multi, drop=()):
    ks = [k for k in multi if k not in drop]
    good = sum(plain(multi[k]) for k in ks)
    total = sum(F.concordant(multi[k])[1] for k in ks)
    rgood = sum(best_rot(multi[k]) for k in ks)
    p = tail([dist(multi[k], plain) for k in ks], good) if ks else 1.0
    prot = tail([dist(multi[k], best_rot) for k in ks], rgood) if ks else 1.0
    return len(ks), good, total, p, rgood, prot


def show(label, multi, drop=()):
    n, good, total, p, rgood, prot = exact(multi, drop)
    print(f"   {label:46s} {n:2d} inscriptions  {good:2d} of {total:2d} in order, exact p {p:.2e}; "
          f"free starting point {rgood:2d} of {total:2d}, exact p {prot:.2e}")


def c1(a):
    la = lab.select("la")
    off = [r for r in la if r.get("cls") not in F.ADMIN]
    half = {h: [r for r in off if r["half"] == h] for h in ("explore", "confirm")}
    print("== C1")
    print(f"open split {len(la)} records; off administrative supports {len(off)}: "
          + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["half"] for r in off).items())))
    print("-- records with a formula word: S<slot>:<word>, * damaged, @w<word index>/L<line>")
    for r in off:
        sw = slot_words(r)
        if not any(x[0] for x in sw):
            continue
        items = " ".join(f"S{s}:{lab.fmt([q or '?' for q in signs])}{'' if clean else '*'}@w{i}/L{line}"
                         for i, (s, signs, clean, line) in enumerate(sw) if s)
        print(f"   {r['id']} | doc {r.get('doc')} | {r['half']} | {r.get('site')} | {r.get('cls')} | words {len(sw)} | {items}")
    halves = defaultdict(set)
    for r in la:
        halves[str(r.get("doc"))].add(r["half"])
    both = sorted(d for d, h in halves.items() if len(h) > 1)
    print(f"-- docs with records in both halves: {len(both)} " + ", ".join(both[:20]))
    stems = defaultdict(set)
    for r in off:
        stems[re.sub(r"[a-z.\s]+$", "", r["id"])].add((r["half"], r["id"]))
    split = {s: v for s, v in stems.items() if len({h for h, _ in v}) > 1}
    print(f"-- id stems (trailing side letters dropped) off admin supports in both halves: {len(split)} "
          + "; ".join(f"{s}: {sorted(v)}" for s, v in sorted(split.items())[:12]))

    mx, mc = multi_seqs(half["explore"]), multi_seqs(half["confirm"])
    print("-- per inscription with two or more slots")
    site_of = {r["id"]: r.get("site") for r in la}
    for name, m in (("explore", mx), ("confirm", mc)):
        for k, s in m.items():
            g, t = F.concordant(s)
            print(f"   {name:8s} {k:16s} {str(site_of.get(k)):16s} slots {s}  {g} of {t}  "
                  f"P(all in order) {dist(s, plain).get(t, 0):.4f}  with free start {dist(s, best_rot).get(t, 0):.4f}")
    print("-- exact shuffle p (all orders of the slot words enumerated)")
    show("explore", mx)
    show("confirm", mc)
    show("confirm, damaged words not counted", multi_seqs(half["confirm"], clean_only=True))
    show("explore, damaged words not counted", multi_seqs(half["explore"], clean_only=True))
    show("confirm, records merged by doc", multi_seqs(half["confirm"], by_doc=True))
    show("confirm, S3 of any length", multi_seqs(half["confirm"], s3_any=True))
    show("confirm, S1 any word with *301", multi_seqs(half["confirm"], s1_any=True))
    show("confirm, both loosened", multi_seqs(half["confirm"], s1_any=True, s3_any=True))
    show("explore, both loosened", multi_seqs(half["explore"], s1_any=True, s3_any=True))
    allc = [r for r in la if r["half"] == "confirm"]
    show("confirm, every support (tablets too)", multi_seqs(allc))
    show("confirm, every support, both loosened", multi_seqs(allc, s1_any=True, s3_any=True))
    print("-- confirm, leave one inscription out")
    for k in mc:
        show(f"without {k}", mc, drop={k})
    print("-- confirm, leave one site out")
    for site in sorted({str(site_of[k]) for k in mc}):
        show(f"without {site}", mc, drop={k for k in mc if str(site_of[k]) == site})
    print("-- confirm, one inscription per site (the one with most slot pairs)")
    best = {}
    for k, s in mc.items():
        st = str(site_of[k])
        if st not in best or F.concordant(s)[1] > F.concordant(mc[best[st]])[1]:
            best[st] = k
    show("one per site", mc, drop={k for k in mc if k not in best.values()})

    def conc(m, order):
        rank = dict(zip(range(1, 6), order))
        return sum(plain([rank[x] for x in s]) for s in m.values())

    orders = list(itertools.permutations(range(1, 6)))
    ex = {o: conc(mx, o) for o in orders}
    top = max(ex.values())
    ties = [o for o in orders if ex[o] == top]
    tc = sum(F.concordant(s)[1] for s in mc.values())
    print(f"-- orders of the five slots (of 120) that reach the explore maximum of {top}: {len(ties)}")
    for o in ties[:12]:
        print(f"   slot ranks {o}: confirm {conc(mc, o)} of {tc}")
    cf = Counter(conc(mc, o) for o in orders)
    print("   confirm count over all 120 orders: " + ", ".join(f"{k}: {v}" for k, v in sorted(cf.items(), reverse=True)[:6]))

    print("-- what the slot patterns catch in the whole open split")
    forms = defaultdict(Counter)
    for r in la:
        adm = "admin" if r.get("cls") in F.ADMIN else "other"
        for t in r["tokens"]:
            if t["t"] == "W" and len(t["signs"]) >= 2:
                s = F.slot(t["signs"])
                if s:
                    forms[(s, adm)][lab.fmt([q or "?" for q in t["signs"]])] += 1
    for s in range(1, 6):
        for adm in ("other", "admin"):
            c = forms[(s, adm)]
            print(f"   S{s} {adm:5s}: {sum(c.values()):2d} tokens, {len(c):2d} forms: "
                  + ", ".join(f"{k} x{v}" for k, v in c.most_common(8)))


# ---- C2 ------------------------------------------------------------------------------------

def seqs(recs, min_len=2, placeholders=False, by_doc=False):
    """Word sequence per text; None is a damaged word that keeps its place."""
    out = {}
    for r in recs:
        ws = out.setdefault(r.get("doc") if by_doc else r["id"], [])
        for t in r["tokens"]:
            if t["t"] != "W" or len(t["signs"]) < min_len:
                continue
            if t["clean"]:
                ws.append(tuple(t["signs"]))
            elif placeholders:
                ws.append(None)
    return out


def pb_tail(ps, k):
    d = [1.0]
    for p in ps:
        nd = [0.0] * (len(d) + 1)
        for i, v in enumerate(d):
            nd[i] += v * (1 - p)
            nd[i + 1] += v * p
        d = nd
    return sum(d[k:])


def exact_roles(texts, min_docs=3):
    """Exact p of the word-order shuffle for every type and role."""
    docs = Counter(w for ws in texts for w in set(ws) if w is not None)
    types = [w for w, n in docs.items() if n >= min_docs]
    out = {}
    for role, pick in (("first", 0), ("last", -1)):
        rows = []
        for w in types:
            ps = [ws.count(w) / len(ws) for ws in texts if w in ws]
            real = sum(1 for ws in texts if ws[pick] == w)
            rows.append((pb_tail(ps, real), w, real, docs[w], sum(ps)))
        rows.sort(key=lambda x: x[0])
        out[role] = rows
    return out, len(types)


def pick_texts(recs, min_words=3, **kw):
    return [ws for ws in seqs(recs, **kw).values() if sum(w is not None for w in ws) >= min_words]


def variant(label, recs, target, **kw):
    texts = pick_texts(recs, **kw)
    res, nt = exact_roles(texts)
    row = next((x for x in res["last"] if x[1] == target), None)
    if row is None:
        print(f"   {label:44s} texts {len(texts):3d}  target in fewer than 3 texts")
        return 1.0
    p, _, real, docs, exp = row
    print(f"   {label:44s} texts {len(texts):3d} types {nt:3d}  last in {real:2d} of {docs:2d}  expected {exp:5.2f}  "
          f"exact p {p:.1e}  Bonferroni {min(1.0, p * 2 * nt):.1e}  rank {res['last'].index(row) + 1}")
    return p


def script_fw(texts, perms, rng, min_docs=3):
    """The family-wise procedure of tools/word_roles.py; smallest family-wise p per role."""
    docs = Counter(w for ws in texts for w in set(ws))
    types = sorted(w for w, n in docs.items() if n >= min_docs)
    idx = {w: i for i, w in enumerate(types)}
    res = {}
    for role, pick in (("first", 0), ("last", -1)):
        real = np.zeros(len(types), dtype=int)
        for ws in texts:
            if ws[pick] in idx:
                real[idx[ws[pick]]] += 1
        null = np.zeros((perms, len(types)), dtype=int)
        for k in range(perms):
            for ws in texts:
                w = ws[rng.randrange(len(ws))]
                if w in idx:
                    null[k, idx[w]] += 1
        p_real = ((null >= real).sum(axis=0) + 1) / (perms + 1)
        order = np.sort(null, axis=0)
        p_null = np.empty(null.shape)
        for j in range(len(types)):
            p_null[:, j] = (perms - np.searchsorted(order[:, j], null[:, j], side="left")) / perms
        min_null = p_null.min(axis=1)
        res[role] = min(((min_null <= p).sum() + 1) / (perms + 1) for p in p_real)
    return res


def c2(a):
    rng = random.Random(a.seed)
    recs = lab.select("la@anon")
    print("== C2")
    print("record keys: " + ", ".join(sorted(recs[0].keys())))
    texts = pick_texts(recs)
    res, nt = exact_roles(texts)
    print(f"la@anon: {len(texts)} texts of 3+ words, {nt} types in 3+ texts")
    for role in ("first", "last"):
        for p, w, real, docs, exp in res[role][:4]:
            print(f"   {role:5s} {lab.fmt(w):22s} {real:2d} of {docs:2d}  expected {exp:5.2f}  exact p {p:.1e}  "
                  f"Bonferroni {min(1.0, p * 2 * nt):.1e}")
    target = res["last"][0][1]
    print(f"-- target {lab.fmt(target)} under other choices")
    variant("as claimed", recs, target)
    variant("single signs count as words (min-len 1)", recs, target, min_len=1)
    variant("damaged words keep their place", recs, target, placeholders=True)
    variant("min-len 1 and damaged keep place", recs, target, min_len=1, placeholders=True)
    variant("records merged by doc", recs, target, by_doc=True)
    variant("texts of 2+ words", recs, target, min_words=2)
    variant("texts of 5+ words", recs, target, min_words=5)
    variant("texts of 8+ words", recs, target, min_words=8)
    for h in ("explore", "confirm"):
        variant(f"half {h}", [r for r in recs if r["half"] == h], target)
    sites = Counter(str(r.get("site")) for r in recs
                    if target in seqs([r]).get(r["id"], []))
    print("   texts with the target by site: " + ", ".join(f"{k} {v}" for k, v in sites.most_common()))
    for s in list(sites)[:6]:
        variant(f"without site {s}", [r for r in recs if str(r.get("site")) != s], target)
    for s in list(sites)[:3]:
        variant(f"site {s} only", [r for r in recs if str(r.get("site")) == s], target)

    print("-- what stands after the target (N number, F fraction, L logogram, W single or damaged word, X lacuna)")
    kinds, strict, has = Counter(), 0, 0
    for r in recs:
        toks = r["tokens"]
        ws = [(i, tuple(t["signs"])) for i, t in enumerate(toks)
              if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 2]
        if len(ws) < 3 or all(w != target for _, w in ws):
            continue
        has += 1
        if ws[-1][1] == target:
            k = "".join(t["t"] for t in toks[ws[-1][0] + 1:] if t["t"] not in ("B", "D"))
            kinds[k or "(nothing)"] += 1
            strict += not any(c in k for c in "WL")
        else:
            last = max(j for j, (_, w) in enumerate(ws) if w == target)
            print(f"   not last in {r['id']}: word {last + 1} of {len(ws)}, followed by "
                  + " ".join(lab.fmt(w) for _, w in ws[last + 1:][:5]))
    print(f"   target in {has} texts; tails after it where it is last: " + ", ".join(f"{k} x{v}" for k, v in kinds.most_common()))
    print(f"   last word with no logogram and no other word after it: {strict}")

    print("-- the same exact test on controls (best type per role)")
    for spec in ("syn:1", "syn:2", "syn:3", "syn-total:1", "syn-total:2", "lb-cut:1@anon", "lb-cut:2@anon",
                 "lb-cut:3@anon", "la-explore@anon", "la-confirm@anon"):
        t = pick_texts(lab.select(spec))
        r2, n2 = exact_roles(t)
        if not n2:
            print(f"   {spec:16s} no types")
            continue
        print(f"   {spec:16s} texts {len(t):3d} types {n2:3d}  " + "  ".join(
            f"{role} {lab.fmt(r2[role][0][1])} {r2[role][0][2]} of {r2[role][0][3]} (exp {r2[role][0][4]:.1f}) "
            f"Bonf {min(1.0, r2[role][0][0] * 2 * n2):.1e}" for role in ("first", "last")))

    print(f"-- the script's family-wise p on word-order shuffles of la@anon ({a.shuffles} shuffles, {a.perms} perms)")
    mins = {"first": [], "last": []}
    for _ in range(a.shuffles):
        sh = []
        for ws in texts:
            ws = ws[:]
            rng.shuffle(ws)
            sh.append(ws)
        fw = script_fw(sh, a.perms, rng)
        for role in mins:
            mins[role].append(fw[role])
    for role, v in mins.items():
        print(f"   role {role}: smallest family-wise p at or under 0.05 in {sum(x <= 0.05 for x in v)} of {len(v)} shuffles, "
              f"at or under 0.01 in {sum(x <= 0.01 for x in v)}, at the floor in {sum(x <= 1 / (a.perms + 1) + 1e-12 for x in v)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["c1", "c2"], required=True)
    ap.add_argument("--perms", type=int, default=1000)
    ap.add_argument("--shuffles", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    (c1 if a.part == "c1" else c2)(a)


if __name__ == "__main__":
    main()

"""Adversary batch 4, P2: the A ~ JA alternation at word start on new material.

Sections: A the words behind the new cases and what the explore half already showed of them;
B the registered test with other free choices; C a stricter drop; D whole words; E the two-step
procedure (best pair of one half, tested on the rest) on shuffled and redealt text.

Usage: .venv/bin/python -I tools/adversary/b4_p2.py [--perms 2000] [--seed 1]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import initial_alt as IA  # noqa: E402
import lab  # noqa: E402

PAIR = ("A", "JA")


def heads(records, share, clean_only=False, whole=False):
    """As initial_alt.heads; clean_only keeps clean words; whole keeps the full word if all signs are read."""
    out = set()
    for r in records:
        for t in r["tokens"]:
            if t["t"] != "W" or (clean_only and not t["clean"]):
                continue
            if whole:
                if len(t["signs"]) >= share + 1 and all(t["signs"]) and not t.get("lb") and not t.get("rb"):
                    out.add(tuple(t["signs"]))
                continue
            h = tuple(t["signs"][:share + 1])
            if len(h) == share + 1 and all(h):
                out.add(h)
    return out


def alternating(hs):
    by = defaultdict(set)
    for h in hs:
        by[h[1:]].add(h[0])
    return {c: f for c, f in by.items() if len(f) > 1}


def test(items, perms, seed, pair=PAIR):
    """Count, per-pair p and family-wise p of `pair`, plus the top pair, by the registered null."""
    items = sorted(items)
    real = IA.pair_counts(items)
    rng = random.Random(seed)
    firsts, conts = [h[0] for h in items], [h[1:] for h in items]
    v = real.get(pair, 0)
    ge, fw, mean = 0, 0, 0.0
    for _ in range(perms):
        f = firsts[:]
        rng.shuffle(f)
        null = IA.pair_counts(set((x,) + c for x, c in zip(f, conts)))
        k = null.get(pair, 0)
        mean += k / perms
        ge += k >= v
        fw += (max(null.values()) if null else 0) >= v
    top = sorted(real.items(), key=lambda kv: (-kv[1], kv[0]))[:1]
    return {"n": len(items), "count": v, "mean": mean, "p": (ge + 1) / (perms + 1), "fw": (fw + 1) / (perms + 1),
            "top": top[0] if top else None, "pairs": sum(real.values())}


def show(label, res):
    top = f"{res['top'][0][0]} ~ {res['top'][0][1]} {res['top'][1]}" if res["top"] else "none"
    print(f"   {label}: heads {res['n']}, A ~ JA {res['count']} (deal mean {res['mean']:.2f}), p {res['p']:.4f}, "
          f"family-wise {res['fw']:.4f}; top pair {top}; all pairs {res['pairs']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    la = lab.select("la")
    ex = [r for r in la if r["half"] == "explore"]
    co = [r for r in la if r["half"] == "confirm"]
    print(f"records: explore {len(ex)}, confirm {len(co)}; perms {a.perms}, seed {a.seed}")

    print("A. every word starting with A or JA whose next two signs follow both signs somewhere in the open split")
    alt2 = {c for c, f in alternating(heads(la, 2)).items() if set(PAIR) <= f}
    for cont in sorted(alt2):
        print(f"  continuation {'-'.join(cont)}")
        for r in la:
            for t in r["tokens"]:
                if t["t"] == "W" and len(t["signs"]) >= 3 and t["signs"][0] in PAIR and tuple(t["signs"][1:3]) == cont:
                    print(f"     {r['half']:8s} {r['id']:12s} {str(r.get('site', ''))[:14]:14s} {str(r.get('cls', '')):13s} "
                          f"{'-'.join(s or '?' for s in t['signs'])}{'' if t['clean'] else '  (damaged)'}")
    for share in (1, 2, 3):
        seen = alternating(heads(ex, share))
        aj = {c: f for c, f in seen.items() if set(PAIR) <= f}
        print(f"  explore half, share {share}: {len(seen)} alternating continuations, A ~ JA in {len(aj)}: "
              + "; ".join("-".join(c) for c in sorted(aj)))
    print("  first signs found in the open split before the continuations of the new cases:")
    for share, conts in ((2, [("PA", "RA"), ("SA", "MU"), ("WA", "PI")]), (3, [("TA", "I", "*301")])):
        for half, recs in (("explore", ex), ("confirm", co)):
            by = defaultdict(set)
            for h in heads(recs, share):
                by[h[1:]].add(h[0])
            print(f"     share {share} {half}: " + "; ".join(f"{'-'.join(c)}: {' '.join(sorted(by.get(c, [])))or 'none'}" for c in conts))

    print("B. registered test and other free choices")
    for share in (1, 2, 3, 4):
        seen = set(alternating(heads(ex, share)))
        items = [h for h in heads(la, share) if h[1:] not in seen]
        show(f"share {share}, drop continuations alternating in explore", test(items, a.perms, a.seed))
    for share in (2, 3):
        seen = set(alternating(heads(ex, share)))
        items = [h for h in heads(la, share) if h[1:] not in seen]
        ps = [test(items, a.perms, sd) for sd in range(2, 6)]
        print(f"   share {share}, seeds 2 to 5: p " + " ".join(f"{r['p']:.4f}" for r in ps)
              + "; family-wise " + " ".join(f"{r['fw']:.4f}" for r in ps))
        seen_c = set(alternating(heads(ex, share, clean_only=True)))
        items_c = [h for h in heads(la, share, clean_only=True) if h[1:] not in seen_c]
        show(f"share {share}, clean words only", test(items_c, a.perms, a.seed))
        show(f"share {share}, confirm half alone", test(heads(co, share), a.perms, a.seed))
        show(f"share {share}, explore half alone", test(heads(ex, share), a.perms, a.seed))
        show(f"share {share}, whole open split, nothing dropped", test(heads(la, share), a.perms, a.seed))
        seen_x = set(alternating(heads(co, share)))
        items_x = [h for h in heads(la, share) if h[1:] not in seen_x]
        show(f"share {share}, halves swapped (drop what alternates in confirm)", test(items_x, a.perms, a.seed))
        # a continuation is old if the explore half has it at all after A or JA
        old = {h[1:] for h in heads(ex, share) if h[0] in PAIR}
        show(f"share {share}, drop continuations the explore half has after A or JA at all",
             test([h for h in heads(la, share) if h[1:] not in old and h[1:] not in seen], a.perms, a.seed))

    print("C. stricter drop for share 3: also drop a continuation whose first two signs alternate inside explore")
    seen3 = set(alternating(heads(ex, 3)))
    seen2 = set(alternating(heads(ex, 2)))
    seen2_aj = {c for c, f in alternating(heads(ex, 2)).items() if set(PAIR) <= f}
    h3 = heads(la, 3)
    show("drop if the two-sign prefix alternates in explore (any pair)",
         test([h for h in h3 if h[1:] not in seen3 and h[1:3] not in seen2], a.perms, a.seed))
    show("drop if the two-sign prefix alternates A ~ JA in explore",
         test([h for h in h3 if h[1:] not in seen3 and h[1:3] not in seen2_aj], a.perms, a.seed))

    print("D. whole words equal but for the first sign (all signs read, 3+ signs)")
    whole = heads(la, 2, whole=True)
    seen_w = set(alternating(heads(ex, 2, whole=True)))
    show("whole open split, nothing dropped", test(whole, a.perms, a.seed))
    show("drop word bodies alternating in explore", test([h for h in whole if h[1:] not in seen_w], a.perms, a.seed))
    aj = {c for c, f in alternating(whole).items() if set(PAIR) <= f}
    print("     whole-word A ~ JA bodies: " + "; ".join("-".join(c) for c in sorted(aj)))

    print("E. two-step procedure on nonsense: best pair of the explore half, then that pair on the rest after the drop (share 2, 300 deals)")
    for kind in ("shuf", "mix"):
        n_pair, n_new2, n_p05, n_p03, n_fw = 0, 0, 0, 0, 0
        for sd in range(1, 41):
            recs = lab.select(f"{kind}:{sd}")
            e = [r for r in recs if r["half"] == "explore"]
            alt_e = IA.pair_counts(sorted(heads(e, 2, clean_only=True)))
            if not alt_e:
                continue
            pair = sorted(alt_e.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            n_pair += 1
            seen = set(alternating(heads(e, 2, clean_only=True)))
            res = test([h for h in heads(recs, 2, clean_only=True) if h[1:] not in seen], 300, sd, pair=pair)
            n_new2 += res["count"] >= 2
            n_p05 += res["count"] >= 1 and res["p"] < 0.05
            n_p03 += res["count"] >= 1 and res["p"] < 0.03
            n_fw += res["count"] >= 1 and res["fw"] < 0.05
        print(f"   {kind}: 40 corpora, {n_pair} with a pair in explore; pair has 2+ new cases in {n_new2}; "
              f"per-pair p < 0.05 in {n_p05}, < 0.03 in {n_p03}; family-wise < 0.05 in {n_fw}")
    # the same per-pair p read for every pair of the registered run: how many pairs look as good as A ~ JA
    for share in (2, 3):
        seen = set(alternating(heads(ex, share)))
        items = sorted(h for h in heads(la, share) if h[1:] not in seen)
        real = IA.pair_counts(items)
        rng = random.Random(a.seed)
        firsts, conts = [h[0] for h in items], [h[1:] for h in items]
        exceed = Counter()
        for _ in range(a.perms):
            f = firsts[:]
            rng.shuffle(f)
            null = IA.pair_counts(set((x,) + c for x, c in zip(f, conts)))
            for k, v in real.items():
                exceed[k] += null.get(k, 0) >= v
        ps = sorted((exceed[k] + 1) / (a.perms + 1) for k in real)
        print(f"   share {share}: {len(real)} pairs with a new case; per-pair p under 0.03 for {sum(p < 0.03 for p in ps)}, "
              f"under 0.01 for {sum(p < 0.01 for p in ps)}; A ~ JA p {(exceed[PAIR] + 1) / (a.perms + 1):.4f}")


if __name__ == "__main__":
    main()

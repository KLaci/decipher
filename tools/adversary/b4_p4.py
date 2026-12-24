"""Adversary batch 4, P4: power of the search for a second accounting word.

A word is planted into the open split in memory (no file is changed) and tools/acct_words.py is run
unchanged on the result. Plants:
  subtotal      after a run of 2 to 4 exact entries: the word and the sum of the run (relation run_above)
  deficit-top   an amount at the top of a face that has a total, and after the total the word with
                amount minus total (relation minus_total)
  deficit-adj   after a total: an amount, then the word with amount minus total (minus_total, adjacent_diff)
Each plant has k true cases in k documents and m more documents where the word stands before a number
copied from that document, with no relation.

Usage: .venv/bin/python -I tools/adversary/b4_p4.py [--perms 1000] [--seeds 4] [--kinds subtotal,deficit-top] [--configs 5:0,5:10]
"""
import argparse
import contextlib
import copy
import io
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_common as A  # noqa: E402
import acct_words as AW  # noqa: E402
import corpus as C  # noqa: E402
import lab  # noqa: E402

WORD, AMOUNT = ("SXX1", "SXX2"), ("SYY1", "SYY2")
BR = {"t": "B"}
CONFIGS = [(3, 0), (5, 0), (7, 0), (10, 0), (3, 5), (5, 5), (5, 10), (7, 7), (10, 10)]


def wtok(signs):
    return {"t": "W", "signs": list(signs), "clean": True, "dotted": False, "lb": False, "rb": False,
            "restored": False, "raw": "-".join(signs)}


def ntok(v):
    return {"t": "N", "v": int(v), "ok": True, "dotted": False, "raw": str(v)}


def layout(r, total):
    toks, out = r["tokens"], []
    for e in C.entries(r):
        if e["qty"] is None:
            continue
        _, _, end = C.quantity(toks, e["at"])
        out.append({"end": end, "q": e["qty"] if e["exact"] else None,
                    "is_total": total in [w for w, _ in e["words"]]})
    return out


def sites(recs, total):
    """Per document: subtotal sites (record index, token position, sum), deficit sites (record index,
    token position after the total, total) and plain sites (record index, token position, a quantity)."""
    sub, dfc, plain = defaultdict(list), defaultdict(list), defaultdict(list)
    for ri, r in enumerate(recs):
        lay = layout(r, total)
        ints = [e["q"] for e in lay if e["q"] is not None and e["q"].denominator == 1 and e["q"] > 0]
        for i, e in enumerate(lay):
            if e["q"] is not None and len(ints) >= 2:
                plain[r["doc"]].append((ri, e["end"], ints))
            if e["is_total"] and e["q"] is not None and e["q"].denominator == 1 and e["q"] > 0:
                dfc[r["doc"]].append((ri, e["end"], int(e["q"])))
            s, n = 0, 0
            for j in range(i, -1, -1):
                if lay[j]["q"] is None or lay[j]["q"] <= 0 or lay[j]["is_total"]:
                    break
                s += lay[j]["q"]
                n += 1
                if 2 <= n <= 4 and s.denominator == 1:
                    sub[r["doc"]].append((ri, e["end"], int(s)))
    return sub, dfc, plain


def plant(kind, k, m, seed, total):
    recs = copy.deepcopy(lab.select("la@anon"))
    rng = random.Random(seed)
    sub, dfc, plain = sites(recs, total)
    pool = sub if kind == "subtotal" else dfc
    docs = sorted(pool)
    if len(docs) < k:
        return None, 0
    true_docs = rng.sample(docs, k)
    edits = defaultdict(list)  # record index -> [(position, tokens)]
    for d in true_docs:
        ri, pos, val = rng.choice(pool[d])
        if kind == "subtotal":
            edits[ri].append((pos, [wtok(WORD), ntok(val), BR]))
        else:
            owed = val + rng.randint(2, 40)
            if kind == "deficit-top":
                edits[ri].append((0, [wtok(AMOUNT), ntok(owed), BR]))
                edits[ri].append((pos, [wtok(WORD), ntok(owed - val), BR]))
            else:
                edits[ri].append((pos, [wtok(AMOUNT), ntok(owed), BR, wtok(WORD), ntok(owed - val), BR]))
    others = [d for d in sorted(plain) if d not in set(true_docs)]
    for d in rng.sample(others, min(m, len(others))):
        ri, pos, ints = rng.choice(plain[d])
        edits[ri].append((pos, [wtok(WORD), ntok(rng.choice(ints)), BR]))
    for ri, eds in edits.items():
        toks = recs[ri]["tokens"]
        for pos, new in sorted(eds, key=lambda x: -x[0]):
            toks[pos:pos] = new
    return recs, len(docs)


def run_search(recs, perms):
    old_select, old_argv = A.select, sys.argv
    A.select = lambda spec: recs
    sys.argv = ["acct_words.py", "--corpus", "la@anon", "--perms", str(perms), "--seed", "1"]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            AW.main()
    finally:
        A.select, sys.argv = old_select, old_argv
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=1000)
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--kinds", default="subtotal,deficit-top,deficit-adj")
    ap.add_argument("--configs", default=",".join(f"{k}:{m}" for k, m in CONFIGS), help="true:noise pairs")
    a = ap.parse_args()
    configs = [tuple(int(x) for x in c.split(":")) for c in a.configs.split(",")]
    total = A.total_word("la@anon")
    recs = lab.select("la@anon")
    docs = A.documents(recs, total)
    occ = defaultdict(set)
    for d, ents in docs.items():
        for e in ents:
            if A.qty(e) is not None:
                for w in set(e["words"]):
                    occ[w].add(d)
    tested = {w: len(ds) for w, ds in occ.items() if len(ds) >= 3}
    dist = Counter(min(n, 10) for w, n in tested.items() if w != total)
    sub, dfc, plain = sites(recs, total)
    print(f"real corpus: {len(tested)} words tested; documents per word besides the total word (10 = 10 or more): "
          f"{dict(sorted(dist.items()))}; single-sign words among them {sum(len(w) == 1 for w in tested)}")
    print(f"documents that can take a plant: subtotal {len(sub)}, deficit (exact whole total) {len(dfc)}, plain {len(plain)}")
    print(f"perms {a.perms}; plant seeds 1 to {a.seeds}; search seed 1")
    print("kind\ttrue\tnoise\tseed\trelation\thits\tdocs_hit\tdocs_word\tshuffle_mean\tp\tp_familywise\tverdict")
    summary = defaultdict(list)
    for kind in a.kinds.split(","):
        for k, m in configs:
            for seed in range(1, a.seeds + 1):
                planted, n_docs = plant(kind, k, m, seed, total)
                if planted is None:
                    print(f"{kind}\t{k}\t{m}\t{seed}\t(only {n_docs} documents can take it)")
                    continue
                out = run_search(planted, a.perms)
                rows = [ln.split("\t") for ln in out.splitlines() if ln.startswith("-".join(WORD) + "\t")]
                passed = any(len(r) > 8 and r[8].startswith("PASS") for r in rows)
                best = min((float(r[7]) for r in rows), default=1.0)
                summary[(kind, k, m)].append((passed, best))
                if not rows:
                    print(f"{kind}\t{k}\t{m}\t{seed}\t(not among the 12 best rows)")
                for r in rows:
                    print(f"{kind}\t{k}\t{m}\t{seed}\t" + "\t".join(r[1:]), flush=True)
    print("\nsummary: kind, true cases, noise documents: plants found (PASS) of plants run; best family-wise p per plant")
    for (kind, k, m), res in summary.items():
        print(f"   {kind:12s} true {k:2d} noise {m:2d}: {sum(p for p, _ in res)} of {len(res)}; "
              + " ".join(f"{b:.3f}" for _, b in res))


if __name__ == "__main__":
    main()

"""Adversary batch 7: is the open split what the plan says, and does the committed tokeniser
reproduce it? Reads data/corpus/open.json and locked/ids.txt (ids only), nothing else.

Usage: .venv/bin/python -I tools/adversary/b7_data.py
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_corpus as B  # noqa: E402
import corpus as C  # noqa: E402
import lab  # noqa: E402
from lock import doc_key, is_locked  # noqa: E402

KEYS = {"W": ("signs", "clean", "lb", "rb", "restored"), "L": ("v", "mods", "ok"), "N": ("v", "ok"),
        "F": ("v", "approx", "ok"), "X": (), "D": (), "B": ()}


def main():
    recs = C.load("open")
    ids = [x for x in (C.ROOT / "locked" / "ids.txt").read_text(encoding="utf-8").split("\n") if x]
    print(f"open records {len(recs)}, documents {len({r['doc'] for r in recs})}; ids.txt {len(ids)} ids, "
          f"{len({doc_key(i) for i in ids})} documents; sum {len(recs) + len(ids)}")
    print(f"open records that lock.py calls locked: {sum(is_locked(r['id']) for r in recs)}; "
          f"ids of ids.txt that it calls open: {sum(not is_locked(i) for i in ids)}; "
          f"ids of ids.txt among open ids: {len(set(ids) & {r['id'] for r in recs})}; "
          f"ids with spaces or odd characters: {sum(i != i.strip() or '\r' in i for i in ids)}")
    print(f"doc field differs from doc_key(id): {sum(r['doc'] != doc_key(r['id']) for r in recs)}; "
          f"cls differs from support_class(support): {sum(r['cls'] != C.support_class(r['support']) for r in recs)}; "
          f"half differs: {sum(r['half'] != B.half_of(r['id']) for r in recs)}")
    # every token with a raw string through the committed classify()
    n = bad = 0
    kinds = Counter()
    for r in recs:
        for t in r["tokens"]:
            if "raw" not in t:
                continue
            n += 1
            res = C.classify(t["raw"], t.get("g", "") if t["t"] == "F" else "")
            res = res if isinstance(res, list) else [res]
            # a vessel sign with a word written over it comes back as two tokens under one raw string
            cand = [u for u in res if u["t"] == t["t"]]
            ok = any(all(u.get(k) == t.get(k) for k in KEYS[t["t"]]) for u in cand)
            if not ok and t["t"] == "W" and "label_of" in t:
                u = C.parse_word(t["raw"])
                ok = all(u.get(k) == t.get(k) for k in KEYS["W"])
            if not ok:
                bad += 1
                kinds[t["t"]] += 1
    print(f"tokens with a raw string: {n}; not reproduced by the committed tokeniser: {bad} {dict(kinds)}")
    sites = Counter(r["site"] for r in recs)
    print("sites: " + ", ".join(f"{s} {k}" for s, k in sites.most_common(8)))
    print("support classes: " + ", ".join(f"{s} {k}" for s, k in Counter(r["cls"] for r in recs).most_common()))
    multi = Counter(r["doc"] for r in recs)
    print(f"documents with 2+ records: {sum(1 for v in multi.values() if v >= 2)}")
    # what a fraction glyph string holds
    glyph = Counter()
    odd = 0
    for r in recs:
        for t in r["tokens"]:
            if t["t"] == "F":
                g = t.get("g")
                glyph[len(g) if g is not None else -1] += 1
                odd += any(not C.FRAC_GLYPH.match(ch) for ch in (g or ""))
    print(f"fraction tokens by number of glyphs (-1: no g field): {dict(sorted(glyph.items()))}; with a character that is no fraction glyph: {odd}")
    # names used both as the label of a goods sign and as a single-sign word (plan, last point of "Where a test differs")
    logo = {t["v"] + "".join("+" + m for m in t["mods"]) for r in recs for t in r["tokens"] if t["t"] == "L"}
    single = {t["signs"][0] for r in recs for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) == 1 and t["signs"][0]}
    logo_v = {t["v"] for r in recs for t in r["tokens"] if t["t"] == "L"}
    print(f"labels of goods signs {len(logo)}, single-sign words {len(single)}, both: {len(logo & single)}; "
          f"base names of goods signs that are also single-sign words: {len(logo_v & single)}")
    print(f"clean words of 2+ signs {lab.n_clean_words(recs)}, types {len(lab.word_types(recs))}")
    # H0054 and the site line of H0028 select by the site name; of the locked records only the ids are known
    ht = "Haghia Triada"
    print(f"open records with the site {ht}: {sum(r['site'] == ht for r in recs)}; with an id that begins with HT: "
          f"{sum(r['id'].startswith('HT') for r in recs)}; both: {sum(r['site'] == ht and r['id'].startswith('HT') for r in recs)}; "
          f"with an empty site: {sum(not r['site'] for r in recs)}")
    print(f"ids of ids.txt that begin with HT: {sum(i.startswith('HT') for i in ids)} of {len(ids)}")


if __name__ == "__main__":
    main()

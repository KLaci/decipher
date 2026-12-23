"""Is the fit between the total word and a word for "all" in some language specific?

The total word of Linear A (KU-RO, shown by arithmetic) has the consonant series K then R; the R
series covers r and l. A word "fits" under one of three rules:
  skeleton  its consonants are exactly K, R in this order (doubles merged, any vowels)
  vowel     skeleton, and its first vowel is U or O
  spelled   written by the Linear B rules (tools/spell.py, convention lb) it is KU-RO, KU-RU,
            KO-RO or KO-RU
A language fits when one of its words with a total-like meaning fits.
Living languages: the NorthEuraLex concepts in CORE (and WIDE). Ancient lists: entries whose
gloss matches GLOSS (GLOSS_DE for the German glosses of one Hittite list).
Chance for a language: the share p of all its words that fit, and 1 - (1 - p)^n for its n
total-like words.

Usage: python3 -I tools/total_etym.py --nelex-dir DIR --kaphtor DIR [--list]
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lexica  # noqa: E402
import spell as S  # noqa: E402

CORE = ("639_everything", "510_full", "585_together", "254_count", "284_amount", "1004_count",
        "947_gather", "920_assemble")
WIDE = CORE + ("276_end", "448_end", "684_end", "816_finish", "285_heap", "257_part", "256_piece")
GLOSS = re.compile(r"\b(all|whole|total|totality|entire|entirety|entirely|sum|every|everything|complete|"
                   r"completely|full|fullness|together|gather|collect|assemble|count|number|amount)\b", re.I)
GLOSS_DE = re.compile(r"\b(all|alle|alles|ganz|gesamt|gesamtheit|summe|voll|zusammen|sammeln|versammeln|"
                      r"z\u00e4hlen|zahl|anzahl|menge|jeder)\b", re.I)
SPELLED = {("KU", "RO"), ("KU", "RU"), ("KO", "RO"), ("KO", "RU")}
SEMITIC = {"nelex:arb", "nelex:heb"}
ANCIENT = (("akkadian", "contact/akkadian_lexicon.jsonl", "normalized", "meaning", GLOSS),
           ("hebrew", "contact/hebrew_lexicon.jsonl", "vocalization", "meaning", GLOSS),
           ("syriac", "contact/syriac_lexicon.jsonl", "normalized", "meaning", GLOSS),
           ("amarna-canaanite", "contact/amarna_canaanite.jsonl", "form", "meaning", GLOSS),
           ("aramaic-roots", "contact/aramaic_lexicon.jsonl", "normalized", "meaning", GLOSS),
           ("proto-semitic", "semitic-roots/semitic_roots.json", "ps", "meaning", GLOSS),
           ("hittite-1936", "ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl", "headword", "meaning", GLOSS),
           ("hittite", "ane/hittite-open-lexicon/tlhdig_lemmas.jsonl", "canonical_stem", "gloss_de", GLOSS_DE))
PREP = {"hebrew": lexica.prep_hebrew, "hittite": lexica.prep_laryngeal, "hittite-1936": lexica.prep_laryngeal,
        "amarna-canaanite": lexica.prep_laryngeal}


def fits(ph):
    """(skeleton, vowel, spelled) for one phoneme list."""
    cons = [p for p in ph if p not in S.VOWELS]
    cons = [c for i, c in enumerate(cons) if i == 0 or c != cons[i - 1]]
    sk = cons == ["K", "R"]
    first_v = next((p for p in ph if p in S.VOWELS), None)
    return sk, sk and first_v in ("U", "O"), S.spell(ph, "lb") in SPELLED


def summarise(name, total_like, everything, show):
    """total_like: [(label, phonemes)]; everything: [phonemes]. Returns per rule (hit, chance)."""
    res = []
    base = [fits(ph) for ph in everything]
    for k in range(3):
        p = sum(b[k] for b in base) / max(len(base), 1)
        hits = [lab for lab, ph in total_like if fits(ph)[k]]
        res.append((bool(hits), 1 - (1 - p) ** len(total_like), hits))
    if show and any(r[0] for r in res):
        print(f"   {name}: " + "; ".join(f"{rule} {', '.join(sorted(set(r[2])))}"
                                         for rule, r in zip(("skeleton", "vowel", "spelled"), res) if r[0]))
    return res


def table(title, rows):
    print(f"-- {title}: {len(rows)} languages")
    for k, rule in enumerate(("skeleton", "vowel", "spelled")):
        n = sum(r[k][0] for r in rows.values())
        exp = sum(r[k][1] for r in rows.values())
        print(f"   {rule:9s} languages that fit: {n} of {len(rows)} ({n / max(len(rows), 1):.0%}); "
              f"expected from the shape of their words {exp:.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex-dir", required=True)
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    by_lang = defaultdict(lambda: defaultdict(list))
    with open(Path(a.nelex_dir) / "forms.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            seg = row["Segments"]
            if not seg or "_" in seg:
                continue
            ph = S.to_phonemes(seg.replace("+", " "), "ipa")
            if len(ph) >= 2:
                by_lang["nelex:" + row["Language_ID"]][row["Parameter_ID"]].append((row["Form"], ph))
    for label, concepts in (("core meanings", CORE), ("wide meanings", WIDE)):
        rows = {}
        if a.list:
            print(f"fits, {label}:")
        for lang, by_c in sorted(by_lang.items()):
            tl = [(f"{c.split('_', 1)[1]} {form}", ph) for c in concepts for form, ph in by_c.get(c, [])]
            everything = [ph for forms in by_c.values() for _, ph in forms]
            rows[lang] = summarise(lang, tl, everything, a.list)
        table(f"living languages, {label}", rows)
        table(f"living languages without Arabic and Hebrew, {label}", {k: v for k, v in rows.items() if k not in SEMITIC})
        for lang in sorted(SEMITIC):
            if lang in rows:
                print(f"   {lang}: skeleton {rows[lang][0][0]}, vowel {rows[lang][1][0]}, spelled {rows[lang][2][0]}")
    print("-- ancient word lists, entries whose gloss is total-like")
    d = Path(a.kaphtor)
    for name, fn, fkey, mkey, rx in ANCIENT:
        path = d / fn
        rows = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()] if fn.endswith(".jsonl") \
            else json.load(open(path, encoding="utf-8"))["roots"]
        tl, everything = [], []
        for r in rows:
            form = str(r.get(fkey) or "")
            form = PREP[name](form) if name in PREP else form
            parts = form.replace("/", " ").replace("-", "").replace("*", "").split()
            if not parts:
                continue
            ph = S.to_phonemes(parts[0], "translit")
            if len(ph) < 2:
                continue
            everything.append(ph)
            if rx.search(str(r.get(mkey) or "")):
                tl.append((parts[0], ph))
        res = summarise(name, tl, everything, a.list)
        print(f"   {name:17s} {len(tl):4d} total-like entries of {len(everything)}: "
              + "; ".join(f"{rule} {'yes' if r[0] else 'no'} (chance {r[1]:.2f})"
                          for rule, r in zip(("skeleton", "vowel", "spelled"), res)))


if __name__ == "__main__":
    main()

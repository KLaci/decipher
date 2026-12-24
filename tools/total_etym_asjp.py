"""The word for "all" in the languages of the ASJP database against the total word.

Replication of H0034 on a second, larger database. A doculect fits when its word for "all"
(ASJP concept 9) has the consonants K, R in this order and no other (rule skeleton of
tools/total_etym.py); rule vowel asks for U or O as the first vowel as well.
Doculects of one family are not independent, so families are counted too.

Usage: python3 -I tools/total_etym_asjp.py --asjp-dir DIR [--list]
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spell as S  # noqa: E402
from total_etym import fits  # noqa: E402

csv.field_size_limit(10 ** 9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asjp-dir", required=True)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    d = Path(a.asjp_dir)
    langs = {}
    with open(d / "languages.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            cls = (row.get("classification_glottolog") or "") + " " + (row.get("classification_wals") or "")
            langs[row["ID"]] = (row.get("Family") or "unclassified", "Semitic" in cls or "SEMITIC" in cls,
                                row.get("Glottocode") or row["ID"])
    words = defaultdict(list)
    with open(d / "forms.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["Parameter_ID"] != "9" or not row["Segments"]:
                continue
            ph = S.to_phonemes(row["Segments"].replace("+", " "), "ipa")
            if len(ph) >= 2:
                words[row["Language_ID"]].append((row["Form"], ph))
    groups = {"Semitic": [], "other Afro-Asiatic": [], "all other families": []}
    fam = defaultdict(lambda: [0, 0, set()])
    seen_glotto = set()
    for lid, forms in sorted(words.items()):
        family, semitic, glotto = langs.get(lid, ("unclassified", False, lid))
        if glotto in seen_glotto:  # one doculect per language
            continue
        seen_glotto.add(glotto)
        res = [fits(ph) for _, ph in forms]
        sk, vw = any(r[0] for r in res), any(r[1] for r in res)
        key = "Semitic" if semitic else "other Afro-Asiatic" if family == "Afro-Asiatic" else "all other families"
        groups[key].append((sk, vw))
        if key == "all other families":
            fam[family][0] += 1
            fam[family][1] += sk
            if sk:
                fam[family][2].add(f"{lid} {forms[0][0]}")
    for key, rows in groups.items():
        n = len(rows)
        print(f"{key}: {n} languages with a word for all; skeleton fits {sum(r[0] for r in rows)} "
              f"({sum(r[0] for r in rows) / max(n, 1):.1%}); with vowel {sum(r[1] for r in rows)} "
              f"({sum(r[1] for r in rows) / max(n, 1):.1%})")
    hit = {k: v for k, v in fam.items() if v[1]}
    print(f"families outside Afro-Asiatic: {len(fam)} with data, {len(hit)} with at least one fit")
    for k, v in sorted(hit.items(), key=lambda kv: -kv[1][1]):
        line = f"   {k}: {v[1]} of {v[0]}"
        if a.list:
            line += " (" + "; ".join(sorted(v[2])[:6]) + ")"
        print(line)


if __name__ == "__main__":
    main()

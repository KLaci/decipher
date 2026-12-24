"""Adversary batch 5, Q2 (H0034, H0038): how the share of languages whose word for "all" fits the
consonants K, R moves with the fit rule, the meaning and the consonant classes.

No Linear A text is read. Deterministic, no random numbers.

Usage: python3 -I tools/adversary/b5_q2.py --asjp-dir sources/lexica/asjp --nelex-dir sources/lexica/northeuralex
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import spell as S  # noqa: E402
from total_etym import CORE, SPELLED  # noqa: E402

csv.field_size_limit(10 ** 9)
V = S.VOWELS
KR = ["K", "R"]


def cons_of(ph):
    c = [p for p in ph if p not in V]
    return [x for i, x in enumerate(c) if i == 0 or x != c[i - 1]]


def two_signs(ph):
    sp = S.spell(ph, "lb")
    return bool(sp) and len(sp) == 2 and S.skeleton(sp) == ("K", "R") and all(len(s) == 2 for s in sp)


RULES = [
    ("exactly K, R (registered)", lambda ph, c: c == KR),
    ("exactly K, R and first vowel U or O", lambda ph, c: c == KR and next((p for p in ph if p in V), None) in ("U", "O")),
    ("two signs K?-R? by the Linear B spelling rules", lambda ph, c: two_signs(ph)),
    ("KU-RO, KU-RU, KO-RO or KO-RU by those rules", lambda ph, c: S.spell(ph, "lb") in SPELLED),
    ("K, R and at most one consonant after", lambda ph, c: c[:2] == KR and len(c) <= 3),
    ("K, R and at most one consonant before or after", lambda ph, c: c == KR or (len(c) == 3 and (c[:2] == KR or c[1:] == KR))),
    ("K next to R anywhere in the word", lambda ph, c: any(c[i:i + 2] == KR for i in range(len(c) - 1))),
]
PATCHES = [
    ("classes of tools/spell.py", {}),
    ("K is k, g, q only", {s: "H" for s in "x ɣ χ ç c ɟ".split()}),
    ("K is k only", {s: "H" for s in "g ɡ q ɢ x ɣ χ ç c ɟ".split()}),
    ("R is l sounds only", {s: "RH" for s in "r ɾ ɹ ɽ ʀ ʁ ɻ".split()}),
    ("R is r sounds only", {s: "LH" for s in "l ɫ ʎ ɭ ɬ ɮ".split()}),
    ("h and glottals count as consonants", {s: "H" for s in "h ɦ ħ ʕ ʔ ʡ ʢ".split()}),
]
MEANINGS = [("all", ("9",)), ("all or many", ("9", "10")), ("all, many or full", ("9", "10", "95"))]


class Patch:
    def __init__(self, patch):
        self.patch = patch

    def __enter__(self):
        self.old = {s: S.IPA_C[s] for s in self.patch}
        S.IPA_C.update(self.patch)

    def __exit__(self, *exc):
        S.IPA_C.update(self.old)


def phon(seg):
    return S.to_phonemes(seg, "ipa")


def fit(rule, segs):
    for seg in segs:
        ph = phon(seg)
        if len(ph) >= 2 and rule(ph, cons_of(ph)):
            return True
    return False


def pct(k, n):
    return f"{k:3d} of {n:4d} ({k / max(n, 1):5.1%})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asjp-dir", required=True)
    ap.add_argument("--nelex-dir", required=True)
    a = ap.parse_args()
    d = Path(a.asjp_dir)
    langs = {}
    with open(d / "languages.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            cls = (row.get("classification_glottolog") or "") + " " + (row.get("classification_wals") or "")
            langs[row["ID"]] = (row.get("Family") or "unclassified", "Semitic" in cls or "SEMITIC" in cls,
                                row.get("Glottocode") or row["ID"], row.get("Macroarea") or "")
    segs = {c: defaultdict(list) for c in ("9", "10", "95")}
    with open(d / "forms.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            c = row["Parameter_ID"]
            if c in segs and row["Segments"]:
                segs[c][row["Language_ID"]].append(row["Segments"].replace("+", " "))

    def group(lid):
        family, semitic, _, _ = langs.get(lid, ("unclassified", False, lid, ""))
        return "Semitic" if semitic else "other Afro-Asiatic" if family == "Afro-Asiatic" else "other"

    def pick(concept):
        """One doculect per language, as tools/total_etym_asjp.py does it."""
        chosen, seen = [], set()
        for lid in sorted(segs[concept]):
            if not any(len(phon(s)) >= 2 for s in segs[concept][lid]):
                continue
            g = langs.get(lid, ("", False, lid, ""))[2]
            if g in seen:
                continue
            seen.add(g)
            chosen.append(lid)
        return chosen

    chosen = pick("9")
    by_group = defaultdict(list)
    for lid in chosen:
        by_group[group(lid)].append(lid)
    print(f"ASJP: {len(chosen)} languages with a word for all: " + ", ".join(f"{k} {len(v)}" for k, v in by_group.items()))
    print("share of languages that fit; in brackets the chance that at least one of thirty such languages fits")
    for pname, patch in PATCHES:
        with Patch(patch):
            print(f"-- consonant classes: {pname}")
            for rname, rule in (RULES if not patch else RULES[:1] + RULES[5:6]):
                cells = []
                for mname, concepts in MEANINGS:
                    hit = {g: sum(fit(rule, [s for c in concepts for s in segs[c].get(lid, [])]) for lid in ls)
                           for g, ls in by_group.items()}
                    r = hit["other"] / len(by_group["other"])
                    cells.append(f"{mname}: outside Afro-Asiatic {pct(hit['other'], len(by_group['other']))} [{1 - (1 - r) ** 30:.2f}], "
                                 f"Semitic {hit['Semitic']}/{len(by_group['Semitic'])}, other AA {hit['other Afro-Asiatic']}/{len(by_group['other Afro-Asiatic'])}")
                print(f"   {rname}")
                for c in cells:
                    print("      " + c)
    reg = RULES[0][1]
    print("-- one meaning alone, every language that has it, registered rule")
    for c, name in (("9", "all"), ("10", "many"), ("95", "full")):
        ch = pick(c)
        other = [lid for lid in ch if group(lid) == "other"]
        sem = [lid for lid in ch if group(lid) == "Semitic"]
        print(f"   {name:5s} outside Afro-Asiatic {pct(sum(fit(reg, segs[c][lid]) for lid in other), len(other))}; "
              f"Semitic {sum(fit(reg, segs[c][lid]) for lid in sem)}/{len(sem)}")
    print("-- every doculect of a language counted (a language fits when any of its doculects fits), word for all")
    by_glotto = defaultdict(list)
    for lid in segs["9"]:
        by_glotto[langs.get(lid, ("", False, lid, ""))[2]].append(lid)
    tally = defaultdict(lambda: [0, 0])
    for g, lids in by_glotto.items():
        grp = group(sorted(lids)[0])
        tally[grp][0] += 1
        tally[grp][1] += any(fit(reg, segs["9"][lid]) for lid in lids)
    for grp, (n, k) in tally.items():
        print(f"   {grp}: {pct(k, n)}")
    print("-- families outside Afro-Asiatic, word for all, registered rule")
    fam = defaultdict(lambda: [0, 0])
    for lid in by_group["other"]:
        fam[langs[lid][0]][0] += 1
        fam[langs[lid][0]][1] += fit(reg, segs["9"][lid])
    for lo in (1, 2, 4, 10):
        sel = [v for v in fam.values() if v[0] >= lo]
        k = sum(1 for v in sel if v[1])
        print(f"   families with {lo}+ languages: {pct(k, len(sel))} have at least one fit; "
              f"chance over thirty such families {1 - (1 - k / max(len(sel), 1)) ** 30:.2f}")
    print("-- Semitic doculects with a word for all (every doculect)")
    for lid in sorted(segs["9"]):
        if group(lid) == "Semitic":
            forms = segs["9"][lid]
            print(f"   {lid}: " + "; ".join(f"{s.replace(' ', '')} {'fits' if fit(reg, [s]) else 'no'}" for s in forms))
    print("-- the fitting words outside Afro-Asiatic (registered rule)")
    kul = 0
    for lid in by_group["other"]:
        hits = [s for s in segs["9"][lid] if fit(reg, [s])]
        if hits:
            ph = phon(hits[0])
            shaped = ph[:3] in (["K", "U", "R"], ["K", "O", "R"]) and hits[0].replace(" ", "")[:1] == "k"
            kul += shaped
            print(f"   {lid} ({langs[lid][0]}, {langs[lid][3]}): {', '.join(h.replace(' ', '') for h in hits)}{'  [kul/kol shape]' if shaped else ''}")
    print(f"   of these, {kul} begin with ku-l/r or ko-l/r")

    print("== NorthEuraLex, living languages without Arabic and Hebrew")
    by_lang = defaultdict(lambda: defaultdict(list))
    with open(Path(a.nelex_dir) / "forms.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            seg = row["Segments"]
            if seg and "_" not in seg:
                by_lang[row["Language_ID"]][row["Parameter_ID"]].append(seg.replace("+", " "))
    others = [lang for lang in sorted(by_lang) if lang not in ("arb", "heb")]
    for pname, patch in (PATCHES[0], PATCHES[5]):
        with Patch(patch):
            print(f"-- consonant classes: {pname}")
            for rname, rule in RULES:
                row = []
                for mname, concepts in (("everything only", ("639_everything",)), ("core meanings", CORE)):
                    k = sum(fit(rule, [s for c in concepts for s in by_lang[lang].get(c, [])]) for lang in others)
                    sem = [("arb", "heb")[i] for i, lang in enumerate(("arb", "heb"))
                           if fit(rule, [s for c in concepts for s in by_lang[lang].get(c, [])])]
                    row.append(f"{mname}: {k} of {len(others)}, Semitic fits: {', '.join(sem) or 'none'}")
                print(f"   {rname}: " + "; ".join(row))


if __name__ == "__main__":
    main()

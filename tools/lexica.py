"""Word lists of candidate and decoy languages, reduced to the sound classes of the syllabary.

Each loader returns {name: [phoneme list, ...]}; a phoneme list is what spell.to_phonemes gives.
Consonant-only lists (roots without vowels) are returned under a name ending in '#'.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spell as S  # noqa: E402


def nelex(path):
    out = defaultdict(list)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            seg = row["Segments"]
            if not seg or "_" in seg:
                continue
            ph = S.to_phonemes(seg.replace("+", " "), "ipa")
            if len(ph) >= 2:
                out["nelex:" + row["Language_ID"]].append(ph)
    return dict(out)


def _jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def prep_hebrew(form):
    """The Hebrew list is in plain letters: ch and kh are velar, sh, ph, th, tz are one sound each."""
    f = str(form).lower()
    for a, b in (("ch", "\u1e2b"), ("kh", "\u1e2b"), ("sh", "\u0161"), ("ph", "p"), ("th", "t"),
                 ("tz", "\u1e63"), ("ts", "\u1e63")):
        f = f.replace(a, b)
    return f


def prep_laryngeal(form):
    """Hittite, Luwian and the Amarna glosses write the laryngeal as a plain h."""
    return str(form).replace("h", "\u1e2b").replace("H", "\u1e2b")


def kaphtor(data_dir, fixed=True):
    d = Path(data_dir)
    out = defaultdict(list)
    prep = {"hebrew": prep_hebrew, "hittite": prep_laryngeal, "hittite-1936": prep_laryngeal,
            "luwian": prep_laryngeal, "amarna-canaanite": prep_laryngeal} if fixed else {}

    def add(name, form, scheme="translit"):
        if not form:
            return
        if name in prep:
            form = prep[name](form)
        for part in str(form).replace("/", " ").replace("-", "").replace("*", "").split():
            ph = S.to_phonemes(part, scheme)
            if len(ph) >= 2:
                out[name].append(ph)
                return

    for row in _jsonl(d / "contact/akkadian_lexicon.jsonl"):
        add("akkadian", row.get("normalized"))
    for row in _jsonl(d / "contact/hebrew_lexicon.jsonl"):
        add("hebrew", row.get("vocalization"))
    for row in _jsonl(d / "contact/syriac_lexicon.jsonl"):
        add("syriac", row.get("normalized"))
    for row in _jsonl(d / "contact/amarna_canaanite.jsonl"):
        add("amarna-canaanite", row.get("form"))
    for row in _jsonl(d / "contact/aramaic_lexicon.jsonl"):
        add("aramaic-roots#", row.get("normalized"))
    for row in _jsonl(d / "ane/hittite-open-lexicon/tlhdig_lemmas.jsonl"):
        add("hittite", row.get("canonical_stem"))
    for row in _jsonl(d / "ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl"):
        add("hittite-1936", row.get("headword"))
    for name, fn, key in (("luwian", "luwian_roots.json", "Proto-Luwian"),
                          ("hurrian", "hurrian_roots.json", "Hurrian"),
                          ("hattic", "hattic_roots.json", "Hattic"),
                          ("egyptian#", "egyptian_roots.json", "Consonantal_Root")):
        for row in json.load(open(d / "linear-a" / fn, encoding="utf-8")):
            add(name, row.get(key))
    for row in json.load(open(d / "semitic-roots/semitic_roots.json", encoding="utf-8"))["roots"]:
        add("proto-semitic", row.get("ps"))
    for row in json.load(open(d / "pre-greek/pregreek_lexicon.json", encoding="utf-8"))["entries"]:
        add("greek-substrate-words", row.get("key"), "greek")
    return {k: v for k, v in out.items()}


def greek_cog(path):
    """Greek side of a Linear B to Greek cognate list: an oracle lexicon for the positive control."""
    out = []
    with open(path, encoding="utf-8") as f:
        next(f)
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 2 or cols[1] == "_":
                continue
            for g in cols[1].split("|"):
                ph = S.to_phonemes(g, "greek")
                if len(ph) >= 2:
                    out.append(ph)
    return {"greek-oracle": out}


def load_all(nelex_path=None, kaphtor_dir=None, cog_path=None):
    out = {}
    if nelex_path:
        out.update(nelex(nelex_path))
    if kaphtor_dir:
        out.update(kaphtor(kaphtor_dir))
    if cog_path:
        out.update(greek_cog(cog_path))
    return out

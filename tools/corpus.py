"""Corpus library: the tokenizer for upstream Linear A records, loaders for the built
splits, and small helpers shared by every analysis script.

Token schema (one dict per token):
  W  word        signs: [str], clean: bool, dotted: bool, lb/rb: broken left/right, raw
  L  logogram    v: base name, mods: [str], raw
  N  number      v: int, ok: bool
  F  fraction    v: "n/d" or None, approx: bool, g: glyph string
  D  divider
  B  line break
  X  lacuna or anything unreadable

Analysis scripts load data/corpus/*.json through load(); only build_corpus.py reads upstream.
"""
import json
import re
import unicodedata
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "corpus"

VOWELS = "AEIOU"
CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
BASIC = {c + v for c in CONSONANTS for v in VOWELS}
# signs with a conventional value outside the plain grid
EXTRA = {"PA3", "RA2", "TA2", "PU2", "NWA", "AU", "QA2", "RA3", "RO2", "TWE", "DWE", "DWO", "TWO",
         "A2", "A3", "PA2", "SWA", "SWI", "PTE", "RJA", "TJA"}
SYLLABIC = BASIC | EXTRA

LACUNA = "\U0001076b"  # private placeholder used upstream for a damaged or uncertain sign
DIVIDERS = {"\U00010101", "\U00010100", "\u00b7", ","}
UNKNOWN_PARTS = {"[?]", "[ ]", "[\u2026]", "[\u00b7]", "?", "\u2026", LACUNA, "", "[?", "?]"}
SUB = str.maketrans("\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089", "0123456789")
SUP = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079", "0123456789")
STAR = re.compile(r"\*\d+[A-Za-z]?\d?$")
LOGO = re.compile(r"\*?[A-Z]{3,}[a-z]?\d?$")
FRAC_GLYPH = re.compile("[\U00010740-\U00010755]")
VULGAR = {"\u00bd": "1/2", "\u00bc": "1/4", "\u00be": "3/4", "\u2153": "1/3", "\u2154": "2/3",
          "\u2155": "1/5", "\u2159": "1/6", "\u215b": "1/8", "\u215c": "3/8", "\u215d": "5/8",
          "\u215e": "7/8", "\u2156": "2/5", "\u2157": "3/5", "\u2158": "4/5", "\u215a": "5/6"}


def norm_sign(s):
    """Upper case, subscript digits to plain digits, combining marks dropped."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.translate(SUB).strip().upper() if not s.startswith("*") else s.translate(SUB).strip()


def is_syllabic(s):
    return s in SYLLABIC or bool(STAR.match(s))


def _strip_brackets(s):
    return re.sub(r"[\[\]\u27e6\u27e7\u231e\u231f<>()]", "", s).replace("?", "").strip()


def _fraction(core):
    c = core.replace("\u2248", "").strip()
    if c in VULGAR:
        return VULGAR[c]
    if "\u2044" in c:
        n, d = c.split("\u2044", 1)
        n, d = n.translate(SUP), d.translate(SUB)
        if n.isdigit() and d.isdigit():
            return f"{int(n)}/{int(d)}"
    return None


def parse_word(raw, glyph=""):
    """A hyphenated token as a list of sign slots plus damage flags."""
    parts = raw.split("-")
    lb = raw.startswith("]")
    rb = raw.endswith("[") and not raw.endswith("[[")
    signs, unknown, restored, foreign, in_rest = [], 0, False, False, False
    for i, p in enumerate(parts):
        p = p.strip()
        if p in UNKNOWN_PARTS:
            signs.append(None)
            unknown += 1
            continue
        if p.startswith("[") and not p.startswith("[["):
            in_rest = True
        closes = p.endswith("]")
        dotted_here = "\u0323" in unicodedata.normalize("NFD", p) or "(?)" in p or "/" in p
        name = norm_sign(_strip_brackets(p))
        if not name:
            signs.append(None)
            unknown += 1
        else:
            signs.append(name)
            if in_rest or dotted_here:
                restored = True
            if not is_syllabic(name):
                foreign = True
        if closes:
            in_rest = False
    erased = "[[" in raw or "\u27e6" in raw
    clean = not (lb or rb or unknown or restored or foreign or erased)
    return {"t": "W", "signs": signs, "clean": clean, "dotted": LACUNA in glyph,
            "lb": lb, "rb": rb, "restored": restored, "raw": raw}


def classify(raw, glyph=""):
    """One upstream token (transliteration, glyph string) to one typed token."""
    if raw == "\n":
        return {"t": "B"}
    s = raw.strip()
    if s in DIVIDERS:
        return {"t": "D"}
    damaged = bool(re.search(r"[\[\]\u2026?]", s))  # broken or restored; a dotted reading still counts
    dotted = LACUNA in glyph
    core = _strip_brackets(s)
    if core in ("", LACUNA, "\u2014", "VS", "\u2026", "."):
        return {"t": "X", "raw": raw}
    if re.fullmatch(r"\d+", core):
        return {"t": "N", "v": int(core), "ok": not damaged, "dotted": dotted, "raw": raw}
    if re.fullmatch(r"\|+", core):
        return {"t": "N", "v": len(core), "ok": not damaged, "dotted": dotted, "tally": True, "raw": raw}
    if "\u2044" in core or core.replace("\u2248", "").strip() in VULGAR or FRAC_GLYPH.search(core) \
            or core == "\u2248":
        return {"t": "F", "v": _fraction(core), "approx": "\u2248" in core, "ok": not damaged,
                "dotted": dotted, "g": glyph.replace(LACUNA, ""), "raw": raw}
    if FRAC_GLYPH.search(glyph) and not re.search(r"[A-Za-z*]", core):
        return {"t": "F", "v": None, "approx": False, "ok": not damaged, "dotted": dotted,
                "g": glyph.replace(LACUNA, ""), "raw": raw}
    if "-" in s:
        parts = s.split("-")
        if len(parts) >= 2 and parts[1] == "VS" and STAR.match(_strip_brackets(parts[0])):
            # upstream writes a vessel sign as *402-VS; a word written over it follows after a hyphen
            vas = {"t": "L", "v": _strip_brackets(parts[0]) + "VAS", "mods": [], "ok": not damaged, "raw": raw}
            if len(parts) == 2:
                return vas
            label = parse_word("-".join(parts[2:]), glyph)
            label["label_of"] = vas["v"]
            return [vas, label]
        return parse_word(s, glyph)
    if "+" in core:
        comps = [norm_sign(c) for c in core.split("+")]
        return {"t": "L", "v": comps[0], "mods": comps[1:], "ok": not damaged, "raw": raw}
    name = norm_sign(core)
    if is_syllabic(name):
        return parse_word(s, glyph)
    if LOGO.match(core) or " " in core or core.isalpha():
        return {"t": "L", "v": norm_sign(core), "mods": [], "ok": not damaged, "raw": raw}
    return {"t": "X", "raw": raw}


SUPPORT_CLASSES = [
    ("tablet", "tablet"), ("lames", "tablet"), ("bar", "bar"), ("nodule", "nodule"),
    ("roundel", "roundel"), ("sealing", "sealing"), ("stone vessel", "stone vessel"),
    ("libation", "stone vessel"), ("ladle", "stone vessel"), ("serpentine", "stone vessel"),
    ("limestone bowl", "stone vessel"), ("stone-vessel", "stone vessel"),
    ("clay vessel", "clay vessel"), ("pithoid", "clay vessel"), ("cup", "clay vessel"),
    ("chalice", "clay vessel"), ("painted", "clay vessel"), ("inked", "clay vessel"),
    ("metal", "metal"), ("bronze", "metal"), ("lead", "metal"), ("stone", "stone object"),
    ("architecture", "architecture"), ("graffito", "architecture"),
]


def support_class(s):
    low = (s or "").lower()
    for needle, cls in SUPPORT_CLASSES:
        if needle in low:
            return cls
    return "other"


def tokenize_record(rec):
    tw = rec.get("transliteratedWords") or []
    gl = rec.get("words") or []
    aligned = len(tw) == len(gl)
    out = []
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            out.append({"t": "X", "raw": str(t), "src": i})
            continue
        g = gl[i] if aligned and isinstance(gl[i], str) else ""
        res = classify(t, g)
        for tok in res if isinstance(res, list) else [res]:
            tok["src"] = i
            out.append(tok)
    return out, aligned


# ---- loaders for the built files -------------------------------------------------------------

def load(name="open"):
    """name: open | open_anon | lb | lb_anon. Returns the list of records."""
    return json.loads((CORPUS_DIR / f"{name}.json").read_text(encoding="utf-8"))["records"]


def words(records, clean=True, min_len=1, strict=False):
    """Yield (record, token index, signs tuple) for word tokens."""
    for r in records:
        for i, t in enumerate(r["tokens"]):
            if t["t"] != "W":
                continue
            if clean and not t["clean"]:
                continue
            if strict and t.get("dotted"):
                continue
            if len(t["signs"]) >= min_len:
                yield r, i, tuple(t["signs"])


def quantity(tokens, i):
    """Read a quantity starting at token i: an integer followed by fractions, or fractions alone.
    Returns (Fraction or None, exact: bool, next index)."""
    total, exact, seen, j = Fraction(0), True, False, i
    if j < len(tokens) and tokens[j]["t"] == "N":
        total += tokens[j]["v"]
        exact &= tokens[j]["ok"]
        seen = True
        j += 1
    while j < len(tokens) and tokens[j]["t"] == "F":
        f = tokens[j]
        if f["v"] is None:
            exact = False
        else:
            total += Fraction(f["v"])
            exact &= f["ok"] and not f.get("approx", False)
        seen = True
        j += 1
    return (total if seen else None), exact, j


def entries(record):
    """Split a record into entries: the tokens leading up to a quantity, and that quantity.
    Yields dicts: {words: [tuple], logos: [str], qty: Fraction, exact: bool, start: int, line: int}."""
    toks = record["tokens"]
    i, line = 0, 0
    cur_w, cur_l, start = [], [], 0
    while i < len(toks):
        t = toks[i]
        if t["t"] in ("N", "F"):
            q, exact, j = quantity(toks, i)
            yield {"words": cur_w, "logos": cur_l, "qty": q, "exact": exact, "start": start,
                   "line": line, "at": i}
            cur_w, cur_l, start = [], [], j
            i = j
            continue
        if t["t"] == "W":
            cur_w.append((tuple(t["signs"]), t["clean"]))
        elif t["t"] == "L":
            cur_l.append(t["v"] + ("+" + "+".join(t["mods"]) if t["mods"] else ""))
        elif t["t"] == "B":
            line += 1
        i += 1
    if cur_w or cur_l:
        yield {"words": cur_w, "logos": cur_l, "qty": None, "exact": False, "start": start,
               "line": line, "at": len(toks)}

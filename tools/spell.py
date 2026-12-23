"""From a word of some language to the signs a Linear B scribe would have used for it.

Two steps. to_phonemes() reduces a form to the sound classes the syllabary can tell apart
(consonant series P T D K Q M N R S Z J W and five vowels). spell() turns that string into CV
signs under one of three spelling conventions:
  lb    the Linear B rules: a nasal, liquid or sibilant before a consonant and any final
        consonant are left out; other consonants before a consonant take the next vowel
  cv    every consonant not followed by a vowel is left out
  echo  every consonant not followed by a vowel takes the next vowel (the previous one at the end)
  lbg   lb plus the Linear B habits for glides: i before a vowel is followed by a J sign, u before
        a vowel by a W sign, and i as the second part of a diphthong is left out
"""
import unicodedata

IPA_C = {}
for series, segs in {
    "P": "p b f ɸ", "T": "t ʈ θ", "D": "d ɖ ð", "K": "k g ɡ q ɢ x ɣ χ ç c ɟ", "M": "m ɱ",
    "N": "n ɲ ŋ ɳ ɴ", "R": "r ɾ ɹ l ɫ ʎ ɭ ɽ ʀ ʁ ɻ ɬ ɮ", "S": "s ʃ ʂ ɕ", "Z": "z ʒ ʐ ʑ",
    "J": "j ʝ", "W": "w v ʋ β ɥ", "": "h ɦ ħ ʕ ʔ ʡ ʢ",
}.items():
    for s in segs.split():
        IPA_C[s] = series
IPA_V = {}
for vowel, segs in {
    "A": "a æ ɑ ɒ ɐ ə ʌ", "E": "e ɛ ø œ ɘ ɵ ɜ ɞ", "I": "i ɪ y ʏ ɨ", "O": "o ɔ ɤ", "U": "u ʊ ɯ ʉ",
}.items():
    for s in segs.split():
        IPA_V[s] = vowel
AFFRICATES = {"ts", "dz", "tʃ", "dʒ", "tɕ", "dʑ", "ʈʂ", "ɖʐ", "tɬ", "pf", "kx"}

GREEK = {"α": "A", "ε": "E", "η": "E", "ι": "I", "ο": "O", "ω": "O", "υ": "U",
         "β": "P", "π": "P", "φ": "P", "τ": "T", "θ": "T", "δ": "D", "κ": "K", "γ": "K", "χ": "K",
         "μ": "M", "ν": "N", "ρ": "R", "λ": "R", "σ": "S", "ς": "S", "ζ": "Z", "ξ": "KS", "ψ": "PS",
         "f": "W", "ϝ": "W", "h": ""}

TRANSLIT = {"a": "A", "e": "E", "i": "I", "o": "O", "u": "U",
            "b": "P", "p": "P", "f": "P", "t": "T", "ṭ": "T", "d": "D", "k": "K", "g": "K", "q": "K",
            "ḫ": "K", "ḥ": "K", "x": "K", "ġ": "K", "m": "M", "n": "N", "r": "R", "l": "R",
            "s": "S", "š": "S", "ś": "S", "ṣ": "S", "ṯ": "S", "z": "Z", "ḏ": "Z", "ẓ": "Z", "c": "Z",
            "y": "J", "j": "J", "w": "W", "v": "W", "h": "", "ʾ": "", "ʿ": "", "'": "", "ʔ": "", "ʕ": "",
            "ꜣ": "", "ꜥ": "", "ỉ": "J", "ẖ": "K", "ḳ": "K", "ṱ": "T", "ḍ": "D", "ḡ": "K", "θ": "T",
            "χ": "K", "φ": "P", "ʒ": "Z", "ǯ": "Z", "č": "Z", "ž": "Z", "ǧ": "Z", "ɣ": "K"}
VOWELS = set("AEIOU")


def _strip(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c) or c == "\u0323" or c == "\u032e" or c == "\u0331")


def to_phonemes(form, scheme):
    """A list of 'A'..'U' and consonant series names; '' for sounds the script ignores."""
    out = []
    if scheme == "ipa":  # space-separated segments
        for seg in form.split():
            base = "".join(c for c in unicodedata.normalize("NFD", seg) if not unicodedata.combining(c))
            base = base.replace("ː", "").replace("ʰ", "").replace("ʲ", "").replace("ˀ", "").replace("ˤ", "")
            lab = "ʷ" in base
            base = base.replace("ʷ", "")
            if base in AFFRICATES or (len(base) == 2 and base[0] in "td" and base[1] in "sʃzʒɕʑʂʐ"):
                out.append("Z")
            elif base[:1] in IPA_C and base[:1] in "kgɡq" and lab:
                out.append("Q")
            elif base in IPA_V:
                out.append(IPA_V[base])
            elif base in IPA_C:
                out.append(IPA_C[base])
            else:  # diphthongs and clusters written as one segment
                for ch in base:
                    if ch in IPA_V:
                        out.append(IPA_V[ch])
                    elif ch in IPA_C:
                        out.append(IPA_C[ch])
        return [p for p in out if p != ""]
    table = GREEK if scheme == "greek" else TRANSLIT
    s = unicodedata.normalize("NFC", _strip(form.lower())) if scheme != "greek" else \
        "".join(c for c in unicodedata.normalize("NFD", form.lower()) if not unicodedata.combining(c))
    for ch in s:
        v = table.get(ch)
        if v is None:
            plain = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
            v = table.get(plain)
        if v:
            out.extend(v if len(v) > 1 else [v])
    return out


def _glides(ph):
    out, n = [], len(ph)
    for i, p in enumerate(ph):
        prev = ph[i - 1] if i > 0 else None
        nxt = ph[i + 1] if i + 1 < n else None
        if p == "I" and prev in VOWELS and prev != "I":
            if nxt in VOWELS:
                out.append("J")
            continue
        out.append(p)
        if p == "I" and nxt in VOWELS and nxt != "I":
            out.append("J")
        if p == "U" and nxt in VOWELS and nxt != "U":
            out.append("W")
    return out


def spell(ph, convention="lb"):
    """Phoneme classes to a tuple of sign names, or None if nothing can be written."""
    ph = [p for i, p in enumerate(ph) if i == 0 or p != ph[i - 1] or p in VOWELS]  # geminates
    if convention == "lbg":
        ph, convention = _glides(ph), "lb"
    signs, n = [], len(ph)
    for i, p in enumerate(ph):
        if p in VOWELS:
            if i == 0 or ph[i - 1] in VOWELS:
                signs.append(p)
            continue
        nxt = ph[i + 1] if i + 1 < n else None
        if nxt in VOWELS:
            signs.append(p + nxt)
            continue
        if convention == "cv":
            continue
        following = next((q for q in ph[i + 1:] if q in VOWELS), None)
        if convention == "lb":
            if nxt is None or p in ("M", "N", "R", "S") or following is None:
                continue
            signs.append(p + following)
        else:  # echo
            v = following or next((q for q in reversed(ph[:i]) if q in VOWELS), None)
            if v:
                signs.append(p + v)
    return tuple(signs) if signs else None


def skeleton(signs):
    return tuple(s[:-1] for s in signs if len(s) > 1)

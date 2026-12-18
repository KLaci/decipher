"""First look: how far do the digital Linear A corpora disagree?

Usage: python3 -I tools/source_diff.py <upstream_dir>
Compares transliterations record by record. Line breaks are ignored.
"""
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


def load_lineara_xyz(path):
    src = path.read_text(encoding="utf-8")
    start = src.index("var inscriptions = new Map(") + len("var inscriptions = new Map(")
    body = src[start: src.index("\n]);", start) + 2]
    # hand-edited JS, not JSON: trailing commas and \\u{...} escapes occur
    body = re.sub(r",(\s*[\]}])", r"\1", body)
    body = re.sub(r"\\u\{([0-9a-fA-F]+)\}", lambda m: chr(int(m.group(1), 16)), body)
    return {k: v.get("transliteratedWords", []) for k, v in json.loads(body)}


def load_kaphtor(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for key, rec in d.items():
        for name in rec.get("names") or [key]:
            out[name] = rec.get("transliteratedWords", [])
    return out, d


def load_pyaegean(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    return {r["id"]: r.get("words", []) for r in d}


def norm(tokens, strip_marks=False):
    out = []
    for t in tokens:
        if not isinstance(t, str):
            t = t.get("transliteration") or t.get("text") or ""
        t = unicodedata.normalize("NFC", t).strip()
        if strip_marks:
            # damage brackets and erasure marks: editorial, not a different reading
            t = re.sub(r"[\[\]⟦⟧]", "", t).strip("-")
        if t and t != "\n":
            out.append(t)
    return out


def compare(a, b, label, strip_marks=False):
    shared = sorted(set(a) & set(b))
    differing, token_edits, sign_edits, tokens_total = 0, 0, 0, 0
    kinds = Counter()
    examples = []
    for key in shared:
        ta, tb = norm(a[key], strip_marks), norm(b[key], strip_marks)
        tokens_total += len(ta)
        if ta == tb:
            continue
        differing += 1
        sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            n = max(i2 - i1, j2 - j1)
            token_edits += n
            kinds[op] += n
            if op == "replace" and i2 - i1 == j2 - j1:
                for x, y in zip(ta[i1:i2], tb[j1:j2]):
                    sx, sy = x.split("-"), y.split("-")
                    sign_edits += sum(
                        1 for o in difflib.SequenceMatcher(None, sx, sy, autojunk=False).get_opcodes() if o[0] != "equal"
                    )
                    if len(examples) < 12:
                        examples.append(f"{key}: {x} | {y}")
    print(f"\n== {label}")
    print(f"records: {len(a)} vs {len(b)}, shared ids {len(shared)}, only-left {len(set(a) - set(b))}, only-right {len(set(b) - set(a))}")
    print(f"shared records with any difference: {differing} ({differing / max(len(shared), 1):.1%})")
    print(f"differing tokens: {token_edits} of {tokens_total} ({token_edits / max(tokens_total, 1):.1%}); by kind {dict(kinds)}")
    print(f"sign-level edits inside same-position word pairs: {sign_edits}")
    for e in examples:
        print("   ", e)


def main():
    up = Path(sys.argv[1])
    xyz = load_lineara_xyz(up / "lineara.xyz" / "LinearAInscriptions.js")
    kaph, kaph_raw = load_kaphtor(up / "kaphtor" / "data" / "linear-a" / "corpus.json")
    pya = load_pyaegean(up / "pyaegean" / "src" / "aegean" / "data" / "bundled" / "lineara" / "inscriptions.json")
    compare(pya, xyz, "pyaegean bundled vs lineara.xyz HEAD")
    compare(xyz, kaph, "lineara.xyz HEAD vs kaphtor")
    compare(xyz, kaph, "lineara.xyz HEAD vs kaphtor, damage brackets ignored", strip_marks=True)
    with_sigla = sum(1 for r in kaph_raw.values() if r.get("sigla"))
    flagged = sum(1 for r in kaph_raw.values() if r.get("sigla_vs_gorila"))
    print(f"\n== SigLA vs GORILA as recorded by kaphtor: {flagged} of {with_sigla} records with a SigLA entry are flagged as differing")
    signs = sum(len(re.findall(r"[A-Z]+[₀-₉]?|\*\d+[A-Z]*", "-".join(norm(v)))) for v in xyz.values())
    print(f"rough sign count in lineara.xyz transliterations (syllabograms and named logograms): {signs}")


if __name__ == "__main__":
    main()

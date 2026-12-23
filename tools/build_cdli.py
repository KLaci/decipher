"""Build a control corpus of cuneiform accounts from the CDLI transliteration dump.

Sumerian texts only. A quantity is a run of count numerals (disz, u, gesz2, gesz'u, szar2, szar'u)
that is not a date and is not followed by a unit of measure; every other numeral is kept as an
inexact quantity, which breaks a run of entries. Texts with three or more exact quantities are
kept, one in eight by hash of the id. Output: data/corpus/cun.json in the token schema of
tools/corpus.py (W, N, B).

Usage: python3 -I tools/build_cdli.py sources/controls/cdli/cdliatf_unblocked.atf
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402

NUM = re.compile(r"^(\d+)(?:/(\d+))?\(([^()]+)\)$")
UNKNOWN_NUM = re.compile(r"^n\(([^()]+)\)$|^n$")
COUNT = {"disz": 1, "u": 10, "gesz2": 60, "gesz'u": 600, "szar2": 3600, "szar'u": 36000}
UNITS = {"sila3", "gin2", "ma-na", "gu2", "sar", "kusz3", "gur", "gi", "sze", "GAN2", "iku"}
DATES = {"u4", "iti", "mu"}
LINE = re.compile(r"^\d+'?\.\s+(.*)$")
FLAGS = str.maketrans("", "", "#?!*<>")


def parse_line(text):
    """Tokens of one line: words and joined count quantities."""
    raw = text.split()
    kinds = []
    for tok in raw:
        bare = tok.replace("[", "").replace("]", "").translate(FLAGS)
        damaged = any(c in tok for c in "[]#?")
        m = NUM.match(bare)
        if m:
            unit = m.group(3).split("@")[0]
            frac = m.group(2) is not None
            val = int(m.group(1)) * COUNT[unit] if unit in COUNT and not frac else None
            kinds.append(("n", val, damaged))
        elif UNKNOWN_NUM.match(bare):
            kinds.append(("n", None, True))
        elif bare == "la2":
            kinds.append(("la2", bare, damaged))
        else:
            kinds.append(("w", bare, damaged or bare in ("x", "...", "") or "x" in bare.split("-")))
    out, i = [], 0
    while i < len(kinds):
        kind, val, dmg = kinds[i]
        if kind != "n":
            if val:
                out.append({"t": "W", "signs": val.split("-"), "clean": not dmg})
            i += 1
            continue
        j, total, exact = i, 0, True
        while j < len(kinds) and kinds[j][0] == "n":
            exact = exact and kinds[j][1] is not None and not kinds[j][2]
            total += kinds[j][1] or 0
            j += 1
        if j + 1 < len(kinds) and kinds[j][0] == "la2" and kinds[j + 1][0] == "n":  # 20 less 1
            k = j + 1
            while k < len(kinds) and kinds[k][0] == "n":
                exact = exact and kinds[k][1] is not None and not kinds[k][2]
                total -= kinds[k][1] or 0
                k += 1
            j = k
        prev = kinds[i - 1][1] if i > 0 and kinds[i - 1][0] == "w" else None
        nxt = kinds[j][1] if j < len(kinds) and kinds[j][0] == "w" else None
        if prev not in DATES:
            out.append({"t": "N", "v": max(total, 0), "ok": bool(exact and nxt not in UNITS and total > 0)})
        i = j
    out.append({"t": "B"})
    return out


def main():
    src = sys.argv[1]
    recs, cur, lang = [], None, ""

    def close():
        if cur and lang == "sux":
            if sum(1 for t in cur["tokens"] if t["t"] == "N" and t["ok"]) >= 3 \
                    and int(hashlib.sha1(cur["id"].encode()).hexdigest(), 16) % 8 == 0:
                recs.append(cur)

    for line in open(src, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("&P"):
            close()
            pid = line.split()[0][1:]
            cur, lang = {"id": pid, "doc": pid, "site": "", "support": "Tablet", "cls": "tablet", "tokens": []}, ""
        elif cur is None:
            continue
        elif line.startswith("#atf: lang"):
            lang = line.split("lang", 1)[1].strip()
        else:
            m = LINE.match(line)
            if m:
                cur["tokens"].extend(parse_line(m.group(1)))
    close()
    C.CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    (C.CORPUS_DIR / "cun.json").write_text(json.dumps({"records": recs}, ensure_ascii=False), encoding="utf-8")
    print(f"{len(recs)} accounts with three or more exact counts written to data/corpus/cun.json")


if __name__ == "__main__":
    main()

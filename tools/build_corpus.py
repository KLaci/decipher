"""Phase 1 build: the open split of the Linear A corpus, tokenised, flagged by cross-source
agreement and anonymised, plus the Linear B control. Locked documents are skipped: this script
writes nothing about them anywhere and prints aggregates only.

With --locked first it builds the locked documents instead, for the one scoring at the end
(tools/score_locked.py), into locked/texts/locked.json, and prints counts only. It first checks
that the same source files rebuild data/corpus/open.json exactly.

Writes (none of it committed):
  data/corpus/open.json        open records, real sign names
  data/corpus/open_anon.json   the same with opaque ids
  data/corpus/anon_key.json    the key, to be opened at scoring time only
  data/corpus/lb.json          Linear B from DAMOS, same token schema
  data/corpus/lb_anon.json

Each open record carries half = explore | confirm (hash of the document id). Hypotheses that come
from looking at the texts are formed on the explore half and tested on the confirm half.

Usage: python3 -I tools/build_corpus.py <kaphtor corpus.json> <lineara.xyz LinearAInscriptions.js> <damos-corpus.json>
       python3 -I tools/build_corpus.py --locked <kaphtor corpus.json> <lineara.xyz LinearAInscriptions.js>
"""
import hashlib
import json
import re
import sys
import traceback
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
from lock import doc_key, is_locked  # noqa: E402

ANON_SALT = "decipher-anon-v1"
HALF_SEED = "decipher-confirm-v1"


def half_of(record_id):
    h = hashlib.sha256(f"{HALF_SEED}:{doc_key(record_id)}".encode("utf-8")).digest()
    return "confirm" if int.from_bytes(h[:8], "big") / 2**64 < 0.5 else "explore"


def load_xyz(path):
    src = Path(path).read_text(encoding="utf-8")
    start = src.index("var inscriptions = new Map(") + len("var inscriptions = new Map(")
    body = src[start: src.index("\n]);", start) + 2]
    body = re.sub(r",(\s*[\]}])", r"\1", body)
    body = re.sub(r"\\u\{([0-9a-fA-F]+)\}", lambda m: chr(int(m.group(1), 16)), body)
    return {k: v.get("transliteratedWords", []) for k, v in json.loads(body)}


def norm_raw(t):
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[\[\]\u27e6\u27e7?]", "", t).translate(C.SUB).strip("-").upper()


def code_of_glyph(ch):
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return None
    m = re.match(r"LINEAR A SIGN (A|AB)0*(\d+)([A-Z]*)", name)
    return f"{m.group(1)}{int(m.group(2))}{m.group(3)}" if m else None


def norm_code(code):
    m = re.match(r"(A|AB)0*(\d+)([A-Za-z]*)", code or "")
    return f"{m.group(1)}{int(m.group(2))}{m.group(3).upper()}" if m else None


def contains(seq, sub):
    n = len(sub)
    return any(seq[i:i + n] == sub for i in range(len(seq) - n + 1))


def build_la(kaphtor_path, xyz_path, locked=False):
    """The open records, or with locked=True the locked ones and nothing else."""
    raw = json.loads(Path(kaphtor_path).read_text(encoding="utf-8"))
    xyz = load_xyz(xyz_path)
    open_recs = []
    stats = Counter()
    for rid, rec in raw.items():
        stats["records"] += 1
        if is_locked(rid) != locked:
            stats["open_skipped" if locked else "locked_skipped"] += 1
            continue
        tokens, aligned = C.tokenize_record(rec)
        stats["glyph_aligned"] += aligned
        xyz_set = {norm_raw(t) for t in xyz.get(rid, []) if isinstance(t, str)} if rid in xyz else None
        sig = rec.get("sigla") or {}
        sig_codes = [norm_code(s.get("code")) for s in sig.get("signs", [])] if sig else None
        gl = rec.get("words") or []
        for i, t in enumerate(tokens):
            if t["t"] != "W":
                continue
            t["xyz"] = (norm_raw(t["raw"]) in xyz_set) if xyz_set is not None else None
            t["sigla"] = None
            g = gl[t["src"]] if aligned and isinstance(gl[t["src"]], str) else None
            if sig_codes and g and "label_of" not in t:
                codes = [code_of_glyph(ch) for ch in g if ch != C.LACUNA]
                if codes and all(codes) and len(codes) == len(t["signs"]):
                    t["sigla"] = contains(sig_codes, codes)
        open_recs.append({
            "id": rid, "doc": doc_key(rid), "half": half_of(rid), "site": rec.get("site") or "",
            "support": rec.get("support") or "", "cls": C.support_class(rec.get("support")),
            "scribe": rec.get("scribe") or "", "context": rec.get("context") or "",
            "findspot": rec.get("findspot") or "", "tokens": tokens,
        })
    return open_recs, stats


# ---- Linear B from DAMOS --------------------------------------------------------------------

LB_EXTRA = {"A2", "A3", "AU", "DWE", "DWO", "NWA", "PA3", "PTE", "PU2", "RA2", "RA3", "RO2", "TA2",
            "TWE", "TWO", "SWA", "SWI", "PHU", "RJA", "RAI", "RJO", "TJA", "HA", "AI"}
LB_SYLL = C.BASIC | LB_EXTRA
LINE_LABEL = re.compile(r"^\s*(\.[0-9A-Za-z]+[a-z]?|v\.|r\.|lat\.\s*(inf|sup|dex|sin)\.?|[αβγ]\s)\s*")
LATIN = {"vac.", "vacat", "vest.", "mut.", "inf.", "sup.", "angustum", "deest", "prior", "pars",
         "sine", "regulis", "reliqua", "graffito", "lat.", "v.", "r.", "verso", "recto"}
BRACKETS = r"[\[\]\u27e6\u27e7<>{}()?\u231e\u231f]"


def lb_token(tok):
    if tok in (",", "/", "\u00b7"):
        return {"t": "D"}
    damaged = bool(re.search(r"[\[\]\u27e6\u27e7?]", tok))
    nfd = unicodedata.normalize("NFD", tok)
    dotted = any(unicodedata.combining(c) for c in nfd)
    core = re.sub(BRACKETS, "", "".join(c for c in nfd if not unicodedata.combining(c)))
    if not core or tok.lower() in LATIN:
        return {"t": "X", "raw": tok}
    if re.fullmatch(r"\d+", core):
        return {"t": "N", "v": int(core), "ok": not damaged, "dotted": dotted, "raw": tok}
    if core == core.lower() and re.search(r"[a-z*]", core):
        names = [p.upper() for p in core.split("-")]
        inner = [n for n in names if n != ""]
        if len(inner) == 1 and re.fullmatch(r"\*\d{3,}", inner[0]):
            return {"t": "L", "v": inner[0], "mods": [], "ok": not damaged, "raw": tok}
        if inner and all(n in LB_SYLL or re.fullmatch(r"\*\d\d", n) for n in inner):
            broken = damaged or "" in names
            return {"t": "W", "signs": inner, "clean": not broken, "dotted": dotted,
                    "lb": tok.startswith("]") or core.startswith("-"),
                    "rb": tok.endswith("[") or core.endswith("-"), "restored": False, "raw": tok}
        return {"t": "X", "raw": tok}
    if re.match(r"\*?[A-Z0-9]", core):
        comps = core.split("+")
        return {"t": "L", "v": comps[0], "mods": comps[1:], "ok": not damaged, "raw": tok}
    return {"t": "X", "raw": tok}


def build_lb(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    recs = []
    for doc in d["documents"]:
        tokens = []
        for line in (doc.get("content") or "").split("\n"):
            line = LINE_LABEL.sub("", line)
            for tok in re.split(r"\s+", line.replace(",", " , ")):
                if tok:
                    tokens.append(lb_token(tok))
            tokens.append({"t": "B"})
        recs.append({
            "id": "LB" + doc["id"], "doc": "LB" + doc["id"], "site": doc.get("site") or "",
            "support": doc.get("support") or "", "cls": C.support_class(doc.get("support")),
            "scribe": doc.get("scribe") or "", "context": doc.get("chronology") or "",
            "series": (doc.get("series") or "") + (doc.get("subseries") or ""),
            "heading": doc.get("heading_short") or "", "findspot": "", "tokens": tokens,
        })
    return recs


# ---- anonymiser -----------------------------------------------------------------------------

def _order(names, salt):
    return sorted(names, key=lambda n: hashlib.sha256(f"{salt}:{n}".encode()).hexdigest())


def anonymise(records, salt):
    signs, logos, sites, scribes, fglyph = set(), set(), set(), set(), set()
    for r in records:
        sites.add(r["site"])
        if r["scribe"]:
            scribes.add(r["scribe"])
        for t in r["tokens"]:
            if t["t"] == "W":
                signs.update(s for s in t["signs"] if s)
            elif t["t"] == "L":
                logos.add(t["v"])
                for m in t["mods"]:
                    (signs if m in C.SYLLABIC else logos).add(m)
            elif t["t"] == "F":
                fglyph.update(t.get("g") or "")
    key = {
        "sign": {n: f"S{i:03d}" for i, n in enumerate(_order(signs, salt + ":s"), 1)},
        "logo": {n: f"L{i:03d}" for i, n in enumerate(_order(logos, salt + ":l"), 1)},
        "site": {n: f"P{i:02d}" for i, n in enumerate(_order(sites, salt + ":p"), 1)},
        "scribe": {n: f"H{i:03d}" for i, n in enumerate(_order(scribes, salt + ":h"), 1)},
        "frac": {n: f"F{i:02d}" for i, n in enumerate(_order(fglyph, salt + ":f"), 1)},
        "record": {r: f"D{n:04d}" for n, r in enumerate(_order([r["id"] for r in records], salt + ":d"), 1)},
    }
    docmap, out = {}, []
    for r in sorted(records, key=lambda r: key["record"][r["id"]]):
        docmap.setdefault(r["doc"], f"O{len(docmap) + 1:04d}")
        toks = []
        for t in r["tokens"]:
            u = {k: v for k, v in t.items() if k != "raw"}
            if t["t"] == "W":
                u["signs"] = [key["sign"][s] if s else None for s in t["signs"]]
            elif t["t"] == "L":
                u["v"] = key["logo"][t["v"]]
                u["mods"] = [key["sign"][m] if m in C.SYLLABIC else key["logo"][m] for m in t["mods"]]
            elif t["t"] == "F":
                u["g"] = "".join(key["frac"][c] for c in (t.get("g") or ""))
            toks.append(u)
        rec = {"id": key["record"][r["id"]], "doc": docmap[r["doc"]], "site": key["site"][r["site"]],
               "cls": r["cls"], "scribe": key["scribe"].get(r["scribe"], ""), "tokens": toks}
        if "half" in r:
            rec["half"] = r["half"]
        out.append(rec)
    return out, key


def dump(path, records, meta):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False), encoding="utf-8")


def summary(label, recs):
    c = Counter()
    for r in recs:
        for t in r["tokens"]:
            c[t["t"]] += 1
            if t["t"] == "W":
                n = len(t["signs"])
                c["W_signs"] += n
                if n >= 2:
                    c["W2+"] += 1
                    c["W2+_clean"] += t["clean"]
                    if t["clean"]:
                        c["W2+_clean_signs"] += n
                    if t.get("xyz") is not None:
                        c["W2+_xyz_known"] += 1
                        c["W2+_xyz_agree"] += bool(t["xyz"])
                    if t.get("sigla") is not None:
                        c["W2+_sigla_known"] += 1
                        c["W2+_sigla_agree"] += bool(t["sigla"])
    docs = len({r["doc"] for r in recs})
    print(f"{label}: {len(recs)} records, {docs} documents, tokens {dict(sorted(c.items()))}")


def main_locked(kaphtor, xyz):
    """Scoring time only. An error is reported by kind and place: its message could quote a locked text."""
    try:
        same = build_la(kaphtor, xyz)[0]
        if json.dumps(same, ensure_ascii=False, sort_keys=True) != json.dumps(C.load("open"), ensure_ascii=False, sort_keys=True):
            sys.exit("these source files do not rebuild data/corpus/open.json: not the edition of the open split")
        recs, stats = build_la(kaphtor, xyz, locked=True)
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        sys.exit(f"the build stopped: {type(e).__name__} in {tb.name}, {Path(tb.filename).name} line {tb.lineno}")
    ids = set((C.ROOT / "locked" / "ids.txt").read_text(encoding="utf-8").split("\n")) - {""}
    if {r["id"] for r in recs} != ids:
        sys.exit("the locked records of this source are not the ids of locked/ids.txt")
    print(f"upstream: {dict(stats)}")
    summary("locked", recs)
    dump(C.ROOT / "locked" / "texts" / "locked.json", recs,
         {"source": "kaphtor corpus.json at the pinned commit", "licence": "upstream terms apply, not redistributed"})


def main():
    if sys.argv[1] == "--locked":
        return main_locked(*sys.argv[2:4])
    kaphtor, xyz, damos = sys.argv[1:4]
    open_recs, stats = build_la(kaphtor, xyz)
    print(f"upstream: {dict(stats)}")
    summary("open", open_recs)
    for h in ("explore", "confirm"):
        summary(h, [r for r in open_recs if r["half"] == h])
    meta = {"source": "kaphtor corpus.json at the pinned commit, flags from lineara.xyz and SigLA",
            "licence": "upstream terms apply, not redistributed"}
    dump(C.CORPUS_DIR / "open.json", open_recs, meta)
    anon, key = anonymise(open_recs, ANON_SALT)
    dump(C.CORPUS_DIR / "open_anon.json", anon, meta)
    (C.CORPUS_DIR / "anon_key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
    lb = build_lb(damos)
    summary("linear b", lb)
    lb_meta = {"source": "DAMOS via pyaegean release asset", "licence": "CC BY-NC-SA 4.0, not redistributed"}
    dump(C.CORPUS_DIR / "lb.json", lb, lb_meta)
    lb_anon, lb_key = anonymise(lb, ANON_SALT + ":lb")
    dump(C.CORPUS_DIR / "lb_anon.json", lb_anon, lb_meta)
    (C.CORPUS_DIR / "lb_anon_key.json").write_text(json.dumps(lb_key, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

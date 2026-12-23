"""Shared by the acct_* scripts: documents as entry lists, the quantity shuffle, and a synthetic
corpus with planted columns, totals, grand totals, deficits and fraction signs.

Extra corpus selectors: acct-syn:<seed> (planted), acct-null:<seed> (same shape, no arithmetic).
"""
import random
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402

TOTAL_ANON = ("S156", "S133")  # found blind by H0001
TOTAL_SYN = ("TO", "TA")


def total_word(spec):
    return TOTAL_SYN if spec.startswith(("syn", "acct-")) else TOTAL_ANON


def _label(tokens):
    for t in reversed(tokens):
        if t["t"] == "L":
            return t["v"] + "".join("+" + m for m in t["mods"])
        if t["t"] == "W" and len(t["signs"]) == 1 and t["signs"][0]:
            return t["signs"][0]
    return None


def documents(records, total):
    """{doc id: [entry dicts]}, faces joined in record id order."""
    groups = defaultdict(list)
    for r in records:
        groups[r["doc"]].append(r)
    out = {}
    for doc in sorted(groups):
        ents = []
        for r in sorted(groups[doc], key=lambda r: r["id"]):
            toks = r["tokens"]
            for e in C.entries(r):
                head = toks[e["start"]:e["at"]]
                _, _, end = C.quantity(toks, e["at"])
                num = toks[e["at"]:end]
                base = sum((t["v"] for t in num if t["t"] == "N"), 0)
                terms = tuple((t.get("g", ""), t["v"]) for t in num if t["t"] == "F")
                broken = any(not t["ok"] for t in num)
                words = [w for w, clean in e["words"] if clean]
                ents.append({
                    "words": words, "label": _label(head),
                    "is_total": total in [w for w, _ in e["words"]],
                    "x": any(t["t"] == "X" for t in head),
                    "has": bool(num),
                    # payload: everything the shuffle moves
                    "pay": (e["qty"], bool(e["exact"]), base, terms, broken),
                })
        out[doc] = ents
    return out


def qty(e):
    """Exact quantity or None."""
    q, exact = e["pay"][0], e["pay"][1]
    return q if (e["has"] and exact) else None


def shuffled(ents, rng, movable=None):
    """Permute payloads among the movable entries of one document; words and labels stay."""
    movable = movable or (lambda e: qty(e) is not None)
    idx = [i for i, e in enumerate(ents) if movable(e)]
    pays = [ents[i]["pay"] for i in idx]
    rng.shuffle(pays)
    out = list(ents)
    for i, p in zip(idx, pays):
        out[i] = dict(ents[i], pay=p)
    return out


def candidate_sets(ents, k):
    """Item index lists a total at k may sum: ('all', None, ids) and ('column', label, ids)."""
    prev = max((i for i in range(k) if ents[i]["is_total"]), default=-1)
    items = [i for i in range(prev + 1, k) if ents[i]["has"] and not ents[i]["is_total"]]
    sets = [("all", None, items)]
    labels = []
    if ents[k]["label"]:
        labels.append(ents[k]["label"])
    above = next((ents[i] for i in range(k - 1, -1, -1) if ents[i]["has"] and not ents[i]["is_total"]), None)
    if above and above["label"] and above["label"] not in labels:
        labels.append(above["label"])
    for lab_ in labels:
        start = max((i for i in range(k) if ents[i]["is_total"] and ents[i]["label"] == lab_), default=-1)
        col = [i for i in range(start + 1, k)
               if ents[i]["has"] and not ents[i]["is_total"] and ents[i]["label"] == lab_]
        sets.append(("column", lab_, col))
    lacuna = any(ents[i]["x"] for i in range(prev + 1, k + 1))
    return sets, lacuna


# ---- synthetic corpus ------------------------------------------------------------------------

SYN_VALUES = {"FA": Fraction(1, 2), "FB": Fraction(1, 4), "FC": Fraction(3, 4), "FD": Fraction(1, 5)}


def _w(*signs):
    return {"t": "W", "signs": list(signs), "clean": True, "dotted": False, "lb": False, "rb": False,
            "restored": False, "raw": "-".join(signs)}


def _num(q):
    """Quantity tokens for q written with an integer and the synthetic fraction signs."""
    out, whole = [], int(q)
    rest = q - whole
    if whole:
        out.append({"t": "N", "v": whole, "ok": True, "raw": ""})
    for g in ("FC", "FA", "FB", "FD"):
        while rest >= SYN_VALUES[g]:
            out.append({"t": "F", "v": str(SYN_VALUES[g]), "approx": False, "ok": True, "g": g, "raw": ""})
            rest -= SYN_VALUES[g]
    assert rest == 0
    return out


def planted(seed, null=False, n_docs=150):
    rng = random.Random(seed)
    names = [(a, b) for a in ("MA", "ME", "MI", "MO", "MU") for b in ("RA", "RE", "RI", "RO", "RU")]
    recs = []
    for d in range(n_docs):
        toks, sums, all_q = [], [], []

        def add(words, q, label=None):
            toks.extend(words)
            if label:
                toks.append({"t": "L", "v": label, "mods": [], "ok": True, "raw": label})
            shown = q
            if null:
                shown = Fraction(rng.randint(1, 40)) + rng.choice([0, 0, 0, Fraction(1, 2), Fraction(1, 4)])
            toks.extend(_num(Fraction(shown)))
            toks.append({"t": "B"})

        kind = rng.random()
        labels = ["WHEAT", "OIL"] if kind < 0.3 else ["WHEAT"]
        for _ in range(rng.randint(3, 8)):
            for lb_ in labels:
                q = rng.randint(1, 30) + rng.choice([0, 0, 0, 0, Fraction(1, 2), Fraction(1, 4), Fraction(3, 4)])
                add([_w(*rng.choice(names))], q, lb_ if len(labels) > 1 else None)
                all_q.append((lb_, q))
        if rng.random() < 0.6:
            for lb_ in labels:
                s = sum(q for l, q in all_q if l == lb_)
                if rng.random() < 0.15:
                    s += rng.choice([-1, 1])
                add([_w("TO", "TA")], s, lb_ if len(labels) > 1 else None)
                sums.append(s)
            if rng.random() < 0.4:
                owed = sum(sums) + rng.randint(2, 40)
                add([_w("KI", "RA")], owed)
                add([_w("DE", "FI")], owed - sum(sums))
            if len(sums) > 1 and rng.random() < 0.7:
                add([_w("PO", "TO")], sum(sums))
        recs.append({"id": f"SYN{d:04d}", "doc": f"SYN{d:04d}", "site": "s", "cls": "tablet",
                     "scribe": "", "half": "explore", "tokens": toks})
    return recs


def select(spec):
    name, _, arg = spec.partition(":")
    if name in ("acct-syn", "acct-null"):
        return planted(int(arg or 0), null=name == "acct-null")
    return lab.select(spec)

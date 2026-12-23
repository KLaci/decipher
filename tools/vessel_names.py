"""Do the words written beside vessel signs match the vessel words of a language?

Labels: clean words attached to a vessel logogram in the open split. A label is reduced to its
consonant series (PA3 counts as P, the Q series as K). A lexicon entry is reduced to all its
consonants (tools/spell.py, doubles merged). The vessel words of a lexicon are the entries whose
gloss names a vessel.
  strict   labels whose consonants equal those of a vessel word
  lenient  the same, or the vessel word has one more consonant at the end
Null: as many entries drawn at random from the same lexicon as it has vessel words.
--control N draws N sets of ordinary Linear A words of the same sign counts as the labels and
reports how often they pass, which should be near the nominal rate.

Usage: python3 -I tools/vessel_names.py --kaphtor DIR [--perms 10000] [--seed 1] [--control 0]
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

VESSEL = re.compile(r"\b(vessel|bowl|cup|jar|pot|jug|goblet|vase|pitcher|basin|flask|beaker|cauldron|kettle|bottle|"
                    r"pail|bucket|vat|tub|pithos|container)s?\b", re.I)
SOURCES = (("akkadian", "contact/akkadian_lexicon.jsonl", "normalized", "meaning"),
           ("hebrew", "contact/hebrew_lexicon.jsonl", "vocalization", "meaning"),
           ("syriac", "contact/syriac_lexicon.jsonl", "normalized", "meaning"),
           ("proto-semitic", "semitic-roots/semitic_roots.json", "ps", "meaning"))


def label_skeleton(signs):
    out = []
    for s in signs:
        if s == "PA3":
            out.append("P")
        elif s in C.BASIC:
            if len(s) > 1:
                out.append("K" if s[0] == "Q" else s[0])
        else:
            return None
    return tuple(out)


def form_skeleton(form):
    form = str(form).replace("/", " ").replace("-", "").replace("*", "").split()
    if not form:
        return None
    sk = [p for p in S.to_phonemes(form[0], "translit") if p not in S.VOWELS]
    sk = tuple(x for i, x in enumerate(sk) if i == 0 or x != sk[i - 1])
    return sk if len(sk) >= 2 else None


def load(data_dir):
    out = {}
    for name, fn, fkey, mkey in SOURCES:
        path = Path(data_dir) / fn
        if fn.endswith(".jsonl"):
            rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
        else:
            rows = json.load(open(path, encoding="utf-8"))["roots"]
        entries = []
        for r in rows:
            form = r.get(fkey) or ""
            sk = form_skeleton(lexica.prep_hebrew(form) if name == "hebrew" else form)
            if sk:
                entries.append((sk, bool(VESSEL.search(str(r.get(mkey, ""))))))
        out[name] = entries
    return out


def score(labels, skels):
    strict = sum(1 for lb in labels if lb in skels)
    longer = {s[:-1] for s in skels if len(s) >= 3}
    lenient = sum(1 for lb in labels if lb in skels or lb in longer)
    return strict, lenient


def run(labels, lex, perms, rng):
    res = {}
    for name, entries in lex.items():
        vessel = {sk for sk, v in entries if v}
        n = sum(1 for _, v in entries if v)
        real = score(labels, vessel)
        ge = [0, 0]
        mean = [0.0, 0.0]
        pool = [sk for sk, _ in entries]
        for _ in range(perms):
            sc = score(labels, set(rng.sample(pool, n)))
            for i in (0, 1):
                ge[i] += sc[i] >= real[i]
                mean[i] += sc[i] / perms
        res[name] = (n, real, mean, [(g + 1) / (perms + 1) for g in ge])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--perms", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--control", type=int, default=0)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    recs = lab.select("la")
    labels, names = [], []
    for r in recs:
        for t in r["tokens"]:
            if t["t"] == "W" and t.get("label_of") and t["clean"]:
                sk = label_skeleton(t["signs"])
                if sk and len(sk) >= 2:
                    labels.append(sk)
                    names.append(lab.fmt(tuple(t["signs"])) + " = " + "-".join(sk))
    lex = load(a.kaphtor)
    if a.control:
        pool = sorted({w for w in lab.word_types(recs, min_len=2)} - set())
        by_len = {}
        for w in pool:
            sk = label_skeleton(w)
            if sk and len(sk) >= 2:
                by_len.setdefault(len(sk), []).append(sk)
        passes = {name: [0, 0] for name in lex}
        for _ in range(a.control):
            fake = [rng.choice(by_len[len(lb)]) for lb in labels]
            for name, (_, _, _, p) in run(fake, lex, min(a.perms, 500), rng).items():
                for i in (0, 1):
                    passes[name][i] += p[i] < 0.05
        print(f"control: {a.control} sets of {len(labels)} ordinary words; share with p under 0.05 (strict, lenient)")
        for name, c in passes.items():
            print(f"   {name:14s} {c[0] / a.control:.3f}  {c[1] / a.control:.3f}")
        return
    print(f"{len(labels)} vessel labels: " + "; ".join(names))
    for name, (n, real, mean, p) in run(labels, lex, a.perms, rng).items():
        print(f"   {name:14s} {n:3d} vessel words of {len(lex[name])}:  strict {real[0]} (chance {mean[0]:.2f}, p {p[0]:.4f})  "
              f"lenient {real[1]} (chance {mean[1]:.2f}, p {p[1]:.4f})")
        vessel = {sk for sk, v in lex[name] if v}
        hits = [("-".join(lb), [("-".join(v)) for v in sorted(vessel) if v == lb or v[:-1] == lb and len(v) >= 3])
                for lb in labels]
        print("      " + "; ".join(f"{lb}: {', '.join(vs)}" for lb, vs in hits if vs))


if __name__ == "__main__":
    main()

"""Adversary batch 7: decoy languages and Linear B in the place of the locked records.

  nelex    dictionary lists of living languages, spelled in the syllabary (tools/spell.py), cut to the
           number and the lengths of the new word types of a part; open part: the open split
  lbnew    a Linear B cut as unseen part against the open split of Linear A; the Linear B list that
           the script matches against is taken without the documents of the cut
  lbworld  Linear B cut to Linear A size as the whole corpus, split like the open split
  lbki     Linear B documents with the single sign KI as a word: the difference test of H0047
  lbsingle Linear B documents with single-sign words: the test of H0053

Usage: .venv/bin/python -I tools/adversary/b7_decoy.py --part nelex --nelex sources/lexica/northeuralex/forms.csv [--n 3] [--scale 0.1]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402

LBTESTS = ("H0010", "H0033", "H0054")
SIGNTESTS = ("H0005a", "H0005b", "H0006", "H0007", "H0043", "H0044", "H0048")
_G = {}


def word_recs(words, site="Khania"):
    """One record for each word type, outside Haghia Triada."""
    out = []
    for i, w in enumerate(words):
        tok = {"t": "W", "signs": list(w), "clean": True, "dotted": False, "lb": False, "rb": False, "restored": False, "raw": ""}
        out.append({"id": f"DEC{i}", "doc": f"DEC{i}", "site": site, "cls": "tablet", "tokens": [tok]})
    return out


def profile(seed):
    """Lengths of the new word types of part `seed` of the open split."""
    o, l = S.split(_G["open"], seed)
    c = S.Ctx(o, l)
    return Counter(min(len(w), 6) for w in c.new2)


def cut_like(types, prof, rng):
    by = defaultdict(list)
    for w in types:
        by[min(len(w), 6)].append(w)
    out = []
    for k, n in prof.items():
        if len(by[k]) < n:
            return None
        out += rng.sample(sorted(by[k]), n)
    return out


def init_nelex(path):
    import lexica
    import spell
    _G["open"] = C.load("open")
    lex = lexica.nelex(path)
    _G["lex"] = {name: sorted({w for w in (spell.spell(ph, "lb") for ph in forms) if w and len(w) >= 2}) for name, forms in lex.items()}


def job_nelex(args):
    name, k, scale = args
    rng = random.Random(f"{name}:{k}")
    ws = cut_like(_G["lex"][name], profile(k + 1), rng)
    if ws is None:
        return None
    return L.score(_G["open"], word_recs(ws), LBTESTS + SIGNTESTS, scale)


def part_nelex(path, n, scale, procs):
    from concurrent.futures import ProcessPoolExecutor
    init_nelex(path)
    jobs = [(name, k, scale) for name in sorted(_G["lex"]) for k in range(n)]
    with ProcessPoolExecutor(procs, initializer=init_nelex, initargs=(path,)) as ex:
        res = list(ex.map(job_nelex, jobs, chunksize=2))
    rows = [r for r in res if r]
    by = defaultdict(list)
    for (name, _, _), r in zip(jobs, res):
        if r:
            by[name].append(r)
    print(f"{len(_G['lex'])} languages, {n} lists each with the lengths of the new types of a part; {len(rows)} lists scored")
    L.summary("dictionary lists as unseen part", rows, LBTESTS + SIGNTESTS, {"H0044": 5, "H0048": 15, "H0043": 3})
    for k in LBTESTS:
        ps = sorted(r[k][3] for r in rows)
        print(f"   {k}: p under 0.05 in {sum(p < 0.05 for p in ps)}, under 0.0056 (Holm line of 9) in {sum(p < 0.0056 for p in ps)} of {len(ps)}")
        hit = {name: sum(r[k][3] < 0.05 for r in rs) for name, rs in by.items()}
        some = {name.split(":")[1]: f"{n}/{len(by[name])}" for name, n in sorted(hit.items(), key=lambda x: -x[1]) if n}
        print(f"      languages with a list under 0.05: {len(some)} of {len(by)}: {some}")


def lb_without(recs):
    skip = {r["id"] for r in recs}
    rest = [r for r in _G["lb"] if r["id"] not in skip]
    for m in (2, 3):
        S._LB[m] = set(lab.word_types(rest, min_len=m))


def job_lbnew(args):
    seed, scale = args
    if "lb" not in _G:
        _G["lb"], _G["open"] = C.load("lb"), C.load("open")
    cut = lab.lb_cut(_G["lb"], seed, target=190)
    cut = [dict(r, site="Khania") for r in cut]
    lb_without(cut)
    return L.score(_G["open"], cut, LBTESTS + SIGNTESTS, scale)


def job_lbworld(args):
    seed, scale = args
    if "lb" not in _G:
        _G["lb"], _G["open"] = C.load("lb"), C.load("open")
    cut = lab.lb_cut(_G["lb"], seed)
    lb_without(cut)
    o, l = S.split(cut, seed)
    return L.score(o, l, ("H0039",) + SIGNTESTS + LBTESTS, scale)


def job_lbki(args):
    seed, scale = args
    if "ki" not in _G:
        lb = C.load("lb")
        _G["ki"] = [r for r in lb if any(t["t"] == "W" and t["clean"] and t["signs"] == ["KI"] for t in r["tokens"])]
    rng = random.Random(seed)
    pool = _G["ki"][:]
    rng.shuffle(pool)
    out = []
    for r in pool:
        out.append(r)
        res = L.score([], out, ("H0047",), 0.01)
        if res["H0047"][0] >= 8:
            break
    return L.score([], out, ("H0047",), scale)


def job_lbsingle(args):
    seed, scale = args
    if "lb" not in _G:
        _G["lb"] = C.load("lb")
    recs = lab.single_sign_docs(_G["lb"], 80, seed)
    return L.score([], recs, ("H0053",), scale)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--nelex", default="sources/lexica/northeuralex/forms.csv")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--scale", type=float, default=0.1)
    ap.add_argument("--procs", type=int, default=7)
    a = ap.parse_args()
    if a.part == "nelex":
        return part_nelex(a.nelex, a.n, a.scale, a.procs)
    job, keys, label = {
        "lbnew": (job_lbnew, LBTESTS + SIGNTESTS, "Linear B cut as unseen part, Linear A open split, Linear B list without the cut"),
        "lbworld": (job_lbworld, ("H0039",) + SIGNTESTS + LBTESTS, "Linear B cut to Linear A size as the whole corpus, split like the open split"),
        "lbki": (job_lbki, ("H0047",), "Linear B documents with KI as a word, taken until 8 entries can be tested"),
        "lbsingle": (job_lbsingle, ("H0053",), "Linear B documents with 80 single-sign words"),
    }[a.part]
    rows = L.pmap(job, [(s, a.scale) for s in range(1, a.n + 1)], a.procs)
    L.summary(label, rows, keys, {"H0044": 5, "H0048": 15, "H0043": 3, "H0047": 5, "H0053": 5})
    for k in keys:
        if k in LBTESTS:
            ps = [r[k][3] for r in rows]
            print(f"   {k}: p under 0.05 in {sum(p < 0.05 for p in ps)}, under 0.0056 in {sum(p < 0.0056 for p in ps)} of {len(ps)}")


if __name__ == "__main__":
    main()

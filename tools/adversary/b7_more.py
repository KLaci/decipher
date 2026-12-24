"""Adversary batch 7, further checks of tools/score_locked.py. Open split and Linear B only.

  whole     the whole open split as unseen part against nothing: the counts of "Checks made before
            the run" of locked/scoring.md
  clean     H0024 and H0013 with and without damaged words (the plan says "Words are clean words")
  h0053     how much of the count of H0053 rests on the text and how much on the sign, and its pass
            rate when the words of each text are dealt again (claim false)
  h0040     pass rate of H0040 when compounds are turned at random, token by token or kind by kind
  h0033     H0033 on words written backwards, and its pass rate when the last signs are dealt again,
            under the registered null and under the variant of its file
  h0039     the count of H0039 against its null in corpora of made-up words, made in three ways
  oddsigns  unseen records with sign names, goods signs and fraction glyphs that the open split lacks

Usage: .venv/bin/python -I tools/adversary/b7_more.py --part h0053 [--n 3000] [--scale 1.0] [--procs 7]
"""
import argparse
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b7_edge as E  # noqa: E402
import b7_lib as L  # noqa: E402
from b7_lib import C, S, lab  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_columns as AC  # noqa: E402
import formula as FO  # noqa: E402
from names_common import twins  # noqa: E402

PAIR = ("I", "TE")


def part_whole(scale):
    c, results = S.run([], C.load("open"), scale, 1)
    print("\n".join(S.report(c, results, [f"the whole open split as unseen part, nothing as open part, scale {scale}"])))


def part_clean():
    op = C.load("open")
    for label, keep in (("all words of 2+ signs, as the script and tools/formula.py", lambda t: True), ("clean words only", lambda t: t["clean"])):
        seqs = []
        for r in op:
            if r.get("cls") in FO.ADMIN:
                continue
            seq = [FO.slot(t["signs"]) for t in r["tokens"] if t["t"] == "W" and len(t["signs"]) >= 2 and keep(t)]
            if any(seq):
                seqs.append(seq)
        multi = [s for s in seqs if len({x for x in s if x}) >= 2]
        good, total = sum(FO.concordant(s)[0] for s in multi), sum(FO.concordant(s)[1] for s in multi)
        print(f"H0024, {label}: inscriptions with a formula word {len(seqs)}, with 2+ slots {len(multi)}, slot pairs in order {good} of {total}")
    docs = S.acct_docs(op)
    for label, strict in (("KU-RO damaged or not, as the script and tools/acct_common.py", False), ("clean KU-RO only", True)):
        d = [[dict(e, is_total=(S.TOTAL in e["words"]) if strict else e["is_total"]) for e in ents] for ents in docs.values()]
        used = [e for e in d if any(x["is_total"] and x["has"] for x in e)]
        t = AC.tally(used)
        print(f"H0013 and H0014, {label}: entries {sum(t.values())}, exact {t['exact']}, exact_column {t['exact_column']}, off_by_one {t['off_by_one']}")


def _h53_rows(recs):
    rows = []
    for r in recs:
        slots = S.word_slots(r, 1)
        if len(slots) < 2:
            continue
        single = [(w, g) for w, g in slots if len(w) == 1]
        if single:
            rows.append((len(single), sum(g for _, g in single), sum(1 for w, _ in single if w[0] in PAIR),
                         sum(g for w, g in single if w[0] in PAIR), len(slots), sum(g for _, g in slots)))
    return rows


def _h53_job(seed):
    o, l = S.split(C.load("open"), seed)
    out = {}
    for name, fn in (("nothing changed", None), ("all words dealt inside each text", L.t_shufwords),
                     ("clean words dealt inside each text", lambda x, g: L.t_shufwords(x, g, L.clean_any)),
                     ("single signs dealt over the whole part", L.t_singles_pool)):
        ll = fn(l, random.Random(f"h53:{name}:{seed}")) if fn else l
        c = S.Ctx([], [], 0.01, 1)
        c.lock = ll
        r = L.FNS["H0053"](c)
        # the exact p with the words of each text dealt among its word places (the null of H0042)
        it = [x for x in _h53_rows(ll) if x[2]]
        pw = S.conv_tail([[S.hyper_pmf(x, t[4], t[5], t[2]) for x in range(t[2] + 1)] for t in it], sum(t[3] for t in it))
        out[name] = (r["size"], r["passed"], r["p"], pw)
    return out


def part_h0053(n, procs):
    op = C.load("open")
    rows = _h53_rows(op)
    N, G, M, K = (sum(r[i] for r in rows) for i in range(4))
    print(f"open split, texts of 2+ words: single-sign words {N}, before goods {G}; I and TE {M}, before goods {K}; "
          f"hypergeometric of the script: expected {M * G / N:.2f}, p {S.hyper_sf(K, N, G, M):.2e}")
    it = [r for r in rows if r[2]]
    print(f"texts with I or TE: {len(it)}; I or TE the only single-sign word in {sum(1 for r in it if r[0] == r[2])}; "
          f"other single-sign words in these texts {sum(r[0] - r[2] for r in it)}, before goods {sum(r[1] - r[3] for r in it)}")
    rest = [r for r in rows if not r[2]]
    print(f"texts without I or TE: single-sign words {sum(r[0] for r in rest)}, before goods {sum(r[1] for r in rest)}")
    pm = [[S.hyper_pmf(x, r[0], r[1], r[2]) for x in range(r[2] + 1)] for r in it]
    print(f"single signs dealt inside each text, exact: expected {sum(sum(x * q for x, q in enumerate(p)) for p in pm):.2f}, p {S.conv_tail(pm, K):.4f}")
    pm = [[S.hyper_pmf(x, r[4], r[5], r[2]) for x in range(r[2] + 1)] for r in it]
    print(f"clean words dealt inside each text, exact (the null of H0042): expected {sum(sum(x * q for x, q in enumerate(p)) for p in pm):.2f}, p {S.conv_tail(pm, K):.2e}")
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h53_job, range(1, n + 1), chunksize=20))
    for name in res[0]:
        col = [r[name] for r in res]
        big = [x for x in col if x[0] >= 5]
        print(f"{n} parts, {name}: PASS {sum(x[1] for x in col)} ({sum(x[1] for x in col) / n:.3f}); parts with 5+ uses {len(big)}, "
              f"PASS {sum(x[1] for x in big)} ({sum(x[1] for x in big) / max(1, len(big)):.3f}), p under 0.0056 in {sum(x[2] < 0.0056 for x in big)} "
              f"({sum(x[2] < 0.0056 for x in big) / max(1, len(big)):.4f}); the exact p inside texts under 0.05 in "
              f"{sum(x[3] < 0.05 for x in big)} ({sum(x[3] < 0.05 for x in big) / max(1, len(big)):.3f})")


def _h40_job(seed):
    o, l = S.split(C.load("open"), seed)
    out = {}
    for unit in ("none", "token", "kind"):
        ll = l if unit == "none" else L.t_fracflip(l, random.Random(f"x{unit}{seed}"), unit)
        c = S.Ctx([], [], 0.01, 1)
        c.open, c.lock = o, ll
        r = L.FNS["H0040"](c)
        pairs, _ = S._fractions(ll)
        order = Counter(S._fractions(o)[0])
        seen = [(x, y) for x, y in pairs if order[(x, y)] != order[(y, x)]]
        out[unit] = (r["size"], r["passed"], r["killed"], len({frozenset(p) for p in seen}))
    return out


def part_h0040(n, procs):
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h40_job, range(1, n + 1), chunksize=50))
    for unit, label in (("none", "nothing changed"), ("token", "every compound token turned with probability one half"),
                        ("kind", "every kind of compound turned as one with probability one half")):
        col = [r[unit] for r in res]
        big = [x for x in col if x[0] >= 5]
        print(f"{n} parts, {label}: PASS {sum(x[1] for x in col)} ({sum(x[1] for x in col) / n:.4f}); parts with 5+ pairs {len(big)}, "
              f"PASS {sum(x[1] for x in big)} ({sum(x[1] for x in big) / max(1, len(big)):.3f}); FAIL {sum(x[2] for x in col)}; "
              f"largest size {max(x[0] for x in col)}; parts with 8+ pairs {sum(x[0] >= 8 for x in col)}")
    col = [r["none"] for r in res]
    ps = [x for x in col if x[1]]
    print(f"passes with nothing changed: {len(ps)}; of them with 5 or more different kinds of pair: {sum(x[3] >= 5 for x in ps)}")


def _h33_both(c, perms):
    lb = S.lb_types(3)
    words = [w for w in c.new3 if w not in lb]

    def reg(ws):
        return sum(w not in lb and any(t in lb for t in twins(w)) for w in ws)

    def var(ws):
        return sum(w in lb or any(t in lb for t in twins(w)) for w in ws)

    obs = reg(words)
    rng, finals, n1, n2 = c.rng("H0033"), [w[-1] for w in words], [], []
    for _ in range(perms):
        rng.shuffle(finals)
        d = [w[:-1] + (f,) for w, f in zip(words, finals)]
        n1.append(reg(d))
        n2.append(var(d))
    return len(words), obs, S.mc_p(obs, n1), S.mc_p(obs, n2), S.mean(n1), S.mean(n2)


def _h33_job(seed):
    o, l = S.split(C.load("open"), seed)
    return {"last signs dealt again": _h33_both(S.Ctx(o, L.t_finals(l, random.Random(f"h33:{seed}"))), 1000),
            "nothing changed": _h33_both(S.Ctx(o, l), 1000)}


def part_h0033(n, procs):
    op = C.load("open")
    types = sorted(lab.word_types(op, min_len=3))
    for label, ws in (("as it stands", types), ("every word backwards", sorted({w[::-1] for w in types}))):
        c = S.Ctx([], [])
        c.new3 = ws
        size, obs, p1, p2, m1, m2 = _h33_both(c, 5000)
        print(f"open split, {label}: {size} types, twins {obs}; registered null mean {m1:.2f}, p {p1:.4f}; "
              f"with dealt words that are Linear B words counted: mean {m2:.2f}, p {p2:.4f}")
    docs = {}
    for r in op:
        for t in r["tokens"]:
            if t["t"] == "W" and t["clean"] and len(t["signs"]) >= 3:
                docs.setdefault(tuple(t["signs"]), set()).add(r["doc"])
    lb = S.lb_types(3)
    back = [w for w in docs if w[::-1] not in lb and any(t in lb for t in twins(w[::-1]))]
    print(f"types whose backward form has a twin: {len(back)}, in {sorted(len(docs[w]) for w in back)} documents; "
          f"expected number of them in an unseen part {sum(1 - (1 - S.FRAC) ** len(docs[w]) for w in back):.2f}")
    with ProcessPoolExecutor(procs) as ex:
        res = list(ex.map(_h33_job, range(1, n + 1), chunksize=10))
    for name in res[0]:
        col = [r[name] for r in res]
        print(f"{n} parts, {name}: p under 0.05 with the registered null {sum(x[2] < 0.05 for x in col)} ({sum(x[2] < 0.05 for x in col) / n:.3f}), "
              f"with the variant {sum(x[3] < 0.05 for x in col)} ({sum(x[3] < 0.05 for x in col) / n:.3f}); under 0.0056: "
              f"{sum(x[2] < 0.0056 for x in col)} and {sum(x[3] < 0.0056 for x in col)}; mean count {S.mean([x[1] for x in col]):.2f}, "
              f"null means {S.mean([x[4] for x in col]):.2f} and {S.mean([x[5] for x in col]):.2f}")


def _h39_job(args):
    kind, seed = args
    rng = random.Random(f"b7:h39:{kind}:{seed}")
    recs = L.synth_words(C.load("open"), rng, flat=kind == "flat")
    if kind == "dealt":
        recs = L.t_nonsense(recs, rng)
    o, l = S.split(recs, seed)
    c = S.Ctx(o, l, 0.01, 1)
    base = L.SS.stats(c.open2)[0]
    obs = L.SS.stats(c.open2 | set(c.new2))[0] - base
    null = [L.SS.stats(c.open2 | set(S.nonsense(c.new2, rng, taboo=c.open2)))[0] - base for _ in range(40)]
    return obs, sum(null) / len(null)


def part_h0039(n, procs):
    """Is the count of H0039 above its null in a corpus of made-up words? Three ways to make the words."""
    names = {"zipf": "unequal sign weights, a word that exists drawn again (the made-up corpus of b7_null.py)",
             "dealt": "the same, then signs dealt between words at one position (uniform given the sign counts)",
             "flat": "equal sign weights (uniform by construction)"}
    for kind, text in names.items():
        with ProcessPoolExecutor(procs) as ex:
            rows = list(ex.map(_h39_job, [(kind, s) for s in range(1, n + 1)], chunksize=4))
        d = [o - e for o, e in rows]
        m = sum(d) / len(d)
        se = (sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d)) ** 0.5
        print(f"{n} made-up corpora, {text}: count {sum(o for o, _ in rows) / n:.2f}, null {sum(e for _, e in rows) / n:.2f}, "
              f"count minus null {m:+.3f} (standard error {se:.3f})")


def part_oddsigns():
    op = C.load("open")
    odd = ["*999", "*301", "TWE", "RJA", "QQ", "", "a", "A2", "PA3", "RA2", "*56b", "?", "AB123", "W", "E", "0", "KU", "RO", "KI", "I", "TE",
           "U", "WA", "DU", "TA", "DA", "RE", "NE", "SA"]
    glyphs = ["", None, "\U00010740", "\U00010740\U00010741", "\U00010741\U00010740\U00010742", "xy", "\U00010740\U00010740"]
    rng, cases = random.Random(3), {}
    for k in range(60):
        toks = []
        for _ in range(rng.randint(1, 40)):
            x = rng.random()
            if x < 0.5:
                toks.append(E.W(*[rng.choice(odd) for _ in range(rng.randint(1, 6))], clean=rng.random() < 0.9))
            elif x < 0.65:
                toks.append(E.N(rng.choice([0, 1, 2, 3, 5, 10, 10 ** 9]), ok=rng.random() < 0.9))
            elif x < 0.75:
                toks.append(E.F(rng.choice([None, "1/2", "1/4", "3/8"]), rng.choice(glyphs)))
            elif x < 0.9:
                toks.append(E.Lg(rng.choice(["GRA", "", "NI", "*999VAS", "OLE", "L:", "KU"]), *([rng.choice(odd)] if rng.random() < 0.3 else [])))
            else:
                toks.append(rng.choice([E.B, E.D, E.X]))
        cases[k] = toks
    runs = stops = 0
    alone = [[E.rec(k, t, site=random.Random(k).choice(["Khania", "Haghia Triada", ""]), cls=random.Random(k).choice(["tablet", "stone vessel", "other"]))]
             for k, t in cases.items()]
    together = [[E.rec(k, t, site="Khania", doc=f"ZZ{k % 7}") for k, t in cases.items()]]
    for lock in alone + together:
        for o in (op, []):
            ok, msg, _ = E.run_case("odd signs", o, lock)
            runs += 1
            if not ok:
                stops += 1
                print("STOP", msg[:300])
    print(f"{runs} runs on records with unknown sign names, empty names, odd goods signs and odd fraction glyphs: stopped {stops}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--procs", type=int, default=7)
    a = ap.parse_args()
    if a.part == "whole":
        part_whole(a.scale)
    elif a.part == "clean":
        part_clean()
    elif a.part == "h0053":
        part_h0053(a.n, a.procs)
    elif a.part == "h0040":
        part_h0040(a.n, a.procs)
    elif a.part == "h0033":
        part_h0033(a.n, a.procs)
    elif a.part == "h0039":
        part_h0039(a.n, a.procs)
    elif a.part == "oddsigns":
        part_oddsigns()
    else:
        sys.exit("unknown part")


if __name__ == "__main__":
    main()

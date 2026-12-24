"""Adversary batch 4, P1: final-vowel twins from nonsense words, decoy lists and other free choices.

Sections: A reproduce; B Linear A like nonsense against the real Linear B list; C real Linear A against
Linear B like nonsense lists; D redeal variants; E other positions and rules; F minimum length;
G reference site; H share of -O twins; I decoy languages spelled in the syllabary.

Usage: .venv/bin/python -I tools/adversary/b4_p1.py --kaphtor DIR [--n 2000] [--seed 4]
"""
import argparse
import itertools
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402
from names_common import pval  # noqa: E402

MAINLAND = {"Pylos", "Thebes", "Mycenae", "Tiryns", "Midea", "Hagios Vasileios", "Volos", "Iklaina",
            "Medeon", "Dimini"}


def twins_at(w, pos=-1, rule="vowel"):
    cv = lab.cv(w[pos])
    if not cv:
        return []
    c, v = cv
    if rule == "vowel":
        alts = [c + x for x in "AEIOU" if x != v]
    else:
        alts = [x + v for x in C.CONSONANTS if x != c and x + v in C.BASIC]
    i = pos % len(w)
    return [w[:i] + (a,) + w[i + 1:] for a in alts]


def near(ws, ref, pos=-1, rule="vowel"):
    """names_near statistic: no exact match and a twin in the reference (over the set of words)."""
    return sum(w not in ref and any(t in ref for t in twins_at(w, pos, rule)) for w in set(ws))


def near_list(ws, ref, pos=-1, rule="vowel"):
    return sum(w not in ref and any(t in ref for t in twins_at(w, pos, rule)) for w in ws)


def any_list(ws, ref, pos=-1, rule="vowel"):
    return sum(w in ref or any(t in ref for t in twins_at(w, pos, rule)) for w in ws)


def exact(ws, ref):
    return len(set(ws) & ref)


class Model:
    """Positional sign frequencies and a position-aware bigram chain, learnt from a word list."""

    def __init__(self, words):
        init, med, fin = Counter(), Counter(), Counter()
        t_med, t_fin = defaultdict(Counter), defaultdict(Counter)
        for w in words:
            init[w[0]] += 1
            for i in range(1, len(w)):
                last = i == len(w) - 1
                (fin if last else med)[w[i]] += 1
                (t_fin if last else t_med)[w[i - 1]][w[i]] += 1
        self.init, self.med, self.fin = map(self._table, (init, med, fin))
        self.t_med = {k: self._table(v) for k, v in t_med.items()}
        self.t_fin = {k: self._table(v) for k, v in t_fin.items()}

    @staticmethod
    def _table(counter):
        keys = sorted(counter)
        return keys, list(itertools.accumulate(counter[k] for k in keys))

    @staticmethod
    def _draw(rng, table):
        return rng.choices(table[0], cum_weights=table[1])[0]

    def pos_word(self, rng, n):
        return ((self._draw(rng, self.init),) + tuple(self._draw(rng, self.med) for _ in range(n - 2))
                + (self._draw(rng, self.fin),))

    def bi_word(self, rng, n):
        w = [self._draw(rng, self.init)]
        for i in range(1, n):
            last = i == n - 1
            t = (self.t_fin if last else self.t_med).get(w[-1])
            w.append(self._draw(rng, t or (self.fin if last else self.med)))
        return tuple(w)

    def sample(self, rng, lengths, kind, banned=frozenset()):
        fn = self.pos_word if kind == "pos" else self.bi_word
        out = set()
        for n in lengths:
            for _ in range(500):
                w = fn(rng, n)
                if w not in out and w not in banned:
                    break
            out.add(w)
        return sorted(out)


def summary(label, real, vals):
    mean = sum(vals) / len(vals)
    sd = (sum((v - mean) ** 2 for v in vals) / max(len(vals) - 1, 1)) ** 0.5
    print(f"   {label}: real {real}; null mean {mean:.2f}, sd {sd:.2f}, max {max(vals)}, p {pval(real, vals):.4f}")
    return mean


def redeal(words, stat, perms, rng, pos=-1, strata=None):
    """Signs at one position dealt again among the words, optionally inside strata. Returns the null list
    and the mean share of words whose sign changed."""
    col = [w[pos] for w in words]
    groups = defaultdict(list)
    for i, w in enumerate(words):
        groups[strata(w) if strata else 0].append(i)
    null, moved = [], 0
    for _ in range(perms):
        f = col[:]
        for idx in groups.values():
            vals = [col[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                f[i] = v
        moved += sum(a != b for a, b in zip(f, col))
        new = []
        for w, x in zip(words, f):
            i = pos % len(w)
            new.append(w[:i] + (x,) + w[i + 1:])
        null.append(stat(new))
    return null, moved / (perms * len(words))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    la_recs = lab.select("la")
    lb_recs = C.load("lb")
    words = sorted(lab.word_types(la_recs, min_len=3))
    ref_site = defaultdict(set)
    for r, _, w in C.words(lb_recs, clean=True, min_len=2):
        ref_site[r["site"]].add(w)
    ref2 = set().union(*ref_site.values())
    ref = {w for w in ref2 if len(w) >= 3}
    lengths = [len(w) for w in words]
    print(f"seed {a.seed}, n {a.n}")
    print(f"A. Linear A types of 3+ signs {len(words)} (lengths {dict(sorted(Counter(lengths).items()))}); "
          f"Linear B reference types {len(ref)}")
    real_near, real_exact = near(words, ref), exact(words, ref)
    hits = [w for w in words if w not in ref and any(t in ref for t in twins_at(w))]
    print(f"   final-vowel twins without exact match {real_near}; exact matches {real_exact}; "
          f"twins by length {dict(sorted(Counter(len(w) for w in hits).items()))}")

    print("B. Linear A like nonsense word lists (same number of types, same lengths) against the real Linear B list")
    la_model = Model(words)
    la_set = set(words)
    for kind, banned, label in (("pos", frozenset(), "positional frequencies"),
                                ("pos", la_set, "positional frequencies, real Linear A words barred"),
                                ("bi", frozenset(), "bigram chain"),
                                ("bi", la_set, "bigram chain, real Linear A words barred")):
        nv, ev, kept = [], [], 0
        for _ in range(a.n):
            ws = la_model.sample(rng, lengths, kind, banned)
            nv.append(near(ws, ref))
            ev.append(exact(ws, ref))
            kept += len(la_set & set(ws))
        print(f"  {label} (real Linear A words per list {kept / a.n:.1f})")
        summary("twins", real_near, nv)
        summary("exact", real_exact, ev)

    print("C. real Linear A words against Linear B like nonsense reference lists (same size and lengths, real Linear B words barred)")
    lb_sorted = sorted(ref)
    lb_model = Model(lb_sorted)
    lb_lengths = [len(w) for w in lb_sorted]
    nref = max(100, a.n // 10)
    for kind in ("pos", "bi"):
        nv, ev = [], []
        for _ in range(nref):
            fake = set(lb_model.sample(rng, lb_lengths, kind, ref))
            nv.append(near(words, fake))
            ev.append(exact(words, fake))
        print(f"  reference from Linear B {'positional frequencies' if kind == 'pos' else 'bigram chain'} ({nref} lists)")
        summary("twins", real_near, nv)
        summary("exact", real_exact, ev)
    nv, ev = [], []
    for _ in range(nref):
        fin = [w[-1] for w in lb_sorted]
        rng.shuffle(fin)
        fake = {w[:-1] + (f,) for w, f in zip(lb_sorted, fin)} - ref
        nv.append(near(words, fake))
        ev.append(exact(words, fake))
    print(f"  reference: Linear B stems with their final signs redealt, real Linear B words removed ({nref} lists)")
    summary("twins", real_near, nv)
    summary("exact", real_exact, ev)

    print("D. redeal of final signs among Linear A words: variants (5000 deals each)")
    nonexact = [w for w in words if w not in ref]
    penult = lambda w: w[-2]  # noqa: E731
    for label, pool, strata in (("registered: words without exact match", nonexact, None),
                                ("all words", words, None),
                                ("without exact, inside length classes", nonexact, len),
                                ("without exact, inside classes of the sign before the last", nonexact, penult),
                                ("without exact, inside classes of the vowel of the sign before the last", nonexact,
                                 lambda w: (lab.cv(w[-2]) or ("", "x"))[1])):
        for sname, stat in (("twin, no exact", lambda ws: near_list(ws, ref)), ("exact or twin", lambda ws: any_list(ws, ref))):
            null, moved = redeal(pool, stat, 5000, random.Random(a.seed), strata=strata)
            print(f"  {label}; statistic {sname}; share of finals changed {moved:.2f}")
            summary("", stat(pool), null)
    for sd in range(1, 6):
        n1, _ = redeal(nonexact, lambda ws: near_list(ws, ref), 5000, random.Random(sd))
        n2, _ = redeal(nonexact, lambda ws: any_list(ws, ref), 5000, random.Random(sd))
        print(f"   seed {sd}: twin no exact p {pval(real_near, n1):.4f}; exact or twin p {pval(any_list(nonexact, ref), n2):.4f}")

    print("E. other positions and rules: real count against a redeal of the signs at that position (2000 deals)")
    for pos, pname in ((-1, "final"), (0, "first"), (1, "second"), (-2, "before last")):
        for rule in ("vowel", "consonant"):
            stat = lambda ws, pos=pos, rule=rule: near_list(ws, ref, pos, rule)  # noqa: E731
            null, _ = redeal(nonexact, stat, 2000, random.Random(a.seed), pos=pos)
            print(f"  {pname} sign, {rule} differs")
            summary("", stat(nonexact), null)

    print("F. minimum length (relabel and order nulls 1000 each, redeal 5000)")
    for name, keep in (("2+", lambda n: n >= 2), ("exactly 2", lambda n: n == 2), ("exactly 3", lambda n: n == 3),
                       ("4+", lambda n: n >= 4)):
        ws = sorted(w for w in lab.word_types(la_recs, min_len=2) if keep(len(w)))
        rf = {w for w in ref2 if keep(len(w))}
        r2 = random.Random(a.seed)
        signs = sorted({s for w in ws for s in w})
        rel, order = [], []
        for _ in range(1000):
            perm = signs[:]
            r2.shuffle(perm)
            m = dict(zip(signs, perm))
            rel.append(near([tuple(m[s] for s in w) for w in ws], rf))
            order.append(near([tuple(r2.sample(w, len(w))) for w in ws], rf))
        ne = [w for w in ws if w not in rf]
        n1, _ = redeal(ne, lambda x: near_list(x, rf), 5000, random.Random(a.seed))
        n2, _ = redeal(ne, lambda x: any_list(x, rf), 5000, random.Random(a.seed))
        print(f"  length {name}: {len(ws)} types, reference {len(rf)}, exact {exact(ws, rf)}")
        summary("twins, relabel null", near(ws, rf), rel)
        summary("twins, order null", near(ws, rf), order)
        summary("twins, redeal (twin, no exact)", near_list(ne, rf), n1)
        summary("twins, redeal (exact or twin)", any_list(ne, rf), n2)

    print("G. reference by site (redeal 5000, statistic exact or twin among words without exact match in that reference)")
    kn = {w for w in ref_site["Knossos"] if len(w) >= 3}
    ml = {w for s in MAINLAND for w in ref_site[s] if len(w) >= 3}
    for name, rf in (("Knossos", kn), ("mainland", ml), ("Knossos only", kn - ml), ("mainland only", ml - kn)):
        ne = [w for w in words if w not in rf]
        n2, _ = redeal(ne, lambda x: any_list(x, rf), 5000, random.Random(a.seed))
        print(f"  {name}: {len(rf)} types")
        summary("twin, no exact", near_list(ne, rf), redeal(ne, lambda x: near_list(x, rf), 5000, random.Random(a.seed))[0])
        summary("exact or twin", any_list(ne, rf), n2)

    print("H. share of twins whose Linear B partner ends in -O")
    def o_share(ws):
        tw = [w for w in ws if w not in ref and any(t in ref for t in twins_at(w))]
        return sum(any(t in ref and t[-1].endswith("O") for t in twins_at(w)) for w in tw), len(tw)
    ro, rn = o_share(words)
    fin_o = sum(1 for w in ref if lab.cv(w[-1]) and w[-1].endswith("O")) / len(ref)
    r3, tot_o, tot_n = random.Random(a.seed), 0, 0
    finals = [w[-1] for w in nonexact]
    for _ in range(2000):
        r3.shuffle(finals)
        o, n = o_share([w[:-1] + (f,) for w, f in zip(nonexact, finals)])
        tot_o += o
        tot_n += n
    print(f"   real {ro} of {rn}; redeal twins {tot_o / max(tot_n, 1):.3f}; Linear B types ending in a plain -O sign {fin_o:.3f}")

    print("I. decoy languages: lexicon words spelled in the syllabary, 390 types with the Linear A lengths, 300 draws each")
    lex = lexica.kaphtor(a.kaphtor)
    want = Counter(lengths)
    for conv in ("lb", "cv"):
        for name in sorted(lex):
            if name.endswith("#"):
                continue
            types = sorted({s for s in (S.spell(ph, conv) for ph in lex[name]) if s and len(s) >= 3})
            by_len = defaultdict(list)
            for t in types:
                by_len[len(t)].append(t)
            if len(types) < len(words):
                print(f"  {name} ({conv}): only {len(types)} types of 3+ signs, skipped")
                continue
            r4, nv, ev, short = random.Random(a.seed), [], [], 0
            for _ in range(300):
                ws = []
                for n, k in want.items():
                    got = r4.sample(by_len[n], min(k, len(by_len[n])))
                    ws += got
                    short += k - len(got)
                if len(ws) < len(words):
                    rest = sorted(set(types) - set(ws))
                    ws += r4.sample(rest, len(words) - len(ws))
                nv.append(near(ws, ref))
                ev.append(exact(ws, ref))
            print(f"  {name} ({conv}): {len(types)} types of 3+ signs; length shortfall per draw {short / 300:.1f}")
            summary("twins", real_near, nv)
            summary("exact", real_exact, ev)


if __name__ == "__main__":
    main()

"""Does the corpus share words with a given language, and does it sound like it?

Every lexicon is cut to the same number of forms and spelled in the syllabary (tools/spell.py).
  lexical  word types of 3+ signs whose first three signs open a spelled form, against pseudo
           lexica: forms drawn from a sign-bigram chain fitted to the same spelled lexicon. The
           chain keeps the sound of the language and removes its words, so the excess counts
           shared vocabulary and not shared phonotactics.
  exact    the same for word types of 3+ signs that equal a spelled form
  relabel  the lexical count against a relabel null (vowels and consonant series of the corpus
           signs permuted); this one also rises with mere similarity of sound
  skel     consonant series only, for lexica without vowels, against the relabel null
  profile  Jensen-Shannon distance between syllable frequencies of corpus and lexicon, by
           position (first, middle, last)
  roots    word types with 3+ consonant signs whose consonant series equal all the consonants
           of a form (the way a root language is compared), against the relabel null
A language is only "found" if it stands out from the other languages:
robust z = (score - median) / (1.4826 MAD) over all lexica.

Usage: python3 -I tools/lang_match.py --corpus la --nelex forms.csv [--kaphtor DIR] [--cog FILE]
           [--convention lb] [--size 800] [--perms 200] [--seed 1] [--top 12] [--show NAME]
--size 0 keeps every lexicon whole.
"""
import argparse
import math
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

CONS = [c for c in C.CONSONANTS if c]
VOW = list(C.VOWELS)


def spelled(forms, convention, consonantal):
    full, skel = set(), set()
    for ph in forms:
        if consonantal:
            sk = tuple(p for p in ph if p not in S.VOWELS)
            if len(sk) >= 3:
                skel.add(sk)
            continue
        signs = S.spell(ph, convention)
        if not signs or len(signs) < 2:
            continue
        full.add(signs)
        sk = S.skeleton(signs)
        if len(sk) >= 3:
            skel.add(sk)
    return full, skel


def relabel(words, rng):
    cp = dict(zip(CONS, rng.sample(CONS, len(CONS))))
    vp = dict(zip(VOW, rng.sample(VOW, len(VOW))))
    return [tuple((cp[s[:-1]] if len(s) > 1 else "") + vp[s[-1]] for s in w) for w in words]


def counts(words, full, prefixes, skel):
    e = sum(1 for w in words if len(w) >= 3 and w in full)
    p = sum(1 for w in words if len(w) >= 3 and w[:3] in prefixes)
    k = 0
    for w in words:
        sk = S.skeleton(w)
        if len(sk) >= 3 and sk in skel:
            k += 1
    return e, p, k


def profile(words):
    pos = [Counter(), Counter(), Counter()]
    for w in words:
        if len(w) < 2:
            continue
        pos[0][w[0]] += 1
        pos[2][w[-1]] += 1
        for s in w[1:-1]:
            pos[1][s] += 1
    return pos


def jsd(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 1.0
    d = 0.0
    for k in set(a) | set(b):
        p, q = a.get(k, 0) / na, b.get(k, 0) / nb
        m = (p + q) / 2
        if p:
            d += 0.5 * p * math.log2(p / m)
        if q:
            d += 0.5 * q * math.log2(q / m)
    return d


def zscore(real, null):
    mu = statistics.fmean(null)
    # the 0.25 keeps a null that is nearly always zero from turning one match into a huge z
    return (real - mu) / math.sqrt(statistics.pvariance(null) + 0.25)


class Chain:
    """Sign-bigram chain over spelled forms, with the empirical length distribution."""

    def __init__(self, forms):
        self.lens = [len(f) for f in forms]
        init, trans = Counter(f[0] for f in forms), {}
        for f in forms:
            for x, y in zip(f, f[1:]):
                trans.setdefault(x, Counter())[y] += 1
        self.init = self._cum(init)
        self.trans = {k: self._cum(v) for k, v in trans.items()}

    @staticmethod
    def _cum(counter):
        keys, cum, t = list(counter), [], 0
        for k in keys:
            t += counter[k]
            cum.append(t)
        return keys, cum

    def draw(self, rng, n):
        out = []
        for _ in range(n):
            length = rng.choice(self.lens)
            f = rng.choices(self.init[0], cum_weights=self.init[1])
            while len(f) < length:
                t = self.trans.get(f[-1])
                if t is None:
                    break
                f.append(rng.choices(t[0], cum_weights=t[1])[0])
            out.append(tuple(f))
        return out


def robust(scores):
    vals = sorted(scores.values())
    med = statistics.median(vals)
    mad = statistics.median(abs(v - med) for v in vals) * 1.4826
    return {k: (v - med) / mad if mad > 0 else 0.0 for k, v in scores.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--cog")
    ap.add_argument("--convention", default="lb")
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--perms", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--show", action="append", default=[], help="list the matched words of this lexicon")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    lex = lexica.load_all(a.nelex, a.kaphtor, a.cog)
    if a.corpus.startswith("lex:"):  # a lexicon spelled in the syllabary stands in for a corpus
        own = lex.pop(a.corpus[4:])
        types = sorted({w for w in (S.spell(ph, a.convention) for ph in own) if w and len(w) >= 2})
        words = sorted(random.Random(a.seed).sample(types, min(440, len(types))))
    else:
        words = sorted(w for w in lab.word_types(lab.select(a.corpus), min_len=2) if all(s in C.BASIC for s in w))
    n3 = sum(1 for w in words if len(w) >= 3)
    print(f"corpus {a.corpus}: {len(words)} word types in plain grid signs, {n3} of 3+ signs; "
          f"{len(lex)} lexica, cut to {a.size} forms, convention {a.convention}")
    perms = [relabel(words, rng) for _ in range(a.perms)]
    cprof = profile(words)
    w3 = [w for w in words if len(w) >= 3]
    rows = {}
    for name in sorted(lex):
        forms = lex[name]
        consonantal = name.endswith("#")
        lrng = random.Random(f"{a.seed}:{name}")
        sub = lrng.sample(forms, a.size) if a.size and len(forms) > a.size else forms
        full, skel = spelled(sub, a.convention, consonantal)
        prefixes = {f[:3] for f in full if len(f) >= 3}
        real = counts(words, full, prefixes, skel)
        null = [counts(p, full, prefixes, skel) for p in perms]
        roots = set()
        for ph in sub:
            sk = [x for x in ph if x not in S.VOWELS]
            sk = tuple(x for i, x in enumerate(sk) if i == 0 or x != sk[i - 1])
            if len(sk) >= 3:
                roots.add(sk)
        r_real = counts(words, (), (), roots)[2]
        r_null = [counts(q, (), (), roots)[2] for q in perms]
        row = dict(n=len(sub), real=real, consonantal=consonantal, r_real=r_real,
                   z_root=zscore(r_real, r_null), m_root=statistics.fmean(r_null),
                   z_rel=zscore(real[1], [n[1] for n in null]), z_skel=zscore(real[2], [n[2] for n in null]),
                   m_rel=statistics.fmean(n[1] for n in null), m_skel=statistics.fmean(n[2] for n in null))
        if not consonantal and full:
            chain, flist = Chain(sorted(full)), len(full)
            pe, pp = [], []
            for _ in range(a.perms):
                pseudo = set(chain.draw(lrng, flist))
                ppre = {f[:3] for f in pseudo if len(f) >= 3}
                pe.append(sum(1 for w in w3 if w in pseudo))
                pp.append(sum(1 for w in w3 if w[:3] in ppre))
            lprof = profile(full)
            row.update(z_lex=zscore(real[1], pp), m_lex=statistics.fmean(pp), z_exact=zscore(real[0], pe),
                       m_exact=statistics.fmean(pe),
                       profile=-statistics.fmean(jsd(cprof[i], lprof[i]) for i in range(3)))
        rows[name] = row
        if name in a.show:
            byp = {}
            for f in sorted(full):
                if len(f) >= 3:
                    byp.setdefault(f[:3], []).append(f)
            for w in w3:
                if w[:3] in byp:
                    print(f"   show {name}: {lab.fmt(w)} ~ " + ", ".join(lab.fmt(f) for f in byp[w[:3]][:4])
                          + ("  [exact]" if w in full else ""))
    voc = {k: r for k, r in rows.items() if "z_lex" in r}

    def table(title, key, mean_key, idx):
        scores = {k: r[key] for k, r in voc.items()}
        rz = robust(scores)
        order = sorted(scores, key=lambda k: -scores[k])
        print(f"-- {title} (top {a.top} of {len(scores)})")
        for k in order[:a.top]:
            r = voc[k]
            print(f"   {k:26s} forms {r['n']:5d}  real {r['real'][idx]:3d}  null {r[mean_key]:6.2f}  "
                  f"z {scores[k]:+6.2f}  robust {rz[k]:+6.2f}")
        return order, rz

    lex_order, lex_rz = table("lexical: first three signs, against pseudo lexica of the same language", "z_lex", "m_lex", 1)
    ex_order, _ = table("exact: whole word, against pseudo lexica", "z_exact", "m_exact", 0)
    rel_order, _ = table("relabel: first three signs, against relabelled corpus", "z_rel", "m_rel", 1)
    prof = {k: r["profile"] for k, r in voc.items()}
    prz = robust(prof)
    porder = sorted(prof, key=lambda k: -prof[k])
    print(f"-- profile: closeness of syllable frequencies (top {a.top} of {len(prof)})")
    for k in porder[:a.top]:
        print(f"   {k:26s} distance {-prof[k]:.4f}  robust {prz[k]:+6.2f}")
    print("-- named candidates: rank and robust z by lexical score, exact, relabel rank, profile rank; skeleton z for all")
    watch = [k for k in rows if not k.startswith("nelex:")] + ["nelex:ell", "nelex:heb", "nelex:arb", "nelex:eus",
                                                              "nelex:kat", "nelex:hun", "nelex:tur", "nelex:lat"]
    for k in watch:
        if k not in rows:
            continue
        r = rows[k]
        if k in voc:
            print(f"   {k:26s} lexical rank {lex_order.index(k) + 1:3d} z {r['z_lex']:+5.2f} robust {lex_rz[k]:+5.2f} "
                  f"({r['real'][1]} vs {r['m_lex']:.1f})  exact {r['real'][0]} vs {r['m_exact']:.2f}  "
                  f"relabel rank {rel_order.index(k) + 1:3d}  profile rank {porder.index(k) + 1:3d}  "
                  f"skel z {r['z_skel']:+5.2f}")
        else:
            print(f"   {k:26s} consonants only: skel {r['real'][2]} vs {r['m_skel']:.1f}, z {r['z_skel']:+5.2f}")
    rt = {k: r["z_root"] for k, r in rows.items()}
    rtz = robust(rt)
    rorder = sorted(rt, key=lambda k: -rt[k])
    above2 = sum(1 for v in rt.values() if v >= 2)
    print(f"-- roots: consonants only, against relabelled corpus (top {a.top} of {len(rt)}); "
          f"{above2} lexica have z of 2 or more, median z {statistics.median(rt.values()):+.2f}")
    for k in rorder[:a.top]:
        r = rows[k]
        print(f"   {k:26s} real {r['r_real']:3d}  null {r['m_root']:6.2f}  z {rt[k]:+6.2f}  robust {rtz[k]:+6.2f}")
    for k in watch:
        if k in rows:
            r = rows[k]
            print(f"   named {k:22s} roots rank {rorder.index(k) + 1:3d}  real {r['r_real']:3d}  null {r['m_root']:6.2f}  "
                  f"z {rt[k]:+6.2f}  robust {rtz[k]:+6.2f}")


if __name__ == "__main__":
    main()

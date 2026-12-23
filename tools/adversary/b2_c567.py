"""Adversary batch 2, claims C5 (roots), C6 (profile), C7 (shared vocabulary). Checks only.

plant    replaces a share of the corpus word types by spelled forms of a donor lexicon and reruns
         the lexical and roots statistics of tools/lang_match.py on the result
spell    what tools/spell.py does to the characters of the word lists (counts only)
profile  the profile ranking under other samples, views and resampled corpora

Usage: python3 -I tools/adversary/b2_c567.py --part plant|spell|profile --nelex forms.csv --kaphtor DIR
           [--donor NAME ...] [--plant-conv lb echo] [--shares 0.05 0.1 0.2 0.4] [--reps 3]
           [--perms 200] [--size 800] [--seed 1] [--roots-only] [--translit "k=v,k=v"]
"""
import argparse
import math
import random
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import lang_match as LM  # noqa: E402
import lexica  # noqa: E402
import spell as S  # noqa: E402

SIGNS = sorted(C.BASIC)
SI = {s: i for i, s in enumerate(SIGNS)}
NS = len(SIGNS)
CI = {c: i + 1 for i, c in enumerate(LM.CONS)}
SEM = ["akkadian", "hebrew", "syriac", "amarna-canaanite", "proto-semitic", "aramaic-roots#", "nelex:heb", "nelex:arb"]


def pcode(f):
    return (SI[f[0]] * NS + SI[f[1]]) * NS + SI[f[2]]


def scode(sk):
    v = 0
    for c in sk:
        v = v * 13 + CI[c]
    return v


def isin(x, arr):
    if len(arr) == 0:
        return np.zeros(len(x), dtype=bool)
    i = np.searchsorted(arr, x)
    i[i == len(arr)] = len(arr) - 1
    return arr[i] == x


def corpus_words(spec):
    return sorted(w for w in lab.word_types(lab.select(spec), min_len=2) if all(s in C.BASIC for s in w))


def prep(lex, a):
    """Per lexicon what lang_match.py builds, with its random draws in the same order."""
    data = {}
    for name in sorted(lex):
        forms = lex[name]
        cons = name.endswith("#")
        lrng = random.Random(f"{a.seed}:{name}")
        idx = lrng.sample(range(len(forms)), a.size) if a.size and len(forms) > a.size else list(range(len(forms)))
        chosen = set(idx)
        sub = [forms[i] for i in idx]
        full, _ = LM.spelled(sub, a.convention, cons)
        roots = set()
        for ph in sub:
            sk = [x for x in ph if x not in S.VOWELS]
            sk = tuple(x for i, x in enumerate(sk) if i == 0 or x != sk[i - 1])
            if 3 <= len(sk) <= 16:
                roots.add(scode(sk))
        d = dict(sub=sub, rest=[forms[i] for i in range(len(forms)) if i not in chosen], full=full,
                 roots=np.array(sorted(roots), dtype=np.int64))
        if not cons and full and not a.roots_only:
            d["pre"] = np.array(sorted({pcode(f) for f in full if len(f) >= 3}), dtype=np.int64)
            chain, flist, parts = LM.Chain(sorted(full)), len(full), []
            for k in range(a.perms):
                codes = {pcode(f) for f in chain.draw(lrng, flist) if len(f) >= 3}
                parts.append(np.array(sorted(codes), dtype=np.int64) + k * NS ** 3)
            d["pseudo"] = np.sort(np.concatenate(parts))
        data[name] = d
    return data


def make_maps(a):
    rng = random.Random(a.seed)
    maps = []
    for _ in range(a.perms):
        maps.append(dict(zip(LM.CONS, rng.sample(LM.CONS, len(LM.CONS)))))
        rng.sample(LM.VOW, len(LM.VOW))  # lang_match draws the vowel permutation here
    return maps


def score(words, data, maps, a):
    w3 = [w for w in words if len(w) >= 3]
    wc = np.array([pcode(w) for w in w3], dtype=np.int64)
    sks = [sk for sk in (S.skeleton(w) for w in words) if len(sk) >= 3]
    real_sk = np.array([scode(sk) for sk in sks], dtype=np.int64)
    null_sk = np.array([[scode([cp[c] for c in sk]) for sk in sks] for cp in maps], dtype=np.int64).ravel()
    q = ((np.arange(a.perms, dtype=np.int64) * NS ** 3)[:, None] + wc[None, :]).ravel()
    out = {}
    for name, d in data.items():
        r_real = int(isin(real_sk, d["roots"]).sum())
        r_null = isin(null_sk, d["roots"]).reshape(a.perms, -1).sum(axis=1)
        row = dict(r_real=r_real, m_root=float(r_null.mean()),
                   z_root=float((r_real - r_null.mean()) / math.sqrt(r_null.var() + 0.25)))
        if "pseudo" in d:
            real = int(isin(wc, d["pre"]).sum())
            pp = isin(q, d["pseudo"]).reshape(a.perms, -1).sum(axis=1)
            row.update(real=real, m_lex=float(pp.mean()), z_lex=float((real - pp.mean()) / math.sqrt(pp.var() + 0.25)))
        out[name] = row
    return out


def table(sc, key):
    vals = {k: r[key] for k, r in sc.items() if key in r}
    order = sorted(vals, key=lambda k: -vals[k])
    return vals, LM.robust(vals), {k: i + 1 for i, k in enumerate(order)}


def plant(words, pool, share, rng):
    n = len(words)
    victims = set(rng.sample(range(n), round(share * n)))
    kept = [w for i, w in enumerate(words) if i not in victims]
    used, by_len = set(kept), defaultdict(list)
    for f in pool:
        by_len[len(f)].append(f)
    for v in by_len.values():
        rng.shuffle(v)
    new = []
    for i in sorted(victims):
        want = len(words[i])
        for length in sorted(by_len, key=lambda x: (abs(x - want), x)):
            while by_len[length] and by_len[length][-1] in used:
                by_len[length].pop()
            if by_len[length]:
                f = by_len[length].pop()
                used.add(f)
                new.append(f)
                break
    return sorted(kept + new), new


def spell_set(forms, conv):
    return {f for f in (S.spell(ph, conv) for ph in forms) if f and len(f) >= 2}


def show_base(base, has_lex):
    rv, rz, rr = table(base, "z_root")
    print(f"-- roots, corpus as it is: {sum(v >= 2 for v in rv.values())} of {len(rv)} lexica at z 2 or more, "
          f"median {statistics.median(rv.values()):+.2f}")
    for k in sorted(rv, key=lambda k: -rv[k])[:3] + [s for s in SEM if s in rv]:
        print(f"   {k:20s} real {base[k]['r_real']:3d}  null {base[k]['m_root']:6.2f}  z {rv[k]:+6.2f}  robust {rz[k]:+6.2f}  rank {rr[k]}")
    if has_lex:
        lv, lz, lr = table(base, "z_lex")
        print("-- lexical, corpus as it is")
        for k in sorted(lv, key=lambda k: -lv[k])[:3]:
            print(f"   {k:20s} real {base[k]['real']:3d}  null {base[k]['m_lex']:6.2f}  z {lv[k]:+6.2f}  robust {lz[k]:+6.2f}  rank {lr[k]}")


def plant_part(a):
    for kv in (a.translit.split(",") if a.translit else []):
        k, _, v = kv.partition("=")
        S.TRANSLIT[k] = v
    lex = lexica.load_all(a.nelex, a.kaphtor)
    words = corpus_words(a.corpus)
    print(f"== plant: corpus {a.corpus}, {len(words)} word types, {sum(len(w) >= 3 for w in words)} of 3+ signs, "
          f"{sum(len(S.skeleton(w)) >= 3 for w in words)} with 3+ consonant signs; {len(lex)} lexica; translit patch {a.translit!r}")
    data = prep(lex, a)
    maps = make_maps(a)
    base = score(words, data, maps, a)
    show_base(base, not a.roots_only)
    if a.roots_only:
        return
    for donor in a.donor:
        d = data[donor]
        for conv in a.plant_conv:
            inn = sorted(spell_set(d["sub"], conv))
            pools = {"in": inn, "out": sorted(spell_set(d["rest"], conv) - set(inn))}
            for mode in ("in", "out"):
                pool = pools[mode]
                print(f"-- donor {donor}, planted forms spelled {conv}, drawn {'from the forms the test sees' if mode == 'in' else 'from the rest of the list'} "
                      f"({len(pool)} forms)")
                if len(pool) < 60:
                    print("   pool too small")
                    continue
                for share in [0.0] + a.shares:
                    acc = defaultdict(list)
                    for rep in range(a.reps if share else 1):
                        rng = random.Random(f"{a.seed}:{donor}:{conv}:{mode}:{share}:{rep}")
                        pw, new = plant(words, pool, share, rng) if share else (words, [])
                        sc = score(pw, data, maps, a) if share else base
                        lv, lz, lr = table(sc, "z_lex")
                        rv, rz, rr = table(sc, "z_root")
                        acc["n"].append(len(new))
                        acc["n3"].append(sum(len(f) >= 3 for f in new))
                        acc["pre"].append(int(isin(np.array([pcode(f) for f in new if len(f) >= 3], dtype=np.int64), d["pre"]).sum()))
                        sk = [S.skeleton(f) for f in new]
                        acc["k3"].append(sum(len(x) >= 3 for x in sk))
                        acc["root"].append(int(isin(np.array([scode(x) for x in sk if len(x) >= 3], dtype=np.int64), d["roots"]).sum()))
                        for key, val in (("lreal", sc[donor]["real"]), ("lnull", sc[donor]["m_lex"]), ("lz", lv[donor]),
                                         ("lrob", lz[donor]), ("lrank", lr[donor]), ("rreal", sc[donor]["r_real"]),
                                         ("rnull", sc[donor]["m_root"]), ("rz", rv[donor]), ("rrob", rz[donor]),
                                         ("rrank", rr[donor]), ("maxlz", max(v for k, v in lv.items() if k != donor)),
                                         ("maxrz", max(v for k, v in rv.items() if k != donor))):
                            acc[key].append(val)
                        others = [(rr[k], k) for k in SEM if k in rr and k != donor]
                        acc["sem"].append(min(others)[0])
                    m = {k: statistics.fmean(v) for k, v in acc.items()}
                    print(f"   share {share:.2f}: planted {m['n']:.0f} ({m['n3']:.0f} of 3+ signs, {m['pre']:.0f} with a seen opening; "
                          f"{m['k3']:.0f} with 3+ consonants, {m['root']:.0f} with a seen root) | "
                          f"lexical {m['lreal']:.1f} vs {m['lnull']:.1f}  z {m['lz']:+.2f}  robust {m['lrob']:+.2f}  "
                          f"ranks {sorted(acc['lrank'])}  best other z {m['maxlz']:+.2f} | "
                          f"roots {m['rreal']:.1f} vs {m['rnull']:.1f}  z {m['rz']:+.2f}  robust {m['rrob']:+.2f}  "
                          f"ranks {sorted(acc['rrank'])}  best other z {m['maxrz']:+.2f}  best other Semitic rank {sorted(acc['sem'])}")


def spell_part(a):
    stats = defaultdict(lambda: dict(parts=0, chars=0, unmapped=Counter(), silent=Counter(), c3=0, c3all=0, kept=0))
    orig = S.to_phonemes
    marks = "ːʰʲˀˤʷ"

    def wrapped(form, scheme):
        loc = sys._getframe(1).f_locals
        name = loc.get("name") or ("nelex:" + loc["row"]["Language_ID"] if "row" in loc else "?")
        ph = orig(form, scheme)
        st = stats[name]
        st["parts"] += 1
        silent_here = 0
        if scheme == "ipa":
            for seg in form.split():
                base = "".join(c for c in unicodedata.normalize("NFD", seg) if not unicodedata.combining(c) and c not in marks)
                st["chars"] += 1
                if S.IPA_C.get(base) == "":
                    st["silent"][base] += 1
                    silent_here += 1
                elif not any(c in S.IPA_V or c in S.IPA_C for c in base):
                    st["unmapped"][base] += 1
        else:
            tab = S.GREEK if scheme == "greek" else S.TRANSLIT
            s = unicodedata.normalize("NFC", S._strip(form.lower())) if scheme != "greek" else \
                "".join(c for c in unicodedata.normalize("NFD", form.lower()) if not unicodedata.combining(c))
            for ch in s:
                v = tab.get(ch)
                if v is None:
                    v = tab.get("".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c)))
                st["chars"] += 1
                if v is None:
                    st["unmapped"][ch] += 1
                elif v == "":
                    st["silent"][ch] += 1
                    silent_here += 1
        if len(ph) >= 2:
            st["kept"] += 1
            ncons = sum(1 for p in ph if p not in S.VOWELS)
            st["c3"] += ncons >= 3
            st["c3all"] += ncons + silent_here >= 3
        return ph

    S.to_phonemes = wrapped
    lexica.load_all(a.nelex, a.kaphtor)
    S.to_phonemes = orig
    print("== spell: characters of each list that tools/spell.py leaves out")
    watch = [k for k in stats if not k.startswith("nelex:")] + ["nelex:heb", "nelex:arb", "nelex:ell"]
    for k in watch:
        st = stats[k]

        def top(c):
            return ", ".join(f"U+{ord(ch[0]):04X} {ch} x{n}" for ch, n in c.most_common(7)) or "none"
        print(f"   {k:22s} forms {st['kept']:5d}  characters {st['chars']:6d}  no mapping {sum(st['unmapped'].values()):5d} ({top(st['unmapped'])})")
        print(f"   {'':22s} read as silent {sum(st['silent'].values()):5d} ({top(st['silent'])}); "
              f"forms with 3+ consonants {st['c3']}, with the silent ones counted {st['c3all']}")


def profile_part(a):
    lex = lexica.load_all(a.nelex, a.kaphtor)
    rng = random.Random(a.seed)

    def ident(w):
        return w

    def o2u(w):
        return tuple(s[:-1] + ("U" if s[-1] == "O" else s[-1]) for s in w)

    def fold(w):
        return tuple(s[:-1] + {"O": "U", "E": "I"}.get(s[-1], s[-1]) for s in w)

    def nov(w):
        return tuple(s for s in w if len(s) > 1)

    views = {"whole": (ident, ident), "O read as U, both sides": (o2u, o2u), "O read as U, lexica only": (ident, o2u),
             "O as U and E as I, both sides": (fold, fold), "pure vowel signs dropped": (nov, nov),
             "consonant series only": (lambda w: tuple(s[:-1] or "0" for s in w),) * 2,
             "vowel only": (lambda w: tuple(s[-1] for s in w),) * 2}

    def spelled(seed, size, conv):
        out = {}
        for name, forms in lex.items():
            if name.endswith("#"):
                continue
            sub = random.Random(f"{seed}:{name}").sample(forms, size) if size and len(forms) > size else forms
            full, _ = LM.spelled(sub, conv, False)
            if full:
                out[name] = sorted(full)
        return out

    def dists(cw, sp, fc, fl):
        cp = LM.profile([fc(w) for w in cw])
        out = {}
        for name, full in sp.items():
            lp = LM.profile([fl(f) for f in full])
            out[name] = statistics.fmean(LM.jsd(cp[i], lp[i]) for i in range(3))
        return out

    hit = ("hittite", "hittite-1936")
    words = corpus_words("la")
    print(f"== profile: {len(words)} word types; list sizes: " + ", ".join(
        f"{k} {len(lex[k])}" for k in ("hittite", "hittite-1936", "akkadian", "luwian", "amarna-canaanite", "hattic", "hurrian")))
    print(f"-- ranks of the two Hittite lists over {a.seeds} draws of every lexicon (convention lb, {a.size} forms)")
    sps = {seed: spelled(seed, a.size, "lb") for seed in range(1, a.seeds + 1)}
    for view, (fc, fl) in views.items():
        r1, r2, tops, gaps, rob = [], [], Counter(), [], []
        for seed, sp in sps.items():
            d = dists(words, sp, fc, fl)
            order = sorted(d, key=d.get)
            r1.append(order.index(hit[0]) + 1)
            r2.append(order.index(hit[1]) + 1)
            tops[order[0]] += 1
            other = min(v for k, v in d.items() if k not in hit)
            gaps.append(other - min(d[hit[0]], d[hit[1]]))
            rob.append(LM.robust({k: -v for k, v in d.items()})[hit[0]])
        print(f"   {view:30s} hittite ranks {sorted(r1)}  hittite-1936 ranks {sorted(r2)}  nearest: "
              + ", ".join(f"{k} x{v}" for k, v in tops.most_common(4))
              + f"  lead of the nearer Hittite list over the best other list {min(gaps):+.3f} to {max(gaps):+.3f}"
              + f"  robust z of hittite {min(rob):+.2f} to {max(rob):+.2f}")
    print("-- other conventions and list sizes, draw 1, whole view")
    for conv, size in (("cv", a.size), ("echo", a.size), ("lbg", a.size), ("lb", 400), ("lb", 200), ("lb", 0)):
        d = dists(words, spelled(1, size, conv), ident, ident)
        order = sorted(d, key=d.get)
        print(f"   {conv:4s} size {size or 'all':>4}: hittite rank {order.index(hit[0]) + 1}, hittite-1936 rank {order.index(hit[1]) + 1}; nearest "
              + ", ".join(f"{k} {d[k]:.3f}" for k in order[:5]))
    print(f"-- corpus word types resampled with replacement, {a.boot} times, lexica of draw 1, whole view")
    sp = sps[1]
    lps = {name: LM.profile(full) for name, full in sp.items()}
    top1, both, any_top = Counter(), 0, 0
    for _ in range(a.boot):
        cp = LM.profile(rng.choices(words, k=len(words)))
        d = {name: statistics.fmean(LM.jsd(cp[i], lp[i]) for i in range(3)) for name, lp in lps.items()}
        order = sorted(d, key=d.get)
        top1[order[0]] += 1
        both += set(order[:2]) == set(hit)
        any_top += order[0] in hit
    print(f"   nearest: " + ", ".join(f"{k} x{v}" for k, v in top1.most_common(6))
          + f"; a Hittite list nearest in {any_top}, both Hittite lists as the nearest two in {both}")
    print("-- known answer: nearest lexica to Linear B cut to Linear A size (whole view, draw 1)")
    for spec in ("lb-cut:1", "lb-cut:2", "lb-cut:3", "lb-cut:4", "lb-cut:5"):
        d = dists(corpus_words(spec), sp, ident, ident)
        order = sorted(d, key=d.get)
        print(f"   {spec}: " + ", ".join(f"{k} {d[k]:.3f}" for k in order[:4])
              + f"; nelex:ell rank {order.index('nelex:ell') + 1}, greek-substrate-words rank {order.index('greek-substrate-words') + 1}")
    print("-- decoys: nearest lexica to redealt and synthetic corpora (whole view, draw 1)")
    for spec in ("mix:1", "mix:2", "shuf:1", "syn:1", "syn:2"):
        d = dists(corpus_words(spec), sp, ident, ident)
        order = sorted(d, key=d.get)
        print(f"   {spec}: " + ", ".join(f"{k} {d[k]:.3f}" for k in order[:4])
              + f"; hittite rank {order.index(hit[0]) + 1}, hittite-1936 rank {order.index(hit[1]) + 1}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["plant", "spell", "profile"], required=True)
    ap.add_argument("--corpus", default="la")
    ap.add_argument("--nelex")
    ap.add_argument("--kaphtor")
    ap.add_argument("--convention", default="lb")
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--perms", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--boot", type=int, default=500)
    ap.add_argument("--donor", nargs="*", default=["hebrew"])
    ap.add_argument("--plant-conv", nargs="*", default=["lb"])
    ap.add_argument("--shares", nargs="*", type=float, default=[0.05, 0.1, 0.2, 0.4])
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--roots-only", action="store_true")
    ap.add_argument("--translit", default="")
    a = ap.parse_args()
    {"plant": plant_part, "spell": spell_part, "profile": profile_part}[a.part](a)


if __name__ == "__main__":
    main()

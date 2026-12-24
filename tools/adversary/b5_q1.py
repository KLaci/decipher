"""Adversary batch 5, Q1 (H0039): the stem-sharing statistic against decoys, tighter nulls and subsets.

The statistic and the swap null are those of tools/stem_share.py. Seeds are fixed in the job list.

Usage: python3 -I tools/adversary/b5_q1.py --nelex-dir sources/lexica/northeuralex [--procs 6]
"""
import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402
import spell as S  # noqa: E402
import stem_share as SS  # noqa: E402

ADMIN = {"tablet", "nodule", "roundel", "sealing", "bar"}
KEYS = ("suf", "pre", "suf3", "suf4", "pre3", "pre4", "suf_att", "suf_pairs", "suf_fams", "pre_fams",
        "suf_sameC", "suf_sameV", "suf_other", "adjV", "adjC")


def parts(types):
    """The two statistics split by stem length (3 = two-sign stem, 4 = longer) and by kind."""
    ts = set(types)
    o = Counter()
    by_stem, by_tail = defaultdict(list), defaultdict(list)
    for w in ts:
        if len(w) >= 3:
            ln = "3" if len(w) == 3 else "4"
            by_stem[w[:-1]].append(w)
            by_tail[w[1:]].append(w)
            if w[:-1] in ts:
                o["suf" + ln] += 1
                o["suf_att"] += 1
            if w[1:] in ts:
                o["pre" + ln] += 1
        for a, b in zip(w, w[1:]):
            ca, cb = lab.cv(a), lab.cv(b)
            if ca and cb:
                o["adjV"] += ca[1] == cb[1]
                o["adjC"] += ca[0] == cb[0] and ca[0] != ""
    for side, d in (("suf", by_stem), ("pre", by_tail)):
        for stem, ws in d.items():
            n = len(ws)
            if n < 2:
                continue
            ln = "3" if len(stem) == 2 else "4"
            o[side + ln] += n * (n - 1) // 2
            o[side + "_fams"] += 1
            if side == "suf":
                o["suf_pairs"] += n * (n - 1) // 2
                for i in range(n):
                    for j in range(i + 1, n):
                        a, b = lab.cv(ws[i][-1]), lab.cv(ws[j][-1])
                        if a and b and a[0] == b[0]:
                            o["suf_sameC"] += 1
                        elif a and b and a[1] == b[1]:
                            o["suf_sameV"] += 1
                        else:
                            o["suf_other"] += 1
    o["suf"] = o["suf3"] + o["suf4"]
    o["pre"] = o["pre3"] + o["pre4"]
    return o


def same_v(x, y):
    a, b = lab.cv(x), lab.cv(y)
    return bool(a and b and a[1] == b[1])


def same_c(x, y):
    a, b = lab.cv(x), lab.cv(y)
    return bool(a and b and a[0] == b[0])


MODES = {"plain": None, "sameV": same_v, "sameC": same_c}


def nonsense2(types, rng, sweeps, ok):
    """The swap of stem_share.nonsense with a number of sweeps and an optional rule on the two signs."""
    words = [list(w) for w in types]
    seen = {tuple(w) for w in words}
    by_len = defaultdict(list)
    for i, w in enumerate(words):
        by_len[len(w)].append(i)
    for _ in range(sweeps * len(words)):
        i = rng.randrange(len(words))
        group = by_len[len(words[i])]
        if len(group) < 2:
            continue
        j = rng.choice(group)
        k = rng.randrange(len(words[i]))
        x, y = words[i][k], words[j][k]
        if i == j or x == y:
            continue
        if ok and not ok(x, y):
            continue
        a, b = list(words[i]), list(words[j])
        a[k], b[k] = y, x
        ta, tb = tuple(a), tuple(b)
        if ta in seen or tb in seen:
            continue
        seen.discard(tuple(words[i]))
        seen.discard(tuple(words[j]))
        seen.update((ta, tb))
        words[i], words[j] = a, b
    return [tuple(w) for w in words]


def job(arg):
    label, types, perms, seed, sweeps, mode = arg
    types = sorted(set(types))
    rng = random.Random(seed)
    real = parts(types)
    null, same = [], 0.0
    for _ in range(perms):
        nt = SS.nonsense(types, rng) if mode == "orig" else nonsense2(types, rng, sweeps, MODES[mode])
        null.append(parts(nt))
        same += sum(a == b for a, b in zip(types, nt)) / max(len(types), 1)
    res = {}
    for k in KEYS:
        xs = [n[k] for n in null]
        mean = sum(xs) / len(xs)
        sd = (sum((x - mean) ** 2 for x in xs) / len(xs)) ** 0.5
        p = (1 + sum(x >= real[k] for x in xs)) / (1 + len(xs))
        res[k] = (real[k], mean, sd, (real[k] - mean) / max(sd, 0.5), p)
    return label, len(types), res, same / perms


def line(label, n, res, keys=("suf", "pre")):
    s = f"{label:40s} n {n:4d}"
    for k in keys:
        r, m, _, z, p = res[k]
        s += f" | {k} {r:3d} vs {m:5.1f} z {z:+5.2f} p {p:.3f}"
    return s


def synlex(seed, n, harmony=0.0):
    """n distinct words from the generator of lab.synthetic; with harmony > 0 a syllable repeats the
    vowel of the syllable before it with that probability. No word is built from another."""
    rng = random.Random(seed)
    sylls = [c + v for c in C.CONSONANTS for v in "AEIOU"]
    rng.shuffle(sylls)
    weights = [1 / (i + 1) ** 0.8 for i in range(len(sylls))]
    lengths, lw = [2, 3, 4, 5, 6], [40, 33, 17, 7, 3]
    lex = set()
    while len(lex) < n:
        w = []
        for _ in range(rng.choices(lengths, lw)[0]):
            s = rng.choices(sylls, weights)[0]
            if w and harmony and rng.random() < harmony:
                pool = [(x, wt) for x, wt in zip(sylls, weights) if x[-1] == w[-1][-1]]
                s = rng.choices([x for x, _ in pool], [wt for _, wt in pool])[0]
            w.append(s)
        lex.add(tuple(w))
    return sorted(lex)


def nelex_lists(d, n, conv):
    by = defaultdict(set)
    with open(Path(d) / "forms.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            seg = row["Segments"]
            if not seg or "_" in seg:
                continue
            sp = S.spell(S.to_phonemes(seg.replace("+", " "), "ipa"), conv)
            if sp and len(sp) >= 2:
                by[row["Language_ID"]].add(sp)
    out = {}
    for k, lang in enumerate(sorted(by)):
        ts = sorted(by[lang])
        if len(ts) >= n:
            out[lang] = random.Random(5000 + k).sample(ts, n)
    return out, len(by)


def summary(name, rows):
    for k in ("suf", "pre"):
        ps = [r[2][k][4] for r in rows]
        zs = [r[2][k][3] for r in rows]
        print(f"   {name:34s} {k}: runs {len(rows):3d}, p<0.05 in {sum(p < 0.05 for p in ps):3d}, "
              f"p<0.01 in {sum(p < 0.01 for p in ps):3d}, median z {statistics.median(zs):+.2f}, "
              f"range {min(zs):+.2f} to {max(zs):+.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nelex-dir", required=True)
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    la = lab.select("la")
    cnt = lab.word_types(la, min_len=2)
    la_types = sorted(cnt)

    def ty(recs, strict=False):
        return sorted(lab.word_types(recs, min_len=2, strict=strict))

    def merged(sign):
        return sign[:-1] if sign in C.EXTRA and sign[:-1] in C.BASIC else sign

    subsets = [
        ("la strict (no dotted reading)", ty(la, strict=True)),
        ("la Haghia Triada only", ty([r for r in la if r["site"] == "Haghia Triada"])),
        ("la without Haghia Triada", ty([r for r in la if r["site"] != "Haghia Triada"])),
        ("la administrative supports", ty([r for r in la if r.get("cls") in ADMIN])),
        ("la other supports", ty([r for r in la if r.get("cls") not in ADMIN])),
        ("la tablets only", ty([r for r in la if r.get("cls") == "tablet"])),
        ("la explore half", ty([r for r in la if r["half"] == "explore"])),
        ("la confirm half", ty([r for r in la if r["half"] == "confirm"])),
        ("la types used 2+ times", sorted(w for w, n in cnt.items() if n >= 2)),
        ("la types used once", sorted(w for w, n in cnt.items() if n == 1)),
        ("la without star signs", [w for w in la_types if not any(s.startswith("*") for s in w)]),
        ("la sign variants merged (RA2=RA ...)", sorted({tuple(merged(s) for s in w) for w in la_types})),
        ("la initial JA read as A", sorted({(("A",) + w[1:]) if w[0] == "JA" else w for w in la_types})),
    ]
    jobs = [("main|la, original null, 1000 lists, seed 1", la_types, 1000, 1, 8, "orig"),
            ("main|la, 40 sweeps instead of 8", la_types, 300, 2, 40, "plain"),
            ("main|la, swaps keep the vowel of each sign", la_types, 500, 3, 24, "sameV"),
            ("main|la, swaps keep the consonant of each sign", la_types, 500, 4, 24, "sameC")]
    jobs += [("sub|" + name, t, 500, 10 + i, 8, "plain") for i, (name, t) in enumerate(subsets)]
    for s in range(1, 41):
        jobs.append((f"mix|mix:{s}", ty(lab.select(f"mix:{s}")), 300, 100 + s, 8, "plain"))
        jobs.append((f"synlex|synlex 584 types seed {s}", synlex(s, 584), 300, 200 + s, 8, "plain"))
    for s in range(1, 21):
        jobs.append((f"syn|syn:{s}", ty(lab.select(f"syn:{s}")), 300, 300 + s, 8, "plain"))
    for s in range(1, 11):
        jobs.append((f"shuf|shuf:{s}", ty(lab.select(f"shuf:{s}")), 300, 400 + s, 8, "plain"))
    for s in range(1, 9):
        jobs.append((f"lb|lb-cut:{s}", ty(lab.select(f"lb-cut:{s}")), 300, 500 + s, 8, "plain"))
    for h in (0.1, 0.2, 0.3, 0.5):
        for s in range(1, 9):
            jobs.append((f"harm{h}|harmony {h} seed {s}", synlex(700 + s, 584, harmony=h), 300, 600 + s, 8, "plain"))
    for conv in ("lb", "cv"):
        lists, n_lang = nelex_lists(a.nelex_dir, 584, conv)
        print(f"NorthEuraLex, spelling {conv}: {len(lists)} of {n_lang} languages have 584+ spelled types of 2+ signs")
        for k, (lang, t) in enumerate(sorted(lists.items())):
            jobs.append((f"nelex-{conv}|{lang}", t, 200, 900 + k, 8, "plain"))
    with Pool(a.procs) as pool:
        out = pool.map(job, jobs, chunksize=1)
    groups = defaultdict(list)
    for label, n, res, same in out:
        g, _, name = label.partition("|")
        groups[g].append((name, n, res, same))
    print("== Linear A, the registered test and tighter nulls")
    for name, n, res, same in groups["main"]:
        print(line(name, n, res))
        print(" " * 12 + line("by stem length", n, res, ("suf3", "suf4", "pre3", "pre4")))
        print(" " * 12 + line("kinds", n, res, ("suf_att", "suf_pairs", "suf_fams", "pre_fams")))
        print(" " * 12 + line("last signs of suffix pairs", n, res, ("suf_sameC", "suf_sameV", "suf_other")))
        print(" " * 12 + line("neighbouring signs", n, res, ("adjV", "adjC")) + f" | types left unchanged by the swap {same:.1%}")
    print("== Linear A subsets (500 lists each)")
    for name, n, res, _ in groups["sub"]:
        print(line(name, n, res))
        print(" " * 12 + line("by stem length", n, res, ("suf3", "suf4", "pre3", "pre4")))
    print("== Linear B cut to Linear A size (300 lists each)")
    for name, n, res, _ in groups["lb"]:
        print(line(name, n, res))
        print(" " * 12 + line("by stem length", n, res, ("suf3", "suf4", "pre3", "pre4")))
    print("== false alarms on text without families")
    for g, name in (("mix", "signs redealt (mix), 787 types"), ("synlex", "synthetic, 584 types"),
                    ("syn", "synthetic as registered (syn)"), ("shuf", "signs shuffled inside words"),
                    ("harm0.1", "vowel harmony 0.1, no families"), ("harm0.2", "vowel harmony 0.2, no families"),
                    ("harm0.3", "vowel harmony 0.3, no families"), ("harm0.5", "vowel harmony 0.5, no families"),
                    ("nelex-lb", "NorthEuraLex lemma lists, lb"), ("nelex-cv", "NorthEuraLex lemma lists, cv"),
                    ("lb", "Linear B cuts")):
        if groups[g]:
            summary(name, groups[g])
    for g in ("harm0.1", "harm0.3", "harm0.5"):
        r = groups[g][0][2]["adjV"]
        print(f"   {g}: same vowel in neighbouring signs {r[0]} vs {r[1]:.1f} under the null (first seed)")
    for conv in ("lb", "cv"):
        zs = sorted(((r[2]["suf"][3], r[2]["pre"][3], r[0]) for r in groups["nelex-" + conv]), reverse=True)
        print(f"   NorthEuraLex {conv}: five highest suffix z " + ", ".join(f"{n} {z:+.1f}/{p:+.1f}" for z, p, n in zs[:5])
              + "; five lowest " + ", ".join(f"{n} {z:+.1f}/{p:+.1f}" for z, p, n in zs[-5:]))
        s4 = [r[2]["suf4"][3] for r in groups["nelex-" + conv]]
        s3 = [r[2]["suf3"][3] for r in groups["nelex-" + conv]]
        print(f"   NorthEuraLex {conv}: median z of two-sign stems {statistics.median(s3):+.2f}, of longer stems {statistics.median(s4):+.2f}")


if __name__ == "__main__":
    main()

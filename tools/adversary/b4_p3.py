"""Adversary batch 4, P3: vessel labels against Semitic vessel words. Is the negative blind, and does a
fair alternative find the effect?

Sections: A chance of each label; B other nulls and statistics; C family-wise p by permutation;
D other gloss classes as decoys; E power with planted vessel words.

Usage: .venv/bin/python -I tools/adversary/b4_p3.py --kaphtor DIR [--perms 2000] [--plants 200] [--seed 4]
"""
import argparse
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab  # noqa: E402
import vessel_names as VN  # noqa: E402

BAR = 0.05 / 8
DECOYS = {
    "animal": r"\b(sheep|goat|ox|cow|bull|calf|dog|horse|donkey|ass|bird|fish|lion|pig|lamb|ram|ewe|deer|snake)s?\b",
    "body": r"\b(hand|foot|head|eye|ear|mouth|heart|arm|leg|tooth|nose|hair|bone|blood|skin|finger|knee|tongue)s?\b",
    "kin and rank": r"\b(father|mother|son|daughter|brother|sister|wife|husband|child|king|queen|slave|servant)s?\b",
    "plant and food": r"\b(tree|wood|grain|barley|wheat|wine|oil|fig|olive|bread|beer|honey|fruit|vine|flour|seed|reed)s?\b",
    "tool and weapon": r"\b(knife|sword|axe|spear|bow|arrow|hammer|plow|plough|sickle|needle|net|rope|staff|weapon|tool)s?\b",
    "textile": r"\b(garment|cloth|wool|linen|robe|cloak|dress|clothing|thread|textile|fabric|tunic)s?\b",
    "building and place": r"\b(house|temple|wall|gate|door|city|town|field|road|river|mountain|well|canal|garden|palace)s?\b",
    "material": r"\b(gold|silver|copper|bronze|iron|tin|lead|stone|clay|salt|metal)s?\b",
    "common verb": r"\bto (go|come|give|take|make|put|say|see|eat|drink|cut|bind|break|build|carry|open|strike|write)\b",
    "sky and time": r"\b(day|night|month|year|time|sun|moon|star|sky|rain|wind|water|fire|earth)s?\b",
}


def labels_of(recs):
    out = []
    for r in recs:
        for t in r["tokens"]:
            if t["t"] == "W" and t.get("label_of") and t["clean"]:
                sk = VN.label_skeleton(t["signs"])
                if sk and len(sk) >= 2:
                    out.append(sk)
    return out


def pvals(labels, entries, perms, rng, matched=False):
    """(n vessel, real, mean, p) for strict and lenient; matched draws null entries of the vessel words' lengths."""
    vessel = {sk for sk, v in entries if v}
    vlen = [len(sk) for sk, v in entries if v]
    pool = [sk for sk, _ in entries]
    by_len = defaultdict(list)
    for sk in pool:
        by_len[len(sk)].append(sk)
    real = VN.score(labels, vessel)
    ge, mean, null = [0, 0], [0.0, 0.0], []
    for _ in range(perms):
        if matched:
            draw = {rng.choice(by_len[n]) for n in vlen}
        else:
            draw = set(rng.sample(pool, len(vlen)))
        sc = VN.score(labels, draw)
        null.append(sc)
        for i in (0, 1):
            ge[i] += sc[i] >= real[i]
            mean[i] += sc[i] / perms
    return len(vlen), real, mean, [(g + 1) / (perms + 1) for g in ge], null


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaphtor", required=True)
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--plants", type=int, default=200)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    recs = lab.select("la")
    labels = labels_of(recs)
    lex = VN.load(a.kaphtor)
    print(f"seed {a.seed}; labels: " + "; ".join("-".join(lb) for lb in labels))

    print("A. per lexicon: skeleton lengths, and the chance that one label is matched by a random draw (strict, 2000 draws)")
    for name, entries in lex.items():
        vl = Counter(len(sk) for sk, v in entries if v)
        al = Counter(len(sk) for sk, _ in entries)
        n = sum(vl.values())
        pool = [sk for sk, _ in entries]
        each = Counter()
        for _ in range(2000):
            draw = set(rng.sample(pool, n))
            for lb in labels:
                each[lb] += lb in draw
        share = lambda c: " ".join(f"{k}:{c[k] / sum(c.values()):.2f}" for k in sorted(c))  # noqa: E731
        print(f"   {name}: vessel words {n}, lengths {share(vl)}; all entries {len(entries)}, lengths {share(al)}")
        print("      chance per label: " + "; ".join(f"{'-'.join(lb)} {each[lb] / 2000:.2f}" for lb in labels))

    print(f"B. other nulls and statistics ({a.perms} draws); bar {BAR}")
    for name, entries in lex.items():
        n, real, mean, p, _ = pvals(labels, entries, a.perms, rng)
        print(f"   {name}: registered null: strict {real[0]} (chance {mean[0]:.2f}, p {p[0]:.4f}), lenient {real[1]} (chance {mean[1]:.2f}, p {p[1]:.4f})")
        n, real, mean, p, _ = pvals(labels, entries, a.perms, rng, matched=True)
        print(f"      null of the same skeleton lengths as the vessel words: strict chance {mean[0]:.2f}, p {p[0]:.4f}; lenient chance {mean[1]:.2f}, p {p[1]:.4f}")
        long = [lb for lb in labels if len(lb) >= 3]
        n, real, mean, p, _ = pvals(long, entries, a.perms, rng)
        print(f"      the {len(long)} labels of 3 consonants only: strict {real[0]} (chance {mean[0]:.2f}, p {p[0]:.4f}), lenient {real[1]} (chance {mean[1]:.2f}, p {p[1]:.4f})")

    print("C. family-wise p of the best of the 8 tests (lexica drawn independently, p of each null draw by rank in its own null)")
    perms = max(a.perms, 5000)
    cols, real_p = [], []
    for name, entries in lex.items():
        n, real, mean, p, null = pvals(labels, entries, perms, rng)
        for i in (0, 1):
            vals = [x[i] for x in null]
            cnt = Counter(vals)
            ge, acc = {}, 0
            for v in sorted(cnt, reverse=True):
                acc += cnt[v]
                ge[v] = acc / perms
            cols.append([ge[v] for v in vals])
            real_p.append(p[i])
    best = min(real_p)
    mins = [min(col[j] for col in cols) for j in range(perms)]
    print(f"   best real p {best:.4f}; share of null rounds whose best p is as small: {(1 + sum(m <= best for m in mins)) / (1 + perms):.4f}")

    print(f"D. other gloss classes as decoys, same labels ({a.perms} draws): strict hits and p, lenient hits and p")
    saved = VN.VESSEL
    rows = defaultdict(dict)
    for cls, pat in [("VESSEL", saved.pattern)] + list(DECOYS.items()):
        VN.VESSEL = re.compile(pat, re.I)
        for name, entries in VN.load(a.kaphtor).items():
            n, real, mean, p, _ = pvals(labels, entries, a.perms, rng)
            rows[name][cls] = (n, real, p)
    VN.VESSEL = saved
    for name in lex:
        print(f"   {name}")
        for cls, (n, real, p) in rows[name].items():
            print(f"      {cls:19s} {n:4d} words: strict {real[0]} p {p[0]:.4f}; lenient {real[1]} p {p[1]:.4f}")
        pv = rows[name]["VESSEL"][2]
        better = sum(1 for cls, (n, real, p) in rows[name].items() if cls != "VESSEL" and min(p) <= min(pv))
        print(f"      decoy classes with a best p at or under the vessel class ({min(pv):.4f}): {better} of {len(DECOYS)}")

    print(f"E. power: k of the 6 labels replaced by skeletons of real vessel words of the lexicon, the rest ordinary Linear A words "
          f"({a.plants} plants, 1000 draws each); share of plants under the bar {BAR} and under 0.05, by the better of the two rules")
    by_len = defaultdict(list)
    for w in sorted(lab.word_types(recs, min_len=2)):
        sk = VN.label_skeleton(w)
        if sk and len(sk) >= 2:
            by_len[len(sk)].append(sk)
    lens = [len(lb) for lb in labels]
    for name, entries in lex.items():
        vsk = defaultdict(list)
        for sk in sorted({sk for sk, v in entries if v}):
            vsk[len(sk)].append(sk)
        print(f"   {name}: vessel skeletons by length {dict((k, len(v)) for k, v in sorted(vsk.items()))}")
        for k in (0, 2, 3, 4, 5, 6):
            under_bar, under_05, strict_mean, done = 0, 0, 0.0, 0
            for _ in range(a.plants):
                slots = rng.sample(range(len(lens)), k)
                fake, ok = [], True
                used = set()
                for i, n in enumerate(lens):
                    if i in slots:
                        cand = [s for s in vsk.get(n, []) if s not in used]
                        if not cand:
                            ok = False
                            break
                        s = rng.choice(cand)
                        used.add(s)
                        fake.append(s)
                    else:
                        fake.append(rng.choice(by_len[n]))
                if not ok:
                    continue
                n_v, real, mean, p, _ = pvals(fake, entries, 1000, rng)
                done += 1
                strict_mean += real[0]
                under_bar += min(p) < BAR
                under_05 += min(p) < 0.05
            if done:
                print(f"      k {k}: plants {done}, mean strict hits {strict_mean / done:.2f}, under the bar {under_bar / done:.2f}, under 0.05 {under_05 / done:.2f}")
            else:
                print(f"      k {k}: not enough vessel skeletons of the label lengths")


if __name__ == "__main__":
    main()

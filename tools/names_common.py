"""Shared matching rules and the fixed Linear B place-name list for the names_ scripts."""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import lab  # noqa: E402

# Cretan toponyms of the Knossos tablets, 3+ signs, base form (after McArthur 1993, from memory)
PLACES = """ko-no-so pa-i-to a-mi-ni-so ku-do-ni-ja tu-ri-so su-ki-ri-ta se-to-i-ja di-ka-ta
u-ta-no ru-ki-to wi-na-to ra-su-to ku-ta-to e-ko-so ti-ri-to pu-na-so a-pa-ta-wa su-ri-mo
si-ja-du-we do-ti-ja da-*22-to *56-ko-we tu-ni-ja"""
# 2-sign toponyms, reported only
PLACES_2 = "da-wo ra-to qa-ra qa-mo e-ra ra-ja"


def parse(s):
    return [tuple(x.upper() for x in w.split("-")) for w in s.split()]


def twins(w, rule="vowel"):
    """Words differing from w only in the final sign: its vowel (rule vowel) or its consonant."""
    last = lab.cv(w[-1])
    if not last:
        return []
    c, v = last
    if rule == "vowel":
        alts = [c + x for x in "AEIOU" if x != v]
    else:
        alts = [x + v for x in C.CONSONANTS if x != c and x + v in C.BASIC]
    return [w[:-1] + (a,) for a in alts]


def lb_types(skip=(), site=None, min_len=3):
    return Counter(w for r, _, w in C.words(C.load("lb"), clean=True, min_len=min_len)
                   if r["id"] not in skip and (site is None or r["site"] == site))


def pval(real, null):
    return (1 + sum(v >= real for v in null)) / (1 + len(null))

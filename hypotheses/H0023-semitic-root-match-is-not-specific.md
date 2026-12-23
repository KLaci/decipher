---
id: H0023
title: The match of Linear A with Semitic roots is no better than its match with any language
date: 2026-12-23
layer: interpretation
track: language affinity
builds_on: [H0002]
status: registered
---

## Claim

A stress test of the claim, made in the kaphtor project and earlier by Gordon, that Linear A sign groups are closer to Semitic roots than chance. The claim here is the opposite one: the consonants of Linear A words match Semitic roots more often than sign-permuted words do, but they match the consonants of unrelated languages just as well, and Linear B does the same.

## Prediction

`tools/lang_match.py --corpus la`, roots statistic:
1. Most lexica, Semitic or not, have z of 2 or more against the relabel null.
2. No Semitic lexicon (akkadian, hebrew, syriac, amarna-canaanite, proto-semitic, aramaic-roots, nelex:heb, nelex:arb) is first of all lexica with a robust z of 3.5 or more.
3. The z of each Semitic lexicon in Linear A lies inside the range the same lexicon reaches for Linear B cuts (+2.0 to +4.3 in three cuts) or below.

## Test

- Script: `tools/lang_match.py`
- Data: as H0021
- Statistic: word types with 3+ consonant signs whose consonant series equal all consonants of a lexicon form
- Null baseline: vowels and consonant series of the corpus signs permuted, 200 times; then the spread over 121 lexica

## Kill condition

A Semitic lexicon is first of all lexica with a robust z of 3.5 or more under both conventions. That would be support for a Semitic reading that my other tests would have to explain.

## Free choices

- All consonants of a form, adjacent doubles merged: 1 option
- Gutturals other than the velar ones are dropped: 1 option
- Minimum of three consonants: 1 option

## Controls

- Linear B cut to Linear A size, three seeds: 89 to 102 of 121 lexica have z of 2 or more, median +3.0 to +3.4. Greek written in Linear B "matches" Akkadian at +2.8 to +4.2, Aramaic roots at +2.0 to +3.8, Proto-Semitic at +2.3 to +2.9.
- Semitic lexica spelled as corpora (Akkadian, Hebrew, Arabic): the other Semitic lexica do not stand out either; ranks 4 to 84. So the statistic cannot find a Semitic language even where there is one, and a pass of this hypothesis does not rule Semitic out. It only removes the root match as evidence.
- Synthetic: 6 of 121 lexica at z of 2 or more, median +0.3.

## Outcome


- 2026-12-24, script at commit c8f121f, relabel null 200 times, 121 lexica (120 after dropping the Greek list built from Linear B).
- Prediction 1 met: 87 of 120 lexica have z of 2 or more against the relabel null (median +2.75) with lexica cut to 800 forms; 91 with whole lexica.
- Prediction 2 met: the first lexica are Burushaski (+5.4), Dutch (+5.4), Latvian (+5.1), Bengali (+5.0), Sakha (+4.9). Semitic ranks: Akkadian 19 (z +4.0), Syriac 20 (+4.0), Hebrew 42 (+3.1), Amarna Canaanite 51 (+2.9), Arabic 67 (+2.6), Modern Hebrew 74 (+2.4), Aramaic roots 90 (+1.9), Proto-Semitic 102 (+1.5). Largest robust z of a Semitic lexicon: +1.07.
- Prediction 3 met: all Semitic z values lie inside or below what Linear B gives for the same lexica (+2.0 to +4.3).
- Kill condition not met. The claim stands: Linear A words do match Semitic roots more often than sign-permuted words, and they match Dutch, Latvian and Bengali better. The root match is no evidence for a Semitic reading. By the control it is no evidence against one either.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS: as a description; it is no evidence for or against Semitic
- Ledger status, 2026-12-24: Probable, a descriptive result with no p value for the comparison
- Post hoc, 2026-12-24: with the Hebrew ch read as a velar (bug found by the adversary, fixed in `tools/lexica.py`) 87 of 120 lexica still have z of 2 or more (median +2.74). Hebrew moves from z +3.06 (rank 42) to +3.39 (rank 33); Akkadian rank 19, Syriac rank 20 as before. Output: `out/posthoc-lang-la-lb.txt`.

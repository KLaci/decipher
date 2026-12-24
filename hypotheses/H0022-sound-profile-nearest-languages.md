---
id: H0022
title: The sound profile of Linear A is nearest to one of the candidate families
date: 2026-12-23
layer: interpretation
track: language affinity
builds_on: [H0002]
status: registered
---

## Claim

Spelled in the same syllabary, the word list of a close relative has the same syllables in the same places. One of the candidate families should then be among the nearest of all lexica.

## Prediction

`tools/lang_match.py --corpus la`, profile distance, conventions `lb` and `cv`: for at least one family the best rank is 4 or better of the vocalised lexica and the distance is 0.22 or less. Families: Semitic (nelex:heb, nelex:arb, hebrew, akkadian, syriac, amarna-canaanite, proto-semitic), Anatolian (luwian, hittite, hittite-1936), Greek (nelex:ell, greek-substrate-words), Hurrian, Hattic.

## Test

- Script: `tools/lang_match.py`
- Data: as H0021
- Statistic: mean Jensen-Shannon distance of the syllable frequencies in first, middle and last position
- Null baseline: the other lexica. For a family of k lexica among n, the chance that its best rank is r or better is 1 - C(n-r, k) / C(n, k); Bonferroni over 5 families

## Kill condition

No family has a best rank of 4 or better with distance 0.22 or less. Then no tested family sounds like Linear A.

## Free choices

- Three positions, sign frequencies: 1 option
- Rank 4 and distance 0.22: read off the controls
- Conventions: 2

## Controls

- Linear B cut to Linear A size, four seeds: the three Greek lexica are ranks 1 to 4 of 119 every time, distance 0.05 to 0.22. Spanish, which is not Greek, is rank 2 or 3 every time. So a pass means "sounds like", never "is related to".
- Finnish as corpus: Karelian, Olonets, Veps are ranks 1 to 3. Latin: Portuguese and Italian are ranks 1 and 2, then Welsh and Sakha.
- Akkadian as corpus: Amarna Canaanite first, no other Semitic lexicon in the top five. The test sees close relatives only.
- Synthetic: best distance 0.30 and 0.36.

## Outcome


- 2026-12-24, script at commit c8f121f, 118 vocalised lexica cut to 800 forms.
- Convention `lb`: Hittite 0.169 (rank 1), Hittite 1936 glossary 0.177 (2), Amarna Canaanite 0.195 (3), Catalan 0.196, Portuguese 0.197, Kannada 0.201, Lezgian 0.207, Albanian 0.213. Convention `cv`: Hittite 0.169, Hittite 1936 0.178, Catalan 0.191, Portuguese 0.193, Amarna Canaanite 0.199.
- Other candidates under `lb`: Luwian rank 9, Modern Hebrew 12, Hebrew 17, Akkadian 20, Hattic 35, Arabic 37, substrate words in Greek 52, Modern Greek 89, Hurrian 101, Proto-Semitic 110.
- Kill condition not met: the Anatolian family has rank 1 with distance under 0.22, and Amarna Canaanite is rank 3 under `lb`.
- The pass is weak. Chance that the best of three lexica is rank 1 of 118: 0.025, and 0.13 after Bonferroni over the five families. The two Hittite lists are one language. The margin over unrelated languages (Catalan, Portuguese, Kannada) is smaller than the margin by which unrelated Spanish beat Modern Greek in the Linear B control.
- Post hoc, `tools/profile_check.py` (output in out/H0022-profile-check-la.txt): Linear A vowels are A 0.42, E 0.14, I 0.24, O 0.03, U 0.17; Hittite in transliteration has A 0.50, E 0.08, I 0.24, O 0.00, U 0.18. The Hittite, Amarna and Akkadian lists come from cuneiform, which writes no O. With O read as U everywhere Hittite stays first (0.152, 0.165), followed by Burushaski 0.169, Amarna Canaanite 0.172, Portuguese 0.172. By vowels alone the nearest are Latvian, Olonets, Veps, Ket, then Hittite. By consonants alone Arabic, Akkadian, Spanish, Modern Greek, Hittite; the same view puts Hittite in the top five for Linear B too, so it says nothing.
- Reading: Linear A sounds like a language with few O and many A, I, U, in open syllables. Hittite as transliterated is such a list. That is a typological statement and no evidence of kinship. Greek, Hurrian and Proto-Semitic are far.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: WEAKENED: fell, the second Hittite list (depends on a spelling bug) and any reading beyond sign frequencies
- Ledger status, 2026-12-24: Open, it passes only its own threshold, not a correction over five families
- Post hoc, 2026-12-24: with the laryngeal of the Hittite, Luwian and Amarna lists kept (bug found by the adversary, fixed in `tools/lexica.py`) the order is unchanged in the registered draw: Hittite 0.173, Hittite 1936 0.187, Amarna Canaanite 0.194, Luwian rank 9. The adversary's ten draws put the second Hittite list at ranks 2 to 8. Output: `out/posthoc-profile-la.txt`.

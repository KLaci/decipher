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


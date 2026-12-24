---
id: H0029
title: The words beside the vessel signs are Semitic vessel names
date: 2026-12-24
layer: interpretation
track: language affinity, vessel names
builds_on: [H0023]
status: registered
---

## Claim

The oldest argument for a Semitic element in Linear A (Gordon) is that the words written beside vessel signs on HT 31 are vessel names known from Semitic languages. Stated as a test: the consonants of the six clean vessel labels of the open split (QA-PA3, SU-PU, KA-RO-PA3, SU-PA3-RA, PA-TA-QE on HT 31, DA-RO-PA on HT 38) match the vessel words of a Semitic lexicon more often than they match the same number of random words of that lexicon. A pass would show loan words for vessels, which travel easily; it would not show the language of the tablets.

## Prediction

`tools/vessel_names.py`: for at least one of four lexica (Akkadian, Hebrew, Syriac, Proto-Semitic roots) the strict or the lenient count has p below 0.00625 (0.05 over 4 lexica and 2 rules).

## Test

- Script: `tools/vessel_names.py`
- Data: vessel labels from the open split; lexica with glosses from the kaphtor data directory (local, outside the tree). Akkadian has 65 entries with a vessel gloss, Hebrew 39, Syriac 16, Proto-Semitic 81
- Statistic: labels whose consonant series equal all consonants of a vessel word (strict), or of a vessel word less its last consonant (lenient)
- Null baseline: as many entries drawn at random from the same lexicon, 10,000 times

## Kill condition

No lexicon under p 0.00625 on either rule. Then the vessel names give no measurable support to the Semitic reading with these lexica.

## Free choices

- PA3 counts as P, the Q series as K: 1 option, the reading most favourable to the Semitic comparisons
- Vessel glosses by a fixed word list in the script: 1 option
- Strict and lenient rule: 2, both registered
- Labels with a damaged sign left out: 1 option

## Controls

- 300 sets of six ordinary Linear A words with the same number of consonants as the labels: p under 0.05 in 0 to 4 percent of sets for every lexicon and rule. The test does not fire on ordinary words.
- There is no positive control with glosses for Linear B, because no Greek lexicon with glosses is at hand. The power of the test is unknown; with six labels it is low.

## Outcome


- 2026-12-24, script at commit 3c84d98, 10,000 draws. Six labels: K-P, S-P, K-R-P, S-P-R, P-T-K, D-R-P.
- Akkadian (62 vessel words): strict 2 of 6 against a chance of 1.5, p 0.48; lenient 3 against 2.6, p 0.57.
- Hebrew (37): strict 2 against 0.4, p 0.048; lenient 3 against 0.9, p 0.043.
- Syriac (9): none.
- Proto-Semitic roots (77): strict 4 of 6 (K-P, S-P, K-R-P, P-T-K) against a chance of 1.9, p 0.058; lenient 4 against 2.5, p 0.16.
- Kill condition met: nothing under 0.00625. Four of the six labels do have a Proto-Semitic vessel root with the same consonants, but two of six is what random roots give, because skeletons of two or three consonants over twelve classes are cheap to match. The uncorrected p values of Hebrew and Proto-Semitic sit at the 0.05 line.
- Reading: the vessel names are neither confirmed nor excluded as Semitic loans. Six labels cannot carry the argument either way.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met
- Post hoc, 2026-12-24: the Hebrew list writes het as ch, which the reader took for the Z series (bug found by the adversary, fixed with `lexica.prep_hebrew` in `tools/vessel_names.py`). Rerun: Hebrew strict 2 (chance 0.63, p 0.118), lenient 3 (chance 1.25, p 0.107); before the fix p 0.048 and 0.043. Akkadian, Syriac and Proto-Semitic unchanged (Proto-Semitic strict 4 of 6, chance 1.91, p 0.058). Output: `out/posthoc-vessel.txt`.
- Adversary verdict, 2026-12-24: STANDS, last sentence weakened (batch 4, P3): a positive was within reach
- Ledger status, 2026-12-24: Dead. The kill condition is met.

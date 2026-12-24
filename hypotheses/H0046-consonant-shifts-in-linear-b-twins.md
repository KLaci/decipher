---
id: H0046
title: Linear A words recur in Linear B with a regular change of consonant series
date: 2026-12-24
layer: interpretation
track: names
builds_on: [H0010, H0031]
status: registered
---

## Claim

Davis 2026 explains the wavering of Linear B spellings in words of Minoan origin by the sounds of Minoan: Linear A t heard as t or d (D03), Linear A d heard as d or l, or as t or s (D05, D06), Linear A z heard as z or k (D10, D11). If so, some Linear A words should recur in Linear B with exactly that change of series: T to D, D to R, D to T, D to S, Z to K.

## Prediction

`tools/series_shift.py --corpus la`: the five named changes together give more Linear A word types of 3+ signs with a Linear B partner than nonsense lists do, p below 0.025, in the exact count or in the twin count (last vowel free).

## Test

- Script: `tools/series_shift.py`
- Data: open split against all Linear B word types of 3+ signs
- Statistic: Linear A types that become a Linear B type when every sign of series X is replaced by the sign of series Y with the same vowel, summed over the five named changes; "twin" also lets the vowel of the last sign differ
- Null baseline: 2,000 nonsense Linear A lists (signs swapped between types of the same length at the same position, all types distinct)
- Also reported: every one of the 132 ordered changes with its family-wise p, as a check whether the named ones stand out among all

## Kill condition

p at or above 0.025 in both counts. With about ten exact matches in all (H0010) the expected yield is small, so a failure says that the corpus cannot show these changes, not that the sounds were otherwise.

## Free choices

- Two counts (exact, twin): Bonferroni 2
- Five named changes, fixed here from the priors file before the run: 1
- Every sign of the series is replaced, not one at a time: 2
- Words of 3+ signs: 1

## Controls

- Linear A with all signs redealt (`mix:1`, 300 lists), run before registration: named changes 1 against 1.7 (exact, p 0.80) and 6 against 10.5 (twin, p 0.93); best of all 132 changes family-wise p 0.55.
- There is no known answer for this test in a solved script: no corpus is held in which a known loan relation runs between two syllabaries.

## Outcome


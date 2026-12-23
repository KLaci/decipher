---
id: H0002
title: The sign grid carried over from Linear B is real inside Linear A (minimal pairs)
date: 2026-12-23
layer: structure
track: sign values
builds_on: []
status: registered
---

## Claim

Signs that share a consonant or a vowel under the Linear B derived values replace each other in otherwise identical Linear A words more often than chance. If so, the consonant series and vowel columns of the grid are real categories of the Linear A script, which is internal evidence that the values carry over.

Packard (1974) argued this way with hand counts. Recognised from the literature; the permutation design and the size-matched Linear B control are ours.

## Prediction

`tools/grid_test.py --corpus la`: statistic A "minimal pairs, all, either" has p below 0.01 under the label-permutation null.

Secondary, reported but not decisive: same consonant alone, same vowel alone, and the split by position.

## Test

- Script: `tools/grid_test.py`, developed on Linear B and synthetic text only
- Data: open split, real sign names (the hypothesis is about the named values), clean word types of 2+ signs
- Statistic: number of minimal pairs (two word types of equal length differing in one position) whose two differing signs lie in the same row or the same column of the grid
- Null baseline: the (consonant, vowel) labels are permuted among the grid signs that occur, 5,000 times

## Kill condition

p at or above 0.05 for the primary statistic. Between 0.01 and 0.05 the hypothesis is Open, not passed.

## Free choices

- Minimum word length 2 (alternative 3): 2 options
- Word types, not tokens: 2 options
- Plain grid signs only; PA3, RA2, TA2, PU2, AU, NWA and the unread signs are left out: 2 options
- Primary statistic "either" (alternatives: same consonant, same vowel): 3 options
- Clean words including dotted readings (alternative: undotted only): 2 options

## Controls

- Linear B cut to Linear A size, three seeds, run before registration: "either" z = +3.8, +3.5, +2.5 (p 0.0005, 0.001, 0.009); same consonant z = +5.3, +4.0, +2.8
- All of Linear B: same consonant z = +11.3, same vowel z = +5.1
- Synthetic grammarless language: z = -1.0, p 0.86

## Outcome


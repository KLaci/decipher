---
id: H0004
title: J signs follow I vowels and W signs follow U vowels
date: 2026-12-23
layer: structure
track: sign values
builds_on: [D15]
status: registered
---

## Claim

In Linear A, as in Linear B, a sign of the J series tends to follow a sign with vowel I, and a sign of the W series a sign with vowel U. This is what glides do, and it is the corpus test attached to D15.

## Prediction

`tools/grid_test.py --corpus la`: statistic C has p below 0.01 under the label-permutation null and under the order null.

## Test

- Script: `tools/grid_test.py`
- Data: open split, real sign names, clean word types of 2+ signs
- Statistic: number of adjacent pairs (vowel I, then J sign) plus (vowel U, then W sign)
- Null baseline: labels permuted among signs (5,000); signs shuffled inside each word (2,000)

## Kill condition

p at or above 0.05 under the label-permutation null.

## Free choices

- I+J and U+W pooled into one count (alternative: tested apart): 2 options
- Types, not tokens: 2 options

## Controls

- Linear B cut to Linear A size, three seeds: z = +7.8, +9.1, +7.7 (label null), +10.8, +10.4, +12.1 (order null)
- Synthetic: z = +1.0, p 0.16

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 5000`: 15 glide pairs against a label-null mean of 22.9 (z = -0.89, p 0.82) and an order-null mean of 16.8 (z = -0.54, p 0.76). Both halves agree (explore 5 against 12.0, confirm 10 against 12.6).
- Kill condition met. Linear A does not write a J sign after an I vowel or a W sign after a U vowel more often than chance. Linear B at the same size shows the effect at z = +8 to +12.
- This kills the corpus test attached to D15, not the claim that the J and W series wrote glides. It does say that the Linear B spelling habit of a glide between vowels was not a Linear A habit, or that the sounds behind J and W behaved as full consonants.
- Ledger status: Dead
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met
- Adversary verdict, 2026-12-24: WEAKENED (batch 3, N1): the I and J half stands, the registered test is blind for U and W
- Ledger status, 2026-12-24: Dead. The kill condition is met; the W half was not tested by a test that can see it.

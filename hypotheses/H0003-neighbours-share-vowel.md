---
id: H0003
title: Neighbouring signs share a vowel more often than chance
date: 2026-12-23
layer: structure
track: sign values
builds_on: [D26]
status: registered
---

## Claim

Inside Linear A words, two adjacent different signs carry the same vowel (under the Linear B derived values) more often than chance. In Linear B this comes from spelling consonant clusters with a copied vowel. In Linear A it would show that the vowel columns of the grid are real, whatever the cause (copied vowels as in D26, or vowel harmony).

## Prediction

`tools/grid_test.py --corpus la`: statistic B "same vowel" has p below 0.01 under the label-permutation null and under the order null.

## Test

- Script: `tools/grid_test.py`
- Data: open split, real sign names, clean word types of 2+ signs
- Statistic: number of adjacent pairs of different grid signs with the same vowel
- Null baseline: (1) labels permuted among signs, 5,000 times; (2) signs shuffled inside each word, 2,000 times

## Kill condition

p at or above 0.05 under the label-permutation null.

## Free choices

- Types, not tokens: 2 options
- Identical neighbours (reduplication) excluded: 2 options
- Minimum word length 2: 2 options

## Controls

- Linear B cut to Linear A size, three seeds: z = +5.3, +4.9, +4.3 under the label null, +5.1, +3.7, +3.9 under the order null
- Synthetic: z = +0.3

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 5000`: 1,030 neighbour pairs. Same vowel 262. Label-permutation null: mean 204.3, z = +3.19, p 0.0020. Order null: mean 262.3, z = -0.04, p 0.55.
- Halves, label null: explore z = +2.51, p 0.0098; confirm z = +3.09, p 0.0030. Order null: no effect in either half.
- The prediction asked for both nulls and only the first is met. The kill condition (label null) is not met.
- Reading: words tend to be built from signs of one vowel column, but neighbours share a vowel no more often than two signs anywhere in the same word. So there is no sign of the copied-vowel spelling that Linear B uses for clusters, and the excess under the label null may come from the weight of the A column alone. Linear B at this size passes both nulls (z +3.7 to +5.1 under the order null).
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: KILL: the whole result, an artefact of unequal sign frequencies
- Ledger status, 2026-12-24: Dead, the registered null is passed by shuffled text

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


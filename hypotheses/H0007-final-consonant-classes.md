---
id: H0007
title: N, R, S, T consonants are over-represented at the word end
date: 2026-12-23
layer: structure
track: morphology
builds_on: [D22]
status: registered
---

## Claim

Corpus test of the consonant half of D22: signs of the N, R, S and T series are more frequent in final position than their overall frequency predicts.

## Prediction

`tools/affix_stats.py --corpus la`: statistic 3a has p below 0.01. Statistic 3b (E and O vowels in final position) is the vowel half and is reported with it.

## Test

- Script: `tools/affix_stats.py`, part 3
- Data: open split, real sign names, clean word types of 3+ signs
- Statistic: number of N, R, S, T signs in final position
- Null baseline: signs shuffled inside each word, 2,000 times

## Kill condition

p at or above 0.05 for 3a.

## Free choices

- The four consonants pooled as the prior lists them: 1 option
- Words of 3+ signs: 3 options

## Controls

- Linear B cut to Linear A size: z = -0.4, -0.6 (Greek does not show it)
- Synthetic: z = -0.3

## Outcome


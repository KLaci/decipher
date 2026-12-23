---
id: H0006
title: E and O signs pile up in the last two syllables
date: 2026-12-23
layer: structure
track: phonology
builds_on: [D19]
status: registered
---

## Claim

Corpus test of D19: signs with the vowels E and O are more frequent in the last two positions of a word than elsewhere.

## Prediction

`tools/affix_stats.py --corpus la`: statistic 2 has p below 0.01.

## Test

- Script: `tools/affix_stats.py`, part 2
- Data: open split, real sign names, clean word types of 3+ signs
- Statistic: number of E and O signs standing in the last two positions
- Null baseline: signs shuffled inside each word, 2,000 times

## Kill condition

p at or above 0.05.

## Free choices

- Last two positions pooled, E and O pooled, as the prior states it: 1 option each
- Words of 3+ signs (alternative 2+ or 4+): 3 options

## Controls

- Linear B cut to Linear A size: z = +6.1, +4.4. Greek shows the same pattern for a different reason (its endings are rich in o and e), so a pass supports the distribution and not the history that D19 tells about it.
- Synthetic: z = +0.8

## Outcome


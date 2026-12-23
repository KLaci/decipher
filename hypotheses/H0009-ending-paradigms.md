---
id: H0009
title: Linear A endings alternate in recurring pairs
date: 2026-12-23
layer: structure
track: morphology
builds_on: []
status: registered
---

## Claim

Linear A words show inflection in Kober's sense: the same pairs of final signs alternate on several different stems, more often than the frequencies of the final signs alone would produce.

## Prediction

`tools/affix_stats.py --corpus la`, part 5: statistic 5b (weighted recurrence of ending pairs) has p below 0.01.

## Test

- Script: `tools/affix_stats.py`, part 5
- Data: open split, real sign names (the test does not use them), clean word types of 3+ signs
- Statistic: sum over ending pairs of n(n-1)/2, where n is the number of stems on which the pair alternates
- Null baseline: endings redealt among the stems that carry more than one ending, 2,000 times

## Kill condition

p at or above 0.05.

## Free choices

- Stem = word minus its last sign (alternative: minus the last two): 2 options
- 5b weighted (alternative 5a, count of pairs on 2+ stems): 2 options

## Controls

- Linear B cut to Linear A size, two seeds: 5b p = 0.004 and 0.002 (JA/JO, NA/NO, RA/RO, ZA/ZO)
- Synthetic: p = 0.28

## Outcome


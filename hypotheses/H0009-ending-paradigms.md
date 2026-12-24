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

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: 29 stems carry 2+ endings, giving 35 ending pairs. None of the pairs recurs on a second stem: 5b = 0 against a redealt mean of 0.7, p 1.0.
- Kill condition met. Linear B at the same size shows 3 or 4 recurring pairs (JA/JO, NA/NO, RA/RO) with p 0.004 and 0.002. Kober's kind of evidence for inflection is not in the Linear A open split.
- This does not show that Minoan had no inflection. It shows that the proof which worked for Linear B at this corpus size does not work here.
- Ledger status: Dead
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met
- Adversary verdict, 2026-12-24: WEAKENED (batch 3, N2): the count stands, the test has low power on Linear B
- Ledger status, 2026-12-24: Dead. The kill condition is met, which does not show that there were no endings.

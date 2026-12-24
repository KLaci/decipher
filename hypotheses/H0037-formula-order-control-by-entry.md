---
id: H0037
title: The formula-order test recovers the Linear B land-tenure formula when the unit is the entry
date: 2026-12-24
layer: structure
track: formula
builds_on: [H0024, H0036]
status: registered
---

## Claim

H0036 failed because its unit was the whole tablet, which repeats the formula in every entry. With one entry as the unit (the words leading up to a quantity), the method of H0024 detects the fixed order of the Linear B land-tenure formula at the sample size of the Linear A test. This is the second attempt at this control, and the ledger should count it as such.

## Prediction

`tools/formula_control.py --unit entry`, same six slot words as H0036:

1. On the test half, in 200 samples of about 16 slot pairs, p is below 0.05 in at least 70 percent of the samples.
2. With `--shuffled`, p is below 0.05 in at most 10 percent of the samples.

The learned order is reported. No prediction is made about it: the order I wrote down from memory for H0036 was wrong.

## Test

- Script: `tools/formula_control.py --unit entry`, statistic of `tools/formula.py`
- Data: all of Linear B, split in two by hash of the document id, entries from `corpus.entries`. No Linear A.
- Statistic: slot pairs in the learned order among entries with two or more different slots
- Null baseline: the words of each entry in random order, 2,000 times per sample

## Kill condition

Fewer than 50 percent of the samples reach p below 0.05, or the shuffled control exceeds 10 percent.

## Free choices

- Unit: entry. The document was tried in H0036 and failed: 2 options, both now used.
- The formula and its six words: 1, unchanged from H0036
- Sample size by slot pairs (16): 1
- Thresholds: prediction lowered from 80 percent (H0036) to 70 percent before this run; the kill line is unchanged at 50 percent.

## Controls

- This test is the Linear B control of H0024.
- Shuffled text: prediction 2.

## Outcome


---
id: H0036
title: The formula-order test recovers a known formula in Linear B at the Linear A sample size
date: 2026-12-24
layer: structure
track: formula
builds_on: [H0024]
status: registered
---

## Claim

The method of H0024 (slots defined on one half of the data, their order tested on the other half against shuffled word order) detects a fixed word order that is known to exist, at the sample size of the Linear A test. The ledger held H0024 at Open for want of such a control.

## Prediction

`tools/formula_control.py`, with the six words of the Linear B land-tenure formula as slots (O-NA-TO, KE-KE-ME-NA, KO-TO-NA, PA-RO, DA-MO, PE-MO):

1. The order learned on one half of the Linear B documents is the order of the formula in the handbooks, the six words as listed.
2. On the other half, in 200 samples of about 16 slot pairs (the size of the Linear A confirm test), p is below 0.05 in at least 80 percent of the samples.
3. With `--shuffled` (word order shuffled inside every document first) p is below 0.05 in at most 10 percent of the samples.

## Test

- Script: `tools/formula_control.py`, which uses the statistic of `tools/formula.py`
- Data: all of Linear B, split in two by hash of the document id. No Linear A.
- Statistic: slot pairs in the learned order among documents with two or more different slots
- Null baseline: the words of each document in random order, 2,000 times per sample

## Kill condition

Fewer than 50 percent of the samples reach p below 0.05, or the shuffled control exceeds 10 percent.

## Free choices

- The formula and its six words, chosen from the handbooks before any run: 1
- How the order is learned (mean relative position of each word in the learning half): 1
- Sample size: by slot pairs (16, as in the Linear A confirm half): 1; by documents (5) would be the alternative

## Controls

- This test is the Linear B control of H0024.
- Shuffled text: prediction 3.

## Outcome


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

- 2026-12-24, script at commit b6a5fa3. Outputs: `out/H0037-formula-control-entry.txt`, `out/H0037-formula-control-entry-shuffled.txt`.
- Learned order: KE-KE-ME-NA < PA-RO < O-NA-TO < KO-TO-NA < DA-MO < PE-MO, the same as in H0036.
- Test half: 147 entries with two or more slots, 745 of 1,017 slot pairs in the learned order (73 percent), p 0.0005 (the floor of 2,000 shuffles).
- Samples of about 16 pairs (median 3 entries, 19 pairs): p below 0.05 in 55 percent, below 0.01 in 4 percent. Prediction 1 (70 percent) is not met. The kill line (50 percent) is not crossed.
- Shuffled control: p below 0.05 in 4 percent of samples. Prediction 2 met.
- Result: at the sample size of the Linear A test the method finds this known formula in about half of the samples and raises a false alarm in 4 percent. The Linear B formula is looser than the Linear A one: 73 percent of its pairs keep the order and no sample had every pair in order, where Linear A has 16 of 16 and 37 of 37.
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q6): 55 percent is one draw from 18 to 96 percent over 12 splits
- Ledger status, 2026-12-24: Dead. The 70 percent prediction failed and the figure measures the learner.

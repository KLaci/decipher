---
id: H0051
title: The formula-order test still recovers the Linear B formula when the learning set is cut to Linear A size
date: 2026-12-24
layer: structure
track: controls
builds_on: [H0024, H0050]
status: registered
---

## Claim

H0050 recovered the Linear B land-tenure formula in samples of 16 slot pairs, but it learned the order from half of all Linear B (170 to 279 entries). The Linear A order came from 21 slot pairs. The ledger keeps H0024 capped until the learning side is cut to size as well. If the method is sound at Linear A size, an order learned from about 21 slot pairs still finds the formula in a test sample of about 16.

## Prediction

`tools/formula_control.py --unit entry --learner pairwise --learn-pairs 21 --salt formula-control-v<k>:` for k = 25 to 36 (twelve splits not used before): p below 0.05 in at least 70 percent of the samples in at least 9 of the 12 splits.

What was seen before registration: one run of the new option on split v1 (83 percent), to see that the script works.

## Test

- Script: `tools/formula_control.py` (option `--learn-pairs` added today; without it the script is unchanged)
- Data: all of Linear B; six formula words fixed in the script since H0036
- For every sample: entries of the learning half are drawn until they hold 21 slot pairs, the order is learned from them pair by pair, slots not seen there are left out, and entries of the test half are drawn until they hold 16 slot pairs of the learned slots
- Statistic and null: those of `tools/formula.py`: slot pairs in the learned order, against the words of each entry in random order
- 200 samples a split, 1,000 shuffles a sample

## Kill condition

The median over the 12 splits is below 50 percent. Then the method is not shown to work at Linear A size and H0024 keeps its cap.

## Free choices

- 21 learning pairs and 16 test pairs, the sizes of the Linear A test: 1
- Slots not seen in the learning set are dropped: 1
- Twelve fresh splits, named here: 1

## Controls

- Shuffled words inside each entry, splits v25 to v27: reported as a check of the script.
- No synthetic or decoy run: a synthetic text has no formula words, and any six frequent words of a real administrative text keep some order, so neither would be a clean negative. The negative here is the shuffle.

## Outcome

- 2026-12-24, script at commit 16e8a1a. Outputs: `out/H0051/`.
- Splits v25 to v36, order learned anew for every sample from about 21 slot pairs (median 3 to 6 entries; all six slots seen in 96 to 100 percent of the learning sets): p below 0.05 in 80, 84, 84, 84, 85, 86, 86, 88, 89, 90, 93 and 93 percent of the samples, below 0.01 in 74 to 85 percent. 12 of 12 splits are at or above 70 percent; the median is 86 percent.
- Prediction met. Kill condition not met.
- Shuffled words, splits v25 to v27: p below 0.05 in 6, 5 and 2 percent of the samples.
- Result: with the learning set and the test sample both cut to the size of the Linear A test, the formula-order test finds the known formula in four samples of five or more.
- Adversary verdict, 2026-12-24: batch 6, R2: WEAKENED, as for H0050. The sizes are lower bounds (30.9 learning pairs and 25.2 test pairs on average); with never more than 21 and 16 the median is 90 percent.
- Ledger status, 2026-12-24: Probable. Reproduced on splits v25, v30, v36 and shuffled v25.
- Note on the command, 2026-12-24 (found by the statistician): the runs used `--perms 1000`, as the Test section says. The command line in the Prediction omits the option and the script default is 2,000.

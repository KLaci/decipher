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


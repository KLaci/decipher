---
id: H0050
title: With the slot order learned pair by pair, the formula-order test recovers the Linear B land-tenure formula
date: 2026-12-24
layer: structure
track: controls
builds_on: [H0024, H0036, H0037]
status: registered
---

## Claim

This is the third attempt at a known-answer control for the formula-order test, and it is stated as such. H0036 failed on the unit (whole tablet). H0037 changed the unit to the entry and found the formula in 55 percent of samples. The adversary (batch 5) then showed that the 55 percent measures the way the order was learned: the mean relative position of a word returns six different orders over twelve splits, while the majority of pairwise orders returns one order on six of six splits and finds the formula in 76 to 99 percent of samples. The Linear A test (H0024) took its order from the inscriptions of one half in which the slots stand together, which is a pairwise reading. So the pairwise learner is the fair copy of the method, and with it the control should pass on splits that nobody has run.

## Prediction

`tools/formula_control.py --unit entry --learner pairwise --salt formula-control-v<k>:` for k = 13 to 24 (twelve splits not used by me or by the adversary), samples of about 16 slot pairs: p below 0.05 in at least 70 percent of the samples in at least 10 of the 12 splits.

What was seen before registration: the adversary's figures for splits v1 to v6, and my own run of split v1 with the new option, which gives the adversary's 99 percent.

## Test

- Script: `tools/formula_control.py` (options `--learner` and `--salt` added today; defaults unchanged)
- Data: all of Linear B; six formula words fixed in the script since H0036
- Statistic and null: those of `tools/formula.py`, unchanged: slot pairs in the learned order, against the words of each unit in random order
- 200 samples a split, 1,000 shuffles a sample

## Kill condition

Fewer than 8 of the 12 splits reach 70 percent. Then the formula-order test has no known-answer control and H0024 keeps its cap.

## Free choices

- Learner (pairwise majority, ties by net count): fixed here after the adversary's report, 1
- Unit (entry): as in H0037, 1
- Twelve fresh splits, named here: 1

## Controls

- Shuffled words inside each unit, splits v13 to v15: reported. The adversary notes that this is the null of the test itself and cannot fail, so it is a check of the script and not evidence.
- What this control cannot show: the Linear B formula is administrative and its words were picked by me from memory of the texts, where the Linear A slots were defined on one half of the data.

## Outcome


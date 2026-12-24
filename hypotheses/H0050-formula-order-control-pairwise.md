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

- 2026-12-24, script at commit 747610b. Outputs: `out/H0050/`.
- Splits v13 to v24: the learned order is the same on all twelve, O-NA-TO, KE-KE-ME-NA, KO-TO-NA, PA-RO, DA-MO, PE-MO. On the test halves 85 to 97 percent of the slot pairs stand in that order (564 of 641 up to 661 of 681), p 0.001 (the floor) on every split.
- Samples of about 16 slot pairs: p below 0.05 in 84 to 100 percent of the samples (84, 84, 85, 88, 88, 90, 90, 95, 97, 98, 98, 100; 12 of 12 splits at or above 70 percent), below 0.01 in 78 to 98 percent. Every pair of a sample in order in 53 to 78 percent of the samples.
- Prediction met. Kill condition not met.
- Shuffled words, splits v13 to v15: p below 0.05 in 4, 4 and 2 percent of the samples.
- Result: at the sample size of the Linear A test, the formula-order test with a pairwise order finds a known formula of a solved script in more than eight samples of ten and raises a false alarm in about one of thirty. This is the third attempt, with the learner changed after the adversary's report and the unit changed after H0036; the twelve splits are fresh.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open. The prediction is met and reproduced, but no adversary has reviewed it.

- Correction, 2026-12-24 (found by the statistician): the shares of slot pairs in the learned order run from 791 of 926 (85 percent, split v13) to 661 of 681 (97 percent, split v23); 564 of 641, quoted above as the low end, is 88 percent.
- Adversary verdict, 2026-12-24: batch 6, R2: WEAKENED. The recovery stands with entries as units; it fails with whole texts and is passed by any recurring words. This replaces 'not reviewed' above.
- Ledger status, 2026-12-24: Probable (was Open), as a recovery with entries as units of an order of recurring words.
- Note on the command, 2026-12-24 (found by the statistician): the runs used `--perms 1000`, as the Test section says. The command line in the Prediction omits the option and the script default is 2,000. The adversary reproduced the twelve figures with `--perms 1000`.
- Correction, 2026-12-24: the adversary's second pass on batch 6 changed "any recurring words" to "nearly any": 13 of 13 series or groups outside the Pylos E series pass, inside it Es stands at 47 percent and Ea at 58 from 21 learning pairs, and 5 of 36 random sets of frequent words fail. No status changes.

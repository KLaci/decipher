---
id: H0020
title: Sign values can be predicted from distribution, and so can the unread signs
date: 2026-12-23
layer: structure
track: unknown sign values
builds_on: [H0002]
status: registered
---

## Claim

A sign's consonant series, and perhaps its vowel, can be predicted above chance from the signs it stands next to, shares words with and alternates with, using the Linear B derived values of the other signs. If that holds for the known signs, the same model gives calibrated guesses for signs without a Linear B twin (*301, *118, *188, *306, *21F and others).

## Prediction

`tools/sign_predict.py --corpus la`: leave-one-out top-1 accuracy for the consonant is above the permuted-label null with p below 0.05. The same for the vowel is reported and expected to be weaker.

Only if the consonant test passes are the predictions for unread signs reported as guesses, each with the leave-one-out accuracy as its ceiling of trust. The signs PA3, RA2, TA2, PU2 and AU, whose Linear B values are known but which were kept out of training, serve as a second check: the model should put PA3 and PU2 in the P series, RA2 in the R series and TA2 in the T series.

## Test

- Script: `tools/sign_predict.py`, developed on Linear B only
- Data: open split, real sign names, clean word types of 2+ signs, signs with 5+ uses
- Statistic: leave-one-out top-1 accuracy, separately for consonant (13 classes) and vowel (5 classes)
- Null baseline: grid labels permuted among the signs, whole leave-one-out repeated, 200 times

## Kill condition

Consonant top-1 accuracy not above the null at p below 0.05. In that case no value is proposed for any unread sign, and the entry reads "cannot be determined from this corpus by this method".

## Free choices

- Six relations used together (alternative subsets; on Linear B cuts the two neighbour relations alone do as well as all six, alternations alone do nothing): 7 subsets looked at on Linear B, the full set registered
- Naive Bayes with add-half smoothing: 1 option
- Minimum 5 uses: 2 options
- Types, not tokens: 2 options

## Controls

- All of Linear B: consonant top-1 0.39 (null 0.07), vowel top-1 0.44 (null 0.21). Out-of-grid signs: RA2, RO2, RA3 go to R, PU2 and *56 to P, A2 and A3 to the pure vowels; TA2 gets S ahead of T; NWA, PTE and AU are wrong.
- Linear B cut to Linear A size, eight seeds: consonant top-1 mean 0.32 (range 0.18 to 0.47, null about 0.065, p at the floor in the three seeds run with a null); vowel top-1 mean 0.31 (range 0.23 to 0.39, null about 0.195, p between 0.06 and 0.32). So at this size the consonant series can be recovered in Linear B about one time in three, and the vowel hardly at all.
- Synthetic: consonant 0.04 (null 0.065), vowel 0.23 (null 0.19)

## Outcome


- 2026-12-23, script at commit 288bfeb, `--corpus la --perms 200`: 584 word types, 49 grid signs.
- Consonant, leave one out: top-1 0.163 (8 of 49 signs) against a permuted-label mean of 0.057, p 0.015; top-2 0.286 against 0.114, p 0.010. Vowel: top-1 0.163 against 0.194, p 0.69. Nothing for the vowel.
- The kill condition is not met, but the pass is thin: one consonant series in six is recovered, half the rate Linear B gives at the same size.
- Second check, signs with a known value that were kept out of training: PA3 is put in the Z series, RA2 in S, TA2 in J, PU2 in K. All four are wrong.
- Model guesses for the unread signs, for the record only: *301 D series, *21F K series, *118 K series, *306 N series. With a measured hit rate of one in six and four misses out of four on the outside check, these are not proposals. The entry for the unread signs is "cannot be determined from this corpus by this method".
- What the pass does add: the consonant series of the grid can be partly recovered from Linear A distribution alone, a second line of support for H0002.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open, p does not survive correction and no adversary has seen it
- Adversary verdict, 2026-12-24: STANDS for the negative (batch 3, N3); the 8 of 49 is weaker than stated
- Ledger status, 2026-12-24: Open. No value for an unread sign, and the weak positive fails the correction.

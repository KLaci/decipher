---
id: H0007
title: N, R, S, T consonants are over-represented at the word end
date: 2026-12-23
layer: structure
track: morphology
builds_on: [D22]
status: registered
---

## Claim

Corpus test of the consonant half of D22: signs of the N, R, S and T series are more frequent in final position than their overall frequency predicts.

## Prediction

`tools/affix_stats.py --corpus la`: statistic 3a has p below 0.01. Statistic 3b (E and O vowels in final position) is the vowel half and is reported with it.

## Test

- Script: `tools/affix_stats.py`, part 3
- Data: open split, real sign names, clean word types of 3+ signs
- Statistic: number of N, R, S, T signs in final position
- Null baseline: signs shuffled inside each word, 2,000 times

## Kill condition

p at or above 0.05 for 3a.

## Free choices

- The four consonants pooled as the prior lists them: 1 option
- Words of 3+ signs: 3 options

## Controls

- Linear B cut to Linear A size: z = -0.4, -0.6 (Greek does not show it)
- Synthetic: z = -0.3

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: 217 N, R, S, T signs in final position against a shuffled mean of 165.3, z = +5.92, p 0.0005. Vowel half: 111 E and O signs in final position against 62.0, z = +7.95.
- Prediction met. Linear B at this size does not show the consonant effect (z -0.4 and -0.6), so it is a property of Linear A and not of the script family.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: WEAKENED: fell, the S series and the claim as one about consonant series; the pooled count stands
- Ledger status, 2026-12-24: Probable, adversary WEAKENED caps it
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0005): size 18 new types of 3+ signs with NE, RE or TE, count 13 against 5.97 expected, p 0.0005. It counts partly the same words as H0005 (RE and TE) and H0006: three readings of one finding, not three confirmations. Status after: Probable.

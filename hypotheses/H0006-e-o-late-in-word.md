---
id: H0006
title: E and O signs pile up in the last two syllables
date: 2026-12-23
layer: structure
track: phonology
builds_on: [D19]
status: registered
---

## Claim

Corpus test of D19: signs with the vowels E and O are more frequent in the last two positions of a word than elsewhere.

## Prediction

`tools/affix_stats.py --corpus la`: statistic 2 has p below 0.01.

## Test

- Script: `tools/affix_stats.py`, part 2
- Data: open split, real sign names, clean word types of 3+ signs
- Statistic: number of E and O signs standing in the last two positions
- Null baseline: signs shuffled inside each word, 2,000 times

## Kill condition

p at or above 0.05.

## Free choices

- Last two positions pooled, E and O pooled, as the prior states it: 1 option each
- Words of 3+ signs (alternative 2+ or 4+): 3 options

## Controls

- Linear B cut to Linear A size: z = +6.1, +4.4. Greek shows the same pattern for a different reason (its endings are rich in o and e), so a pass supports the distribution and not the history that D19 tells about it.
- Synthetic: z = +0.8

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: 163 E and O signs in the last two positions against a shuffled mean of 124.1, z = +5.83, p 0.0005.
- Prediction met. The distribution D19 describes is there. Linear B at this size shows it as well (z +4.4 to +6.1), so the test cannot tell the history D19 proposes (late vowels from contraction) from plain suffix vowels.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: WEAKENED: fell, O and the penultimate position; only E-vowel signs in final position stand
- Ledger status, 2026-12-24: Probable, adversary WEAKENED caps it
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0002): size 32 new types of 3+ signs with an E-vowel sign, count 21 against 11.20 expected, p 0.0002. It counts partly the same words as H0005 (RE and TE) and H0007: three readings of one finding, not three confirmations. Status after: Probable.

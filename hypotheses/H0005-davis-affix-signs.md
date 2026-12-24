---
id: H0005
title: The affix signs of Davis come out as the top positional outliers
date: 2026-12-23
layer: structure
track: morphology
builds_on: [D23]
status: registered
---

## Claim

Replication of D23 with a simpler statistic. In words of three or more signs, A is the leading word-initial outlier, and RE, RO, TE are among the leading word-final outliers. I (initial) and TI (final) were added by Davis from earlier scholarship and are reported without being required.

## Prediction

`tools/affix_stats.py --corpus la`: A ranks first or second in the word-initial table with p below 0.01. At least two of RE, RO, TE rank in the top six of the word-final table with p below 0.05 each.

## Test

- Script: `tools/affix_stats.py`, part 1
- Data: open split, real sign names, clean word types of 3+ signs, signs with 5+ uses
- Statistic: z of the count of a sign in first (last) position against the within-word shuffle
- Null baseline: signs shuffled inside each word, 2,000 times

## Kill condition

A is not in the top three initial signs, or fewer than two of RE, RO, TE are in the top six final signs.

## Free choices

- Our z against a shuffle instead of the Packard deviation index with its iterated correction: 2 options
- Word types of 3+ signs, as in the book (alternative 2+): 2 options
- Types counted once (the book does not say): 2 options
- Thresholds top 2 or 3 and top 6: chosen before the run

## Controls

- Linear B cut to Linear A size, two seeds: initial A, E, O; final JO, JA, RO or QE, NO. Real Greek endings come out at the end. The initial vowels come out for a reason of spelling, not grammar: a pure vowel sign can hardly stand anywhere else. A pass for initial A in Linear A therefore does not show that A is a prefix.
- Synthetic: no sign beyond z = +3.2 among 84 sign-position cells

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: 390 word types of 3+ signs, 56 signs with 5+ uses.
- Initial: A first, 68 of 79 uses, shuffled mean 20.6, z = +12.4, p 0.0005. Then I (z = +3.44), O (+3.44), *306 (+3.34), QA (+2.99).
- Final: RE first (27 of 44, z = +5.10), TE second (23 of 41, z = +4.57), NE third (13 of 19, z = +4.45), NA (+3.27), ME (+3.01), SE (+2.76), RO seventh (11 of 19, z = +2.53, p 0.012). TI ranks twelfth.
- Prediction met: A first, and RE and TE in the top six. RO misses the top six by one rank. Of the two signs Davis added from earlier scholarship, I comes out second at the start and TI does not come out at the end. NE is as strong as TE and is not among the six.
- The caution in the Controls section stands: initial A is what a pure vowel sign does in any CV script.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS
- Ledger status, 2026-12-24: Probable, one listed choice combination (tokens, 2+ signs) meets the kill condition and half the prediction is a property of the script
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): both halves PASS, passed on the locked documents (uncorrected). A first: size 11 new types of 3+ signs with A, count 10 against 3.08 expected, p 1.9e-05. RE or TE last: size 15 new types, count 11 against 4.88, p 0.0009. It counts partly the same words as H0006 and H0007: three readings of one finding, not three confirmations. RO is not part of the scored claim. Status after: Probable.

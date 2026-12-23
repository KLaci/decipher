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


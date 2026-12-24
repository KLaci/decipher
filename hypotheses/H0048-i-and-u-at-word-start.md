---
id: H0048
title: The signs I and U stand first in new words more often than other signs
date: 2026-12-24
layer: interpretation
track: sign grid
builds_on: [H0045]
status: registered
---

## Claim

H0045 failed its bar for the vowel signs other than A, because E is too rare to count. In the open split U stands first in 19 of its 32 uses and I in 31 of 62, ranks 2 and 7 of 45 signs, where the mean share is 0.28. This was seen in the data and is not evidence yet. If I and U are plain vowel signs in a language with many words that begin with i and u, new words will show the same.

## Prediction

In word types of 2+ signs that do not occur in the open split: the uses of I and U taken together are in first position more often than the uses of all other signs except A, one-sided hypergeometric p below 0.05.

## Test

- Script: to be written against `tools/vowel_signs.py`, which holds the count
- Data: the locked documents. Not available to the agent that wrote this file.
- Statistic: first uses of I and U among all their uses in new word types
- Null baseline: hypergeometric, with the first-use share of all other signs except A as base rate

## Kill condition

p at or above 0.05 with 15 or more uses of I and U. With fewer uses the lead stays open without a verdict.

## Free choices

- I and U pooled: 1
- A left out of the base rate, because it is known to stand first: 1
- Only types absent from the open split: 1

## Controls

- Linear B cut to Linear A size, five seeds: I ranks 14 to 28 and U ranks 29 to 39 of about 50 signs, so the pattern is not a property of the script.
- Shuffled and redealt Linear A: nothing (H0045).

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open. Not run; needs unseen text.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents before correction (p 0.0337, Holm p 0.2693): size 19 uses of I and U in new types, count 10 against 5.82 expected. Status after: Open.

---
id: H0044
title: A W sign follows a U-vowel sign more often than other signs do
date: 2026-12-24
layer: structure
track: sign grid
builds_on: [H0004]
status: registered
---

## Claim

H0004 found no Linear B style glide spelling. The adversary showed that its test could not see the U and W half even in Linear B, and that in the open split 6 of the 13 W signs with a grid sign before them follow a U-vowel sign, where 18 percent of other signs do (p 0.018, seen in the data, 0.04 to 0.16 under other nulls). If Linear A wrote a glide after U, unseen text will show the same.

## Prediction

In word types that do not occur in the open split: among W-series signs with a plain grid sign before them inside a clean word, the share that follow a U-vowel sign is above the share for all other grid signs in the same position, hypergeometric p below 0.05.

## Test

- Script: to be written against `tools/adversary/b3_n1.py`, which holds the count
- Data: the locked documents. Not available to the agent that wrote this file.
- Statistic: W signs after a U-vowel sign, against all W signs with a grid sign before them
- Null baseline: hypergeometric, with the share of other signs after a U-vowel sign as base rate

## Kill condition

p at or above 0.05. The locked fifth should hold about three such W signs, so the test is unlikely to decide; a result on fewer than five W signs is reported without a verdict.

## Free choices

- Word types, not tokens: 2
- Only types absent from the open split: 1

## Controls

- Linear B: a W sign follows a U-vowel sign 13 to 14 percent of the time against a base of 8 percent (adversary batch 3).

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open. Not run; needs unseen text.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 4 W signs with a grid sign before them, count 1 against 0.68 expected, p 0.5290, Holm p 1.0000; a verdict needs 5 W signs. Status after: Open.

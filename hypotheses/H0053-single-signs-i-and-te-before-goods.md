---
id: H0053
title: Among single signs written alone, I and TE stand before goods signs
date: 2026-12-24
layer: structure
track: accounting
builds_on: [H0049]
status: registered
---

## Claim

The adversary of H0049 (batch 6, R1) showed that its null tested the class "one sign standing alone" and not the sign. With single signs dealt among the places of single signs of the whole corpus, no sign stands out before a number, but two stand out before a goods sign: I in 6 of 7 uses and TE in 6 of 16, where the class gives 8 percent (family-wise p 0.0007 and 0.0066; within each site 0.0003 and 0.0031). This was found after looking and is not evidence yet. If I and TE are signs of the account that introduce goods, new texts will show the same.

## Prediction

In the locked documents: the uses of I and TE as single-sign words, taken together, stand directly before a logogram more often than the uses of all other single-sign words, one-sided hypergeometric p below 0.05.

## Test

- Script: to be written against `test_pool` in `tools/adversary/b6_r1.py`, which holds the count and the null used here
- Data: the locked documents. Not available to the agent that wrote this file.
- Statistic: uses of I and TE directly before a logogram among all their uses as single-sign words
- Null baseline: hypergeometric, with the share of all other single-sign words that stand directly before a logogram as base rate

## Kill condition

p at or above 0.05 with 5 or more uses of I and TE. With fewer uses the lead stays open without a verdict.

## Free choices

- I and TE pooled: 1
- Base rate from the single-sign words of the locked documents, not of the open split: 1

## Controls

- Linear B, the same null on ten draws of 336 single signs (batch 6, R1): the known adjuncts stay, PE in 10 draws, KI and KU in 8, PA in 3.
- With single signs dealt among the single-sign places of their own text, neither sign passes on the open split (batch 6, R1), so the lead rests on a comparison across texts.

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed. The lead comes from batch 6. Note: under the same null on Linear B, of the seven known signs only PE, KI, KU and PA pass (10, 8, 8, 3 of 10 draws).
- Ledger status, 2026-12-24: Open. Not run; it needs the locked documents.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed as registered, not inside its texts: size 9 uses of I and TE, count 3 against 0.91 expected, p 0.0448, Holm p 0.3136. With the words of each text dealt among its word places: 1.42 expected, p 0.1250. Status after: Open.

---
id: H0047
title: KI-RO and its one-sign short form KI stand before the difference of the two numbers above
date: 2026-12-24
layer: structure
track: accounting
builds_on: [H0016]
status: registered
---

## Claim

H0016 found no second word with an arithmetic function. The adversary then counted a single sign standing as a word together with the one frequent word that begins with it (a rule chosen after the registered output was seen, and the only one tried). On anonymised signs the pair S103 and S103-S133 then stands before a number equal to the difference of the two numbers directly above it in 4 of 13 documents (family-wise p 0.015 to 0.050 in three runs; three of the four hits in the explore half; two of the four are differences of 1). With the key opened these are KI and KI-RO. This was seen in the data and is not evidence yet. If it is a real function, unseen accounts will show it.

## Prediction

In documents that no one has looked at for this purpose: among entries of KI-RO or of KI standing alone as a word, with an exact number and two exact numbers directly above, the number equals the difference of those two more often than the numbers of the document shuffled give, p below 0.05, with at least 2 hits.

## Test

- Script: `tools/adversary/b4_p4b.py` holds the pooling rule; relation `adjacent_diff` of `tools/acct_words.py`
- Data: the locked documents. Not available to the agent that wrote this file.
- Statistic: hits of adjacent_diff for the pooled word
- Null baseline: exact numbers shuffled within the document, 20,000 times

## Kill condition

p at or above 0.05, or fewer than 2 hits when 5 or more entries can be tested. With fewer than 5 testable entries the lead stays open without a verdict.

## Free choices

- The pooling rule (a single sign with the only word of 3+ documents that begins with it): fixed here, 1
- One relation of nine, fixed here: 1

## Controls

- The same pooling on three Linear B cuts passes nothing (adversary batch 4).
- Planted deficit words with 5 to 10 true cases are found by the unchanged script in 84 of 84 plants (adversary batch 4).

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open. Not run; needs unseen text.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 1 testable entry, count 0 against 0.01 expected, p 1.0000, Holm p 1.0000; a verdict needs 5 testable entries. Status after: Open.

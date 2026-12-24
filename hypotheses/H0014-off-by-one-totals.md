---
id: H0014
title: Totals miss by exactly one more often than chance
date: 2026-12-23
layer: structure
track: accounting
builds_on: [H0001, H0013]
status: tested
---

## Claim

Among the entries of the total word, misses of exactly 1 are a real feature of the accounts and not the chance rate of small numbers.

Disclosure: before writing this file the author printed every record of the open split that holds the total word (anonymised), and the counts of fraction glyphs and their corpus values. The rules below were then fixed in code and checked on synthetic documents only. The prediction is therefore not blind; the shuffle uses the same rules.

## Prediction

The count in class off_by_one is above the shuffled count at p below 0.05.

## Test

- Script: `tools/acct_columns.py --corpus la@anon --perms 10000`
- Data: open split only, anonymised, faces of one object joined (field doc)
- Statistic: number of total entries in class off_by_one (no lacuna, a fully exact candidate set misses by exactly 1, no candidate exact)
- Null baseline: exact quantities shuffled among the entries of each document, words and labels stay, 10,000 times

## Kill condition

off_by_one has p of 0.05 or more.

## Free choices

- Candidate sets as in H0013 (up to 3 per total, so up to 3 chances to miss by one, the same in the null)
- Lacuna in the section removes a total from this class
- Exact hits take precedence

## Controls

- acct-syn:1 (planted 15 percent off by one): 18, shuffled mean 0.97
- acct-null:1: 0, shuffled mean 0.04
- Shuffled text: the null of the test itself
- Decoy language: not involved

## Outcome

Appended after the test. Never edit the sections above once this is filled in.

- 2026-12-23, script at commit 5c8a3fc: off_by_one 2 (O0027:5 by -1, O0346:9 by +1), shuffled mean 0.37, p 0.030.
- Prediction met, kill condition not met. Two instances; p does not survive correction over the 9 rows of the class table (Bonferroni 0.27). The explore half of H0001 had already shown near misses, so this is not a blind result.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open, p does not survive correction
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 5 KU-RO entries with a number, count 0 against 0.01 expected, p 1.0000. A pass needs 2 hits, and a miss does not count at this size. Status after: Open.

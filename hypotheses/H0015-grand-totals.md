---
id: H0015
title: Some entries are the sum of the totals of their object
date: 2026-12-23
layer: structure
track: accounting
builds_on: [H0001]
status: tested
---

## Claim

Some documents hold an entry equal to the sum of their total-word entries, or of those plus the entries after the last total.

Disclosure: before writing this file the author printed every record of the open split that holds the total word (anonymised), and the counts of fraction glyphs and their corpus values. The rules below were then fixed in code and checked on synthetic documents only. The prediction is therefore not blind; the shuffle uses the same rules.

## Prediction

At least one instance, and the number of instances is above the shuffle at p below 0.05.

## Test

- Script: `tools/acct_grand.py --corpus la@anon --perms 20000` (definition in its docstring)
- Data: open split only, anonymised, faces of one object joined (field doc)
- Statistic: number of entries that qualify as grand totals
- Null baseline: exact quantities shuffled among the entries of each document, words and labels stay, 20,000 times; also a chance probability per instance

## Kill condition

The number of instances has p of 0.05 or more.

## Free choices

- Two forms (totals; totals plus tail), both in the null
- Any entry of the document may be the grand total, any position
- All totals of the document are summed, no subsets
- Exact quantities only

## Controls

- acct-syn:1 (planted): 45 instances, shuffled mean 1.89, p 0.001
- acct-null:1: 3, shuffled mean 2.79, p 0.51 (single instances reach chance_p 0.004, so a lone low chance_p means little)
- syn-total:1 and syn:1: 0
- Shuffled text: the null of the test itself
- Decoy language: not involved

## Outcome

Appended after the test. Never edit the sections above once this is filled in.

- 2026-12-23, script at commit 5c8a3fc, `--perms 20000`: 23 documents with a total, 7 with 2 or more. Grand-total instances 0, shuffled mean 3.22, p 1.0.
- Kill condition met. Dead in the open split.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

---
id: H0013
title: Totals that fail the plain sum close by commodity column
date: 2026-12-23
layer: structure
track: accounting
builds_on: [H0001]
status: tested
---

## Claim

A share of the entries of the total word S156-S133 are exact sums of one label column of the entries above them.

Disclosure: before writing this file the author printed every record of the open split that holds the total word (anonymised), and the counts of fraction glyphs and their corpus values. The rules below were then fixed in code and checked on synthetic documents only. The prediction is therefore not blind; the shuffle uses the same rules.

## Prediction

Exact-by-column (sets not already exact over all entries) is at least 3 and above the shuffle at p below 0.01; exact plus exact-by-column is above the shuffle at p below 0.01.

## Test

- Script: `tools/acct_columns.py --corpus la@anon --perms 10000` (rules and class order in its docstring)
- Data: open split only, anonymised, faces of one object joined (field doc)
- Statistic: number of total entries in class exact_column, and in exact or exact_column
- Null baseline: exact quantities shuffled among the entries of each document, words and labels stay, 10,000 times

## Kill condition

exact_column has p of 0.01 or more, or exact plus exact_column has p of 0.01 or more.

## Free choices

- Label: last logogram or single-sign word before the number, not carried to later lines (2 options: carried or not)
- Column taken from the total's own label and from the entry directly above: 2 candidate columns, both counted in the null
- Section starts after the previous total (for a column: after the previous total of that label)
- At least 2 items in a sum
- Fraction values as in the corpus
- Also reported per class without correction: 9 rows

## Controls

- acct-syn:1 (planted columns): exact 53, exact_column 39, off_by_one 18, all at the permutation floor
- acct-null:1 (same shape, random numbers): nothing above the shuffle
- syn-total:1: 35 of 35 exact
- Linear B: no positive control is available for totals (see H0001)
- Shuffled text: the null of the test itself
- Decoy language: not involved

## Outcome

Appended after the test. Never edit the sections above once this is filled in.

- 2026-12-23, script at commit 5c8a3fc, `--corpus la@anon --perms 10000`: 31 total entries in 23 documents. exact 4 (shuffled mean 0.26, p 0.0001), exact_column 1 (mean 0.00, p 0.0014), together 5 (p 0.0001).
- Prediction partly failed: exact_column is 1, not the 3 or more predicted. It is one entry, O0371:12.
- Kill condition not met. The support for columns is one entry and is too thin for more than open.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open, rests on one entry and no adversary has seen it
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0005): size 5 KU-RO entries with a number, count 2 against 0.06 expected, p 0.0005. Both hits are sums over all entries; none is exact only over a goods column (0, p 1.0000, no verdict), so the pass says nothing on the column half of the claim. H0001 draws on the same KU-RO entries, and the report does not show whether the hits are the same ones. The cap (no adversary review of the claim) stays. Status after: Open.

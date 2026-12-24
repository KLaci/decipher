---
id: H0016
title: A second word has an arithmetic function
date: 2026-12-23
layer: structure
track: accounting
builds_on: [H0001]
status: tested
---

## Claim

Besides the total word S156-S133, at least one word stands in a fixed arithmetic relation with its neighbours (deficit, second total, grand total, rate).

Disclosure: before writing this file the author printed every record of the open split that holds the total word (anonymised), and the counts of fraction glyphs and their corpus values. The rules below were then fixed in code and checked on synthetic documents only. The prediction is therefore not blind; the shuffle uses the same rules.

## Prediction

At least one (word, relation) pair other than the total word passes: family-wise p below 0.05, 3 or more hits in 2 or more documents.

## Test

- Script: `tools/acct_words.py --corpus la@anon --perms 5000` (nine relations fixed in its docstring)
- Data: open split only, anonymised, faces of one object joined (field doc)
- Statistic: hits per (word, relation) pair, for every clean word with exact quantities in 3 or more documents
- Null baseline: exact quantities shuffled among the entries of each document, words and labels stay, 5,000 times; minP over all pairs

## Kill condition

No pair without the total word passes. A passing pair made only of the total word does not count.

## Free choices

- 9 relations x all words in 3+ documents, all corrected for
- A word belongs to the entry whose number follows it
- Single-sign words are included
- Exact quantities only

## Controls

- acct-syn:1: planted total, deficit (DE-FI) and grand total (PO-TO) words all pass
- acct-null:1, syn:1: no pair passes; syn-total:1: only the planted total
- lb-cut:1 and lb-cut:2: no pair passes
- Shuffled text: the null of the test itself
- Decoy language: not involved

## Outcome

Appended after the test. Never edit the sections above once this is filled in.

- 2026-12-23, script at commit 5c8a3fc, `--perms 5000`: 48 words x 9 relations = 432 tests. Three pairs pass, all of them the total word S156-S133 (multiple_prev 13, run_above 6, column_above 3). Best other pair: S050 minus_run, 1 hit, family-wise p 0.33; S103-S133 adjacent_diff, 2 hits, family-wise p 0.69.
- Kill condition met: no second function word can be shown on this data.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

- Post hoc, 2026-12-24: the adversary (batch 4) showed that the family-wise p of `tools/acct_words.py` had a floor of 1/(shuffles + 1) for a value above every shuffle, whatever the number of tests. The formula was replaced (`lab.familywise`, the data row ranked among the shuffles) and the registered command rerun with 20,000 shuffles (`out/posthoc/H0016-fwfix-20000.txt`): the total word passes three relations with family-wise p 0.0012, 0.0026 and 0.0048; the best other pair has 0.31. The outcome above is unchanged.
- Adversary verdict, 2026-12-24: WEAKENED (batch 4, P4): S103 counted with S103-S133 passes post hoc
- Ledger status, 2026-12-24: Dead. As registered no second word passes.

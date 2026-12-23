---
id: H0001
title: A total word can be found from arithmetic alone
date: 2026-12-23
layer: structure
track: accounting
builds_on: []
status: registered
---

## Claim

In the Linear A accounts one word marks the sum of the entries listed before it, and it can be identified from the numbers alone, with the signs anonymised.

This is the oldest accepted result in the field (KU-RO as "total"). The test is whether our pipeline rediscovers it blind, as the brief asks in Phase 3. The script never looks at a sign name.

## Prediction

`tools/acct_totals.py --corpus la@anon` returns one word whose entries are sum hits at least 5 times, with a family-wise p below 0.01. The same word comes out on each half (`la-explore@anon`, `la-confirm@anon`) as the top word. If a grand total word exists, it shows in the second pass as a different word.

## Test

- Script: `tools/acct_totals.py`, developed on Linear B and synthetic documents only, frozen at the commit that registers this file
- Data: open split, anonymised, kaphtor corpus at the pinned commit
- Statistic: for each word, the number of its entries whose quantity equals the sum of a contiguous run of two or more entries directly before it
- Null baseline: the quantities of each document are shuffled among its entries, 2,000 times; family-wise p from the maximum over all words

## Kill condition

No word reaches a family-wise p below 0.01 on the whole open split, or the top word differs between the two halves.

## Free choices

- Minimum run length 2 (alternatives: 3, or "all preceding entries"): 3 options
- Each face of a tablet on its own, or faces joined (`--by-doc`): 2 options
- Exact quantities only; entries with a broken number end a run: 2 options
- Fraction values as given upstream (after Corazza and others 2020): 1 option, not ours

## Controls

- Synthetic documents with a planted total on 30 percent of them: the planted word comes out, 32 to 35 hits, family-wise p at the floor (run before registration)
- Synthetic documents without totals: no word passes (run before registration)
- Linear B cut to Linear A size: no word passes, and none passes on all of Linear B either. Linear B tablets rarely carry a complete list plus its sum on one tablet, so Linear B cannot serve as the positive control for this method. The planted synthetic is the positive control.

## Outcome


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

- 2026-12-23, script at commit 46a9dff, `--corpus la@anon --perms 2000`: 144 documents with 3+ exact quantities, 970 entries. One word passes: S156-S133, 6 sum hits in 26 quantified entries, family-wise p 0.0010. No other word has more than 1 hit. Sum-hit entries overall 30 against a shuffled mean of 20.0 (p 0.008).
- Halves: explore, top word S156-S133 with 2 hits (family-wise p 0.22 on its own); confirm, top word S156-S133 with 4 hits (family-wise p 0.002). Same top word in both, as predicted.
- Faces joined (`--by-doc`): S156-S133, 6 hits in 27, family-wise p 0.0005.
- Key opened after the run: S156-S133 is KU-RO. The blind pipeline returns the accepted total word and nothing else.
- Only 6 of 26 KU-RO entries are exact sums of the run above them. A look at the explore half shows why: columns of two commodities interleaved (HT 118, HT 123+124a), damaged entries, and totals that miss by one (HT 94a: 111 against 110; HT 119: 159 against 160). A column-aware audit is registered separately as H0013.
- Prediction met. Kill condition not met.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS
- Ledger status, 2026-12-24: Open, the method has not recovered the known answer from Linear B, which the protocol requires before it counts
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0015): size 4 KU-RO entries with an exact number, count 2 against 0.08 expected, p 0.0015. The cap (failed control) stays. H0013 draws on the same KU-RO entries and the report does not show whether its 2 hits are these, so the two passes are not two findings. Status after: Open.

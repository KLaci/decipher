---
id: H0010
title: Linear A words recur in Linear B more often than chance
date: 2026-12-23
layer: interpretation
track: names
builds_on: []
status: registered
---

## Claim

Linear A words of three or more signs recur sign for sign among the words of the Linear B tablets, far beyond what random sign identifications would give. This is the standard argument that shape-identical signs keep their values and that Minoan names lived on in Mycenaean Crete. Recognised from the literature; the baselines are ours.

## Prediction

`tools/name_match.py --corpus la`: at least 5 exact matches against all of Linear B, with p below 0.01 under the relabel null and under the order null.

## Test

- Script: `tools/name_match.py`, parts 1 and 2
- Data: open split, real sign names; Linear B word types from DAMOS, clean, 3+ signs
- Statistic: number of Linear A word types that are also Linear B word types
- Null baseline: A, sign names permuted among the Linear A signs; B, signs shuffled inside each Linear A word; 2,000 each

## Kill condition

Fewer than 5 matches, or p at or above 0.05 under either null.

## Free choices

- Minimum length 3 (alternative 2 or 4): 3 options
- Exact match only: 1 option here; loosened matching is H0012
- Clean words only on both sides: 2 options

## Controls

- A Linear B cut matched against the rest of Linear B: 247 of 427 types match, null mean 0.5
- Synthetic, two seeds: 0 matches, null mean 0.4

## Outcome


---
id: H0011
title: The matches sit at Knossos, not on the mainland
date: 2026-12-23
layer: interpretation
track: names
builds_on: [H0010]
status: registered
---

## Claim

If the shared words are Minoan names that survived on Crete, Linear B word types found only at Knossos match Linear A words more often than types found only on the mainland.

## Prediction

`tools/name_match.py --corpus la`, part 3: the share of Knossos-only types matching a Linear A word is higher than the share of mainland-only types, Fisher one-sided p below 0.05.

## Test

- Script: `tools/name_match.py`, part 3
- Data: as H0010; mainland = Pylos, Thebes, Mycenae, Tiryns, Midea, Hagios Vasileios, Volos, Iklaina, Medeon, Dimini
- Statistic: 2x2 table, site group by matched or not
- Null baseline: Fisher exact test

## Kill condition

p at or above 0.05, or the mainland share is the higher one.

## Free choices

- Types found at both are left out: 2 options
- Khania and the inscribed vases are left out of both groups: 2 options

## Controls

- A Linear B cut as target: Knossos-only 77 of 1,091, mainland-only 126 of 1,839, p 0.44, no preference, as it should be for Greek

## Outcome

- 2026-12-23, script at commit 46a9dff: Knossos-only types matched 6 of 1,153 (0.52 percent), mainland-only 4 of 1,944 (0.21 percent). Fisher one-sided p 0.12.
- Kill condition met. The direction is the predicted one and the rate at Knossos is 2.5 times the mainland rate, but ten matches cannot carry the comparison.
- Ledger status: Dead (underpowered; a version with more matches would be a new hypothesis)
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

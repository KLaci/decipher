---
id: H0012
title: Linear A final -u answers to Linear B final -o
date: 2026-12-23
layer: interpretation
track: names
builds_on: [H0010]
status: registered
---

## Claim

Where a Linear A word and a Knossos Linear B word differ only in the vowel of the last sign, the pair "Linear A -Cu, Linear B -Co" dominates. That is the known adaptation of Minoan names into Greek o-stems. Recognised from the literature (noted since the 1960s); the count against all other vowel changes is ours.

## Prediction

`tools/name_match.py --corpus la`, part 4: at least 3 U to O pairs, and their rate is higher than the pooled rate of all other vowel changes, Fisher one-sided p below 0.01.

## Test

- Script: `tools/name_match.py`, part 4
- Data: as H0010, Knossos types only
- Statistic: number of Linear A types ending in a U sign whose twin with the O sign of the same consonant stands at Knossos, against all other off-diagonal cells of the 5x5 vowel table
- Null baseline: Fisher exact test

## Kill condition

Fewer than 3 pairs, or p at or above 0.05.

## Free choices

- Knossos only (alternative all Linear B): 2 options
- Final sign only: 1 option
- The cell U to O named in advance from the literature: 1 option, against 20 cells if it had been picked after the run

## Controls

- A Linear B cut as target: U to O 0 of 22; the off-diagonal mass sits in A/O (17 and 14), which is Greek gender and case

## Outcome

- 2026-12-23, script at commit 46a9dff: U to O 2 of 45 types; all other vowel changes 9 of 1,407 chances; Fisher one-sided p 0.043.
- Kill condition met (fewer than 3 pairs).
- What the table shows instead: 9 of the 11 final-vowel changes end in Linear B O, whatever the Linear A vowel (E to O 4, I to O 2, U to O 2, A to O 1). That pattern was seen after the run, the Linear B O column is the commonest ending in any case, and it has no baseline yet. It goes into the log as an observation, not a result.
- Ledger status: Dead
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

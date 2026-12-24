---
id: H0002
title: The sign grid carried over from Linear B is real inside Linear A (minimal pairs)
date: 2026-12-23
layer: structure
track: sign values
builds_on: []
status: registered
---

## Claim

Signs that share a consonant or a vowel under the Linear B derived values replace each other in otherwise identical Linear A words more often than chance. If so, the consonant series and vowel columns of the grid are real categories of the Linear A script, which is internal evidence that the values carry over.

Packard (1974) argued this way with hand counts. Recognised from the literature; the permutation design and the size-matched Linear B control are ours.

## Prediction

`tools/grid_test.py --corpus la`: statistic A "minimal pairs, all, either" has p below 0.01 under the label-permutation null.

Secondary, reported but not decisive: same consonant alone, same vowel alone, and the split by position.

## Test

- Script: `tools/grid_test.py`, developed on Linear B and synthetic text only
- Data: open split, real sign names (the hypothesis is about the named values), clean word types of 2+ signs
- Statistic: number of minimal pairs (two word types of equal length differing in one position) whose two differing signs lie in the same row or the same column of the grid
- Null baseline: the (consonant, vowel) labels are permuted among the grid signs that occur, 5,000 times

## Kill condition

p at or above 0.05 for the primary statistic. Between 0.01 and 0.05 the hypothesis is Open, not passed.

## Free choices

- Minimum word length 2 (alternative 3): 2 options
- Word types, not tokens: 2 options
- Plain grid signs only; PA3, RA2, TA2, PU2, AU, NWA and the unread signs are left out: 2 options
- Primary statistic "either" (alternatives: same consonant, same vowel): 3 options
- Clean words including dotted readings (alternative: undotted only): 2 options

## Controls

- Linear B cut to Linear A size, three seeds, run before registration: "either" z = +3.8, +3.5, +2.5 (p 0.0005, 0.001, 0.009); same consonant z = +5.3, +4.0, +2.8
- All of Linear B: same consonant z = +11.3, same vowel z = +5.1
- Synthetic grammarless language: z = -1.0, p 0.86

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 5000`: 584 word types, 49 grid signs, 755 minimal pairs. Either: 250 against a null mean of 198.4, z = +4.21, p 0.0002. Same consonant: 77 against 48.8, z = +4.30, p 0.0002. Same vowel: 173 against 149.6, z = +2.02, p 0.031.
- By position: final, same consonant 47 against 26.2, z = +4.49, p 0.0002; initial, same vowel 82 against 65.0, z = +2.12, p 0.028; medial, nothing (21 pairs).
- Halves: explore "either" z = +2.71, p 0.0064; confirm z = +3.31, p 0.0016.
- Listed alternative, words of 3+ signs: 73 minimal pairs, either 33 against 19.2, z = +3.40, p 0.0018; final same consonant 7 against 2.0, p 0.004.
- Prediction met. The consonant series carried over from Linear B behave as categories inside Linear A, most clearly at the word end, at about the strength Linear B itself shows at this size.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: KILL: the primary statistic "either" and the vowel-column half; the secondary same-consonant count stands
- Ledger status, 2026-12-24: Dead, the registered primary statistic is reproduced from nonsense text

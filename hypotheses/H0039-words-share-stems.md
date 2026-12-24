---
id: H0039
title: Linear A words share stems more often than nonsense words do
date: 2026-12-24
layer: structure
track: affixes
builds_on: [H0008, H0009]
status: registered
---

## Claim

No pair of endings recurs on two stems (H0009), but that test never asked whether stems are shared at all. They are: more Linear A word types differ only in their last sign, or are another type plus one final sign, than in nonsense words with the same signs at the same positions.

## Prediction

`tools/stem_share.py --corpus la`: the statistic "suffix side" is above the nonsense null with p below 0.01. The prefix side is reported.

## Test

- Script: `tools/stem_share.py`
- Data: open split, clean word types of 2+ signs
- Statistic: pairs of types of equal length (3+ signs) that differ only in the last sign, plus types (3+ signs) whose first signs without the last are a type themselves
- Null baseline: 1,000 nonsense word lists. Signs are swapped between types of the same length at the same position while all types stay distinct, which keeps the frequency of every sign at every position of every word length.

## Kill condition

p of the suffix side at or above 0.05.

## Free choices

- Types, not tokens: 2
- Shortest stem 2 signs: 2 (1 or 2)
- Null keeps positional frequencies per word length; a looser null would be easier to beat: 1
- Suffix side registered, prefix side reported: 2

## Controls

- Synthetic language with no grammar, 8 seeds, run before registration to check the null: p below 0.05 in 1 of 8 for the suffix side (0.007, an unlucky draw), 0 of 8 for the prefix side.
- Linear B cut to Linear A size, 5 seeds: expected to pass clearly, Greek inflects.
- Linear A with all signs redealt (`mix`), 5 seeds: expected empty.

## Outcome


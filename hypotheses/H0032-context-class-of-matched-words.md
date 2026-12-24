---
id: H0032
title: Linear A words with a Linear B match differ in what follows them
builds_on: [H0010]
date: 2026-12-24
layer: interpretation
track: names
status: registered
---

## Claim

On Linear A tablets, words that match Linear B (exactly or by final vowel) differ from the others in how often they are followed only by the numeral 1.

## Prediction

`tools/names_context.py --corpus la --mode test`: one of the two one-sided Fisher p values is below 0.025.

## Test

- Script: `tools/names_context.py`
- Data: tablets of the open split; clean word types of 3+ signs that stand last before a quantity
- Classes: "one" if every such quantity is 1, "more" otherwise
- Statistic: class by match (exact or final-vowel twin among all Linear B types)
- Null baseline: Fisher exact test

## Kill condition

Both one-sided p at or above 0.025.

## Free choices

- Threshold of the class (only 1 against anything else): several options, 1 run
- Two directions, corrected by halving the level

## Controls

- All of Linear B, listed places against other words: class one 1 of 16 against 715 of 1,631 (p 0.0014 for fewer), so the classifier separates a known name class
- Linear B cuts 1 to 3: 0 of 5, 1 of 8, 0 of 5 against about half, p 0.036, 0.23, 0.032: weak at Linear A size
- Size only, seen before registration: Linear A has 198 such types, 49 in class one. With perhaps a dozen matches only a large difference can show.

## Outcome

- 2026-12-24, script at commit ff79082, `--corpus la --mode test`.
- Matched words followed only by 1: 4 of 16; other words 45 of 182. One-sided p 0.59 (more) and 0.64 (fewer).
- Kill condition met. With 16 matched words only a large difference could have shown.
- Ledger status (proposed): Dead (underpowered)
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

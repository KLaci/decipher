---
id: H0041
title: Linear A doubles signs inside words more often than chance
date: 2026-12-24
layer: structure
track: sign grid
builds_on: [H0003]
status: registered
---

## Claim

Words such as SA-SA-RA, KI-KI-NA and QA-QA-RU suggest that the language repeats syllables. If so, adjacent identical signs are more frequent inside Linear A words than in nonsense words with the same signs at the same positions.

## Prediction

`tools/stem_share.py --corpus la`: the statistic "doubled signs" is above the nonsense null with p below 0.05.

## Test

- Script: `tools/stem_share.py` (third statistic)
- Data: open split, clean word types of 2+ signs
- Statistic: adjacent identical signs inside a type
- Null baseline: the nonsense word lists of H0039, 1,000

## Kill condition

p at or above 0.05.

## Free choices

- Types, not tokens: 2
- Adjacent repeats only; repeats at a distance are not counted: 2

## Controls

- Synthetic language, 8 seeds, run before registration: p below 0.05 in 1 of 8.
- Linear B cut to Linear A size, 5 seeds: reported. Greek has little syllable doubling, so no excess is expected.
- Linear A with all signs redealt (`mix`): expected empty.

## Outcome


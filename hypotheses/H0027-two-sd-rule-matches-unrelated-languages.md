---
id: H0027
title: By the 2 SD rule many unrelated languages match the Linear A benchmark
date: 2026-12-24
layer: structure
track: syllabotactics, stress test of Davis 2026
builds_on: [H0026]
status: registered
---

## Claim

The decision rule of Davis 2026 (a target matches a benchmark when its shared sign pairs are 2 SD above a sign permutation) is passed by word lists of languages that cannot be the language of the benchmark. Against Pylos this holds (controls of H0026). The claim here is that it holds against the Linear A benchmark as well, so that a match by this rule (priors D30, D31, D35, D39) cannot show that two corpora write one language.

## Prediction

`tools/syllabotactic.py --mode la`, lexica cut to the size of the east target: more than a quarter of the spelled lexica score 2 SD or more against the Linear A benchmark under convention `lb` or `cv`.

## Test

- Script: `tools/syllabotactic.py`
- Data: as H0026
- Statistic: share of lexica at 2 SD or more
- Null baseline: the rule's own false positive rate, 2.3 percent

## Kill condition

A quarter or fewer of the lexica reach 2 SD under both conventions. Then the rule is selective for Linear A and the same-language reading of a match stands better than I expect.

## Free choices

- Threshold of a quarter: 1 option, set before the run
- Conventions: 2

## Controls

- As H0026: against Pylos 71 percent of lexica reach 2 SD at 120 pairs under the Linear B convention.

## Outcome


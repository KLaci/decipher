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


- 2026-12-24, script at commit db0043e, lexica cut to 175 pairs, 500 permutations each.
- Convention `lb`: 42 of 116 lexica (36 percent) score 2 SD or more against the Linear A benchmark, median +1.7 SD; highest Icelandic +4.7, Northern Khanty +4.6, Uzbek +4.0. Convention `cv`: 46 of 116 (40 percent), highest Northern Khanty +4.9, Uzbek +4.5, Korean +4.1.
- Prediction met, kill condition not met. The rule has a false positive rate near 40 percent against Linear A and near 70 percent against Pylos, where 2.3 percent is implied. A match by this rule shows that two texts use the same sign values for languages that are not wildly different in sound. It cannot show that they write one language. This bears on priors D30, D31, D35 and D39; D31 is rescued by the calibrated test in H0026, the others are not tested here.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS
- Ledger status, 2026-12-24: Solid, threshold met in every seed and convention and the adversary could not remove it
- Post hoc, 2026-12-24: rerun with the corrected Hebrew, Hittite, Luwian and Amarna spellings (`tools/lexica.py`): 40 of 116 lexica reach 2 SD under lb (was 42) and 47 of 116 under cv (was 46). Outputs: `out/posthoc-syll-la-lb.txt`, `out/posthoc-syll-la-cv.txt`.

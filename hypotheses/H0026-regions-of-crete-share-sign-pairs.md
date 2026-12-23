---
id: H0026
title: The regions of Crete share sign pairs with the south central benchmark, more than unrelated languages do
date: 2026-12-24
layer: structure
track: syllabotactics, replication of Davis 2026
builds_on: [H0002]
status: registered
---

## Claim

A replication on the open split of Davis 2026 (priors D29 and D31) and a calibrated version of it. Word-internal sign pairs of the west, north central, east central and east of Crete recur in the benchmark of south central Crete (Haghia Triada and Phaistos) more often than under a permutation of signs, and they do not recur in a Linear B benchmark from Pylos. The calibrated claim: the regions are also more like the benchmark than word lists of unrelated languages are when spelled in the same syllabary.

## Prediction

`tools/syllabotactic.py --mode la`:
1. Each of the four regions scores 2 SD or more above the permutation mean against the Linear A benchmark (D31).
2. No region scores 2 SD against the Pylos benchmark cut to the same size (D29).
3. At least three of the four regions score above the 95th percentile of the 117 spelled lexica cut to the region's own size.

## Test

- Script: `tools/syllabotactic.py`, developed on Linear B only
- Data: open split, clean words, plain grid signs found in both scripts; region assignment in the script (the book gives a map only); lexica as H0021, convention `lb`, second run `cv`
- Statistic: target pairs found in the benchmark
- Null baseline: signs of the target permuted among themselves, 5,000 times; then the spread over the spelled lexica

## Kill condition

For 1: any region with enough material (60 pairs or more) under 2 SD. For 2: two or more regions at 2 SD against Pylos. For 3: fewer than three regions above the 95th percentile of the lexica under both conventions; then the regional match shows a shared script and sound pattern, and not yet one language.

## Free choices

- Region of each site: mine, 1 assignment; sites outside Crete and unlocated ones left out
- Damaged words left out; a pair needs both signs in the shared grid: 1 option
- Target sizes: whatever the open split holds, not the book's sizes
- Conventions for the lexica: 2

## Controls

- Linear B sites against Pylos, cut to 120 pairs: Mycenae +7.8 SD, Thebes +7.7, Knossos +5.5; cut to 250 pairs: +11.2, +12.3, +9.2. The book has +8.3 to +11.7 at its sizes.
- Spelled lexica against Pylos, 120 pairs each: 83 of 117 reach 2 SD under the Linear B convention (median +2.7; Hungarian +6.3, Georgian +6.0, Modern Greek +5.9), 45 of 117 under `cv`. At 250 pairs: 99 of 115 and 83 of 115, highest +7.6. So most unrelated languages "match" Greek by the 2 SD rule once they are written with the same sign values, and a true Linear B site is above all of them only at the larger size.

## Outcome


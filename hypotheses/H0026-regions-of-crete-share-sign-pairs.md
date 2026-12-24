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


- 2026-12-24, script at commit db0043e, 5,000 permutations, 47 shared signs, Linear A benchmark 353 pairs, Pylos cut to 353.
- Prediction 1 met. Against the Linear A benchmark: west 33 of 70 (+5.9 SD), north central 59 of 162 (+6.2 SD), east central 20 of 47 (+3.2 SD), east 74 of 175 (+8.0 SD). The book has +5.4, +7.8, +3.8, +8.4 on the whole corpus.
- Prediction 2 failed, kill condition met for this part: against Pylos the west scores +2.3 SD (18 of 70, p 0.019) and the east central +2.2 SD (14 of 47, p 0.030); north central +1.9, east -0.4. By the 2 SD rule two Linear A regions "match" Greek. Linear B sites against the Linear A benchmark do not: Mycenae +0.9, Thebes -0.3, Knossos +1.2.
- Prediction 3 met under both conventions: every region scores above the highest of 116 to 118 spelled lexica cut to its own size (west +5.8 against a highest lexicon of +3.0 and +3.5; north central +6.1 against +4.6 and +4.7; east central +3.3 against +3.3 and +2.8; east +8.0 against +4.4 and +5.0).
- Reading: the regions share with the south central benchmark more than a sound pattern. No unrelated language written with the same values comes as close. That supports one language, or at least one stock of words, names and formulas, across Crete, and it does so on a firmer footing than the 2 SD rule. The "not Greek" half cannot be had from the 2 SD rule on this material; it rests on the other evidence (H0021, H0022).
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: WEAKENED: fell, the east central region in prediction 3; prediction 2 had already failed
- Ledger status, 2026-12-24: Dead, kill condition 2 is met for the registered claim
- Post hoc, 2026-12-24: rerun with the corrected Hebrew, Hittite, Luwian and Amarna spellings (`tools/lexica.py`). Regions unchanged to 0.01 SD. Under convention cv one lexicon is now at or above the east central region (+3.39 against +3.29), in line with the adversary's finding for that region. Outputs: `out/posthoc-syll-la-lb.txt`, `out/posthoc-syll-la-cv.txt`.

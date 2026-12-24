---
id: H0052
title: At Linear A size the single-sign test finds the known one-sign adjuncts of Linear B
date: 2026-12-24
layer: structure
track: controls
builds_on: [H0049]
status: registered
---

## Claim

H0049 found single signs with a fixed place in Linear A. Its known-answer control ran on all of Linear B, because an ordinary cut of Linear A size holds only about 24 single signs. The fair size is the number of single signs, not of words: the Linear A test had 336 single signs in texts of two or more words. On Linear B documents drawn until they hold as many, the test should still find the known adjuncts.

## Prediction

`tools/word_before.py --corpus lb-single:336:<seed> --min-len 1 --max-len 1 --perms 5000`, seeds 1 to 10: in at least 8 of the 10 draws some single sign has a family-wise p below 0.025 in the role "before goods", and every sign that passes there is one of the seven found on the whole corpus (MI, PE, PA, O, KI, KU, NE).

What was seen before registration: the result on all of Linear B (H0049, Controls) and the number of documents in one draw (189).

## Test

- Script: `tools/word_before.py`, unchanged since H0049; selector `lb-single` added to `tools/lab.py` today
- Data: Linear B documents with two or more clean words of which one is a single sign, in random order until they hold 336 single signs
- Statistic, null and correction as in H0049

## Kill condition

Fewer than 5 of the 10 draws show a passing sign, or a sign passes that is not one of the seven. Then the test of H0049 has no known answer at its own size.

## Free choices

- 336 single signs, the size of the Linear A test: 1
- Ten seeds, named here: 1

## Controls

- Words of each text dealt out once before the test (`--deal-once`), seeds 1 to 3: reported.

## Outcome


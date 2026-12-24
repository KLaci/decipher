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

- 2026-12-24, scripts at commit 16e8a1a. Outputs: `out/H0052/`.
- Ten draws of 189 to 217 documents, 8 to 14 single signs with four or more uses each.
- Role "before goods": KI, KU, PA and PE pass in 10 of 10 draws (family-wise p 0.0002 to 0.0006), O in 9, NE in 4, MI in 2. The first part of the prediction is met: 10 of 10 draws show a passing sign.
- The second part is not met. Two signs outside the seven also pass: E in 3 draws (7 of 7 uses before a goods sign, family-wise p 0.003 to 0.010) and MA in 2 draws (7 of 8 uses, 0.020 and 0.023). **Kill condition met by its second clause.**
- What the two signs are in the data: on the whole corpus MA has 7 of 8 uses before a goods sign (family-wise p 0.041 at 5,000 deals) and E has 7 of 14 (0.77); the draws in which E passes hold exactly its seven uses before goods signs.
- Dealt texts (`--deal-once`, the same ten draws): no sign under 0.025 in either role in 10 of 10 draws (smallest family-wise p 0.19 before goods, 0.045 before a number).
- Role "before a number", reported: DI passes in 8 draws, O in 6, PA in 4.
- As registered, the control failed: I had written that any sign outside the seven counts against it. The numbers themselves say that the test finds the same four adjuncts in every draw of Linear A size and raises no alarm on dealt texts; whether E and MA are further adjuncts or noise this corpus cannot tell without a handbook.
- Correction, 2026-12-24 (found by the adversary, batch 6): in the role "before a number" DI passes in 9 draws and O in 7, not 8 and 6; PA in 4 stands.
- Adversary verdict, 2026-12-24: batch 6, R1: WEAKENED. The control passes adjuncts before goods signs while the Linear A result is before a number; the draws overlap.
- Ledger status, 2026-12-24: Dead. The kill condition was met by its second clause. Surviving part, Open: KI, KU, PA and PE pass in every draw. Reproduced on seeds 1, 4, 7.
- Note on the commands, 2026-12-24 (found by the statistician): the ten main runs used `--perms 5000 --top 8`. The dealt runs used `--deal-once <seed> --perms 2000 --top 1`, not 5,000 deals; the adversary's dealt reruns give a sign under 0.025 in 1 of 100 runs.

---
id: H0024
title: The words of the stone vessel formula keep one order
date: 2026-12-24
layer: structure
track: libation formula
builds_on: []
status: registered
---

## Claim

The inscriptions on stone vessels and other non-administrative objects repeat a formula whose words stand in a fixed order: a word with *301 after I or TI, a word with SA-SA-RA, a word opening with U-NA, a word opening with I-PI-NA, a word opening with SI-RU. The slots and the order were read off the explore half of the open split. The formula is known in the literature; the test is whether the order holds on inscriptions I have not looked at.

## Prediction

`tools/formula.py --corpus la-confirm`: at least four slot pairs can be tested, and the number standing in formula order is above the shuffled word order with p below 0.05. Formula words turn up in at least five inscriptions of the confirm half.

## Test

- Script: `tools/formula.py`
- Data: confirm half of the open split, inscriptions not on tablets, nodules, roundels, sealings or bars; damaged words count when the defining signs are read
- Statistic: slot pairs in the order S1 < S2 < S3 < S4 < S5 over inscriptions with two or more different slots
- Null baseline: word order shuffled inside each inscription, 20,000 times

## Kill condition

Fewer than four slot pairs, or p of 0.05 or more.

## Free choices

- Slot patterns: fixed from the explore half before the confirm half was touched, 1 set
- Supports included: 1 option

## Controls

- Definition half: 21 of 21 pairs in order, p 0.00005. This is circular and only shows the script runs.
- The null of the test is its own negative control: an exact permutation of word order. The sign-shuffled corpus is not a control here, because it keeps word order.

## Outcome


- 2026-12-24, script at commit 688bb17, `--corpus la-confirm`, 20,000 shuffles.
- 89 inscriptions off the administrative supports in the confirm half; 14 hold a formula word (S1 in 8 inscriptions at 5 sites, S2 in 4 at 3, S3 in 3 at 2, S4 in 4 at 3, S5 in 4 at 2); 5 hold two or more slots.
- Slot pairs in formula order: 16 of 16, p 0.0002. One inscription holds all five slots in order.
- Kill condition not met. With the definition half (21 of 21) the open split has 37 of 37 pairs in order.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: WEAKENED: fell, the strength of the confirm p (needs IOZa2, damaged readings and a fixed start together); the order stands
- Ledger status, 2026-12-24: Open, the method has no known-answer control, which the protocol requires before it counts
- Adversary verdict, 2026-12-24: batch 6, R2, on the control of this test: WEAKENED. With entries as units it finds the Linear B formula at size; it passes any recurring words and fails with whole texts as units. On Linear A, slots chosen by rule give the same 16 of 16.
- Ledger status, 2026-12-24: Probable (was Open). The known-answer control now passes at size (H0051) and has been reviewed. The claim is only that these recurring words have an order; 10 of the 16 pairs are one inscription.
- Correction, 2026-12-24: the adversary's second pass on batch 6 changed "any recurring words" to "nearly any": 13 of 13 series or groups outside the Pylos E series pass, inside it Es stands at 47 percent and Ea at 58 from 21 learning pairs, and 5 of 36 random sets of frequent words fail. No status changes.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 2 slot pairs, count 2 against 1.00 expected, p 0.2518. A pass needs 4 slot pairs; a miss counts from 8. Status after: Probable.

---
id: H0031
title: Linear A words have final-vowel twins in Linear B beyond chance
builds_on: [H0010, H0012]
date: 2026-12-24
layer: interpretation
track: names
status: registered
---

## Claim

Linear A words of 3+ signs that are not in Linear B sign for sign often differ from a Linear B word only in the vowel of the last sign.

## Prediction

`tools/names_near.py --corpus la`: the count is above both nulls, p below 0.05.

## Test

- Script: `tools/names_near.py`
- Data: open split; all clean Linear B word types of 3+ signs (DAMOS)
- Statistic: Linear A types with no exact match and at least one final-vowel twin in Linear B
- Null baseline: A, sign names permuted among the Linear A signs; B, signs shuffled inside each word; 2,000 each
- Reported only: the same count for twins that differ in the final consonant (decoy rule)

## Kill condition

p at or above 0.05 under either null.

## Free choices

- Which sign may vary: 1 registered (final vowel)
- Minimum length 3: 3 options (2, 3, 4)
- Not blind: H0012 saw 11 final-vowel changes against Knossos, without a baseline

## Controls

- Linear B cuts 1 to 3: 18, 23, 22 matches, relabel mean about 1.5, order mean 5 to 7, p 0.0005 (case endings supply these, so a hit is not proof of a name)
- Synthetic 1 and 2: 2 and 0, p 0.43 and 1.0
- The consonant decoy rule passed the relabel null on synthetic 2 (p 0.009), so it is not a clean control

## Outcome

- 2026-12-24, script at commit ff79082, `--corpus la`, 2,000 permutations.
- 390 types; final-vowel twins without exact match 16. Relabel null mean 1.02, maximum 7, p 0.0005. Order null mean 7.11, maximum 15, p 0.0005.
- Decoy rule (final consonant): 11; relabel mean 2.09, p 0.0005; order mean 9.42, p 0.35.
- Kill condition not met. Against the order null about 7 of the 16 are expected by accident, and the test does not say which.
- Adversary verdict: pending
- Ledger status (proposed): Probable
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open, no adversary has seen it and a fairer sibling null does not survive correction
- Adversary verdict, 2026-12-24: WEAKENED (batch 4, P1): decoy and nonsense lists pass both registered nulls
- Ledger status, 2026-12-24: Dead. The registered pass is not evidence; what is left is the claim of H0033.

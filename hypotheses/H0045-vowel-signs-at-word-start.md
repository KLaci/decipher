---
id: H0045
title: The signs that are plain vowels in Linear B stand at the start of words in Linear A
date: 2026-12-24
layer: interpretation
track: sign grid
builds_on: [H0005]
status: registered
---

## Claim

In a syllabary of consonant and vowel signs a plain vowel sign is needed mostly at the start of a word. If the Linear A signs that look like the Linear B signs a, e, i, o, u are plain vowels too, they stand in first position more often than other signs. This is a test of the borrowed vowel values for five signs, the part of the grid that H0002 could not test.

## Prediction

`tools/vowel_signs.py --corpus la`, word types of 2+ signs, signs with 10 or more uses:

1. The set without A (E, I, O, U, as far as they reach 10 uses): the mean share of first uses is above that of random sets of as many signs, p below 0.025.
2. The set of all five: p below 0.025. This is expected, because A alone is known to stand first (H0005: 68 of 79 uses in words of 3+ signs).

What was seen before registration: the result for A (H0005), and from the shuffled controls run today the number of uses of each of the five signs (not their positions). I have not looked at the positions of E, I, O, U in Linear A in this pass. The handbooks say that A, I and U are common at the word start, so the prediction is informed by the literature.

## Test

- Script: `tools/vowel_signs.py`
- Data: open split, named signs (the claim is about named signs)
- Statistic: mean over the set of the share of a sign's uses that are in first position
- Null baseline: 20,000 random sets of as many signs from all signs with 10 or more uses

## Kill condition

Prediction 1 fails (p at or above 0.025). Then only A is shown to behave as a vowel sign, and the claim for the other four is dead. A failure would not show the values to be wrong: Greek has few words that begin with i or u, and Linear B itself fails prediction 1 (see Controls).

## Free choices

- Two sets: Bonferroni 2 (bar 0.025 each)
- Word types of 2+ signs against 3+ signs: 2
- Minimum of 10 uses: 1

## Controls

Run before registration, on controls only:
- Linear B cut to Linear A size, seeds 1 to 5: all five signs p 0.002 to 0.010 (A, E, O rank 1 to 7 of about 50; I rank 14 to 28; U rank 29 to 39). Without A: p 0.04 to 0.10, under 0.05 in 1 of 5 cuts. So the known answer is found for the set of five and mostly missed for the set without A: in Greek i and u seldom begin a word and their signs mostly write the second half of a diphthong.
- Linear A with signs shuffled inside words (`shuf:1`) and redealt (`mix:1`): p 0.50 and 0.56 for five, 0.44 and 0.71 without A.
- Synthetic text (`syn:1`): p 0.31.

## Outcome

- 2026-12-24, script at commit 3874cae. Outputs: `out/H0045/`.
- `--corpus la`: 584 word types of 2+ signs, 45 signs with 10 or more uses, mean share of first uses 0.281. A 84 of 95 uses first (0.88, rank 1 of 45). U 19 of 32 (0.59, rank 2). I 31 of 62 (0.50, rank 7). E 3 of 11 (0.27, rank 20). O has 8 uses, under the minimum.
- Prediction 2 (all that reach the minimum: A, E, I, U): mean share 0.563 against 0.281, p 0.0019. Met.
- Prediction 1 (without A: E, I, U): mean share 0.455 against 0.280, p 0.056. Not met. **Kill condition met.**
- Listed choice, words of 3+ signs: E and O fall under the minimum, I and U alone give p 0.043. Halves with a minimum of 5 uses (not a listed choice): explore p 0.058, confirm p 0.038.
- Reading, post hoc: U and I rank second and seventh of 45 signs and stand first in half of their uses, where their Linear B twins do not (ranks 14 to 39 in five cuts). E has 11 uses and decides the failure. As registered the claim for the four signs is dead. What is left is a lead for I and U, registered for unseen text as H0048.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead. The kill condition is met; the set with A and the I and U lead stay open.

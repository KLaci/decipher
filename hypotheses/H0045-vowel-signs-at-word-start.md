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


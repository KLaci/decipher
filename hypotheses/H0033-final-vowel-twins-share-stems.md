---
id: H0033
title: The final-vowel twins of H0031 depend on which stem carries which final sign
builds_on: [H0031]
date: 2026-12-24
layer: interpretation
track: names
status: registered
---

## Claim

H0031 passed, but its nulls could be beaten by the commonness of some final signs alone. If Linear A and Linear B share stems, redealing the final signs among the Linear A words lowers the number of final-vowel twins.

## Prediction

`tools/names_stem.py --corpus la`: p below 0.05.

## Test

- Script: `tools/names_stem.py`
- Data: as H0031
- Statistic: final-vowel twins among Linear A types of 3+ signs without an exact match
- Null baseline: the final signs of these words redealt among them, 5,000 times. Stems and the frequency of each sign in final position stay.

## Kill condition

p at or above 0.05.

## Free choices

- Registered after H0031 had run: its count of 16 is known, this null is not
- A first version of the script redealt over all words; on the Linear B cuts it came out below the null, because exactly matched words were excluded from the count but not from the null. It was changed before any Linear A run.

## Controls

- Linear B cuts 1 to 3: 18, 23, 22 against means 4.7, 5.1, 8.0, p 0.0002
- Synthetic 1 and 2: p 0.31 and 1.0; shuffled Linear A: p 0.17

## Outcome

- 2026-12-24, script at commit dbd4315, `--corpus la`, 5,000 redeals.
- 380 types without exact match; twins 16; redeal mean 8.86, maximum 20, p 0.0114. Kill condition not met.
- Post hoc (`tools/names_stem_check.py`): the registered null can create exact matches, which its statistic drops, so it may run low. Counting exact or twin in the null: mean 10.47, p 0.042. The Linear B cuts stay at p 0.009 or lower, shuffled Linear A 0.35.
- Adversary verdict: pending
- Ledger status (proposed): Open
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open, p does not survive correction and no adversary has seen it
- Adversary verdict, 2026-12-24: WEAKENED (batch 4, P1): the excess stands weakly and is not specific to names or the final vowel
- Ledger status, 2026-12-24: Open. It fails the correction.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents before correction (p 0.0204, Holm p 0.1836): size 90 new types of 3+ signs without an exact match, count 7 against 3.19 expected. Status after: Open.

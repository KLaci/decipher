---
id: H0010
title: Linear A words recur in Linear B more often than chance
date: 2026-12-23
layer: interpretation
track: names
builds_on: []
status: registered
---

## Claim

Linear A words of three or more signs recur sign for sign among the words of the Linear B tablets, far beyond what random sign identifications would give. This is the standard argument that shape-identical signs keep their values and that Minoan names lived on in Mycenaean Crete. Recognised from the literature; the baselines are ours.

## Prediction

`tools/name_match.py --corpus la`: at least 5 exact matches against all of Linear B, with p below 0.01 under the relabel null and under the order null.

## Test

- Script: `tools/name_match.py`, parts 1 and 2
- Data: open split, real sign names; Linear B word types from DAMOS, clean, 3+ signs
- Statistic: number of Linear A word types that are also Linear B word types
- Null baseline: A, sign names permuted among the Linear A signs; B, signs shuffled inside each Linear A word; 2,000 each

## Kill condition

Fewer than 5 matches, or p at or above 0.05 under either null.

## Free choices

- Minimum length 3 (alternative 2 or 4): 3 options
- Exact match only: 1 option here; loosened matching is H0012
- Clean words only on both sides: 2 options

## Controls

- A Linear B cut matched against the rest of Linear B: 247 of 427 types match, null mean 0.5
- Synthetic, two seeds: 0 matches, null mean 0.4

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: 390 Linear A word types of 3+ signs. Exact matches in Linear B: 10 (Knossos 6, mainland 4). Relabel null: mean 0.23, maximum 3. Order null: mean 1.44, maximum 7. p 0.0005 under both.
- Matched: A-RO-TE (mainland), A-TI-KA (Knossos), DA-I-PI-TA (Knossos), DA-MA-TE (mainland), I-TA-JA (Knossos), KU-MI-NA (mainland), MA-TE-RE (mainland), PA-I-TO (Knossos), PA-RA-NE (Knossos), SE-TO-I-JA (Knossos).
- Listed alternative, 4+ signs: 2 matches, both at Knossos (DA-I-PI-TA, SE-TO-I-JA), nulls at 0.00.
- Prediction met. The count says that the shared sign names produce far more shared words than random identifications. It does not say that each match is a shared name: on the mainland side at least DA-MA-TE and MA-TE-RE are ordinary Greek words, and the order null expects 1 or 2 accidents.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS: the count; the relabel half of the prediction has no weight
- Ledger status, 2026-12-24: Probable, it does not survive the correction under the hardest baseline
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0078): size 93 new types of 3+ signs, count 3 against 0.41 expected, p 0.0078. Null: nonsense lists. Registered order null, reported without a verdict: mean 0.40, p 0.0002. The matches are not named, so which words or whose stays not shown. Status after: Probable.

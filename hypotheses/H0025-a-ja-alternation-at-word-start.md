---
id: H0025
title: A and JA replace each other at the start of otherwise equal words
date: 2026-12-24
layer: structure
track: libation formula
builds_on: [H0005]
status: registered
---

## Claim

Words that differ only in an initial A against an initial JA are the commonest initial alternation in Linear A, and commoner than chance. In the explore half A-SA-SA-RA stands beside JA-SA-SA-RA and A-DI-KI-TE beside JA-DI-KI-TE. The pair is known in the literature; the test is whether it shows on material I have not looked at.

## Prediction

`tools/initial_alt.py --corpus la --drop-seen la-explore`, with 3 shared signs and with 2: after every continuation that already alternates inside the explore half is removed, A ~ JA is the pair with the most alternations, with at least two of them, and a family-wise p below 0.025 in at least one of the two runs.

## Test

- Script: `tools/initial_alt.py`
- Data: open split, all words whose first three or four signs are read
- Statistic: number of continuations found after both signs
- Null baseline: first signs dealt out again among the words, 2,000 times; family-wise p against the largest count of any pair

## Kill condition

A ~ JA has fewer than two new alternations, or is not the first pair, or family-wise p is 0.025 or more in both runs.

## Free choices

- Shared signs: 2 options, both registered, Bonferroni
- Dropping seen continuations instead of whole words: 2 options

## Controls

- Explore half (where the pattern was seen): A ~ JA 2 with 3 shared signs, family-wise p 0.014; 3 with 2 shared signs, family-wise p 0.044.
- Linear B cut to Linear A size, two seeds: no pair above 1 with 3 shared signs; with 2 shared signs the best pair is A ~ E with 3, family-wise p 0.77.
- Synthetic: no alternating pair.

## Outcome


- 2026-12-24, script at commit 688bb17, `--corpus la --drop-seen la-explore`, 2,000 deals.
- Three shared signs: 2 continuations dropped; A ~ JA is the only alternating pair, with 1 new case (after TA-I-*301); p 0.028, family-wise p 0.92.
- Two shared signs: 18 continuations dropped; A ~ JA is the first pair with 3 new cases (after PA-RA, SA-MU, WA-PI); p 0.006, family-wise p 0.12. No other pair has more than 1.
- Kill condition met as registered: family-wise p is above 0.025 in both runs, and the run with three shared signs has a single new case.
- What remains: A ~ JA is the first pair in the explore half and again on new material, in both runs. The pair was named before the test, so the family-wise bar was stricter than the question needed; the pointwise p values (0.028 and 0.006) would pass a Bonferroni of two. That reading was not registered and is not claimed. The alternation stays an open lead.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met
- Adversary verdict, 2026-12-24: WEAKENED (batch 4, P2): one of the three new cases is a pair of otherwise equal words
- Ledger status, 2026-12-24: Dead. The kill condition is met.

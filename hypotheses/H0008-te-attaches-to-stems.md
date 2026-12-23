---
id: H0008
title: Final TE attaches to words that also stand bare
date: 2026-12-23
layer: structure
track: morphology
builds_on: [D24]
status: registered
---

## Claim

Corpus test of D24: words ending in TE are more often "an attested word plus TE" than chance, as a suffix or clitic would be.

## Prediction

`tools/affix_stats.py --corpus la`, part 4, final side: TE has at least 3 attachments and p below 0.05 against the redeal null. All other signs are reported with the same test, and a sign counts only if its p survives a Bonferroni correction over the signs listed.

## Test

- Script: `tools/affix_stats.py`, part 4
- Data: open split, real sign names, clean word types of 2+ signs (stems of 2+ signs)
- Statistic: number of types stem + TE whose stem is an attested type
- Null baseline: final signs redealt among types of the same length, 2,000 times

## Kill condition

Fewer than 3 attachments for TE, or p at or above 0.05.

## Free choices

- Stem must be an attested word (alternative: stem shared with any other ending): 2 options
- Minimum stem length 2: 2 options

## Controls

- Linear B cut to Linear A size: the enclitics come out (DE p 0.014, QE p 0.03), next to JO
- Synthetic: nothing below p 0.08

## Outcome

- 2026-12-23, script at commit 46a9dff, `--corpus la --perms 2000`: TE is not among the signs that attach to an attested stem above chance. The signs that do best are JA (6 against a redealt mean of 2.0, p 0.0075) and ME (3 against 0.55, p 0.0095); neither survives a Bonferroni correction over the 20 or so final signs tested.
- Kill condition met. On the open split, final TE is frequent (second strongest final outlier, H0005) but there is no evidence that it is added to words that also stand bare.
- Ledger status: Dead
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

---
id: H0017
title: The corpus fraction values are the best the open sums allow
date: 2026-12-23
layer: structure
track: accounting
builds_on: [H0001, H0013]
status: tested
---

## Claim

With the fraction signs treated as unknowns, no assignment from the candidate set closes more total sums than the values the corpus gives.

Disclosure: before writing this file the author printed every record of the open split that holds the total word (anonymised), and the counts of fraction glyphs and their corpus values. The rules below were then fixed in code and checked on synthetic documents only. The prediction is therefore not blind; the shuffle uses the same rules.

## Prediction

The corpus values close more sums than on shuffled quantities (p below 0.05) and equal the maximum over all assignments.

## Test

- Script: `tools/acct_fractions.py --corpus la@anon --perms 200`
- Data: open split only, anonymised, faces of one object joined (field doc)
- Statistic: number of checkable sums with fractions that close
- Null baseline: quantities without a broken number shuffled within each document, 200 times, best assignment searched again on each shuffle

## Kill condition

Another assignment closes strictly more sums than the corpus values, or the corpus values do not beat the shuffle at p below 0.05.

## Free choices

- 13 candidate values per glyph, independent (two glyphs may share a value)
- Composite glyphs are the sum of their parts
- Candidate item sets as in H0013
- Approximate readings (editor's doubt) count with their glyph
- Unglyphed fractions keep the corpus value
- A glyph is pinned only if all maximal assignments agree on it; a glyph supported by a single sum is weak and reported as such

## Controls

- acct-syn:1 and acct-syn:2 (planted values 1/2, 3/4, 1/4): all three recovered uniquely
- acct-null:1: at most 1 sum closes
- Shuffled text: the null of the test itself
- Decoy language: not involved

## Outcome

Appended after the test. Never edit the sections above once this is filled in.

- 2026-12-23, script at commit 5c8a3fc, `--perms 200`: 8 checkable sums with fractions in 7 documents. Corpus values close 2 (O0371:12, O1142:3); shuffled mean 0.26, p 0.010. The maximum over all assignments is 3, reached by 296 assignments.
- Kill condition met: other assignments close strictly more than the corpus values. No glyph is pinned down: O0371:12 closes whatever the values, the third sum comes from changing a glyph that only one equation constrains, and F07 = 1/2 rests on the single sum O1142:3 (see tools/acct_detail.py).
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met
- Adversary verdict, 2026-12-24: STANDS (batch 4, P5)
- Ledger status, 2026-12-24: Dead. The kill condition is met.

---
id: H0049
title: Some single signs written alone have a fixed place before goods signs or before numbers
date: 2026-12-24
layer: structure
track: word classes
builds_on: [H0042]
status: registered
---

## Claim

Linear A accounts hold many single signs written as a word of their own (1,119 clean ones in the open split, 214 of them before a number and 36 before a goods sign). In Linear B such signs are short forms with a function: adjuncts that qualify a goods sign, or units that are counted. If Linear A used them the same way, some single signs stand before a goods sign, or before a number, more often than the other words of their texts.

## Prediction

`tools/word_before.py --corpus la@anon --min-len 1 --max-len 1`: at least one single sign has a family-wise p below 0.025 in the role "before goods" or in the role "before a number".

What was seen before registration: the counts in the claim (how many single signs, and what kind of token follows them, over all signs together). Not which signs.

## Test

- Script: `tools/word_before.py` with `--min-len 1 --max-len 1` (all clean words of 1+ signs are places; only single signs with four or more uses are tested)
- Data: open split, anonymised; texts with two or more words
- Statistic: uses of a single sign directly before a logogram, or directly before a number or fraction
- Null baseline: the words of each text dealt out again among its word places, 20,000 times; family-wise p over all tested signs (`lab.familywise`)

## Kill condition

No single sign under family-wise p 0.025 in either role.

## Free choices

- Two roles: Bonferroni 2
- Minimum of four uses: 1
- Damaged words keep their place and are not counted: 2

## Controls

- Known answer, run before registration on all of Linear B (`--corpus lb --min-len 1 --max-len 1`, 1,000 deals): before goods the test finds MI, PE, PA, O, KI, KU (family-wise p 0.003) and NE (0.025), the known adjuncts; before a number DI, PA and O (0.001). A cut of Linear A size holds only about 24 single signs, so the control is the whole corpus and not a cut.
- The null is the shuffle. As a check the test is also run on texts whose words were dealt out once (`--deal-once`).

## Outcome


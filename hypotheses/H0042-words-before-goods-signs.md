---
id: H0042
title: Some words stand before a sign for goods more often than chance
date: 2026-12-24
layer: structure
track: word classes
builds_on: [H0016, H0028]
status: registered
---

## Claim

Arithmetic showed no second function word (H0016), but position can show one. On anonymised signs at least one word type stands directly before a sign for goods more often than a random placing of the words of its texts would give. Such a word is a term for a kind of entry and not a name.

## Prediction

`tools/word_before.py --corpus la@anon`: some word type has a family-wise p below 0.025 in the role "before goods". The role "before a number" is reported; the total word is expected there.

Note on what was seen first: a descriptive table of the commonest words of the open split (what follows each) was printed before this registration, and one word in it is followed by a sign for goods in 13 of 16 uses. This test asks whether that is more than chance given the texts it stands in. It is a check of something already looked at, not a discovery on fresh data.

## Test

- Script: `tools/word_before.py`
- Data: open split, anonymised; clean words of 2+ signs; texts with two or more such words; types with four or more uses
- Statistic: uses of a type directly before a logogram (dividers and line breaks aside)
- Null baseline: the words of each text dealt out again among its word places, 5,000 times; family-wise p over all types by the smallest pointwise p

## Kill condition

No type under family-wise p 0.025 in the role "before goods".

## Free choices

- Two roles: Bonferroni 2
- Minimum of four uses, words of 2+ signs: 1 each
- Damaged words keep their place and are not counted: 2

## Controls

- Linear B cut to Linear A size: run once before registration to see that the script works (`lb-cut:1`, 1,000 deals). Seeds 2 to 4 are run after registration and reported.
- Shuffled text: the null is the shuffle. As a check the same test is run on texts whose words were dealt out again once (`--corpus` unchanged, see Outcome).
- Synthetic text has no logograms.

## Outcome


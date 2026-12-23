---
id: H0034
title: The fit between the total word and a word for "all" is not specific to one language
date: 2026-12-24
layer: interpretation
track: language
builds_on: [H0001, H0023]
status: registered
---

## Claim

The total word is the one Linear A word whose meaning the texts themselves show (H0001). It has been compared with Semitic kull "all". A fit of this kind is common by chance: a sizeable share of unrelated languages has a word of a total-like meaning with the same two consonants, K then R or L.

## Prediction

`tools/total_etym.py`: under the rule "skeleton" with the core meanings, at least 10 percent of the living languages that are not Semitic fit. The Semitic lists are expected to fit.

## Test

- Script: `tools/total_etym.py --nelex-dir sources/lexica/northeuralex --kaphtor <kaphtor data dir>`
- Data: no Linear A text is read. The form KU-RO and its meaning come from H0001. NorthEuraLex (107 living languages, meanings by concept id) and the kaphtor lists that carry glosses.
- Statistic: the number of languages in which a word with a total-like meaning fits, under three rules (skeleton, vowel, spelled; defined in the script).
- Null baseline: for each language the share of all its words that fit, and from it the probability that at least one of its total-like words fits. The decoy languages are the baseline for the Semitic fit.

## Kill condition

Under the rule "skeleton" with the core meanings fewer than 5 percent of the non-Semitic living languages fit. A Semitic fit would then stand out and becomes an Open lead.

## Free choices

- Meaning list: 2 (core, 8 concepts; wide, 15 concepts), fixed in the script before the run
- Fit rule: 3 (skeleton, vowel, spelled)
- Consonant classes of `tools/spell.py`, with r and l as one series as in Linear B: 1
- Gloss patterns for the ancient lists: 1 English, 1 German

## Controls

- Linear B: no recovery test is possible with one word. The Greek word behind the Linear B total word TO-SO means "so much", which is not in the meaning list: a reminder that the meaning list is itself a free choice.
- Shuffled text: not applicable, no text is read.
- Decoy language: the test is the decoy measurement.

## Outcome


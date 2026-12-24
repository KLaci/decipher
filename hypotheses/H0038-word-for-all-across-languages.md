---
id: H0038
title: A word for "all" with the consonants of the total word is rare outside Semitic
date: 2026-12-24
layer: interpretation
track: language
builds_on: [H0034]
status: registered
---

## Claim

H0034 found, against its own prediction, that almost no unrelated language has a K-R word of a total-like meaning. This file repeats the count on a second and much larger database, for the one meaning "all": outside Afro-Asiatic the fit is rare, inside Semitic it is common.

## Prediction

`tools/total_etym_asjp.py`, one doculect per language, rule skeleton:

1. Outside Afro-Asiatic, fewer than 2 percent of the languages with a word for "all" fit.
2. Among the Semitic languages at least 30 percent fit.

## Test

- Script: `tools/total_etym_asjp.py --asjp-dir sources/lexica/asjp`
- Data: the ASJP database (lexibank release), concept 9 "all". No Linear A text is read.
- Statistic: share of languages whose word for "all" has exactly the consonants K, R (r and l as one series), by group and by family
- Null baseline: the languages outside Afro-Asiatic are the baseline for the Semitic share

## Kill condition

Outside Afro-Asiatic 5 percent or more of the languages fit, or fewer than 10 percent of the Semitic languages fit.

## Free choices

- Meaning: "all" only, the one concept of this database that names a total: 1 ("many" and "full" are also in it and are not used)
- Rule: skeleton (registered), vowel (reported): 2
- One doculect per Glottolog language, the first in the file: 1
- Loans from Arabic are not removed; fits are listed by family so that they can be seen

## Controls

- Decoy language: the test is the decoy measurement.
- Shuffled text and Linear B: not applicable, no text is read.

## Outcome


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

- 2026-12-24, script at commit 33dc9b9. Output: `out/H0038-asjp-all.txt`.
- Outside Afro-Asiatic: 1,402 languages with a word for "all" in 228 families. 24 fit the skeleton (1.7 percent), 12 with U or O as first vowel (0.9 percent). Prediction 1 met.
- Semitic: only 4 languages have the word in this database; 2 fit (50 percent). Prediction 2 met, on a sample too small to mean much. Other Afro-Asiatic: 3 of 22.
- 15 of the 228 families have at least one fit. At least five of the 24 fits are loans of Arabic kull (Brahui, Berta, Fur, Gula Iro, Kazakh); without them the share is 1.4 percent.
- Kill condition not met. The count of H0034 is confirmed on a second database: a word for "all" with the consonants of the total word turns up in about one unrelated language in sixty.
- What this does and does not show. For one language named in advance the fit has a chance of about 0.017. But the language was not named in advance by this project: about ten families and some thirty languages have been tried against Linear A by others, and the chance that at least one of thirty offers such a word is about 0.4. The comparison with Semitic kull therefore stays an Open lead and no more. A loan of an accounting term would explain it as well as kinship.
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q2): rarity stands at 0.6 to 2.0 percent; 0.017 and 0.4 become 0.033 and 0.63 under the rule the Arabic form needs
- Ledger status, 2026-12-24: Probable. Only the rarity of the strict fit stands, which is not evidence for Semitic.

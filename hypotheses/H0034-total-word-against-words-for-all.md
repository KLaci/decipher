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

- 2026-12-24, script at commit 6965d96. Output: `out/H0034-total-etym.txt`.
- Living languages, core meanings, rule skeleton: 2 of 107 fit. Hebrew (hakol, "everything") and Kazakh (a word for "everything" that is a loan from Arabic kull). Without Arabic and Hebrew: 1 of 105, 1 percent. Rule vowel: 1 of 105 (the same Kazakh loan). Rule spelled: 0 of 107.
- Standard Arabic is entered with its article (alkull), which the rule does not strip, so it does not count as a fit here.
- The share expected from the shape of each language's words was 13.8 of 105. Words with these meanings are far less often two-consonant K-R words than words in general, so the shape baseline is not a fair null; the count over the decoy languages is the one to use.
- Wide meanings (adding end, finish, heap, part, piece): 15 of 105, 14 percent. Nine of them are one Arabic loan for "end" in languages of the Caucasus, Iran and Central Asia. Native fits: Greek, Icelandic, Nganasan, Ossetian, Avar, Dargwa, Lezgian.
- Ancient lists: Akkadian (kalu), Hebrew (kol and five more), the Aramaic roots (kll, klh, qhl) and Proto-Semitic fit. With 50 to 66 total-like glosses in a list the chance of at least one fit is 0.72 to 0.77, and a Hittite list fits as well, so the large lists carry no weight. Only the living languages, with the same eight concepts each, are comparable.
- Kill condition met: fewer than 5 percent of the non-Semitic living languages fit under the registered rule. The claim that such a fit is common is dead. As registered, the Semitic fit stands out and becomes an Open lead: under the narrow meanings no unrelated language has an independent fit (0 of 104, upper 95 percent bound about 3 percent), under the wide meanings about one language in fifteen has.
- Limits: one word. The final vowel of KU-RO is not explained by kull. Semitic is one of about ten families that have been proposed for Linear A, and it was chosen by scholars who knew this word. The database has eight core concepts and no entry for "whole" or "sum".
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q2): rarity stands; under the Linear B spelling rules no Semitic form fits
- Ledger status, 2026-12-24: Dead. The kill condition is met.

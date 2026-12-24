---
id: H0028
title: Some words open or close texts more often than their frequency explains
date: 2026-12-24
layer: structure
track: word classes
builds_on: [H0001]
status: registered
---

## Claim

Administrative texts have headings and closing terms. On anonymised signs, at least one word type stands first in its texts, or last, more often than a random order of the words would give.

## Prediction

`tools/word_roles.py --corpus la@anon`: some word type has a family-wise p below 0.025 in the role "first" or in the role "last". The total word S156-S133 (H0001) is expected among the late words but need not be last, since its number follows it and other entries can come after.

## Test

- Script: `tools/word_roles.py`, developed on Linear B and synthetic text
- Data: open split, anonymised, texts with three or more clean words of 2+ signs, word types in three or more texts
- Statistic: texts in which the type is the first word, and the last word
- Null baseline: word order shuffled inside each text, 5,000 times; family-wise p over all types by the smallest pointwise p

## Kill condition

No type under family-wise p 0.025 in either role.

## Free choices

- Two roles: Bonferroni 2
- Minimum of three texts, words of 2+ signs, texts of 3+ words: 1 option each
- Record sides are separate texts: 2 options

## Controls

- Linear B cut to Linear A size, two seeds: PU-RO (Pylos, the heading of a tablet) is first in 3 of 3 and 4 of 4 texts, family-wise p 0.10 and 0.0075. PE-MO (seed) and KO-WO (boy) are last in 6 of 7 and 6 of 6, 6 of 6 and 12 of 13 texts, family-wise p 0.0005 to 0.03.
- All of Linear B: the same words and more, all at the floor.
- Synthetic: smallest family-wise p 0.14. Words dealt out again among texts: no type in three texts.

## Outcome


- 2026-12-24, script at commit fcc72b1, `--corpus la@anon`, 5,000 shuffles: 85 texts of three or more words, 18 word types in three or more texts.
- Role "last": S156-S133 is the last word in 15 of its 21 texts, expected 4.3, family-wise p 0.0002. Next is S103-S133 with 4 of 8, family-wise p 0.45.
- Role "first": S021-S148-S075-S117-S080-S168 in 3 of 3 texts (family-wise p 0.05), S113-S081 in 3 of 4 (0.10). Neither passes.
- Kill condition not met. Key opened after the run: S156-S133 is KU-RO, the total word of H0001, now placed by position alone. S103-S133 is KI-RO. The two near misses in the first role are A-TA-I-*301-WA-JA (the opening of the stone vessel formula, H0024) and KA-PA.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: PASS
- Ledger status, 2026-12-24: Solid, it survives the correction, the Linear B control and the adversary, within one site

- Post hoc, 2026-12-24: `tools/word_roles.py` had the family-wise p formula that the adversary faulted in batch 4. Replaced by `lab.familywise` and rerun with 20,000 shuffles (`out/posthoc/H0028-fwfix.txt`): role last, the total word in 15 of 21 texts against 4.27, above every shuffle, family-wise p 0.00005; role first, best type 3 of 3 texts, family-wise p 0.050. The outcome above is unchanged.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 3 texts of 3+ words that hold KU-RO, all at Haghia Triada, count 2 against 0.44 expected, p 0.0518. A miss counts from 8 texts. Status after: Solid.

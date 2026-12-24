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

- 2026-12-24, script at commit 4378262 (the `--deal-once` control option was added after registration and does not touch the test). Outputs: `out/H0042/`.
- `--corpus la@anon`, 5,000 deals: 143 texts of two or more words, 16 word types with four or more uses. Role "before goods": S003-S138 stands before a sign for goods in 12 of its 14 uses, expected 8.0, pointwise p 0.006, family-wise p 0.0086. No other type is near (next family-wise p 0.95).
- Role "before a number": S156-S133 in 22 of 29 uses, expected 18.3, family-wise p 0.057. Not under the bar.
- Kill condition not met. Key opened after the run: S003-S138 is SA-RA2, S156-S133 is KU-RO. On the named corpus the same run gives family-wise p 0.019 for SA-RA2.
- Controls. Words dealt out once before the test, three seeds: smallest family-wise p 0.15, 0.52, 0.92. Linear B cut to Linear A size, seeds 1 to 4: PE-MO (seed, before the grain sign) passes in 4 of 4 with family-wise p 0.001 or less, KA-KO (bronze, before the bronze sign) in the cut that holds it; the words the test finds there name or describe the goods.
- Limits: all uses are from one site. The excess is 12 against 8, because the texts that hold the word are full of goods signs. The p does not survive a correction over the hypotheses of this pass.

- Post hoc, 2026-12-24: `tools/word_before.py` had the family-wise p formula that the adversary faulted in batch 4. Replaced by `lab.familywise` and rerun with 20,000 deals (`out/posthoc/H0042-fwfix.txt`): 12 of 14 uses against 8.02, pointwise p 0.0071, family-wise p 0.0094. The outcome above is unchanged.
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q4): p 0.059 with the first word held in place
- Ledger status, 2026-12-24: Open. The pass fails the correction and was seen before registration.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 3 uses of SA-RA2, count 3 against 1.50 expected, p 0.1250, Holm p 0.6250; a miss does not count at this size. Status after: Open.

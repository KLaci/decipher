---
id: H0035
title: The arithmetic method recovers the known total word of solved accounting scripts
date: 2026-12-24
layer: structure
track: accounting
builds_on: [H0001]
status: registered
---

## Claim

The method of H0001 (a word whose number equals the sum of the entries before it) recovers the known total word of a solved accounting script from a sample of the size of the Linear A accounts. The adversary found that the registered Linear B control of H0001 does not do this, partly because the entry reader cuts one measured Linear B quantity into several entries.

## Prediction

A. Sumerian accounts (CDLI). In 20 random draws cut to the size of the Linear A accounts (`cun-entries:970:<seed>`, seeds 1 to 20; Linear A has 970 entries in 144 documents) a spelling of the Sumerian total word (szunigin, szu-nigin2 or szu-nigin) is the word with the most sum hits, with family-wise p below 0.01, in at least 15 draws. The same with 144 documents (`cun:144:<seed>`).

B. Linear B with each measured quantity joined into one number (`lbm`): on all of Linear B a form of the total word (TO-SO, TO-SA, TO-SO-DE, TO-SA-DE, TO-SO-PA) is the word with the most sum hits, with family-wise p below 0.05. At Linear A size (`lbm-entries:970:<seed>`, seeds 1 to 10) the result is reported; a pass is not expected there, because few Linear B tablets carry a sum of their own entries.

## Test

- Script: `tools/acct_totals.py`, unchanged since H0001. New corpus selectors in `tools/lab.py`. The cuneiform control corpus is built by `tools/build_cdli.py`.
- Data: no Linear A. Sumerian texts of the CDLI transliteration dump with three or more exact counts, one in eight by hash (2,841 texts). Linear B from DAMOS as before.
- Statistic and null: as in H0001. Quantities are shuffled among the entries of a document, 2,000 times; the p of a word is family-wise over all words.

## Kill condition

Part A: fewer than 10 of the 20 draws of 970 entries return the total word at family-wise p below 0.01. The method then has no known-answer control at Linear A size. Part B is reported as passed or failed on its own and does not rescue part A.

## Free choices

- Reader for the cuneiform numbers, fixed before the run: only count numerals are exact quantities; numbers after the words for day, month and year are skipped; measured quantities are inexact and break a run. 1 option, others possible.
- Size matching: by entries (970) or by documents (144): 2
- Linear B metrology (dry unit 10 T, liquid unit 3 S, T and S 6 V, V 4 Z; L 30 M, M 4 N, N 12 P; wool unit 3 M) and the lists of dry and liquid commodities: written from memory of the handbooks, to be checked. 1 option.
- Forms that count as the known answer: listed above.

## Controls

- The shuffled and synthetic controls of the method were run for H0001.
- Here: in each draw the best word that is not the total word is reported with its family-wise p. It should not pass.

## Outcome


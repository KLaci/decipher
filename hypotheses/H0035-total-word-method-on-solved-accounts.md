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

- 2026-12-24, scripts at commit 6965d96 (`tools/acct_totals.py` unchanged since H0001). Outputs: `out/H0035/`.
- Part A, Sumerian accounts, 970 entries (73 documents on average): the total word is the word with the most sum hits in 0 of 20 draws. It is among the twelve most hit words in 4 draws and has a pointwise p below 0.01 in 1. Another word passes family-wise at 0.01 in 9 draws. The most hit words are u4 (6 draws), mu (6), udu (3), niga (2), iti, ki, masz2.
- Part A with 144 documents: on top in 0 of 20; among the twelve most hit in 6; pointwise p below 0.01 in 2. Another word passes family-wise at 0.01 in 17 draws (mu 7, u4 5, udu 3, ki 2, iti 2, gu4 1).
- Part B, all of Linear B with measured quantities joined: 643 documents, 4,658 entries, 82 sum-hit entries against 77.2 in the shuffle (p 0.27). TO-SO-DE is the most hit word with 4 hits in 99 entries, family-wise p 0.82; TO-SO 3 in 63. At 970 entries (10 draws): a form of the total word is on top in 2 draws, never below family-wise p 0.27.
- Kill condition met. The method does not recover the known total word in either solved script, at Linear A size or on the whole of Linear B.
- What the numbers show. In the Sumerian accounts the method does find words that stand before sums, with family-wise p at the floor, but they are not the total word: mu (year), u4 (day), iti (month) and ki open the closing formula of a tablet, after which the total is often written as a bare number, and udu (sheep), gu4 (ox) and niga are the goods of the entry before. Two features of that script defeat the reading rule: the number comes before its words, and goods are written as words where the Aegean scripts use separate signs. In Linear B the totals are there but few tablets sum their own entries, so there is next to nothing to find. Neither corpus is a fair known answer for this method, and I have no third one.
- Consequence for H0001: it keeps the status the ledger gave it. The Sumerian run adds a caution to its reading: the method shows that the number after a word is a sum, not what the word means.
- Adversary verdict, 2026-12-24: STANDS (batch 5, Q5): fairer readers do not rescue the control
- Ledger status, 2026-12-24: Dead. The method does not recover the known total word.

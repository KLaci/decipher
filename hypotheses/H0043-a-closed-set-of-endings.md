---
id: H0043
title: Five endings, RA, RE, RO, TE and TI, alternate with each other on shared stems
date: 2026-12-24
layer: structure
track: affixes
builds_on: [H0009, H0039]
status: registered
---

## Claim

No pair of endings recurs on two stems (H0009). The adversary found afterwards, on the open split, that the endings of the stems that take more than one are not scattered: five of them, RA, RE, RO, TE and TI, alternate with each other on six stems (SI-DA, A-DA, DA-TA, TA-NA, MA-TE, SA-MA), 8 of the 10 possible pairs, each once. A count of triangles in the graph of ending pairs gave 7 against 3.6 (p 0.005 before, 0.035 after correction for the looks taken). This was seen in the data and is not evidence yet. If it is a real system, new stems will take their endings from the same five.

## Prediction

On text that no one has looked at for this purpose (the locked documents, or new finds): take the clean word types of 3+ signs of the whole corpus, cut the last sign off, and keep the stems that have two or more endings, that are not one of the six stems above, and that have at least one word found only in the unseen text. Among the ending pairs of these stems, the number with both endings in the set RA, RE, RO, TE, TI is at least 2 and is above what a redeal of the final signs among the same words gives, p below 0.05.

## Test

- Script: to be written against the statistic of `tools/adversary/b3_n2b.py`; the rule above fixes what it counts
- Data: the locked documents together with the open split. Not available to the agent that wrote this file.
- Statistic: ending pairs inside the set of five, on new stems
- Null baseline: the final signs dealt out again among the words of those stems, no ending twice on a stem, 5,000 times

## Kill condition

p at or above 0.05. If fewer than three stems qualify, the test has no power and the lead stays open without a verdict.

## Free choices

- The set of five endings, fixed here: 1
- Stem is the word without its last sign; stems of 2+ signs: 1
- New evidence means at least one word of the stem occurs only in unseen text: 1

## Controls

- Linear B cut to Linear A size has a two-ending system and no triangles (adversary batch 3), so this statistic has no positive control there.
- Shuffled text: the adversary's triangle count is empty on shuffled, redealt and synthetic text (0 of 60 runs at 0.05).

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Open. Not run; needs unseen text.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): FAIL, its registered kill condition: size 12 stems with 2+ endings and a new word, pairs inside the set 0 against 0.37 expected, p 1.0000, Holm p 1.0000. The same test says FAIL in 399 of 400 parts of the open split (1.00 of all parts, 399 of 399 parts with a verdict), and Linear B gives it no positive control. Status after: Dead.

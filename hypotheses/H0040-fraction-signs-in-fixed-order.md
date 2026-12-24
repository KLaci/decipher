---
id: H0040
title: Compound fractions are written in a fixed order, the larger value first
date: 2026-12-24
layer: structure
track: accounting
builds_on: [H0017]
status: registered
---

## Claim

The sums could not fix the value of any fraction sign (H0017). The order of the signs can still say something: when two different fraction signs stand together, they stand in a fixed order, and it is the descending order of the values given in the corpus.

## Prediction

`tools/fraction_order.py --corpus la`:

- A. Pairs of neighbouring, different fraction glyphs stand in the commoner order of their kind more often than random turning gives, p below 0.01.
- B. Of the pairs whose glyphs both have a corpus value, at least 80 percent have the larger value first, binomial p below 0.01.

## Test

- Script: `tools/fraction_order.py`
- Data: open split, fraction tokens of two or more glyphs (35 tokens); glyph values from the single-glyph fraction tokens of the same split
- Statistic and null: as in the docstring of the script; 100,000 random turnings for A, exact binomial for B

## Kill condition

p of A at or above 0.05, or p of B at or above 0.05.

## Free choices

- Neighbouring pairs inside one token; pairs across tokens do not occur in this corpus: 1
- Value of a glyph: the commonest value of its single uses: 1
- Damaged and dotted compounds are kept: 2

## Controls

- Linear B has no fraction signs but writes sub-units in a fixed descending order. `--lb`, run before registration as a check of the idea: neighbouring measure signs inside one quantity have the larger unit first in 280 of 280 cases.
- Shuffled text: the null of A is the shuffle.

## Outcome

- 2026-12-24, script at commit 6780f8b. Output: `out/H0040-fraction-order.txt`.
- 28 neighbouring pairs of different fraction glyphs inside compounds, of 20 kinds. A: all 28 stand in the commoner order of their kind, p 0.0037. Only 8 pairs repeat a kind already seen, so this p is close to its floor of 0.0039. Prediction A met.
- B: 13 pairs have a corpus value for both glyphs; the larger value is first in 10 (77 percent), binomial p 0.046. Prediction B (80 percent, p below 0.01) not met.
- Kill condition not met (both p below 0.05). The result is weak: no pair of signs is ever written in both orders, and the order agrees with the corpus values in three cases out of four.
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q3): p 1.0 with the compound as unit; one reversal once the composite JE is opened
- Ledger status, 2026-12-24: Open. Prediction B failed and a general order is not shown.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 3 kinds of pair, count 6 against 3.00 expected, p 0.1250, Holm p 0.6250; all 6 pairs of these kinds stand in the open order, but three kinds cannot go below 0.125. With a coin for every pair p 0.0156, reported without a verdict; larger value first 4 of 4, p 0.0625, no verdict. Status after: Open.

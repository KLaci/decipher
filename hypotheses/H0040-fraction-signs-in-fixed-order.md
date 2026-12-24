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


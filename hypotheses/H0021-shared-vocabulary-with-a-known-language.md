---
id: H0021
title: Linear A shares vocabulary with one of the tested languages
date: 2026-12-23
layer: interpretation
track: language affinity
builds_on: [H0002]
status: registered
---

## Claim

Read with the Linear B derived values, the Linear A words share more beginnings with the word list of some known language than the sound pattern of that language alone would give.

## Prediction

`tools/lang_match.py --corpus la` with conventions `lb` and `cv`: some lexicon reaches a lexical z of 6 or more and is first among all lexica. Candidates of interest: Semitic (Akkadian, Hebrew, Syriac, Amarna Canaanite, Proto-Semitic, Arabic), Anatolian (Luwian, Hittite), Hurrian, Hattic, Greek and the substrate words in Greek. Everything else in NorthEuraLex is a decoy.

## Test

- Script: `tools/lang_match.py`, developed on Linear B and on lexica spelled as corpora
- Data: open split, word types of 3+ plain grid signs; 107 NorthEuraLex languages (local, `sources/lexica`), 13 lexica from the kaphtor data directory (local, outside the tree); the Greek list built from Linear B words is left out, because Linear A shares names with Linear B (H0010)
- Statistic: word types whose first three signs open a spelled form of the lexicon, each lexicon cut to 800 forms; second run with whole lexica
- Null baseline: 200 pseudo lexica per language, drawn from a sign-bigram chain fitted to the spelled lexicon

## Kill condition

No lexicon reaches z of 6 as the first-ranked one under either convention. Then no shared vocabulary is shown. Because of the controls below this is a failure to find, not a proof of absence.

## Free choices

- First three signs and not the whole word: 2 options
- Conventions: 3 tried on Linear B (`lbg`, `lb`, `cv`), 2 registered (Linear A shows no glide spelling, H0004)
- Lexicon size 800: 1 option, plus the whole-lexicon run
- Threshold 6: read off the controls. Bonferroni for two conventions and 120 lexica is already inside it

## Controls

- Linear B cut to Linear A size, four seeds, three conventions: the Greek list built from Linear B words reaches z +13.9 to +25.5. Modern Greek, 800 words, reaches +1.1 to +3.9 and is rank 2 to 29. So the language itself is found only with a lexicon of the right period; a descendant three thousand years younger is not enough.
- Lexica spelled as corpora: Finnish finds Karelian (+12.5), Olonets (+8.1) and Veps (+6.3); Latin finds Italian (+8.7) and nothing else; Akkadian finds no Semitic relative.
- Largest z of an unrelated lexicon in ten control runs: +4.9 (Hattic, 299 forms, 5 hits against 0.7).
- Synthetic: largest z +3.0.

## Outcome


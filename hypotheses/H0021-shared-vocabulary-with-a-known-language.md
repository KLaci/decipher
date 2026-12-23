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


- 2026-12-24, script at commit c8f121f, 200 pseudo lexica per language, 442 word types in plain grid signs, 291 of 3+ signs, 118 vocalised lexica.
- Lexica cut to 800 forms. Convention `lb`: best is Lak (10 hits against 3.6, z +3.1), then Turkish (+2.7), substrate words in Greek (+2.0). Convention `cv`: Dargwa (+3.0), substrate words in Greek (+2.4), Lak (+2.4).
- Whole lexica. `lb`: Turkish (+2.5), Lule Sami (+2.4), substrate words in Greek (19 hits against 12.2, +2.2). `cv`: Dargwa (+4.8), substrate words in Greek (21 against 11.3, +3.2).
- Named candidates, best z in the four runs: Akkadian +2.2, Hebrew +1.6, Syriac +0.5, Amarna Canaanite -0.0, Proto-Semitic -0.3, Arabic +1.5, Luwian +0.6, Hittite +1.4, Hurrian 0.0 (no hit), Hattic -0.8 (no hit), Modern Greek +0.7.
- Kill condition met: no lexicon reaches z of 6. No shared vocabulary with any of the 118 lexica is shown. By the controls this is what one also gets for Linear B against Modern Greek, so it rules out no language; it only says that none of these word lists is the language of the tablets or a close dialect of it.
- The one list that is near the top in all four runs is the substrate words in Greek (rank 2 or 3, z +2.0 to +3.2). Its hits are mostly the names already found in H0010 (PA-I-TO, MA-TE-RE, PA-RA-NE). Not significant; recorded as a lead.
- Adversary verdict: pending
- Ledger status: pending
- Adversary verdict, 2026-12-24: KILL: the negative conclusion of no shared vocabulary; the run stands only as a failure to find
- Ledger status, 2026-12-24: Dead, kill condition met for the registered claim
- Post hoc, 2026-12-24: the adversary found two transliteration bugs in the word list reader (Hebrew ch read as the Z series; the plain h of the Hittite, Luwian and Amarna lists dropped). Fixed in `tools/lexica.py` (`prep_hebrew`, `prep_laryngeal`) and rerun with convention lb: the best lexical z is unchanged (+3.12, nelex:lbe; then nelex:tur +2.69, greek-substrate-words +2.02). Hebrew goes from lexical z +1.17 (rank 11) to +0.50 (rank 29), Hittite 1936 from +1.17 to -0.28, Luwian from +0.62 to +0.96. No lexicon reaches 6. Output: `out/posthoc-lang-la-lb.txt`.

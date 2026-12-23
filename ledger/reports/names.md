# Name catalogue: Linear A words that answer to Linear B words

Date: 2026-12-24. Open split only. Sign values are the conventional shared-sign identifications. A match gives a possible sound correspondence, not a meaning.

## Tests

| Id | Question | Result | Baseline | Verdict (proposed) |
|---|---|---|---|---|
| H0030 | Do Cretan place names of the Knossos tablets match more often than other Knossos words? Near rule (final vowel), which decides | 0 of 21 | decoy lists 0.23, p 1.0 | Dead |
| H0030 | same, exact (not blind) | 2 of 21 | decoy lists 0.00 (max 0 in 10,000), p 0.0001 | description only |
| H0031 | Words with a final-vowel twin in Linear B | 16 of 390 | relabel 1.02, order 7.11, p 0.0005 both | passes |
| H0033 | Same count, final signs redealt among words | 16 of 380 | 8.86, p 0.011 (post hoc stricter version 10.47, p 0.042) | passes weakly, Open |
| H0032 | Does what follows a word differ for matched words? | 4 of 16 followed only by 1 | others 45 of 182, p 0.59 | Dead, underpowered |

Earlier: H0010 found 10 exact matches against 0.23 (relabel) and 1.44 (order).

## What passed

- Linear A and Linear B share more "word minus last vowel" strings than chance. How much more depends on the null: excess of about 15 over relabelling, about 9 over order shuffling, about 7 over redealing final signs, about 5 to 6 over the strict post hoc version.
- So roughly 5 to 9 of the 16 near pairs may be real and the rest accidents. No single pair is shown to be real.
- The Linear B side of 12 of the 16 includes a form in -O, the commonest Linear B ending. H0012 saw this; it has no test of its own here.

## What failed

- Place names are not shown to be preferred as a class. Only PA-I-TO and SE-TO-I-JA are on the list, both exact and both already known. The near rule added none. The test needed 2 near matches to reach p 0.05, and Linear B controls give it no positive control.
- Context does not separate matched from unmatched words.

## Controls

- Places, exact rule on Linear B cuts 1 to 3: 15, 12, 15 of 21 (p 0.016 or lower). Synthetic corpora: 0.
- Final-vowel twins on Linear B cuts: 18 to 23. Synthetic: 2 and 0. In Linear B, case endings produce twins, so a twin is not by itself evidence of a shared name.
- Final-consonant decoy rule: passed the relabel null on Linear A and on synthetic 2, so the relabel null alone is too easy. Read H0031 against the order null.
- Context classifier on all of Linear B: listed places are followed only by 1 in 1 of 16 cases, other words in 715 of 1,631 (p 0.0014). At Linear A size the difference is weak (p 0.03 to 0.23).

## Limits

- The place list (23 entries of 3+ signs, after McArthur 1993) was written from the model's memory of the literature and not checked against the book. Someone should check it.
- Nothing here has been to the adversary or statistician.
- Four tests were registered in this round. At 0.05 / 4, H0031 holds and H0033 only barely (0.011), and its stricter version does not.
- H0033 was added after H0031 had run. Its script was changed once, on Linear B controls, before any Linear A run.

## Catalogue

Kinds of evidence:

- E: exact sign-for-sign match. As a set, beyond both nulls (H0010).
- P: E and also a Cretan place name in Linear B. The strongest anchors.
- V: final-vowel twin. Evidence for the set only (H0031, H0033); each pair is a candidate.

The column "number after it in LA" is the quantity written after the word (a dash: none). DA-MA-TE and MA-TE-RE are ordinary Greek words in Linear B, so their match may be accidental.

### Exact

| Linear A | Linear B | LA sites (tokens) | LA support | number after it in LA | LB sites (tokens) | kind |
|---|---|---|---|---|---|---|
| A-RO-TE | A-RO-TE | Crete 1 | stone object | - | Pylos 1 | E |
| A-TI-KA | A-TI-KA | Zakros 1 | roundel | - | Knossos 1 | E |
| DA-I-PI-TA | DA-I-PI-TA | Zakros 2 | tablet | 1 5/2 | Knossos 1 | E |
| DA-MA-TE | DA-MA-TE | Kythera 1 | stone vessel | - | Pylos 1 | E |
| I-TA-JA | I-TA-JA | Haghia Triada 1 | tablet | 10 | Knossos 1 | E |
| KU-MI-NA | KU-MI-NA | Haghia Triada 1 | roundel | - | Mycenae 1 | E |
| MA-TE-RE | MA-TE-RE | Phaistos 1 | tablet | - | Pylos 1 | E |
| PA-I-TO | PA-I-TO | Haghia Triada 2 | tablet | 16/5 6 | Knossos 38 | P |
| PA-RA-NE | PA-RA-NE | Haghia Triada 2 | tablet | 1 1/2 | Knossos 1 | E |
| SE-TO-I-JA | SE-TO-I-JA | Prassa 1 | stone vessel | - | Knossos 15 | P |

### Final-vowel twins

| Linear A | Linear B | LA sites (tokens) | LA support | number after it in LA | LB sites (tokens) | kind |
|---|---|---|---|---|---|---|
| A-KA-TA | A-KA-TO | Knossos 1 | tablet | - | Knossos 2 | V |
| A-RA-NA-RE | A-RA-NA-RO | Haghia Triada 1 | tablet | 105 | Knossos 1 | V |
| A-TA-RE | A-TA-RA; A-TA-RO | Zakros 1 | tablet | - | Mycenae 1; Pylos 1 | V |
| I-KU-TA | I-KU-TO | Haghia Triada 1 | tablet | 1 | Mycenae 1 | V |
| KA-SA-RU | KA-SA-RO | Haghia Triada 1 | tablet | 6 | Knossos 2 | V |
| KA-TA-RE | KA-TA-RA; KA-TA-RO | Khania 1 | tablet | - | Knossos 1; Knossos 1, Vases - Mycenae 1 | V |
| KU-NI-TE | KU-NI-TA | Khania 1 | tablet | 10 | Knossos 1 | V |
| KU-PA-RI | KU-PA-RO | Petras 1 | tablet | 50 | Knossos 3 | V |
| PA-JA-RE | PA-JA-RO | Haghia Triada 1, Zakros 1 | tablet | 1 1 | Knossos 1 | V |
| QA-QA-RU | QA-QA-RO | Haghia Triada 3 | tablet | 6 2 | Knossos 1 | V |
| SA-MA-RO | SA-MA-RA | Haghia Triada 1 | tablet | 1 | Pylos 2 | V |
| SA-SA-ME | SA-SA-MA | Haghia Triada 1 | tablet | 1/16 | Mycenae 3 | V |
| TA-NA-TE | TA-NA-TO | Zakros 1 | tablet | 2 | Knossos 1 | V |
| TA-NA-TI | TA-NA-TO | Haghia Triada 3 | tablet | 37/4 1 1 | Knossos 1 | V |
| TA-NI-KA | TA-NI-KO | Haghia Triada 2 | roundel | - | Pylos 1 | V |
| U-RE-WI | U-RE-WE | Haghia Triada 1 | tablet | 1 | Thebes 1 | V |

## Reproduce

From the repository root, `.venv/bin/python -I tools/names_X.py --corpus la`, with X one of `places`, `near`, `context` (add `--mode test`), `stem`, `stem_check`. `tools/names_catalogue.py` takes no arguments. Outputs of this run are in `out/names/`.

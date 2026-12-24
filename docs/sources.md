# Sources: what we hold, under which terms, and a first look

Checked on 18 December 2026. Everything below is fetched by `tools/fetch_sources.sh` into `sources/`, which is not committed.

## Linear A

| Source | What it is | Licence | Note |
|---|---|---|---|
| [lineara.xyz](https://github.com/mwenge/lineara.xyz) | 1,721 records, transliterations after GORILA, images | No licence stated. The code header disclaims copyright. Images are credited to the Ecole Francaise d'Athenes | The data file is hand-edited JavaScript, not JSON |
| [pyaegean](https://github.com/ryanpavlicek/pyaegean) | Python toolkit with a bundled Linear A corpus of 1,721 records | Code Apache 2.0 | The bundled corpus is a snapshot of lineara.xyz, not an independent source |
| [kaphtor](https://github.com/plasma-ai/kaphtor) | 1,719 records reconciled from lineara.xyz and SigLA, checked against GORILA and other editions | Code Apache 2.0, own data CC BY 4.0, SigLA-derived parts CC BY-NC-SA 4.0 | Includes the partial text of the Knossos sceptre (KN Zg 57, KN Zg 58) |
| [SigLA](https://sigla.phis.me) | Palaeographic database, sign by sign, about 800 documents | CC BY-NC-SA 4.0 | Reached through kaphtor and through pyaegean's download |

The three repositories are one lineage, not three witnesses. lineara.xyz is the root, pyaegean copies it, kaphtor corrects it. The independent digital witness is SigLA, and behind both stand the printed editions (GORILA, Younger). Davis 2026 uses Younger's transcriptions, which we do not hold in machine-readable form.

Consequence for publishing: a merged corpus that contains SigLA readings can be shared only under CC BY-NC-SA 4.0, and lineara.xyz has no stated licence at all. Until that is settled the merged corpus stays out of the repository, and the repository carries the code that rebuilds it.

## Controls

| Source | What it is | Licence |
|---|---|---|
| DAMOS, via the pyaegean release asset | Linear B, 5,932 documents with transliteration and site | CC BY-NC-SA 4.0 |
| Inscriptiones Graecae XV 1, bundled in pyaegean | Cypriot Syllabary, 178 inscriptions | CC BY 4.0 |
| [NeuroDecipher](https://github.com/j-luo93/NeuroDecipher) data | Ugaritic and Hebrew cognate list, Linear B and Greek cognate list | No licence stated |
| EUPT tokens, inside kaphtor | 2,510 vocalised Ugaritic tokens | CC BY-SA 4.0 |

Open gap: a full running-text Ugaritic corpus. It is needed for the decipherability curve (track 2), not for the first two tracks.

Linear B was the main unknown before this check. It is available in bulk and the download is checksum-pinned.

## Added during the first full pass (24 December 2026)

| Source | What it is | Licence | Used for |
|---|---|---|---|
| [NorthEuraLex](https://github.com/lexibank/northeuralex), CLDF | Word lists of 107 living languages of northern Eurasia, about 1,000 meanings each, in one transcription | CC BY 4.0 | Decoy languages for every language test (H0021 to H0023, H0026, H0027, H0034) |
| [ASJP](https://github.com/lexibank/asjp), CLDF | 40 basic meanings in several thousand languages | CC BY 4.0 | The rate of a word shape for "all" across language families (H0038) |
| [CDLI data dump](https://github.com/cdli-gh/data) | Transliterations of about 135,000 cuneiform texts | No licence stated in the repository | A second solved accounting corpus: Sumerian accounts as a known answer for the total word method (H0035) |
| Word lists inside kaphtor (`data/contact`, `data/ane/hittite-open-lexicon`, `data/semitic-roots`, `data/pre-greek`, and the root lists in `data/linear-a`) | Akkadian, Hebrew, Syriac, Aramaic, Amarna Canaanite, Hittite (two lists), Luwian, Hurrian, Hattic, Egyptian, Semitic roots and substrate words in Greek, of uneven quality and size | As stated per list upstream | Ancient comparison lists in the language tests |
| IG XV 1 records inside kaphtor | 311 inscriptions in the Cypriot syllabary | CC BY 4.0 | Looked at as a second solved syllabary. Only 273 clean Greek words of 2+ signs, too few for a control, so not used |

All are fetched by `tools/fetch_sources.sh` at pinned commits with checksums, except the lists inside kaphtor, which come with that repository. None of it is committed here.

## First look: how far the Linear A sources disagree

`python3 -I tools/source_diff.py sources/upstream`. Token = one word, number or logogram. Line breaks ignored.

| Comparison | Records that differ | Tokens that differ |
|---|---|---|
| pyaegean snapshot against lineara.xyz today | 33 of 1,721 (1.9%) | 51 of 6,406 (0.8%) |
| lineara.xyz against kaphtor | 320 of 1,711 shared (18.7%) | 942 of 6,385 (14.8%) |
| The same, ignoring damage brackets | 209 of 1,711 (12.2%) | 500 of 6,385 (7.8%) |
| SigLA against GORILA, as flagged by kaphtor | 106 of 713 records with a SigLA entry | not counted yet |

Reading these numbers: they are upper bounds on real disagreement. Many differences are notation (how a broken edge, a ligature or a fraction is written). Sorting notation from substance, sign by sign, is the corpus audit of Phase 1. What the numbers already show is that a study gets a different text in about one record in eight depending on which repository it loaded, before any analysis starts.

## First look: can the data reproduce a figure from Davis 2026?

Chapter 6 of the book counts the unique word-internal pairs formed by the 50 syllabograms that Linear A and Linear B share. `tools/pair_counts.py` recounts them from kaphtor (Linear A) and DAMOS (Linear B). First run, nothing tuned.

| Count | Book | Ours |
|---|---|---|
| Pairs attested in Linear A | 841 | 840 |
| Pairs attested in Linear B | 1,527 | 1,498 |
| Attested in both | 607 | 600 |
| Linear A pairs absent from Linear B | 234 | 240 |
| Linear B pairs absent from Linear A | 920 | 898 |

Within 2 percent everywhere, from a different Linear A edition and a naive tokeniser. This is not a replication of any hypothesis yet. It says the corpora are close enough to the book's for a replication to be meaningful, and that the Linear B gap of 29 pairs is the first thing to explain.

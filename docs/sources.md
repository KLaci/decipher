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

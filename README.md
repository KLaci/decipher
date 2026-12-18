# decipher

A personal research project on what AI agents can and cannot establish about Linear A, the undeciphered script of Minoan Crete.

The aim is not to propose a decipherment. It is to build a judge that can tell a true reading from a false one, prove that judge on solved scripts, and only then point it at Linear A. A rigorous null result counts as success. The full reasoning is in [docs/brief.md](docs/brief.md).

## Status

Preparation, December 2026. Nothing here is a finding yet.

- The 50 hypotheses of Davis 2026 are encoded as the starting prior: [priors/davis-2026.yaml](priors/davis-2026.yaml).
- The locked test set is fixed: [locked/](locked/README.md).
- First look at the sources, their licences and how far they disagree: [docs/sources.md](docs/sources.md).
- Working rules: [docs/protocol.md](docs/protocol.md).
- What a replication of Davis 2026 has to reproduce: [docs/davis-replication.md](docs/davis-replication.md).

Plan: corpus audit first, then a replication of Davis 2026. Go or stop review in June 2027.

## Layout

| Path | What it holds |
|---|---|
| `data/` | What is on the clay: the merged corpus and the record of disagreements between sources |
| `structure/` | Patterns that hold whatever the language is, computed on anonymised signs |
| `interpretation/` | Readings in terms of a language or a meaning |
| `hypotheses/` | One file per hypothesis, with its failure condition, committed before the test runs |
| `ledger/` | The evidence ledger: what is solid, probable, open or dead |
| `priors/` | Published hypotheses we start from |
| `locked/` | The ids of the held-out fifth of the corpus |
| `tools/` | Deterministic scripts. The code makes the claims |
| `sources/` | Upstream corpora and reading material, fetched locally, never committed |

## Getting the data

```sh
tools/fetch_sources.sh
python3 -I tools/source_diff.py sources/upstream
python3 -I tools/pair_counts.py sources/upstream/kaphtor/data/linear-a/corpus.json sources/controls/damos/damos-corpus.json
```

Upstream data keeps its own licence and is not redistributed here. See [docs/sources.md](docs/sources.md).

## Licence

Everything original in this repository, code, text and data alike, is dedicated to the public domain under [CC0 1.0](LICENSE). Use it for anything, with or without credit.

This covers only our own work. The upstream corpora and the books we study keep their own terms and are not part of the repository; see [docs/sources.md](docs/sources.md). The hypotheses in `priors/` are our own restatements of published claims and cite their source.

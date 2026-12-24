# decipher

A personal research project on what AI agents can and cannot establish about Linear A, the undeciphered script of Minoan Crete.

The aim is not to propose a decipherment. It is to build a judge that can tell a true reading from a false one, prove that judge on solved scripts, and only then point it at Linear A. A rigorous null result counts as success. The full reasoning is in [docs/brief.md](docs/brief.md).

## Status

First full pass finished on 24 December 2026. The result is in [docs/verdict.md](docs/verdict.md), and the status of every claim is in [ledger/ledger.md](ledger/ledger.md).

In short: Linear A is not deciphered here, and the pass measures why. One word closes the accounts of one archive. The recurring words on the stone vessels keep one order. Three signs prefer the end of words. Ten words recur in Linear B. Three regions of Crete share spellings with the south. Two common kinds of argument (sign pairs "2 standard deviations above chance", Semitic roots "above chance") are shown not to work. No word is translated, no grammar is shown, and no language is identified or excluded. The same methods on Linear B cut to the size of Linear A find recurring endings and Linear B's spelling habits. The ledger holds 2 claims as Solid, 10 as Probable, 14 as Open and 26 as Dead.

- 52 hypothesis files in [hypotheses/](hypotheses/): 46 tests, each pushed before it ran, and 6 leads registered for unseen text.
- Six adversary reports, an accounting audit, a name catalogue and a literature check in [ledger/reports/](ledger/reports/).
- The 50 hypotheses of Davis 2026 were the starting prior: [priors/davis-2026.yaml](priors/davis-2026.yaml). What this pass can say about them is in the verdict.
- Working rules: [docs/protocol.md](docs/protocol.md). Background: [docs/brief.md](docs/brief.md). Sources and licences: [docs/sources.md](docs/sources.md).

Still owed: the one scoring of the surviving hypotheses on the locked fifth of the corpus ([locked/](locked/README.md)), which agents are barred from and which is the owner's to start, and a check by a specialist.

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

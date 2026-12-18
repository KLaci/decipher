# Working rules

The seven rules of the brief ([brief.md](brief.md), section 10), made operational. Decisions taken on 18 December 2026.

## Frame

- Time box: six months. Go or stop review in mid June 2027.
- Order: corpus audit (track 1), then replication of Davis 2026 (track 3). Everything else waits.
- The repository is public from the first commit of work, so the git history is the pre-registration.
- Model budget: about 100 USD of API a month. The strongest model is used only for the proposer and the adversary. Statistics are plain code.
- Success: any result that is checkable and survives the adversary, including "this cannot be determined from this corpus". A null result is written up like any other.

## The three layers

1. `data/`: what is written on the objects. Only the corpus keeper changes it, and every change cites an edition.
2. `structure/`: language-blind patterns, computed on anonymised sign ids.
3. `interpretation/`: meanings and language comparisons.

Work on a higher layer never edits a lower one. If an interpretation needs a different reading of a sign, that is a request to the corpus keeper, with a source.

## Life of a hypothesis

1. A file in `hypotheses/` from [the template](../hypotheses/TEMPLATE.md): the claim, the prediction, the test, the null baseline, and the result that would kill it. Committed and pushed before the test is run.
2. The test is a script in `tools/` or next to the hypothesis. It runs on the open part of the corpus only.
3. The adversary gets the claim and the script, not the reasoning behind them, and tries to get the same result from shuffled text, a decoy language, or a different free choice.
4. The statistician scores it. Every reading is compared with a permutation baseline that had the same freedom, and the number of things tried is counted and corrected for.
5. The outcome goes into `ledger/ledger.md` as Solid, Probable, Open or Dead. Dead hypotheses stay in the repository.

A hypothesis file is never edited after its test has run, except to append the outcome. A changed idea is a new file.

## The locked test set

- A fifth of all documents, fixed by hash of the document id (`tools/lock.py`), plus the Knossos ivory sceptre. The ids are in `locked/ids.txt`.
- Nothing that generates hypotheses reads the locked documents. Agents are denied the `locked/texts/` folder, and discovery work reads only the open split that Phase 1 will produce. Once that split exists, the raw upstream corpora move out of the working tree, because they contain the locked documents too.
- Surviving hypotheses are scored on the locked set once, at the end, by script.
- One exception: reproducing an aggregate figure that a publication computed on the whole corpus may use the whole corpus, through a script that prints aggregates only.

## Controls

A method counts only after it has

- recovered the known answer from Linear B cut down to Linear A size, with the signs anonymised, and
- come back empty on shuffled text, on a synthetic language, and on a decoy language.

## Anonymised signs

Discovery runs see opaque ids (S017), not KU-RO, and no site names. The mapping is revealed at scoring time. This keeps a model from repeating what it has read.

## What a model may claim

Nothing. A model writes a test, and the test output is the evidence. A sentence such as "this word means wine" has no standing until a script shows the distribution that supports it, with its baseline.

## Sources and licences

Upstream corpora and reading material live in `sources/`, which is not committed. Derived data is committed only when the upstream licence allows it, under that licence. See [sources.md](sources.md).

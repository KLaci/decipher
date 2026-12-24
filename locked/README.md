# Locked test set

`ids.txt` lists the records that no hypothesis-generating work may read: 328 of 1,719 records, 308 of 1,596 documents, about a fifth of the multi-sign words. Fixed on 18 December 2026, before any analysis.

The rule is in `tools/lock.py`: a document is locked when the hash of its id falls in the lowest fifth, so the same documents are locked in every source and every later edition. The Knossos ivory sceptre (KN Zg 57, KN Zg 58) is locked by name.

The list holds ids only. The texts of the locked documents are written to `locked/texts/` by `tools/build_corpus.py --locked`, at scoring time only. That folder is not committed, and agents are denied it in `.claude/settings.json`.

Surviving hypotheses are scored against the locked documents once, by script, at the end. That was done on 24 December 2026:

- `scoring.md` is the plan, pushed before the texts were built, with the outcome at its end.
- `ledger/reports/locked-score.txt` is the report of the run: counts, expected values and p values, no text.
- 20 tests: 11 passed, 1 failed, 8 had too little text for a verdict. One status changed (H0043, Open to Dead).

The owner lifted the deny rule for the build and the one run, and it was put back directly after. No agent has read the texts, so they stay locked for any later test that is registered first. A second run of the same script is refused while the report exists.

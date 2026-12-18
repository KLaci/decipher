# Locked test set

`ids.txt` lists the records that no hypothesis-generating work may read: 328 of 1,719 records, 308 of 1,596 documents, about a fifth of the multi-sign words. Fixed on 18 December 2026, before any analysis.

The rule is in `tools/lock.py`: a document is locked when the hash of its id falls in the lowest fifth, so the same documents are locked in every source and every later edition. The Knossos ivory sceptre (KN Zg 57, KN Zg 58) is locked by name.

The list holds ids only. The texts of the locked documents will be written to `locked/texts/` by the corpus build in Phase 1. That folder is not committed, and agents are denied it in `.claude/settings.json`.

Surviving hypotheses are scored against the locked documents once, by script, at the end.

# Statistician: ledger entries from the one locked run

24 December 2026. Input: `ledger/reports/locked-score.txt` (commit a5a8014), run at ad8200f, and rules 1 to 9 of `locked/scoring.md`. `tools/score_locked.py` is the same at ad8200f as at db7f896. The run was not repeated and cannot be: the locked texts stay unread. So these figures have not been reproduced from a clean checkout. What is checked below is the arithmetic that follows from the printed lines.

## The 20 verdicts

| Test | Size | Count / expected | p | Holm p | Verdict | Rule | Status |
|---|---|---|---|---|---|---|---|
| H0001 | 4 entries | 2 / 0.08 | 0.0015 | | PASS | 4, cap by 8 | Open |
| H0005a | 11 types | 10 / 3.08 | 1.9e-05 | | PASS | 6 (both pass) | Probable |
| H0005b | 15 types | 11 / 4.88 | 0.0009 | | PASS | 6, 7 | Probable |
| H0006 | 32 types | 21 / 11.20 | 0.0002 | | PASS | 4, 7 | Probable |
| H0007 | 18 types | 13 / 5.97 | 0.0005 | | PASS | 4, 7 | Probable |
| H0010 | 93 types | 3 / 0.41 | 0.0078 | | PASS | 4 | Probable |
| H0013 | 5 entries | 2 / 0.06 | 0.0005 | | PASS | 4, cap by 8 | Open |
| H0014 | 5 entries | 0 / 0.01 | 1.0000 | | NO VERDICT | 4 | Open |
| H0024 | 2 slot pairs | 2 / 1.00 | 0.2518 | | NO VERDICT | 4 | Probable |
| H0028 | 3 texts | 2 / 0.44 | 0.0518 | | NO VERDICT | 4 | Solid |
| H0039 | 131 types | 31 / 19.30 | 0.0068 | | PASS | 4 | Probable |
| H0033 | 90 types | 7 / 3.19 | 0.0204 | 0.1836 | PASS | 2 (before correction) | Open |
| H0040 | 3 kinds | 6 / 3.00 | 0.1250 | 0.6250 | NO VERDICT | 2 | Open |
| H0042 | 3 uses | 3 / 1.50 | 0.1250 | 0.6250 | NO VERDICT | 2 | Open |
| H0043 | 12 stems | 0 / 0.37 | 1.0000 | 1.0000 | FAIL | 2 | **Dead** |
| H0044 | 4 W signs | 1 / 0.68 | 0.5290 | 1.0000 | NO VERDICT | 2 | Open |
| H0047 | 1 entry | 0 / 0.01 | 1.0000 | 1.0000 | NO VERDICT | 2 | Open |
| H0048 | 19 uses | 10 / 5.82 | 0.0337 | 0.2693 | PASS | 2 (before correction) | Open |
| H0053 | 9 uses | 3 / 0.91 | 0.0448 | 0.3136 | PASS | 3 (not inside its texts, p 0.1250) | Open |
| H0054 | 47 types | 1 / 0.09 | 0.0920 | 0.5517 | NO VERDICT | 2 | Open |

11 PASS, 1 FAIL, 8 NO VERDICT. No promote test is below 0.05 after correction, so rule 1 applies to nothing and no status rises. No pass rests on one hit. The seven rows not scored (H0020, H0022, H0023, H0027, H0038, H0050, H0051) read "Locked score: not applicable".

## Status changes and counts

One change: H0043, Open to Dead.

| | Solid | Probable | Open | Dead |
|---|---|---|---|---|
| Before | 2 | 10 | 14 | 26 |
| After | 2 | 10 | 13 | 27 |

## Arithmetic checked

| Check | Result |
|---|---|
| Holm over the nine printed p | agrees for seven. H0048 gives 0.2696 and H0054 0.5520 from the rounded p, against 0.2693 and 0.5517 printed |
| Those two from unrounded p | H0048: 8 x hypergeometric 0.033663 = 0.2693. H0054: 6 x 184/2001 = 0.5517, the Monte Carlo fraction that rounds to 0.0920 |
| Hypergeometric p from printed counts | H0044 0.5290, H0048 0.0337, H0053 0.0448, all as printed |
| H0040 | three kinds all in order 0.1250; coin per pair 6 of 6 0.0156; larger value first 4 of 4 0.0625 |
| Expected counts | H0040 3.00, H0044 0.68, H0048 5.82, H0053 0.91 |
| Sizes against NEED | H0005a 11 (from 7), H0005b 15 (14), H0006 32 (31), H0007 18 (10) |

The other p values need the texts or the shuffles and are not checked.

## What the rules did not foresee

1. H0001 and H0013 draw on the same KU-RO entries, each with 2 hits. Rule 7 names shared words only for H0005b, H0006 and H0007. The rows say the two passes are not two findings. No status depends on it.
2. H0013 passes on sums over all entries; none is exact only over a goods column. The pass does not bear on the column half of its claim, and the row says so.
3. H0043 is Dead by its file. The test needed 2 pairs inside the set where 0.37 were expected, and it says FAIL in 399 of 400 parts of the open split. The row gives that rate. The Dead row H0009 still calls H0043 an open lead; Dead rows were not edited.
4. H0040's file registered a coin for every pair. The plan replaced it before the run with a coin for every kind. Under the file's null the p is 0.0156; times 9 that is 0.14, so the row would be Open either way.
5. Rule 9 made the review of the plan count for the leads, while their rows said "Adversary: not reviewed". Those rows now say that the claim was not attacked on its own and that batch 7 reviewed the test and script. H0013 and H0014 keep their cap (rule 8).
6. The multiplicity paragraph of the ledger said the six leads were not run. It now says they were run once on the locked documents under Holm over nine, and that the open-split bar of 46 tests is not moved.

## Against the Outcome table of the plan

I derived the rows from the report and the rules. No verdict or status differs from the table under Outcome. One wording there needs care: it calls the coin for every kind of H0040 "as registered here"; that is the plan's registration, not the hypothesis file's (item 4).

## Stale outside the ledger (not edited)

`README.md` and `docs/verdict.md` state 2 Solid, 10 Probable, 14 Open and 26 Dead, and `docs/verdict.md` says the locked fifth has not been scored.

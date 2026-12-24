# Scoring of the locked documents: the plan

Written on 24 December 2026, before the run, after the owner asked for it. Until this run no script and no agent has read a locked document. The protocol allows one scoring of the surviving hypotheses at the end, by script. This file fixes that run. It is pushed before the locked texts are built. After the run only the section Outcome is added.

## What is run

1. `tools/build_corpus.py --locked` writes the 328 locked records to `locked/texts/locked.json` with the tokeniser of the open split. It prints counts only and stops if the records are not the ids of `ids.txt`. The folder is not committed.
2. `tools/score_locked.py --data locked` runs every test below once, with fixed seeds, and writes `ledger/reports/locked-score.txt`. It prints counts, expected values and p values: no word, no id and no text of a locked document. It computes every test before it prints anything, refuses to run when the report exists, and refuses to run from a commit that is not pushed.
3. The deny rule on `locked/texts/` in `.claude/settings.json` is taken out for these two commands and put back after them. No agent opens the file. The locked texts stay unread, so a later registered test can still use them, at the price of one more comparison.

## What is scored

The 26 rows of the ledger that are Solid, Probable or Open.

Scored, 19 rows through 20 tests: H0001, H0005 (two tests), H0006, H0007, H0010, H0013, H0014, H0024, H0028, H0033, H0039, H0040, H0042 and the six leads H0043, H0044, H0047, H0048, H0053, H0054.

Not scored, 7 rows, because the locked documents cannot bear on them:

- H0023 and H0027 say that a method cannot tell languages apart. That was shown by controls (planted Hebrew and Akkadian, relabelled word lists). A fifth of the texts gives the method less to work with: the same finding there would add nothing and its absence would mean nothing.
- H0038 is a count over the languages of the world. No Linear A text is read.
- H0050 and H0051 are controls on Linear B.
- H0020 is a negative result on the sign inventory. The method recovers one sign in three on Linear B at the full size of Linear A, so a fifth of that size can show nothing.
- H0022 describes sign frequencies and claims no evidence: Linear A signs in random order come out as near.

Dead rows are not scored. That includes the parts of H0002, H0017, H0021, H0025, H0026 and H0034 that the ledger marks as surviving: they were defined after their tests and have no registered statistic. Each needs a registration of its own before the locked documents can be used for it.

## Rules for every test

- Unseen part: the locked records. Open part: the 1,391 records of the open split.
- A new word type is a clean word type of the locked records that is not a clean word type of the open split. Tests on word lists use new types only, because a word that the open split already holds was counted there.
- All tests are one-sided. The pass line is p below 0.05, with a minimum number of hits where the table says so.
- p is exact where the null can be written down (a sum of independent draws, hypergeometric, binomial). Otherwise it is (1 + shuffles at or above the count) / (1 + shuffles), seed 1.
- Three verdicts: PASS, FAIL, NO VERDICT.
- For the six leads the verdict follows the lead's file to the letter. Its kill condition is a FAIL. Where the file says that a small count leaves the lead "open without a verdict", there is no verdict at that count whatever the p (H0043, H0044, H0047, H0048, H0053). H0054 can pass at any count and fail only from 300 types on, as its file says.
- For the other claims a miss is a FAIL only from a size on at which the test would be expected to pass if the claim holds. The sizes are in the table and come from the power run below. Under that size a miss is NO VERDICT.

## Multiple comparisons and statuses

Two families.

- confirm: the claims that are Solid or Probable, and the Open claims under a cap that the locked score cannot lift (H0001: its control failed; H0013 and H0014: no adversary review). A pass confirms and raises nothing, so no correction is applied.
- promote: the Open claims that a pass could raise: H0033, H0040, H0042 and the six leads, 9 tests. Their p values are corrected by Holm's method over the 9.

Status rules, to be applied by the statistician and not changed after the run:

1. promote, PASS with Holm p below 0.05: Probable. PASS with Holm p at or above 0.05: stays Open, and the row says that it passed before correction. FAIL: Dead. NO VERDICT: unchanged.
2. confirm, PASS: unchanged, "confirmed on the locked documents". FAIL: one step down (Solid to Probable, Probable to Open, Open to Dead). NO VERDICT: unchanged. H0005 has two tests: the row goes down only when both fail, and when one fails the claim is cut to the half that held.
3. The caps of the ledger stay as they are.
4. A row that is not scored keeps its status and gets "Locked score: not applicable".
5. For rule (2) of the ledger (a positive claim with no adversary review is at most Open): the adversary reviews this plan and the script before the run. That review is the one that counts for the six leads. No variant is run on the locked documents after the result is known.

## The tests

Words are clean words. "Text" is one record. "Document" joins the faces of one object in the order of their ids. Linear B words are the clean word types of DAMOS.

| Test | Family | What is counted in the locked records | Null | Pass | A miss counts from |
|---|---|---|---|---|---|
| H0028 | confirm | Texts of 3+ words of 2+ signs that hold KU-RO: those whose last word is KU-RO | A uniformly chosen word of the text stands last, which is what shuffling the word order gives. Exact | p below 0.05 | 8 texts |
| H0001 | confirm | KU-RO entries with an exact number, in texts of 3+ exact numbers: those whose number is the sum of a run of 2+ entries directly above (`tools/acct_totals.py`) | Exact numbers shuffled among the entries of the text, 20,000 times | p below 0.05 and 2+ hits | never |
| H0013 | confirm | KU-RO entries with a number: those in class exact or exact_column of `tools/acct_columns.py` | Exact numbers shuffled among the entries of the document, 10,000 times | p below 0.05 and 2+ hits | 13 entries |
| H0014 | confirm | The same entries: those in class off_by_one | The same | p below 0.05 and 2+ hits | never |
| H0005a | confirm | New types of 3+ signs that hold A: those with A first | A uniformly chosen sign of the word stands first, which is what shuffling inside the word gives. Exact | p below 0.05 | 10 types |
| H0005b | confirm | New types of 3+ signs that hold RE or TE: those with RE or TE last | The same, for the last place | p below 0.05 | 15 types |
| H0006 | confirm | New types of 3+ signs that hold a grid sign with the vowel E: those with such a sign last | The same | p below 0.05 | 32 types |
| H0007 | confirm | New types of 3+ signs that hold NE, RE or TE: those with one of them last | The same | p below 0.05 | 16 types |
| H0010 | confirm | New types of 3+ signs that are Linear B words | 5,000 nonsense lists made from the new types: signs change places between words of one length at one position, all words stay different, none is a word of the open split | p below 0.05 | never |
| H0024 | confirm | Records off the administrative supports: slot pairs in the order S1 to S5 of `tools/formula.py`, over inscriptions with 2+ different slots | Word order shuffled inside each inscription, 20,000 times | p below 0.05 and 4+ slot pairs | 8 slot pairs |
| H0039 | confirm | Suffix-side pairs of `tools/stem_share.py` that the new types of 2+ signs add to the open list (pairs in open plus new, less pairs in open) | 5,000 nonsense versions of the new types, as for H0010; the open list stays | p below 0.05 | never |
| H0033 | promote | New types of 3+ signs that are not Linear B words: those with a Linear B twin that differs in the vowel of the last sign | The last signs dealt again among these words, 5,000 times | p below 0.05 | never |
| H0040 | promote | Neighbouring pairs of different fraction signs inside compounds, of a kind that has a commoner order in the open split: those in that order | Each pair turned with probability one half. Exact | p below 0.05 | 8 pairs |
| H0042 | promote | Uses of SA-RA2 in texts of 2+ words of 2+ signs: those directly before a goods sign, dividers and line breaks aside | The words of each text dealt again among its word places. Exact | p below 0.05 | never |
| H0043 | promote | As its file: stems (a type of 3+ signs of open plus locked, less its last sign) with 2+ endings, not one of the six, with a word found only in the locked records: ending pairs with both endings among RA, RE, RO, TE, TI | The endings of these stems dealt again, no ending twice on a stem, 5,000 times | 3+ stems, 2+ pairs, p below 0.05 | 3 stems (FAIL: p at or above 0.05) |
| H0044 | promote | As its file: in new types of 2+ signs, neighbouring pairs of different grid signs; W signs after a sign with the vowel U among all W signs in second place | Hypergeometric | 5+ W signs, p below 0.05 | 5 W signs |
| H0047 | promote | As its file: entries of KI-RO or of the single sign KI with an exact number and two exact numbers directly above: those equal to the difference of the two | Exact numbers shuffled among the entries of the document, 20,000 times | 5+ such entries, 2+ hits, p below 0.05 | 5 entries (FAIL: p at or above 0.05, or under 2 hits) |
| H0048 | promote | As its file: uses of I and U in new types of 2+ signs: those in first place, against the uses of all signs but A | Hypergeometric | 15+ uses, p below 0.05 | 15 uses |
| H0053 | promote | As its file: uses of I and TE as single-sign words in texts of 2+ words: those directly before a goods sign, against all other single-sign words | Hypergeometric | 5+ uses, p below 0.05 | 5 uses |
| H0054 | promote | As its file: new types of 2+ signs from records not of Haghia Triada: those that are a Linear B word of 2+ signs after every D sign becomes the T sign of the same vowel, or every T sign the D sign. Each word once | 2,000 nonsense lists of `tools/stem_share.py` | p below 0.05 | 300 types |

H0005b, H0006 and H0007 count partly the same words, as they did on the open split. They are three readings of one finding and not three confirmations.

Reported with a test and without a verdict: the entries of H0013 that are exact only over a goods column; H0010 against the registered order null; for H0040 the pairs with the larger value first.

## Where a test differs from the one registered for the open split

- H0028, H0001, H0042 and H0047 searched all words on the open split and corrected for it. Here the word is fixed in advance, so p is for that word alone. The registered minimum of three texts per word type belonged to the search and is dropped.
- H0005 ranked signs by z. Here the signs the row names are counted against the same shuffle. RO, which the registration listed and which came seventh, is left out. H0006 and H0007 are scored in the form that survived the adversary (E in last place; NE, RE and TE), not in the registered one (E and O in the last two places; all N, R, S, T signs).
- H0010 is scored against nonsense lists, the kind of baseline that the adversary found hardest, and not against the two registered nulls.
- H0039 counts what the new words add to the open list, since pairs inside the open list are already known.
- H0040 learns the order of each pair on the open split and tests it on the locked records.
- H0001, H0013, H0014 need two hits to pass. One sum can be an accident.
- H0013, H0014 and H0047 join the faces of an object in the order of their ids. On the anonymised open split the faces were joined in the order of their opaque ids, which is arbitrary: 49 of 82 objects with 2+ records were joined in another order than their ids give. In id order the open split has 3 exact totals and 2 exact by column, where the registered run had 4 and 1; the other counts scored here do not change.
- The same three tests were registered on anonymised signs, where a goods sign and a syllabic sign never share an id. On real names 29 names are used both ways, so the script marks goods signs before it builds the entries.

## Power

`tools/score_locked.py --power 400 --scale 0.25`: 400 random parts of the open split, each of the size of the locked set, scored against the rest. The claims were found on these texts, so the pass rates are upper bounds.

| Test | PASS | FAIL | Size: 10th percentile, median, 90th |
|---|---|---|---|
| H0028 | 0.69 | 0 | 2, 5, 8 |
| H0001 | 0.36 | 0 | 3, 6, 10 |
| H0013 | 0.40 | 0 | 4, 7, 11 |
| H0014 | 0.06 | 0 | 4, 7, 11 |
| H0005a | 0.99 | 0 | 11, 17, 23 |
| H0005b | 0.86 | 0 | 11, 17, 23 |
| H0006 | 0.95 | 0 | 26, 35, 46 |
| H0007 | 0.96 | 0 | 14, 20, 28 |
| H0010 | 0.39 | 0 | 63, 82, 104 |
| H0024 | 0.61 | 0 | 1, 7, 18 |
| H0039 | 0.49 | 0 | 95, 117, 144 |
| H0033 | 0.13 | 0 | 62, 80, 101 |
| H0040 | 0.10 | 0 | 1, 3, 5 |
| H0042 | 0.09 | 0 | 1, 3, 6 |
| H0043 | 0.00 | 1.00 | 5, 8, 11 |
| H0044 | 0.04 | 0.14 | 1, 3, 5 |
| H0047 | 0.17 | 0.16 | 1, 3, 7 |
| H0048 | 0.57 | 0.22 | 12, 19, 26 |
| H0053 | 0.57 | 0.07 | 3, 5, 9 |
| H0054 | 0.36 | 0 | 48, 65, 81 |

The FAIL column of the first fourteen rows is 0 because the run was made before the sizes below were set.

What follows from the table:

- Most tests are more likely to give no verdict than a pass. The locked fifth is small, and that was known when it was set aside.
- The size from which a miss counts was read off the per-part results (`--dump`): the smallest size from which at least 80 percent of the parts passed. H0028: 8 texts (21 of 23 parts at 8, 42 of 55 at 7). H0005a: 10 types. H0005b: 15. H0006: 32. H0007: 16. H0013: 13 entries. H0024 passed in every part with 5+ slot pairs and H0040 in every part with 5+ pairs; both are set to 8, so that a single pair out of order does not fail them. H0001, H0010, H0014, H0033, H0039 and H0042 never reach 80 percent, so a miss never counts.
- The kill conditions of the leads were registered without a power calculation, and they stand. On parts of the open split, where the effect is present by construction, they kill H0048 in 22 percent of parts, H0047 in 16, H0044 in 14 and H0053 in 7. A FAIL of one of these on the locked documents is a FAIL by its file, and the ledger row will give the rate from this table beside it.
- H0043 is killed in every part. Outside the six stems on which the adversary found the five endings, no stem of the open split has an ending pair inside the set. The lead predicted that unseen text would change exactly that.

## Checks made before the run

- With the whole open split in place of the locked records and nothing in place of the open split, the script gives the counts of the registered tests: KU-RO last in 15 of 21 texts against 4.27 (exact p 2.3e-7); 6 sum hits on 26 entries; A first in 68 types; a sign with E last in 98 against 51.0; 10 Linear B words among 390 types; 37 of 37 slot pairs; 77 suffix-side pairs against 49.8; 16 twins against 8.85; SA-RA2 12 of 14 against 8.00; W after U 6 of 13; KI and KI-RO 4 hits; I and U first in 50 of 94 uses; I and TE 12 of 23 before goods where single signs give 27 of 336; D and T 9 among 310 types against 2.90.
- Review by the adversary and by the statistician: see the end of this file, added before the run.

## Outcome

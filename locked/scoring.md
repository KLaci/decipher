# Scoring of the locked documents: the plan

Written on 24 December 2026, before the run. The owner asked for it in their own message ("lift the rule and run it"); no agent's message is the authority for it. Until this run no script and no agent has read a locked document. The protocol allows one scoring of the surviving hypotheses at the end, by script. This file fixes that run. It is pushed before the locked texts are built. After the run only the section Outcome is added.

The first version of this plan (commit 1ec7896) was reviewed by the adversary and by the statistician before anything was run. What they found and what was changed is in the section Review before the run.

## What is run

1. `.venv/bin/python -I tools/build_corpus.py --locked <kaphtor corpus.json> <lineara.xyz LinearAInscriptions.js>` writes the 328 locked records to `locked/texts/locked.json` with the tokeniser of the open split. It first rebuilds the open split from the same two files and stops unless the result equals `data/corpus/open.json`, and it stops if the locked records are not the ids of `ids.txt`. It prints counts only. If it meets an error it prints the kind of error and the place in the code, not the message, which could quote a text. No test has run at that point, so a stop of the build is repaired in a new pushed commit and described under Outcome. The folder is not committed.
2. `.venv/bin/python -I tools/score_locked.py --data locked` runs every test below once, with fixed seeds, and writes `ledger/reports/locked-score.txt`. It prints counts, expected values and p values: no word, no id and no text of a locked document. It refuses to run from a commit that is not on `origin/main`, with uncommitted files in `tools/`, or when `data/corpus/open.json` and `data/corpus/lb.json` are not the files this plan was made on (sha256 4821521e300be3f1e3762d88a3947fc48c768d6d4b39a1e2b82ac6a5a6fa555c and 0a59a7d583d4c91dcd2974d671432c3d8237fcb907e74d690015d213868206b6; neither file is in git).
3. The script creates the report file before the first test and computes every test before it prints anything. A second start is refused while that file exists. If the run stops with an error, nothing has been printed and no result has been seen: the script names the kind of error and its place in the code. In that case, and in no other, the fault is repaired in a new pushed commit, the repair is described under Outcome, the started report is removed by hand, and the run is started again. A run that is cut off from outside before it has printed anything (killed, interrupted, the machine stops) is treated the same way, with nothing to repair: it is described under Outcome, the started report is removed by hand, and the run is started again from the same commit.
4. The deny rule on `locked/texts/` in `.claude/settings.json` is taken out for the two commands and put back after them. No agent opens the file. The locked texts stay unread, so a later registered test can still use them, at the price of one more comparison.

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
- For the six leads the verdict follows the lead's file to the letter. Its kill condition is a FAIL. Where the file says that a small count leaves the lead "open without a verdict", there is no verdict at that count whatever the p (H0043, H0044, H0047, H0048, H0053). H0054 can pass at any count and fail only from 300 types on, as its file says. H0043 with one pair inside the set and p below 0.05 is NO VERDICT: its file asks for two pairs to pass and for p at or above 0.05 to kill.
- For the other claims a miss (p at or above 0.05, or too few hits) is a FAIL only from a size on at which the test would be expected to pass if the claim holds. The sizes are in the table and come from the power run below. Under that size a miss is NO VERDICT.

## Multiple comparisons and statuses

Two families.

- confirm: the claims that are Solid or Probable, and the Open claims under a cap that the locked score cannot lift (H0001: its control failed; H0013 and H0014: no adversary review). A pass confirms and raises nothing, so no correction is applied. No status can rise through this family.
- promote: the other Open claims: H0033, H0040, H0042 and the six leads, 9 tests. Their p values are corrected by Holm's method over the 9.

Status rules, to be applied by the statistician and not changed after the run. The verdicts are decided inside the script. Where a rule needs a p that the report prints (the Holm p, the p of H0053 inside its texts), it is read as printed, to four decimals: 0.0500 is not below 0.05.

1. promote, PASS with Holm p below 0.05. Rule (1) of the ledger stays in force: a claim whose test has not recovered a known answer from a solved script cut to size is at most Open. So only two of the nine can rise to Probable, H0033 and H0042, which have a Linear B control at size (and at the size of the locked set: on 100 cuts of Linear B the tests of this script pass in 57 and 55, the second with PE-MO in the place of SA-RA2, and never fail). The other seven stay Open, and the row says "passed on the locked documents after correction; a control on a solved script at this size is what it lacks": H0043 (its file says it has no positive control), H0047 (a planted control only, and Linear B empty), H0053 (a partial one: of seven known Linear B signs, three in 8 or more of 10 draws), H0040, H0044, H0048 and H0054 (no known answer recovered by this test at size).
2. promote, PASS with Holm p at or above 0.05: stays Open, and the row says "passed on the locked documents before correction (p, Holm p)". FAIL: Dead. NO VERDICT: unchanged.
3. H0053 has a second condition. Its registered null deals single signs over all texts, and the adversary showed that it passes too often when I and TE merely stand in texts with many goods signs (9.6 percent of parts with 5+ uses where the claim is false). The script therefore also reports the exact p with the words of each text dealt among its word places. The row calls the lead passed only when that p is below 0.05 as well. With the registered p alone it says "passed as registered, not inside its texts", and the status is unchanged. That wording takes the place of the wording of rule 1 or 2 for this row, and the row gives the Holm p as well.
4. confirm, PASS: status unchanged; the row says "passed on the locked documents (uncorrected, p)". FAIL: one step down (Solid to Probable, Probable to Open, Open to Dead). NO VERDICT: unchanged.
5. The row gives the count and the expected count beside every p. A pass that rests on one hit is called that.
6. H0005 has two tests. Both pass: as rule 4. One passes and one has no verdict: "one half confirmed", status unchanged. One passes and one fails, or one fails and one has no verdict: status unchanged, the failed half is cut from the claim, and the other half is marked passed or "not tested on the locked documents". Both fail: one step down. Neither has a verdict: unchanged.
7. H0005b, H0006 and H0007 count partly the same words. Each row says so, also when they pass or fail together: they are three readings of one finding.
8. The caps of the ledger stay as they are. A row that is not scored keeps its status and gets "Locked score: not applicable".
9. For rule (2) of the ledger (a positive claim with no adversary review is at most Open): the adversary reviewed this plan and the script before the run, in a new session that had proposed none of the leads. That review is the one that counts. No variant is run on the locked documents after the result is known.

## The tests

"Text" is one record. "Document" joins the faces of one object in the order of their ids. Linear B words are the clean word types of DAMOS. Words are clean words, with two exceptions that follow the registered scripts: H0024 also counts a damaged word when the signs that define its slot can be read, and a damaged KU-RO still marks its entry as a KU-RO entry in H0013 and H0014.

| Test | Family | What is counted in the locked records | Null | Pass | A miss counts from |
|---|---|---|---|---|---|
| H0028 | confirm | Texts of 3+ words of 2+ signs that hold KU-RO: those whose last word is KU-RO | A uniformly chosen word of the text stands last, which is what shuffling the word order gives. Exact | p below 0.05 | 8 texts |
| H0001 | confirm | KU-RO entries with an exact number, in texts of 3+ exact numbers: those whose number is the sum of a run of 2+ entries directly above (`tools/acct_totals.py`) | Exact numbers shuffled among the entries of the text, 20,000 times | p below 0.05 and 2+ hits | never |
| H0013 | confirm | KU-RO entries with a number: those in class exact or exact_column of `tools/acct_columns.py` | Exact numbers shuffled among the entries of the document, 10,000 times | p below 0.05 and 2+ hits | never |
| H0014 | confirm | The same entries: those in class off_by_one | The same | p below 0.05 and 2+ hits | never |
| H0005a | confirm | New types of 3+ signs that hold A: those with A first | A uniformly chosen sign of the word stands first, which is what shuffling inside the word gives. Exact | p below 0.05 | 7 types |
| H0005b | confirm | New types of 3+ signs that hold RE or TE: those with RE or TE last | The same, for the last place | p below 0.05 | 14 types |
| H0006 | confirm | New types of 3+ signs that hold a grid sign with the vowel E: those with such a sign last | The same | p below 0.05 | 31 types |
| H0007 | confirm | New types of 3+ signs that hold NE, RE or TE: those with one of them last | The same | p below 0.05 | 10 types |
| H0010 | confirm | New types of 3+ signs that are Linear B words | 5,000 nonsense lists made from the new types: signs change places between words of one length at one position, all words stay different, none is a word of the open split | p below 0.05 | never |
| H0024 | confirm | Records off the administrative supports: slot pairs in the order S1 to S5 of `tools/formula.py`, over inscriptions with 2+ different slots | Word order shuffled inside each inscription, 20,000 times | p below 0.05 and 4+ slot pairs | 8 slot pairs |
| H0039 | confirm | Suffix-side pairs of `tools/stem_share.py` that the new types of 2+ signs add to the open list (pairs in open plus new, less pairs in open) | 5,000 nonsense versions of the new types, as for H0010; the open list stays | p below 0.05 | never |
| H0033 | promote | New types of 3+ signs that are not Linear B words: those with a Linear B twin that differs in the vowel of the last sign | The last signs dealt again among these words, 5,000 times | p below 0.05 and 2+ hits | never |
| H0040 | promote | Kinds of pair of different fraction signs, neighbours inside a compound, that have a commoner order in the open split: their pairs in the locked records that stand in that order | One coin for each kind turns all its pairs together. Exact | p below 0.05 | never |
| H0042 | promote | Uses of SA-RA2 in texts of 2+ words of 2+ signs: those directly before a goods sign, dividers and line breaks aside | The words of each text dealt again among its word places. Exact | p below 0.05 and 2+ hits | never |
| H0043 | promote | As its file: stems (a type of 3+ signs of open plus locked, less its last sign) with 2+ endings, not one of the six, with a word found only in the locked records: ending pairs with both endings among RA, RE, RO, TE, TI | The endings of these stems dealt again, no ending twice on a stem, 5,000 times | 3+ stems, 2+ pairs, p below 0.05 | 3 stems (FAIL: p at or above 0.05) |
| H0044 | promote | As its file: in new types of 2+ signs, neighbouring pairs of different grid signs; W signs after a sign with the vowel U among all W signs in second place | Hypergeometric | 5+ W signs, p below 0.05 | 5 W signs |
| H0047 | promote | As its file: entries of KI-RO or of the single sign KI with an exact number and two exact numbers directly above: those equal to the difference of the two | Exact numbers shuffled among the entries of the document, 20,000 times | 5+ such entries, 2+ hits, p below 0.05 | 5 entries (FAIL: p at or above 0.05, or under 2 hits) |
| H0048 | promote | As its file: uses of I and U in new types of 2+ signs: those in first place, against the uses of all signs but A | Hypergeometric | 15+ uses, p below 0.05 | 15 uses |
| H0053 | promote | As its file: uses of I and TE as single-sign words in texts of 2+ words: those directly before a goods sign, against all other single-sign words | Hypergeometric | 5+ uses, p below 0.05 | 5 uses |
| H0054 | promote | As its file: new types of 2+ signs from records not of Haghia Triada: those that are a Linear B word of 2+ signs after every D sign becomes the T sign of the same vowel, or every T sign the D sign. Each word once | 2,000 nonsense lists of `tools/stem_share.py` | p below 0.05 | 300 types |

Reported with a p and without a verdict: the entries of H0013 that are exact only over a goods column; H0010 against the registered order null; for H0040 the same count with a coin for every pair, and the pairs with the larger value first (condition B of its file, which carries no verdict here); for H0053 the two p values inside the texts (words dealt among the word places of the text, which rule 3 uses, and single signs dealt among the single-sign places of the text). H0054 also prints how many locked records are not from Haghia Triada and how many have an id that does not begin with HT. On the open split the two are the same 506 records. If they differ on the locked records, the site name decides, as in the lead's file, and the row gives both numbers.

## Where a test differs from the one registered for the open split

- H0028, H0001, H0042 and H0047 searched all words on the open split and corrected for it. Here the word is fixed in advance, so p is for that word alone. The registered minimum of three texts per word type belonged to the search and is dropped.
- H0005 ranked signs by z. Here the signs the row names are counted against the same shuffle. RO, which the registration listed and which came seventh, is left out. H0006 and H0007 are scored in the form that survived the adversary (E in last place; NE, RE and TE), not in the registered one (E and O in the last two places; all N, R, S, T signs).
- H0010 is scored against nonsense lists, the kind of baseline that the adversary found hardest, and not against the two registered nulls.
- H0039 counts what the new words add to the open list, since pairs inside the open list are already known.
- H0040 learns the order of each kind of pair on the open split and tests it on the locked records, with the kind as the unit: a compound that is written many times is one habit and not many independent choices. The kinds are independent choices only if a site does not have one habit for all its compounds: with the compounds turned site by site the test passes in 73 of 387 parts with five kinds. The row of a pass says so.
- H0001, H0013, H0014, H0033 and H0042 need two hits to pass. One hit can be an accident.
- H0013, H0014 and H0047 join the faces of an object in the order of their ids. On the anonymised open split the faces were joined in the order of their opaque ids, which is arbitrary: 49 of 82 objects with 2+ records were joined in another order than their ids give. In id order the open split has 3 exact totals and 2 exact by column, where the registered run had 4 and 1; the other counts scored here do not change.
- The same three tests were registered on anonymised signs, where a goods sign and a syllabic sign never share an id. On real names 29 names are used both for a goods sign and for a single sign, so the script marks goods signs before it builds the entries. As full labels one name collides, and the mark changes no count on the open split.

## Power

`.venv/bin/python -I tools/score_locked.py --power 400 --scale 0.25`: 400 random parts of the open split, each of the size of the locked set, scored against the rest by the final script. The claims were found on these texts, so the pass rates are upper bounds.

| Test | PASS | FAIL | FAIL among the parts with a verdict | Size: 10th percentile | Median | 90th percentile | A miss counts from: rule | In force |
|---|---|---|---|---|---|---|---|---|
| H0028 | 0.69 | 0.01 | 0.01 | 2 | 5 | 8 | 8 | 8 |
| H0001 | 0.36 | 0.00 | 0.00 | 3 | 6 | 10 | never | never |
| H0013 | 0.40 | 0.00 | 0.00 | 4 | 7 | 11 | never | never |
| H0014 | 0.06 | 0.00 | 0.00 | 4 | 7 | 11 | never | never |
| H0005a | 0.99 | 0.00 | 0.00 | 11 | 17 | 23 | 7 | 7 |
| H0005b | 0.86 | 0.05 | 0.05 | 11 | 17 | 23 | 14 | 14 |
| H0006 | 0.95 | 0.01 | 0.01 | 26 | 35 | 46 | 31 | 31 |
| H0007 | 0.96 | 0.04 | 0.04 | 14 | 20 | 28 | 10 | 10 |
| H0010 | 0.39 | 0.00 | 0.00 | 63 | 82 | 104 | never | never |
| H0024 | 0.61 | 0.00 | 0.00 | 1 | 7 | 18 | 5 | 8 |
| H0039 | 0.49 | 0.00 | 0.00 | 95 | 117 | 144 | never | never |
| H0033 | 0.13 | 0.00 | 0.00 | 62 | 80 | 101 | never | never |
| H0040 | 0.02 | 0.00 | 0.00 | 1 | 2 | 4 | never | never |
| H0042 | 0.09 | 0.00 | 0.00 | 1 | 3 | 6 | never | never |
| H0043 | 0.00 | 1.00 | 1.00 | 5 | 8 | 11 | - | as its file |
| H0044 | 0.04 | 0.14 | 0.79 | 1 | 3 | 5 | - | as its file |
| H0047 | 0.17 | 0.16 | 0.49 | 1 | 3 | 7 | - | as its file |
| H0048 | 0.57 | 0.22 | 0.28 | 12 | 19 | 26 | - | as its file |
| H0053 | 0.57 | 0.07 | 0.11 | 3 | 5 | 9 | - | as its file |
| H0054 | 0.36 | 0.00 | 0.00 | 48 | 65 | 81 | - | as its file |

Size is the unit of the test (texts, entries, types, kinds of pair, uses), as in the table of the tests.

What follows from the table:

- Many tests are more likely to give no verdict than a pass. The locked fifth is small, and that was known when it was set aside.
- H0040 needs five or more kinds of pair to pass, and with five kinds each of them mostly in the open order. 7 of the 400 parts have five kinds, none has more, and all 7 pass.
- The size from which a miss counts follows one rule, `need_from` in the script: the smallest size with 20 or more parts at or above it, such that at every single size from there on at least 80 percent of the parts of that size passed. The column "rule" is its output. The sizes in force are those, with one exception: for H0024 the rule gives 5 slot pairs and 8 is set, so that one pair out of order cannot fail it. Where the rule finds no size, a miss never counts.
- What the rule accepts. Of the parts at or above the size in force, these did not pass and so were a FAIL: H0028 3 of 57 (5.3 percent), H0005a 1 of 399 (0.3), H0005b 20 of 301 (6.6), H0006 4 of 294 (1.4), H0007 15 of 396 (3.8), H0024 0 of 191. In 35 of the 400 parts (9 percent) at least one of the six tests gives FAIL. These are texts on which the claims were found. So a FAIL of one of these tests says that the effect is smaller on the locked documents than on the open split, at about the 5 percent level for H0028, H0005b and H0007. It does not say that there is no effect, and with six such tests one FAIL in about eleven runs is expected when every claim holds in full. That is why a FAIL costs one step and not the claim.
- The lines are not firm. They rest on single sizes with 3 to 28 parts. With the 400 parts drawn again with replacement the line of H0007 is 10 in 23 percent of the draws and 14 in 38 percent, that of H0005a is 7 or 9, that of H0005b is 14, 15 or 19 in 81 percent of the draws, and that of H0006 lies between 17 and 33. A FAIL at a size under 9 (H0005a), 19 (H0005b), 33 (H0006) or 14 (H0007) is a FAIL by rule 4 all the same, and the row says that it lies where the line is uncertain.
- The kill conditions of the leads were registered without a power calculation, and they stand. The table gives their FAIL rate twice: over all parts, and over the parts that reach a verdict. A FAIL of a lead on the locked documents is a FAIL by its file, and the ledger row will give both rates beside it.
- H0043 is killed in 399 of the 400 parts. Outside the six stems on which the adversary found the five endings, no stem of the open split has an ending pair inside the set. The lead predicted that unseen text would change exactly that.

## Checks made before the run

- With the whole open split in place of the locked records and nothing in place of the open split, the script gives the counts of the registered tests (full scale): KU-RO last in 15 of 21 texts against 4.27 (exact p 2.3e-7); 6 sum hits on 26 entries; A first in 68 of 76 types; a sign with E last in 98 against 51.00; 10 Linear B words among 390 types; 37 of 37 slot pairs; 77 suffix-side pairs against 49.65; 16 twins against 8.83; SA-RA2 12 of 14 against 8.00; W after U 6 of 13; KI and KI-RO 4 hits on 16 testable entries; I and U first in 50 of 94 uses; I and TE 12 of 23 before goods where single signs give 27 of 336 (inside their texts: 5.77 expected, p 0.0005); D and T 9 among 310 types against 2.94.
- The two source files rebuild `data/corpus/open.json` byte for byte, so the locked records will come from the edition and the tokeniser of the open split.
- `tools/score_locked_dry.py`: the branch of the script that reads the locked file had never run. It was run on a stand-in, a part of the open split written to a temporary folder, with the real guard. The report equals that of the same part run as a split, a second start is refused, and a stand-in that breaks a test stops the run with the kind of error only and leaves the started report.

## Review before the run

Both reviews were made on commit 1ec7896 with the claim and the script only, on the open split, Linear B and nonsense text. Reports: `ledger/reports/adversary-batch7.md` (scripts `tools/adversary/b7_*.py`) and `ledger/reports/statistician-locked-plan.md` (`tools/statistician_locked_check.py`).

The adversary: 18 of 20 tests stand. Every test counts what this table says and each lead what its file says; the exact p values equal rational arithmetic; no test but H0053 passes clearly above 5 percent on text made so that its claim is false (H0039 5.1 percent, H0010 5.6 on dictionary lists, H0040 2.4); the known answers come out on Linear B (H0010 in 100 of 100 cuts, H0039 in 96 of 100, H0054 in 4 of 100). The statistician: the tail functions and Holm agree with scipy and brute force, and the verdict logic matches the table and the files.

Changed because of the reviews:

- H0053 (adversary, fault 1): the within-text p is reported and rule 3 was added.
- The sizes from which a miss counts (adversary 2, statistician R4) were read by eye in the first version (10, 15, 32, 16 for H0005a, H0005b, H0006, H0007, and 13 for H0013), which did not follow the sentence that described them. They are now the output of one rule in code. That gives 7, 14, 31 and 10, and no size for H0013, which rested on 17 parts.
- H0043 (adversary 3): the deal of the endings could find no valid deal and stop the run, exactly where the lead holds best. It now falls back to swaps, which cannot fail and have the same target.
- H0040 (statistician R2, adversary 8): the unit is now the kind of pair. With a coin for every pair, eight repeats of one compound gave p 0.004; that version is still reported.
- Rule 1 now says which claims the ledger's control rule keeps at Open (statistician R1), and rule 6 covers every outcome of the two tests of H0005 (R3).
- H0033 and H0042 need two hits (statistician A1).
- The run: the report file is created before the first test, the commit must be on `origin/main`, the two built input files are pinned by hash, an error shows its kind only, and the build first checks that the source rebuilds the open split (adversary 4 to 7).
- A p of exactly 0.05 could read as just under it in floating point; the comparison now allows for that (adversary 10).
- Text: the power table is that of the final script; "words are clean words" names its two exceptions; the figures of the checks are those of the full scale.

Second pass, on commit db7f896, with the same limits. The adversary could not kill a repair, found no path that prints a word, an id or a text of the unseen part, and ended with "run it". The statistician checked the nine status rules on all 360 outcomes of a row (none without exactly one action) and signed them. Both reproduced the power table and the dry run. Added after that pass, as sentences that they asked for and with no change to the script: the rule for a run cut off from outside, the reading of printed p values, the wording of rule 3 against rules 1 and 2, the one-hit sentence without its list of tests, the correct sentence on the kinds of H0040 and what a pass of it does not show, and the note that the lines for a miss are not firm.

Not changed: the kill conditions of the six leads, which are registered. The adversary's note that H0053's wording does not say "in texts of 2+ words" needs no change: the count of its file (23 uses) is made that way.

## Outcome

Run once on 24 December 2026 at commit ad8200f. The report is `ledger/reports/locked-score.txt` (commit a5a8014).

- The build wrote 328 records in 308 documents: 218 clean words of 2+ signs, 178 word types, 131 of them new, 93 of those of 3+ signs. The two source files rebuilt the open split exactly and the ids were those of `ids.txt`.
- Neither the build nor the run stopped. Nothing was repaired and nothing was run a second time; a second start is refused.
- The deny rule was out of `.claude/settings.json` for the two commands and was put back from git directly after them. It was never committed in the lifted state.
- No agent has opened the locked file. What is known of the locked documents is the report: counts, expected values and p values.

| Test | Size | Count | Expected | p | Holm p | Verdict | By the rules |
|---|---|---|---|---|---|---|---|
| H0028 | 3 texts | 2 | 0.44 | 0.052 | | NO VERDICT | Solid, unchanged: under 8 texts a miss does not count |
| H0001 | 4 entries | 2 | 0.08 | 0.0015 | | PASS | Open, unchanged: passed, uncorrected; its cap stands |
| H0013 | 5 entries | 2 | 0.06 | 0.0005 | | PASS | Open, unchanged: passed, uncorrected; its cap stands |
| H0014 | 5 entries | 0 | 0.01 | 1 | | NO VERDICT | Open, unchanged |
| H0005a | 11 types | 10 | 3.08 | 0.00002 | | PASS | Probable, unchanged: both halves passed, uncorrected |
| H0005b | 15 types | 11 | 4.88 | 0.0009 | | PASS | as above; shares words with H0006 and H0007 |
| H0006 | 32 types | 21 | 11.20 | 0.0002 | | PASS | Probable, unchanged: passed, uncorrected; shares words |
| H0007 | 18 types | 13 | 5.97 | 0.0005 | | PASS | Probable, unchanged: passed, uncorrected; shares words |
| H0010 | 93 types | 3 | 0.41 | 0.0078 | | PASS | Probable, unchanged: passed, uncorrected |
| H0024 | 2 slot pairs | 2 | 1.00 | 0.25 | | NO VERDICT | Probable, unchanged |
| H0039 | 131 types | 31 | 19.30 | 0.0068 | | PASS | Probable, unchanged: passed, uncorrected |
| H0033 | 90 types | 7 | 3.19 | 0.020 | 0.18 | PASS | Open, unchanged: passed before correction only |
| H0040 | 3 kinds | 6 of 6 pairs | 3.00 | 0.125 | 0.63 | NO VERDICT | Open, unchanged |
| H0042 | 3 uses | 3 | 1.50 | 0.125 | 0.63 | NO VERDICT | Open, unchanged |
| H0043 | 12 stems | 0 | 0.37 | 1 | 1 | FAIL | Open to Dead |
| H0044 | 4 W signs | 1 | 0.68 | 0.53 | 1 | NO VERDICT | Open, unchanged: under 5 W signs |
| H0047 | 1 entry | 0 | 0.01 | 1 | 1 | NO VERDICT | Open, unchanged: under 5 entries |
| H0048 | 19 uses | 10 | 5.82 | 0.034 | 0.27 | PASS | Open, unchanged: passed before correction only |
| H0053 | 9 uses | 3 | 0.91 | 0.045 | 0.31 | PASS | Open, unchanged: passed as registered, not inside its texts (p 0.125 there) |
| H0054 | 47 types | 1 | 0.09 | 0.092 | 0.55 | NO VERDICT | Open, unchanged |

11 tests pass, 1 fails and 8 give no verdict. One status changes: H0043 goes from Open to Dead. No claim rises, because no test of the family promote is below 0.05 after the correction; the smallest Holm p is 0.18.

What the reported lines add:

- H0010 against its registered order null: 3 where 0.40 is expected, p 0.0002.
- H0013: both hits are exact sums over all entries; none is exact only over a goods column.
- H0040: all 6 pairs stand in the open order. With a coin for every kind of pair, the unit this plan fixed before the run, three kinds cannot go below 0.125. With a coin for every pair, the null of the hypothesis file, p is 0.016, and 0.14 after the correction over nine: Open either way. Larger value first: 4 of 4 pairs with both values known, p 0.0625.
- H0053: inside its texts 1.42 hits are expected with all words dealt and 2.50 with single signs dealt, against 3 found.
- H0054: 102 locked records are not from Haghia Triada by site name and 102 by id. The one hit is not a pass, so no pass rests on a single hit.
- The four tests on the place of signs passed at 11, 15, 32 and 18 types, each at or above the size from which a miss would have counted.

The last column is a reading of the rules. The ledger entries are written by the statistician from the report and the rules, in `ledger/ledger.md` and `ledger/reports/statistician-locked-score.md`; where they differ from this table, the ledger governs.

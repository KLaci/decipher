# Adversary report, batch 7: the plan and the script for the one scoring of the locked documents

24 December 2026. Reviewed at commit 1ec7896: `locked/scoring.md`, `tools/score_locked.py`, the `--locked` mode of `tools/build_corpus.py`, the 19 hypothesis files and the registered scripts they name. Claim and script only. Nothing was run on the locked documents: `score_locked.py --data locked` and `build_corpus.py --locked` were not run, nothing under `locked/texts/` was read, no upstream corpus was opened. All checks use the open split, Linear B, text made from them, and dictionary lists of living languages (`sources/lexica/northeuralex/forms.csv` through `tools/lexica.py`; counts only are kept). All runs from the repo root with `.venv/bin/python -I`. Own scripts: `tools/adversary/b7_*.py`. Outputs: `out/adversary/b7/`. Nothing I did not write was changed; nothing was committed.

## Result

- Every test counts what the table of the plan says, and each of the six leads what its file says. The one sentence of the plan that the script does not follow is "Words are clean words" (plan text 3). With the whole open split as unseen part the script gives every figure of "Checks made before the run" (`b7_more.py --part whole --scale 0.25`). The power table is reproduced: 400 parts, 20 tests, size and p equal in all 8,000 cells.
- Two tests have a fault: H0053 (its p is too small when its claim is false) and H0043 (the script can stop). 18 stand.
- 2 faults to fix before the run, 7 that should be fixed, 8 cosmetic. The list by severity is at the end.

## The 20 tests

The first figures of each row are the counts of the plan on the open split, recounted. The PASS counts are over parts of the open split (the split of the script; 300 parts unless a number is given) after a change that makes the claim false. Nominal is 5 percent at most.

| Test | | Evidence |
|---|---|---|
| H0028 | STANDS | 15 of 21 against 4.27. The exact p equals rational arithmetic (difference under 4e-16) and 50,000 shuffles. Word order dealt inside texts: PASS 4 to 6 of 257 parts with 3+ texts. |
| H0001 | STANDS | 6 hits on 26 entries. Numbers dealt inside documents: PASS 2 of 300; inside records 1. |
| H0013 | STANDS | 3 and 2 of 31. Numbers dealt inside documents: PASS 0 of 300; inside records 4. The "L:" mark changes no count on the open split or in 200 parts. |
| H0014 | STANDS | 2 of 31. Numbers dealt either way: PASS 0 of 300. |
| H0005a | STANDS | 68 of 76. Exact p checked as for H0028. Signs shuffled inside words: PASS 13 of 300; every word in another order 4; all signs dealt again 15. Its size line: fault 2. |
| H0005b | STANDS | 50 of 76. The same three changes: 9, 4, 7 of 300. Linear B as the text: 0 of 100. Size line: fault 2. |
| H0006 | STANDS | 98 of 160 against 51.00. 9, 3, 15 of 300. Linear B: 0 of 100. Size line: fault 2. |
| H0007 | STANDS | 63 of 93. 11, 3, 9 of 300. Linear B: 1 of 100. Size line: fault 2. |
| H0010 | STANDS | 10 of 390 against 2.14. Nonsense words: PASS 7 of 300; another order 12; a corpus of made-up words split the same way 20 of 1,500. Dictionary lists of 104 languages: 61 of 1,085 (5.6 percent). Known answer: a Linear B cut as unseen part, 100 of 100. |
| H0024 | STANDS | 37 of 37. Word order dealt: PASS 3 of 198 parts with 4+ slot pairs. It counts damaged words: plan text 3. |
| H0039 | STANDS | 77 against 49.76. Nonsense words 15 of 300; all signs dealt 9; nonsense corpus 11. A corpus of made-up words split the same way: 51 of 1,000 (5.1 percent) when the words are uniform given their sign counts. My first made-up corpus gave 87 of 1,500 (5.8 percent); that excess is in the corpus and not in the null, see below. Known answer: Linear B at Linear A size, split the same way, 96 of 100. |
| H0033 | STANDS | 16 against 8.85. Last signs dealt again, 2,000 parts: p under 0.05 in 46 (2.3 percent). The count then averages 2.63 and the registered null 2.62 (the variant of its file 3.20), so the registered null does not run low at this size. Dictionary lists 58 of 1,085 (5.3 percent). |
| H0040 | STANDS | Open split on both sides: 28 of 28. 20,000 parts, every compound token turned at random: PASS 49 of 2,050 parts with 5+ pairs (2.4 percent). Fault 7 for kinds that repeat. |
| H0042 | STANDS | 12 of 14 against 8.00. Exact p checked as for H0028. Words dealt inside texts: PASS 3 to 5 of 300. |
| H0043 | FAULT | Fault 3: the deal of the endings can stop the run. The count and the null are as the file says: false claims pass in 0 to 3 of 300, planted stems pass (p 0.048 with 2 pairs, 0.002 with 6 or more). |
| H0044 | STANDS | 6 of 13. PASS 6 of 166, 7 of 180 and 4 of 145 parts with 5+ W signs; dictionary lists 38 of 895. Linear B as the text: 9 and 16 of 100, see below. |
| H0047 | STANDS | 4 hits, 16 testable. Numbers dealt: PASS 0 and 1 of 92 parts with 5+ entries. Linear B documents with the word KI: 0 of 100. |
| H0048 | STANDS | 50 of 94. Shuffled inside words: PASS 2 of 285 parts with 15+ uses; another order 0 of 291; all signs dealt 6 of 292. Linear B: 0 of 85. |
| H0053 | FAULT | Fault 1: p too small when the claim is false. The count is as its file says: 12 of 23, single signs 27 of 336. |
| H0054 | STANDS | 9 of 310 against 2.90. Nonsense words 8 of 300; another order 5; made-up corpus 4. Dictionary lists 40 of 1,085 (3.7 percent). Linear B against the rest of Linear B: 4 of 100. |

Five numbers in the outputs that look like faults and are not:

- A plain shuffle leaves a two-sign word as it is half the time. H0010 (33 of 300) and H0054 (35 of 300) under that change are real matches that survived. With every word forced into another order: 12 and 5.
- Every word written backwards gives H0033 47 of 300. That is one fixed list: 4 backward words have a twin against 2.85 expected (p 0.31 on the whole list), and one of the four stands in 6 documents, so most parts hold it.
- The claims about place pass on many dictionary lists: H0005a 59 percent, H0005b 12, H0006 19, H0007 18, H0048 153 of the 514 lists with 15+ uses. Pure vowel signs stand first, and some syllables last, in many languages spelled this way. The claims say where signs stand in Linear A and nothing more; these lists are no test of that.
- H0044 passes on Linear B as the text in 9 and 16 of 100 cuts (count 3.3 against 2.6 and 2.1 expected). Linear B writes a W sign after u before a vowel (`tools/spell.py`, convention lbg), so the claim may hold there.
- H0039 passes in 87 of 1,500 corpora of made-up words (5.8 percent). I drew those words one after another and drew a word again when it existed. With unequal sign weights that puts common signs into one word a little more often than chance, and words of common signs share stems more often. `b7_more.py --part h0039`, 1,200 corpora each: count minus null +0.93 (standard error 0.17) for that corpus, -0.08 (0.17) when its signs are then dealt between words at one position, +0.01 (0.07) with equal sign weights. On the two corpora that are uniform by construction the count does not run above the null.

## Faults of the script and the build

### 1. H0053: the p is too small when the claim is false

`tools/score_locked.py` lines 520 to 538, as the lead's file registers it. The hypergeometric pools all texts. The texts that hold I and TE have more word places before goods signs than the texts that hold other single signs, so the test also passes when I and TE are placed like any other word of their text.

```
$ .venv/bin/python -I tools/adversary/b7_more.py --part h0053 --n 3000
open split, texts of 2+ words: single-sign words 336, before goods 27; I and TE 23, before goods 12; hypergeometric of the script: expected 1.85, p 4.08e-09
texts with I or TE: 22; I or TE the only single-sign word in 10; other single-sign words in these texts 21, before goods 1
single signs dealt inside each text, exact: expected 9.17, p 0.0139
clean words dealt inside each text, exact (the null of H0042): expected 5.77, p 5.14e-04
3000 parts, nothing changed: PASS 1656 (0.552); parts with 5+ uses 1919, PASS 1656 (0.863), p under 0.0056 in 1138 (0.5930); the exact p inside texts under 0.05 in 801 (0.417)
3000 parts, all words dealt inside each text: PASS 167 (0.056); parts with 5+ uses 1919, PASS 167 (0.087), p under 0.0056 in 19 (0.0099); the exact p inside texts under 0.05 in 34 (0.018)
3000 parts, clean words dealt inside each text: PASS 185 (0.062); parts with 5+ uses 1919, PASS 185 (0.096), p under 0.0056 in 23 (0.0120); the exact p inside texts under 0.05 in 33 (0.017)
3000 parts, single signs dealt over the whole part: PASS 32 (0.011); parts with 5+ uses 1735, PASS 32 (0.018), p under 0.0056 in 6 (0.0035); the exact p inside texts under 0.05 in 8 (0.005)
```

With the words of each text dealt again the claim is false, and the test says PASS in 9.6 percent of the parts that reach 5 uses. It is under the Holm line of 0.0056 in 1.2 percent, where 0.56 is nominal. Twice too often at both lines. The null that the file names (single signs dealt over the corpus) holds: 1.8 percent. The file says that the lead "rests on a comparison across texts"; this is the size of it: the pooled null expects 1.85 where the words of the same texts give 5.77.

- Changes: the p of H0053, and its verdict or its rise to Probable when the count is near a line.
- Smallest repair: leave the registered verdict. Add to `t_h0053` one reported line without a verdict: the exact p with the words of each text dealt among its word places (per text `hyper_pmf(x, len(slots), places before goods, uses)`, then `conv_tail`, as `t_h0042` does), and name it in line 81 of the plan. That p is under 0.05 in 1.7 percent of the dealt parts and in 41.7 percent of the parts as they stand (last figure of each line above); on the whole open split it is 5.14e-04. With the line alone the verdict and the rise to Probable still follow the pooled p, and the row can say which case it is. To repair the rate itself, status rule 1 of the plan (line 46) needs for H0053 "and the p inside texts below 0.05"; the rate is then 1.7 percent at most. After the run neither can be added: rule 5 of the plan allows no variant.

### 2. The sizes from which a miss counts are not the ones the stated rule gives

`tools/score_locked.py` lines 52 to 54 (`NEED`); `locked/scoring.md` lines 62 to 65 and 126. The script and the table of the plan agree with each other. The sentence of the plan that derives the sizes does not give them: "the smallest size from which at least 80 percent of the parts passed". On the plan's own per-part results:

```
$ .venv/bin/python -I tools/adversary/b7_plan.py --part sizes
out/locked/power-400.json: 400 parts
   H0028   size in the script 8; smallest size from which every size has 80 percent passes: 8; ...
   H0013   size in the script 13; smallest size from which every size has 80 percent passes: 13; ...
   H0005a  size in the script 10; smallest size from which every size has 80 percent passes: 7; parts at or above 10: 382, of them not passed: 0; parts between the two sizes: 17, not passed 1; largest size seen 33
   H0005b  size in the script 15; smallest size from which every size has 80 percent passes: 14; parts at or above 15: 273, of them not passed: 15; parts between the two sizes: 28, not passed 5; largest size seen 34
   H0006   size in the script 32; smallest size from which every size has 80 percent passes: 31; parts at or above 32: 272, of them not passed: 1; parts between the two sizes: 22, not passed 3; largest size seen 63
   H0007   size in the script 16; smallest size from which every size has 80 percent passes: 10; parts at or above 16: 327, of them not passed: 7; parts between the two sizes: 69, not passed 8; largest size seen 37
readings of the rule tried: 96; the one nearest to the plan gives 4 of its 6 sizes: (0.9, 'at least', 1, 'PASS', {'H0005a': 9, 'H0005b': 19, 'H0006': 32, 'H0007': 16, 'H0013': 13, 'H0028': 8})
```

Passes by size: H0005a 5 of 5 at 7, 4 of 5 at 8, 7 of 7 at 9. H0005b 23 of 28 at 14. H0006 19 of 22 at 31. H0007 3 of 3 at 10, 4 of 5 at 11, 4 of 4 at 12, 12 of 15 at 13, 15 of 16 at 14, 23 of 26 at 15. "More than 80 percent" gives 9, 14, 31, 14. Of 96 readings of the rule (75 to 100 percent, "at least" or "more than", 1 to 10 parts at the first size, PASS or p under 0.05) none gives the six sizes of the plan; the nearest, 90 percent, gives 9, 19, 32, 16 for the four. All four registered sizes err to the side of the claim.

- Changes: a verdict. A miss at 7 to 9 types (H0005a), 14 (H0005b), 31 (H0006) or 10 to 15 (H0007) is NO VERDICT in the script and FAIL by the stated rule. 17, 28, 22 and 69 of the 400 parts have such a size.
- Smallest repair, before the run because the plan cannot be changed after it: either set the four sizes to 7, 14, 31, 10 (line 52 and the table), or replace the sentence of line 126 by the rule that gave 10, 15, 32, 16.

### 3. H0043: the deal of the endings can stop the run

`tools/score_locked.py` lines 438 to 447. A deal is drawn by shuffling all endings until no stem holds one twice; after 100,000 failures the script raises. The share of valid deals falls as the lead comes true.

```
$ .venv/bin/python -I tools/adversary/b7_edge.py --part made
STOP many stems with the five endings | open split: RuntimeError: H0043: no valid deal of the endings | ... tools/score_locked.py", line 447, in t_h0043
$ .venv/bin/python -I tools/adversary/b7_edge.py --part deal
whole open split as unseen part: stems and share of valid deals (23, 0.632)
200 parts: stems 2 to 15; share of valid deals lowest 0.600, median 0.827
part 1 with 8 planted stems of 3 of the five endings each: stems 14, share of valid deals 0.03664; the test: pairs inside the set 24, null mean 13.77, p 0.0020, PASS
part 1 with 16 planted stems of 3 of the five endings each: stems 22, share of valid deals 0.00022
part 1 with 10 planted stems of 4 of the five endings each: stems 16, share of valid deals 0.00010
part 1 with 9 planted stems of 5 of the five endings each: stems 15, share of valid deals 0.00000
```

- Changes: nothing on a part like those of the open split (share 0.60 or more). At a share of 0.0001 (ten new stems that take four of the five endings) the 5,000 deals take minutes and about one run in five stops with nothing written; with nine stems that take all five it stops at the first deal. The message itself then says something about the locked words. The run fails exactly where the lead holds best.
- Smallest repair: line 447. When the tries run out, draw the deal by swaps (two endings of two stems change places when neither stem then holds an ending twice), as `swap_samples` in `tools/adversary/b3_n2b.py`, the script the lead's file names. A part that finds its deals by shuffling is unchanged.

### 4. The "pushed" test passes for a commit that is not on main

`tools/score_locked.py` line 661: `git branch -r --contains` accepts any branch of origin. This machine pushes an hourly snapshot of the working tree to `origin/wip/devserver`, as a commit with the local HEAD as parent.

```
$ git branch -r --contains HEAD
  origin/main
  origin/wip/devserver
$ .venv/bin/python -I tools/adversary/b7_guard.py      (throwaway repository: a commit never pushed to main, one snapshot)
git branch -r --contains HEAD: ['origin/wip/devserver']
HEAD is on origin/main: False
```

- Changes: no count. The run can start from a plan or script that is not on main, and the report then names that commit.
- Smallest repair: line 661: `git merge-base --is-ancestor <commit> origin/main`, after `git fetch origin main`.

### 5. Two of the three inputs are not pinned

`tools/score_locked.py` lines 663 to 666; plan lines 29 and 54. The report head pins the commit and `locked.json`. `data/corpus/open.json` (it decides what a new word type is) and `data/corpus/lb.json` (the Linear B list of H0010, H0033 and H0054) are outside git (`.gitignore` line 7) and no hash of either is on record. `open.json` on this machine was written on 23 December at 23:32.

```
$ .venv/bin/python -I tools/adversary/b7_guard.py --files      (every file of the repository that a plumbing run opens)
IGNORED BY GIT, no hash in the report head: 2
   data/corpus/lb.json
   data/corpus/open.json
bytecode, ignored by git, used when date and size of the source match: 10
$ git check-ignore -v data/corpus/open.json
.gitignore:7:/data/corpus/	data/corpus/open.json
$ shasum -a 256 data/corpus/open.json data/corpus/lb.json
4821521e300be3f1e3762d88a3947fc48c768d6d4b39a1e2b82ac6a5a6fa555c  data/corpus/open.json
0a59a7d583d4c91dcd2974d671432c3d8237fcb907e74d690015d213868206b6  data/corpus/lb.json
```

- Changes: nothing while the two files stay as they are today; with them the script gives every count of the plan. If either is rebuilt, 12 tests change without a trace.
- Smallest repair: write the two hashes into the plan and print them in the report head (two lines after line 666). Better: refuse to run when they differ.

### 6. The locked build checks the ids and nothing else

`tools/build_corpus.py` lines 251 to 259.

- It does not show that the upstream file is the edition that built the open split. The pin is in `tools/fetch_sources.sh`; the path is typed by hand. A later edition with the same ids passes.
- The tokeniser has never met a locked record: `build_la` skips them before it tokenises (line 84). One path of it can stop. `tools/corpus.py` lines 67 and 68 call `int()` on whatever `isdigit()` accepts:

```
$ .venv/bin/python -I tools/adversary/b7_tok.py --n 300000
300000 changed raw strings classified; token kinds {'B': 43, 'D': 72, 'F': 65941, 'L': 33620, 'N': 8423, 'W': 153782, 'X': 38509}
exceptions: 106
   106 x ValueError at _fraction: ValueError("invalid literal for int() with base 10: '₂'")
raw strings of the open split with a fraction slash: 16 of 1400; ...
```

- Changes: nothing if the file is the pinned one and the locked fractions are written like the 16 of the open split. Otherwise new word types are counted across two editions, or the build stops and its message shows a character of a locked record.
- Smallest repair: in `main_locked`, before `dump`, call `build_la(kaphtor, xyz)` as well and stop unless its records equal those of `data/corpus/open.json`; catch any exception of the two calls and print its type only.

### 7. H0040: a kind of pair counts as often as it stands

`tools/score_locked.py` lines 389 to 394. Known from batch 5; measured here at the size of the locked set.

```
$ .venv/bin/python -I tools/adversary/b7_more.py --part h0040 --n 20000
20000 parts, nothing changed: PASS 2050 (0.1025); parts with 5+ pairs 2050, PASS 2050 (1.000); FAIL 0; largest size 8; parts with 8+ pairs 2
20000 parts, every compound token turned with probability one half: PASS 49 (0.0024); parts with 5+ pairs 2050, PASS 49 (0.024); FAIL 2; largest size 8; parts with 8+ pairs 2
20000 parts, every kind of compound turned as one with probability one half: PASS 128 (0.0064); parts with 5+ pairs 2050, PASS 128 (0.062); FAIL 2; largest size 8; parts with 8+ pairs 2
passes with nothing changed: 2050; of them with 5 or more different kinds of pair: 387
```

- Changes: no verdict by itself. The null of the plan (each token turned) holds: 2.4 percent. But 1,663 of 2,050 passes rest on fewer than 5 different kinds, and a reader of a PASS cannot see which case it is.
- Smallest repair: print the number of different kinds among the counted pairs as a reported line. Like fault 1, only before the run.

### 8. An exact p of exactly 0.05 can read as below 0.05

`tools/score_locked.py` line 181, `p < ALPHA` on a float. `b7_exact.py`: of 24 small Poisson binomial tails that are exactly 1/20, 7 come out as 0.049999999999999996; of 23 hypergeometric tails, 0. Changes a verdict only if an exact p is exactly 0.05. Repair: `p < ALPHA - 1e-12`.

### 9. The usage line names an interpreter that cannot run the script

`tools/score_locked.py` lines 14 and 15 say `python3 -I`; the plan names none. `python3` on this machine is 3.9.6 without numpy and stops at `tools/series_shift.py` line 17 before anything is read. `.venv/bin/python` (3.12.14) is the one that reproduces the power table. Changes nothing. Repair: name it in the plan and the docstring.

### 10. A run that stops leaves nothing that refuses the next one

`tools/score_locked.py` lines 654 and 663 to 669. The refusal of a second run is the test "the report exists", and the report is written after the last test. A run that stops with an exception between lines 663 and 669 (fault 3 is one way) has read the locked records and leaves no file, so the same command runs again. Read from the code, not run.

- Changes: nothing in a run that ends. After a stop, "once" rests on the operator alone. A traceback is all that was shown.
- Smallest repair: before line 663 create the report with `REPORT.open("x")` and one line "run started", and write the results over it at line 669. Or say in the plan what is done after a stop.

### 11. Nothing in the output shows which records H0054 used

`tools/score_locked.py` lines 543 and 198. H0054 and the site line of H0028 select by the string "Haghia Triada".

```
$ .venv/bin/python -I tools/adversary/b7_data.py
open records with the site Haghia Triada: 885; with an id that begins with HT: 885; both: 885; with an empty site: 0
ids of ids.txt that begin with HT: 226 of 328
```

- Changes: nothing if the locked records carry the site name as the open ones do. If some do not, H0054 counts words of Haghia Triada, and its size line (new types) does not show it.
- Smallest repair: one more line under H0054, the number of locked records from other sites. It must be 102.

## Faults of the plan text

1. Lines 62 to 65 and 126, the sizes: fault 2 above.
2. Lines 98 to 121, the FAIL column. It is 0 for the first fourteen rows "because the run was made before the sizes below were set". With the registered sizes the plan's own command gives FAIL in 3 (H0028), 15 (H0005b), 1 (H0006) and 7 (H0007) of 400 parts, on texts where the claims hold (my rerun: size and p equal in every cell, 26 verdicts differ). Repair: replace the column.
3. Line 54, "Words are clean words". Not so in two places, where the script follows the registered tools: H0024 counts damaged words whose defining signs can be read (37 of 37; clean words only 19 of 19), and a damaged KU-RO counts as an entry of H0013 and H0014 (31 entries; clean only 30). `b7_more.py --part clean`. Repair: one sentence.
4. Line 132. The three Monte Carlo means (49.8, 8.85, 2.90) are those of `--scale 0.25`. At full scale, as the real run: 49.65, 8.83, 2.94 (`b7_more.py --part whole`). Not said.
5. Line 92, "29 names are used both ways". 29 base names; as full labels 1 collides, and the mark changes no count on the open split or in 200 parts. Harmless.
6. Lines 70 and 126, H0040 "8 pairs". No part of 400 and 2 of 20,000 reach 8 pairs. In practice the column reads "never".
7. Line 126, "never reach 80 percent". By the letter of the rule H0039 reaches it at 166 types (4 parts) and H0010 at 130 (1 part). The rule needs a least number of parts. No effect at the sizes expected (90th percentile 144 and 104).
8. Line 76, "in texts of 2+ words". This is in the plan and in the counts of the lead's file (23 uses) but not in its wording. Without it the open split has 74 uses, 12 before goods, p 1e-6. The plan follows `build()` of `tools/adversary/b6_r1.py`, which the file names. No change needed.

Checked and found as stated: the 26 live rows of the ledger are the 19 scored and the 7 not scored; 82 objects with 2+ records, 49 joined in another order by the opaque ids, and the counts 3 and 2 in id order against 4 and 1 as registered; the 20 locked documents with two records are all faces a and b; every kill rate of line 127.

## Other checks that found nothing

- Unusual records: 19 hand-made unseen parts (nothing, empty records, damaged words only, fractions without glyphs, zero after KU-RO, one word per length, faces out of order and so on), 160 odd cuts of the open split and 122 runs on records with unknown sign names, empty names and odd fraction glyphs. Only the H0043 case of fault 3 stopped the script.
- Tail functions against scipy and rational arithmetic on 3,000 random inputs: largest difference 4.4e-16. Empty inputs give p 1.
- Output: `report()` prints sizes, counts, expected values, p values, the commit and one hash. No word, id or site of a locked record can reach a line. The counts of the fixed words (KU-RO, SA-RA2, KI, I, TE) are shown, as the tests require. The only text an error can show is the message of fault 3 and a tokeniser error of fault 6.
- Order of work: every test is computed, then the report is written, then printed. The numbers do not depend on the process: the power run was reproduced in another one. A full run on part 1 takes 15 seconds.
- The open split: 1,391 records, none that `tools/lock.py` calls locked; all 4,699 raw strings are reproduced by the committed tokeniser.
- The guard will refuse while the new files in `tools/` are untracked (the 10 `b7_*.py` here and `tools/statistician_locked_check.py`). That is as intended: they need a commit and a push first.
- Code that runs: a plumbing run opens no file of the repository but the two of fault 5 and 10 bytecode files in `tools/__pycache__/`, which git ignores (`b7_guard.py --files`). Python takes bytecode when date and size of the source match, so the git test of line 658 does not see it. I found no way for this to go wrong short of a file put there on purpose.
- Nothing reaches stdout before the head line and nothing reaches stderr in a plumbing run (same command).

## What I could not check

- The branch `--data locked` of `main()` (lines 653 to 669) was read, not run. Its git tests were tried by hand.
- The locked build: whether the upstream file that will be passed is the pinned one, whether it gives back `open.json`, and what the tokeniser does on the 328 records.
- Whether `open.json` on this machine is the file on which H0001 to H0054 were registered. It reproduces every count that the plan quotes; that is all I can say.
- H0040 with the whole open split as unseen part: the size is 0 by construction. Checked with the open split on both sides and by parts instead.
- H0053 on Linear B: I and TE are single-sign words in 3 Linear B records. No known answer.
- H0043 has no known answer in real text. Planted stems pass; that is all.
- Whether the locked records of Haghia Triada carry that site name (fault 11).
- Step 3 of "What is run" (the deny rule taken out and put back) is outside the script.
- Whether any of the claims holds in the locked documents.

## Faults by severity

Must fix before the run (each changes a p value or a verdict line and cannot be repaired afterwards):

1. Fault 1. H0053, p twice too small when the claim is false: `tools/score_locked.py` 520 to 538. Add the reported line (`locked/scoring.md` 81); for the rate itself a condition in status rule 1 (`locked/scoring.md` 46).
2. Fault 2. Sizes from which a miss counts, H0005a, H0005b, H0006, H0007: `tools/score_locked.py` 52; `locked/scoring.md` 62 to 65 and 126.

Should fix:

3. Fault 3. H0043 deal can stop the run: `tools/score_locked.py` 438 to 447.
4. Fault 10. A stopped run leaves nothing that refuses the next one: `tools/score_locked.py` 654 and 663 to 669.
5. Fault 4. "Pushed" test passes through the snapshot branch: `tools/score_locked.py` 661.
6. Fault 5. `open.json` and `lb.json` not pinned: `tools/score_locked.py` 663 to 666; `locked/scoring.md` 29.
7. Fault 6. Locked build checks ids only; tokeniser can stop with a character of a locked record in the message: `tools/build_corpus.py` 251 to 259; `tools/corpus.py` 67 to 68.
8. Fault 7. H0040, number of different kinds not printed: `tools/score_locked.py` 389 to 394.
9. Plan text 2. FAIL column of the power table: `locked/scoring.md` 98 to 121.

Cosmetic:

10. Fault 8. Float comparison at exactly 0.05: `tools/score_locked.py` 181.
11. Fault 9. Interpreter not named: `tools/score_locked.py` 14 to 15; `locked/scoring.md` 8.
12. Fault 11. Number of records behind H0054 not printed: `tools/score_locked.py` 543.
13. Plan text 3. "Words are clean words": `locked/scoring.md` 54.
14. Plan text 4. Scale of the pre-run check not said: `locked/scoring.md` 132.
15. Plan text 5. "29 names": `locked/scoring.md` 92.
16. Plan text 6. H0040 "8 pairs" is never reached: `locked/scoring.md` 70 and 126.
17. Plan text 7. "Never reach 80 percent" by the letter: `locked/scoring.md` 126.

## Second pass (commit db7f896)

24 December 2026. Re-check of the repairs at commit db7f896 (on `origin/main`) before the one run: `locked/scoring.md`, `tools/score_locked.py`, the `--locked` mode of `tools/build_corpus.py` and the new `tools/score_locked_dry.py`. Scope: the repairs and what they could have broken, not the 20 tests again. Limits as in the first pass: `score_locked.py --data locked` and `build_corpus.py --locked` were not run, nothing under `locked/texts/` was read (the folder does not exist), no upstream corpus was opened, no file but my own was changed, nothing was committed or pushed. The guard was tried only in a scratch copy of the repository under a temporary folder, with a part of the open split as stand-in for the locked file, the way `tools/score_locked_dry.py` does it. New scripts: `tools/adversary/b7_second.py` (its parts are named below) and `tools/adversary/b7_guard2.py`. Outputs: `out/adversary/b7/pass2/` (not committed). All commands from the repo root with `.venv/bin/python -I`.

### Result

- The repairs hold. I found no fault that changes a p value, a verdict or a status, and no path that prints a word, an id or a text of the unseen part.
- One outcome of the run has no answer in the plan (a run cut off from outside, point 1 at the end). Four more points are wording. None changes a number.
- In the working tree as it is now the guard refuses the run, as it should: `tools/` holds uncommitted files (the statistician's `tools/statistician_locked_check.py` and my two new scripts). They have to be committed and pushed first.

### 1. H0053: the two lines inside the texts, and status rule 3. Not killed.

`b7_second.py --part h0053`, `--part h0053b`, `--part print53`; 3,000 parts each.

- The two lines are what they say. Whole open split as unseen part: the script prints "expected 5.77, exact p 0.0005" and "expected 9.17, exact p 0.0139". My own rows give 5.768 and 5.142e-04, 9.167 and 1.389e-02. 400,000 deals by hand with `random.sample`: mean 5.769, share at or above the count 4.650e-04 (standard error 3.6e-05); mean 9.166, share 1.378e-02 (standard error 1.9e-04). Over 3,000 parts and 6 constructions the printed p is my value as `fmt_p` rounds it in every case (largest difference 5.0e-05).
- Rule 3 (registered PASS with 5+ uses, and the word-place p below 0.05 as well). Shares are of the parts with 5+ uses.

| What was done to the part | Parts with 5+ uses | Registered PASS | Passed under rule 3 |
|---|---|---|---|
| nothing | 1,919 | 1,656 (86.3 percent) | 787 (41.0 percent) |
| all words dealt inside each text | 1,919 | 178 (9.3) | 31 (1.6) |
| clean words dealt inside each text, the construction of fault 1 | 1,919 | 172 (9.0) | 29 (1.5) |
| single signs dealt over the whole part | 1,783 | 31 (1.7) | 1 (0.1) |
| single signs dealt inside each site | 1,540 | 26 (1.7) | 4 (0.3) |
| single signs dealt inside each kind of support | 1,839 | 30 (1.6) | 5 (0.3) |
| single signs dealt inside site and kind of support | 2,040 | 43 (2.1) | 3 (0.1) |
| single signs dealt among texts as rich in goods places over all their words, 4 classes | 1,919 | 168 (8.8) | 9 (0.5) |
| the same, 8 classes | 1,919 | 310 (16.2) | 24 (1.3) |
| the names I and TE given to two other single signs | 2,093 | 7 (0.3) | 0 |
| single signs dealt among texts with the same share of single-sign places before goods, 3 classes | 1,919 | 832 (43.4) | 146 (7.6; 95 percent interval 6.5 to 8.9) |
| single signs dealt among the single-sign places of their own text | 1,919 | 1,164 (60.7) | 277 (14.4) |

- So where the claim is made false, the lead comes out "passed" in 0 to 1.6 percent of the parts that reach a verdict. The registered test alone still passes in up to 16 percent (rows 8 and 9), so rule 3 is needed and it works.
- The last two rows are not text on which the claim is false. Their classes are made from the very places that are counted, so most hits cannot move: on the whole open split I or TE is the only single-sign word in 10 of its 22 texts, and the deal inside the text leaves 9.17 of the 12 hits in place on average. The lead's file says the same of itself: inside its texts neither sign passes, "so the lead rests on a comparison across texts". The script prints the p for that deal (second line); with it under 0.05 as well, 3 of 1,919 pass in the three-class row.
- Decoy signs, whole open split: each of the 78 single signs alone in the place of the pair; 21 have 5+ uses; the registered p is under 0.05 for two, I (6 of 7, word-place p 0.0056) and TE (6 of 16, word-place p 0.037), and for no other.
- The price: on parts as they stand rule 3 passes 787 of 3,000 (26.2 percent) where the registered test passes 1,656 (55.2 percent). "Passed as registered, not inside its texts" is the likeliest wording for this lead even if it holds as on the open split.
- Reading the printed p: in 9,000 part cases the 4 printed decimals never fall on another side of 0.05 than `below()`. In 13 of 1,656 passing parts the word-place p prints as 0.0500; all 13 are 0.05 to nine decimals, not below it by either reading. See point 2.

### 2. Sizes from which a miss counts. Not killed.

`b7_second.py --part sizes`, `--part needboot`.

- `need_from` on `out/locked/power-400-final.json` gives H0028 8, H0005a 7, H0005b 14, H0006 31, H0007 10, H0024 5 (8 set, the stated exception) and no size for H0001, H0013, H0014, H0010, H0039, H0033, H0040, H0042. That is `NEED`. The sentence of the plan written out by me gives the same for every test.
- All 20 rows of the Power table equal the dump. My own run of the plan's command (`--procs 7`, `out/adversary/b7/pass2/power-400-mine.json`) gives the same size, p and verdict in all 8,000 cells.
- False FAIL at or above the size in force: H0028 3 of 57 (5.3 percent), H0005a 1 of 399 (0.3), H0005b 20 of 301 (6.6), H0006 4 of 294 (1.4), H0007 15 of 396 (3.8), H0024 0 of 191. At least one FAIL of the six in 35 of 400 parts (8.8 percent, one in 11.4). H0040: 0 to 5 kinds per part, 7 parts with 5 kinds, all 7 PASS, no PASS with fewer. H0043: FAIL in 399 of 400. All as the plan says.
- Not a fault of the repair, but the caller should know how firm the rule's output is. It reads the share of PASS at single sizes that hold 3 to 5 parts. H0005a: 7 rests on 5 parts at size 7 and on size 8 with 4 of 5 passed, exactly 80 percent. H0007: 10 rests on sizes 10 to 13 with 3, 5, 4 and 15 parts, two of them at exactly 80 percent (4 of 5, 12 of 15). With the 400 parts drawn again with replacement, 2,000 times, the rule gives for H0028 8 in 68 percent (range 5 to 10), H0005a 7 in 57 percent and 9 in 43, H0005b 14 in 38, 15 in 30, 19 in 13 (range 10 to 22), H0006 31 in 44, 32 in 19 (range 17 to 33), H0007 10 in 23, 12 in 20, 14 in 38 (range 9 to 22), H0013 no size in 58 percent and 11 to 13 in 42, H0024 always 5. With its two numbers set to their neighbours: 85 percent asked instead of 80 gives H0005a 9, H0005b 15 and H0007 14; 90 percent gives H0005b 19, H0006 32 and H0007 16; 75 percent gives H0028 6 and H0006 23; 10 parts asked instead of 20 gives H0013 its 13 back, and 40 changes nothing. Computed in exact fractions the rule gives the sizes of `need_from` for all 20 tests, so a share of exactly 4 in 5 is not a matter of rounding. The rule is fixed and written down before the run, so nothing is left to choose. A FAIL close to a size line, above all for H0005b at 14 to 18 and H0007 at 10 to 13, rests on a line that another draw of 400 parts would have put elsewhere.

### 3. H0043: `_deals`. Not killed.

`b7_second.py --part deals`, `--part dealsrep`, `--part planted`.

- It cannot stop. By reading (`tools/score_locked.py` 444 to 482): nothing raises; the shuffle loop ends after `tries` shuffles per deal; the swap loop adds one deal per turn. By running: 5,000 deals come back, all valid (no ending twice on a stem, the same endings, the same stem sizes), for 9 stems with all five endings plus six others (0.8 s), 10 stems with four of the five (0.7 s), 16, 12 and 8 stems with three (0.8, 0.7, 1.8 s), 40 stems with four (3.0 s), one stem, and two stems that share both endings. The planted parts that stopped or nearly stopped the first version run through `t_h0043` at full scale in under a second each (9 stems of five endings: 90 pairs against 58.08, p 0.0002, PASS). Linear B, 3,000 words, 154 stems, where the old loop found no valid deal: 6.5 s.
- Where only one deal exists (one stem; two stems with the same two endings) every deal is that one and p is 1.
- Uniform over valid deals. Four small cases with every valid deal listed (6, 370, 1,875 and 180 deals), chi-square against equal shares. Shuffles: p 0.998, 0.601, 0.279, 0.533. Swaps, first deal of each call: 0.652, 0.046, 0.063, 0.347; repeated with new seeds, 5 runs of 40,000 calls: 0.340, 0.668, 0.675, 0.599, 0.097 (370 deals) and 0.179, 0.041, 0.595, 0.415, 0.996 (1,875 deals); all 200,000 calls together 0.690 and 0.858. Mixed (one shuffle tried, then swaps), deals 1, 2, 4 and 8 of a call: 16 values from 0.013 to 0.979; with 200,000 calls, deals 1 and 2: 0.428, 0.280 and 0.593, 0.650. Nothing near 0.001.
- The 20 sweeps before the first swap deal are enough. 8 stems with three of the five plus six others, 30,000 deals each: shuffles only, mean 19.202 (standard error 0.007), 4,352 at or above 21, 3 at or above the count of 25; first deal of the swap path, 19.212 (0.007), 4,415 and 4; one call of the swap path, 19.199, 4,230 and 7. On the planted parts the three ways agree: 2 stems of 2 endings (78 percent of shuffles valid): as in the run 0.71 and p 0.0862, shuffles only the same, swaps only 0.71 and p 0.0910; 8, 12 and 16 stems of 3 (4.6, 0.16 and 0.03 percent valid): null means 13.89, 13.89, 13.86; 24.18, 24.18, 24.20; 35.39, 35.40, 35.42.
- On the 400 parts of the power run the p of H0043 is the same number as in the first version in every part: there the shuffles find a deal and the random stream is unchanged.

### 4. H0040 with the kind of pair as unit. Not killed.

`b7_second.py --part h0040`, `--part h0040doc`; 20,000 parts.

- The p is exact: equal to the count over all ways to turn the kinds in every one of 100,000 part cases; the size is the number of kinds counted independently.
- 387 parts have 5 kinds (no part has more) and only these can pass. Shares of these 387:

| What was done | PASS |
|---|---|
| nothing | 387 (100 percent) |
| every kind of compound turned as one, coin per kind | 11 (2.8 percent; the exact null gives 1 in 32, 3.1) |
| every compound turned on its own | 4 (1.0) |
| all compounds of a document turned as one | 8 (2.1; interval 1.1 to 4.0) |
| every compound turned | 0 |
| fraction signs renamed at random in the part | 1 of the 4 parts that still have 5 kinds; 1 of 20,000 |
| all compounds of a site turned as one | 73 (18.9; interval 15.3 to 23.1) |

- The last row is not a false claim that a split by document can produce: the locked and the open records share their sites, and where the coin leaves a site as it is the claim is true there. It shows what a pass is: the five kinds are five independent choices only if sites do not each have one habit. In these 387 parts the counted pairs stand in 5 to 8 documents and no document holds two of the kinds, so the document is not the problem. Over all parts the site row is 73 of 20,000 (0.4 percent). Rule 1 keeps H0040 at Open in any case.

### 5. The guard of `locked_run` and the dry run. Not killed.

`b7_guard2.py` (scratch copy: a bare clone as origin, a working clone, `data/corpus/open.json` and `lb.json` copied in), `b7_second.py --part audit`, `b7_guard.py --files`.

- `tools/score_locked_dry.py 1` in the clean scratch copy at db7f896: "DRY RUN PASSED" (four runs). In the working tree it stops at once with "uncommitted changes in tools/ or locked/scoring.md", which is right.
- Refused with the right message: an untracked file in `tools/`; a changed tracked file; the same change staged; a changed `locked/scoring.md`; a commit that was never pushed; the same commit pushed only to `origin/wip/devserver` (the hole of the first version: `git branch -r --contains` lists it, the new test refuses it); one space added to `open.json`; one space added to `lb.json`; a second start after a finished run; a start after a stopped run.
- Let through, as intended: the commit once it is on `origin/main`; an older commit of main checked out. `locked/ids.txt` is not among the paths that are tested; the build checks it.
- The two hashes in the plan are `PINNED` and are the files on disk. A run opens no other data file: tools modules and these two (`b7_guard.py --files`).
- An error shows its kind and place only. Stand-ins in which every fraction, every number or every sign list is the made-up string ZZSECRET, and one that is not valid text: "ValueError in __new__, fractions.py line 239", "TypeError in quantity, corpus.py line 214", "KeyError in _label, acct_common.py line 28", "UnicodeDecodeError in locked_run, score_locked.py line 755". The string is in none of the outputs; the marker stays; the next start is refused.
- A run killed after one second prints nothing; the marker reads "Run started at commit ... and not finished."; the next start is refused. A run interrupted from the keyboard prints a Python traceback (25 to 31 lines: file, line, function and source line of each frame, no values) and leaves the same marker. See point 1.
- Can a word, an id or a text come out? The report of a stand-in run (153 lines) and the traceback of the interrupted run were searched for the 331 ids and document names, 183 words of 2+ signs, 343 raw strings, 23 site names and 87 other field values of the stand-in. Found: one raw string, the number 300, which is fixed text of the script ("a miss counts only from 300 types on") and also stands in the report of an empty unseen part. Nothing else. A run prints nothing but the report: of the 10 modules of `tools/` that it loads, the nine helpers print only inside their own `main` and never call `sys.exit`, and their two raises (`lab.select` 261, the assert in `acct_common._num` 121) are caught by the `except` of `locked_run`; `score_locked.py` itself prints in `main` and `power` only. `/locked/texts/` is in `.gitignore`, so the hourly snapshot of the working tree does not push the built file.

### 6. `main_locked` of `tools/build_corpus.py`, by reading. Not killed.

- Lines 255 to 262: inside one `try` the open records are rebuilt, compared with `data/corpus/open.json` as sorted JSON, and only then the locked records are built. A difference stops the build with a fixed sentence before any locked record is tokenised (`sys.exit` passes the `except Exception`). Any other error gives "the build stopped: kind in function, file line".
- What a script can decide without the source files (`--part audit`): writing the loaded records again the way the build does gives the bytes of `open.json`, and none of the 28 dict keys could sort differently before and after a round trip through JSON. So the comparison is exact when the plain build is. That the two source files do rebuild the file (plan line 140) I could not check: the upstream folder is closed to me.
- Lines 263 to 269 stand outside the `try`: the id check (a fixed sentence), two prints and the write. The keys of what is printed are fixed names and token kinds, the values are counts. An error there would show its message, but these lines handle counts, field names and a path. Point 5.
- `locked/ids.txt`: 328 ids, all different, none in the open split; `tools/lock.py` calls all of them locked and no open record.

### 7. Nothing else moved. Not killed.

`b7_more.py --part whole --scale 1.0`, `b7_second.py --part hits`, `--part sizes`.

- Whole open split as unseen part, full scale: KU-RO last 15 of 21 against 4.27, p 2.3e-07; 6 sum hits on 26 entries; A first 68 of 76; E last 98 against 51.00; 10 Linear B words among 390 types; 37 of 37 slot pairs; 77 against 49.65; 16 twins against 8.83; SA-RA2 12 of 14 against 8.00; W after U 6 of 13; 4 hits on 16 testable entries; I and U first 50 of 94; I and TE 12 of 23 with 27 of 336 single signs, inside their texts 5.77 expected and p 0.0005; D and T 9 among 310 against 2.94; 506 of 1,391 records not from Haghia Triada, and the same 506 records have an id that does not begin with HT. Every figure of "Checks made before the run".
- Two hits: H0042 with one hit, p 0.0400, NO VERDICT; with two, p 0.0016, PASS. H0033 with one hit, p 0.0138, NO VERDICT; with two, p 0.0002, PASS.
- Against the dump of the first power run (`out/locked/power-400.json`): size and p are equal in all 400 parts for 19 tests. H0040 differs in 114 parts, as it must (PASS 41 before, 7 now). The only other differences are 43 verdicts that went from NO VERDICT to FAIL, all at or above a size in force (H0028 3, H0005a 1, H0005b 20, H0006 4, H0007 15; that dump was written before any size was in force and has no FAIL in the confirm family). PASS counts of H0033 (51) and H0042 (35) are unchanged: every pass there had two hits.

### 8. The plan against the script, and the status rules.

- I found no sentence of the plan that the script contradicts. The table, the size column, the families, the lines reported without a verdict and the figures of the Power section were compared with the script and its output. The five points below are places where the text says a little more or a little less than the code does.
- Status rules: every verdict of every row has one answer. Confirm: only H0028, H0005a, H0005b, H0006, H0007 and H0024 can give FAIL; rule 4 covers the three verdicts and rule 6 the six pairs of verdicts of H0005. Promote: H0033, H0040 and H0042 cannot give FAIL; rules 1 and 2 cover PASS with the Holm p on either side, FAIL and NO VERDICT; rule 3 changes the wording of H0053 and never its status. The rows of H0033 and H0042 carry no cap in the ledger (they are Open because they failed the count and were weakened), so rule 1 and rule 8 do not collide.
- Rule 1 lets two tests rise and says they have a Linear B control at size. The controls on file were run at the full size of Linear A on the registered tests. I ran the tests of the script on Linear B at the size of the locked set (`b7_second.py --part lbsize`, 100 cuts of 810 word tokens, a fifth split off as the locked set is). H0033, with the rest of Linear B as the word list: PASS in 100 of 100 on the whole cut (17.12 twins against 5.37) and in 57 of 100 on the fifth (3.93 against 1.29), no FAIL. H0042, with PE-MO, the word its control found before the grain sign, under the name SA-RA2: 100 of 100 on the whole cut, 55 of 100 on the fifth (median 2 uses), no FAIL. The known answer comes out at this size about half the time and never comes out wrong.

### Points, by weight

None of them changes a p value, a verdict or a status.

1. A run cut off from outside has no rule. `locked/scoring.md` line 11 allows the started report to be removed after a stop with an error that the script names, "and in no other" case. Evidence: `b7_guard2.py`, section 7: a killed run prints nothing and an interrupted run prints a traceback without values; both leave the marker, and every later start is refused. By the letter the locked set could then never be scored. Smallest repair: one sentence in line 11, for example "A run that is cut off from outside before it has printed (the report file still reads Run started and not finished) counts as such a stop: nothing was seen, the file is removed by hand, the cut is described under Outcome, and the run is started again from the same commit."
2. Rules 1 to 3 are decided from 4 printed decimals. `tools/score_locked.py` 594 and 675 print the word-place p of H0053 and the Holm p through `fmt_p` (627); `below()` decides the verdicts but not these two. `locked/scoring.md` lines 49 to 51. A value from 0.04995 to just under 0.05 prints as 0.0500. Evidence: `--part print53`: it did not happen in 9,000 part cases. It can happen with shuffled p values: 250/5001 = 0.04999 (H0033, H0043), 100/2001 = 0.04998 (H0054), 1000/20001 = 0.049998 (H0047), and Holm multiples that land there (2 x 125/5001, 5 x 50/5001 and so on). Smallest repair: one sentence under the status rules, "The Holm p and the word-place p are read as printed: 0.0500 is not below 0.05."
3. Rule 5, `locked/scoring.md` line 53: a pass on one hit is said to be allowed by "the tests of H0010 and H0054". Evidence: `--part hits`: H0028 passes on one text of 24 words (p 0.0417), H0044 on one hit among 5 W signs (p 0.0303), H0053 on one hit among 5 uses (p 0.0370, word-place p 0.0186). The rule itself covers them; the parenthesis is short. Smallest repair: drop the parenthesis.
4. `locked/scoring.md` line 131: "five or more kinds of pair, all in the open order". Exactly: with 5 to 7 kinds every kind must have more pairs in the open order than against it; a single pair against it inside a kind does not stop the pass; from 8 kinds on one kind may be against (9/256 = 0.035). In 20,000 parts none has more than 5 kinds and none passed with a kind against. Smallest repair: "each mostly in the open order", or none.
5. `locked/scoring.md` line 9 says the build prints kind and place of an error. That holds for lines 255 to 262 of `tools/build_corpus.py`; lines 263 to 269 stand outside the `try`. No text can be quoted from there. No repair needed.

### Not checked

- That the two upstream files rebuild `data/corpus/open.json` (plan line 140), and anything else that needs the upstream folder.
- The step of plan line 12 (the deny rule taken out and put back): it is done by hand.
- Tail functions and Holm, which the statistician covers. The six kill conditions of the leads, which are registered and stand.
- Whether any claim holds in the locked documents.

run it

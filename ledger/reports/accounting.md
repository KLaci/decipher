# Accounting audit of the open split

2026-12-23. Anonymised open split, faces of one object joined. Total word S156-S133 (found blind by H0001). Ids are anonymised document ids; `doc:n` is the n-th entry (from 0) of the joined document. Registered at commit 5c8a3fc. Adversary and statistician have not yet seen any of this.

Not blind: before H0013 to H0017 were written, every record holding the total word was printed, and the H0001 outcome (which names example tablets with near misses) had been read. The names were not used.

## Scripts and outputs

| Script | Hypothesis | Output (gitignored) |
|---|---|---|
| tools/acct_columns.py --corpus la@anon --perms 10000 --list | H0013, H0014 | out/acct/H0013-la.txt |
| tools/acct_grand.py --corpus la@anon --perms 20000 | H0015 | out/acct/H0015-la.txt |
| tools/acct_words.py --corpus la@anon --perms 5000 | H0016 | out/acct/H0016-la.txt |
| tools/acct_fractions.py --corpus la@anon --perms 200 | H0017 | out/acct/H0017-la.txt |
| tools/acct_detail.py (post hoc, descriptive) | none | out/acct/detail-la.txt |
| tools/acct_common.py | shared, planted corpora | |

## Controls

| Corpus | Columns | Grand | Words | Fractions |
|---|---|---|---|---|
| acct-syn:1 (planted) | 53 exact, 39 by column, 18 off by one, all p 0.001 | 45 found (shuffle 1.89) | planted total, deficit and grand total words pass | 3 of 3 planted values recovered |
| acct-null:1 (random numbers) | nothing above shuffle | 3 (shuffle 2.79, p 0.51) | no pass | at most 1 sum closes |
| syn-total:1 | 35 of 35 exact | 0 | planted total only | no fractions |
| syn:1 | no totals | 0 | no pass | no fractions |
| lb-cut:1, lb-cut:2 | not run | not run | no pass | not run |

Damaged and lacuna classes have no synthetic control: the planted corpora have no damage.

## 1. Totals (31 entries, 23 documents)

| Class | n | Shuffled mean | p |
|---|---|---|---|
| exact (all entries since the previous total) | 4 | 0.26 | 0.0001 |
| exact by column only | 1 | 0.00 | 0.0014 |
| off by one | 2 | 0.37 | 0.030 |
| off by a fraction | 2 | 0.16 | 0.0025 (not registered) |
| damaged section | 9 | 10.98 | 1.0 |
| total itself not exact | 3 | 3.00 | fixed by design |
| fewer than 2 items to add | 3 | 3.00 | fixed by design |
| mismatch | 7 | 13.23 | 1.0 |

- Exact: O0004:5, O0024:15, O1068:3, O1142:3. By column: O0371:12 (label L036, 4 items; all 12 items miss by -22 3/4).
- Columns explain far less than H0001 suggested: one entry. H0013 predicted 3 or more.
- Two more totals that are not exact here are sums of a contiguous run directly above (H0001 rule): O0027:17 (run of 5) and O0916:9 (run of 6). The registered "all entries" rule does not count them.

## 2. Grand totals

None. 0 instances in 23 documents (7 with 2 or more totals), shuffled mean 3.22. Neither the sum of the totals nor totals plus the entries after the last total is matched by any entry. H0015: kill condition met.

## 3. Other function words

48 words in 3 or more documents, 9 relations, 432 tests. Only the total word passes (multiple_prev 13 hits, run_above 6, column_above 3). multiple_prev means "an integer multiple, at least 2, of the entry above", which a large number after a 1 meets trivially; it is not a second function. No deficit, rate, second-total or grand-total word can be shown. Closest others, none near significance: S050 minus_run (1 hit, family-wise p 0.33), S103-S133 adjacent_diff (2 hits, p 0.69). H0016: kill condition met. This says the open data cannot show such a word, not that none exists.

## 4. Fraction signs

8 sums with fractions can be checked (7 documents). Corpus values close 2: O0371:12 and O1142:3 (shuffled mean 0.26, p 0.010). The best assignments close 3 (296 of them). H0017: kill condition met.

| Glyph | Sums containing it | Corpus value | Values across maximal assignments | Pinned |
|---|---|---|---|---|
| F07 | 6 | 1/2 | 1/2, 2/3, 3/4 | no; 1/2 rests on O1142:3 alone |
| F10 | 3 | 1/4 | any | no |
| F05 | 2 | 1/6 | any | no |
| F15 | 2 | 1/6 | any | no |
| F18 | 3 | 3/4 | any | no |
| all others | 0 | | not testable | no |

- O0371:12 closes under every assignment, so it says nothing about values.
- O0371:13 does not close with the corpus values (miss -1/4) and does close in every maximal assignment. It is the only equation that pushes against them, and it contains an uncertain reading. It is a place to check the signs, not evidence for new values.
- The alternative 37 assignments drop O1142:3 and close O0024:7 instead (miss +3/4 with corpus values).

## 5. Where the arithmetic fails

Miss = total minus sum of all entries since the previous total. Positive: the total is larger.

| Entry | Class | Total | Miss | Note |
|---|---|---|---|---|
| O0004:9 | mismatch | 10 | +4 | second total of the object; first is exact |
| O0024:7 | off by fraction | 31 3/4 | +3/4 | second total (O0024:15) is exact |
| O0027:5 | off by one | 110 | -1 | |
| O0056:7 | mismatch | 1060 | -10 | |
| O0300:11 | mismatch | 100 | +42 1/4 | |
| O0346:9 | off by one | 160 | +1 | |
| O0478:23 | mismatch | 65 | +49 | |
| O0615:7 | mismatch | 30 | -20 | |
| O0758:3 | damaged | 156 | +141 | column S129 has no items |
| O0810:6 | off by fraction | 130 1/2 | -1/2 | |
| O0885:2 | damaged | 129 | +121 | column S148 misses by +125 |
| O0916:9 | mismatch | 6 | -33 | run of 6 above is exact |
| O1048:9 | damaged | 78 | -17 1/2 | column L042 has one item |
| O1090:3 | mismatch | 100 | +72 | |

No miss can be computed (damage or nothing to add): O0027:17 (run of 5 above is exact), O0077:0, O0185:0, O0371:13, O0371:22, O0377:5, O0446:1, O0478:16, O0758:9, O0940:18, O0942:4, O1068:0.

## Kill conditions

| Id | Claim | Kill condition met | Result |
|---|---|---|---|
| H0013 | column-aware totals | no | passes, but 1 column hit against 3 predicted |
| H0014 | off by one above chance | no | passes weakly (2 instances, p 0.030 uncorrected) |
| H0015 | grand totals | yes | dead |
| H0016 | second function word | yes | dead |
| H0017 | corpus fraction values are optimal | yes | dead as stated; open data pins no glyph |

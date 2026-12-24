# Adversary report, batch 6 (H0046, H0049 to H0052, with H0024)

24 December 2026. Claims and scripts only; of the hypothesis files only Prediction, Test, Kill condition, Free choices and Outcome were read. All runs from the repo root with `.venv/bin/python -I`. Own scripts: `tools/adversary/b6_*.py`. Raw outputs: `out/adversary/b6/`. Nothing under `locked/texts/` and no upstream Linear A file was opened; Linear A was read through the selectors of `tools/lab.py` only. A second and a third pass by the adversary stand at the end; four sentences were corrected in place and are listed in the second.

## Verdicts

| Claim | Verdict |
|---|---|
| R1 H0049, H0052 single signs before a number | Weakened. The counts stand. Under the registered null NI holds in each half and outside Haghia Triada, *304 in the explore half (confirm 5 of 5, family-wise 0.026), both with the first word of each text kept. What fell: the null deals one-sign tokens into the places of longer words, so it tests the class and not the sign. One-sign tokens stand before a number in 68 percent of their places, longer words in 49, the reader's own logograms in 71. With single signs dealt among the places of single signs no sign passes (NI 37 against 36.5 in the text, 37 against 31.3 over the corpus, family-wise 0.21). Texts in which only the class has a place pass the registered test in 100 of 100 and 46 of 100 runs. KA is one text (5 of its 8 hits; without it p 0.26). The Linear B control tests the other role, takes its known answer from the same test, and each draw is 58 percent of its pool. Left: NI and *304 stand where the reader's logograms stand. |
| R2 H0050, H0051 formula-order control (for H0024) | Weakened. The recovery stands with entries as units: reproduced draw for draw, and unchanged by the tie rule, exact sizes, samples without a complete entry, any slot left out, series as halves, and slots chosen by rule. What fell: the control does not tell a formula from other text. The six most frequent words of a series pass in 13 of 13 testable series or groups outside the Pylos E series (medians 84 to 100 percent), random sets of six frequent words in 31 of 36 testable cases, cuneiform accounts in 8 of 9 draws. With the whole text as the unit the control fails both registered lines (medians 48 and 42 percent, 0 of 12 splits at 70). Left: the test finds a fixed order of recurring words at 16 pairs and is empty on shuffled and grammarless text. It certifies "these words have an order", no more. |
| R3 H0046 five consonant changes | Broken. The 21 are 17 words. With a word and its final-vowel variants counted once: 16 against 12.44, p 0.18. Neither half passes (0.15 and 0.09). Two stems give 9 of the 21; without them 12 against 10.8. The three changes named one way (9 against 6.6, p 0.20) do worse than their mirror images (6 against 2.0, p 0.015). Dictionary lists of unrelated languages reach p under 0.025 in 7 of 76 cases, Linear B against itself in 10 of 40. The negative half of the claim (no better than random sets, no single change passes) stands. |

Bugs that change a result:

1. `tools/series_shift.py` counts a Linear A word once for every named change it matches under, and counts final-vowel variants of one word as separate words although the twin rule cannot tell them apart. The Linear A list holds 7 such variants, the nonsense lists 1.9 on average. With a word and its variants counted once per change the twin count is 16 against 12.44, p 0.18; as registered 21 against 12.66, p 0.0175. The "21 of them" of the claim are 17 words.
2. `tools/word_before.py` with `--min-len 1` deals one-sign tokens into the places of longer words. For single signs this is a test of the class. With the class kept no sign passes, and texts in which only the class has a place pass in 100 of 100 and 46 of 100 runs.
3. `lab.single_sign_docs` (selector `lb-single`): 336 single signs are 58 percent of the 581 that Linear B has in such documents. Two draws share 61 percent of their documents on average. The "10 of 10 draws" of H0052 are not ten trials.

Bugs that do not change a result: `pairwise_order()` and the pairwise branch of `main()` in `tools/formula_control.py` sort with a stable sort, so slots that tie keep the order of `SLOTS`, which is the formula order (with the tie rule random or reversed the medians stay at 86 percent); `--learn-pairs` and `--pairs` are lower bounds, so "about 21" and "about 16" are means of 30.9 and 25.2 pairs with samples up to 233 and 228 (exact sizes give a median of 90 percent); the Outcome of H0052 says DI passes before a number in 8 draws and O in 6, its own output files give 9 and 7; H0050 ran the shuffled negative on 3 of its 12 splits (all twelve: 0 to 7 percent); `corpus.classify()` files a lone sign under words when its name is a syllabic value or a star number and under logograms when it carries a ligature, so *304 is 14 times a word and 9 times a logogram; `lab.synthetic` gives 135 to 176 types of 3+ signs, too few to stand in for the 390 of Linear A.

## R1 (H0049, H0052) single signs before a number

Commands: `tools/word_before.py --corpus la@anon --min-len 1 --max-len 1 --perms 20000`; `tools/word_before.py --corpus lb-single:336:<s> --min-len 1 --max-len 1 --perms 5000` and the same with `--deal-once <s>`, s = 1 to 10; `tools/adversary/b6_r1.py --part survey`; `--part nulls --perms 20000`; `--part choices --perms 10000`; `--part dealt --perms 2000 --seeds 200`; `--part classsim --perms 2000 --seeds 100`; `--part lb --perms 5000`; `--part lb --perms 2000 --first 11 --last 40`; `--part lbdoc --perms 5000`; `--part lbclass --perms 5000`; `--part lbdealt --perms 2000`; `--part lbupper --perms 5000`.

Reproduced: 215 texts, 33 signs. S019 13 of 14 against 6.19, family-wise under 0.0001; S146 37 of 46 against 25.24, 0.0001; S113 8 of 9 against 4.98, 0.019. Exact pointwise p (hypergeometric per text, convolved): NI 0.00002, *304 0.00001, KA 0.0062. Linear B: KI, KU, PA, PE in 10 of 10 draws, O in 9, NE in 4, E in 3, MA and MI in 2. Before a number DI passes in 9 draws and O in 7, not 8 and 6 as the Outcome says.

What a single-sign word is:
- `corpus.classify()` makes a lone sign a word when its name is a syllabic value or a star number, and a logogram when it is written with three or more letters or carries a ligature. NI alone is always a word. *304 is a word 14 times and the name of a logogram token 9 times. KA is a word 9 times and part of a ligatured logogram 12 times; KI 11 and 21; PA 9 and 25.
- Of the 33 signs tested, 13 are star-numbered signs without a sound value (75 of the 263 uses tested). Of the 336 single-sign words, 116 are star-numbered.
- The class: single-sign words stand before a number in 229 of 336 places (68 percent), longer words in 322 of 658 (49 percent), the reader's logogram tokens in 402 of 570 (71 percent). The Prediction section says that these class counts were seen before registration.

The null:
- Logograms read as one-sign words and put through the registered test (5,000 deals): GRA 39 of 45 (family-wise 0.0004), OLIV 19 of 20 (0.005), CYP 28 of 33 (0.015) and VIN 21 of 25 (0.021) pass, NI 0.011; KA (0.030) and *304 (0.077) do not. The test finds what the reader already calls goods signs.
- Single signs dealt among the places of single signs of their text: NI 37 against 36.50, exact p 0.50; *304 13 against 11.27, p 0.071, family-wise 0.38; KA 8 against 6.57, p 0.067, family-wise 0.27. No sign under 0.025 in either role. This null can move 16 of the 46 uses of NI to a place of the other kind, 6 of 14 for *304, 6 of 9 for KA.
- Single signs dealt among the places of single signs of the whole corpus: *304 13 against 9.55, family-wise 0.19; NI 37 against 31.34, 0.21. Inside each site: 0.16 and 0.22. No sign passes before a number. Before goods I (6 of 7 against 0.56, family-wise 0.0007) and TE (6 of 16 against 1.28, 0.0066) pass; the Outcome says TE is not shown to have a fixed place.
- The same class nulls do not remove the Linear B adjuncts. Over draws 1 to 10, KI passes in 10 and PE in 4 (dealt in the text); PE in 10, KI and KU in 8, PA in 3 (dealt over the draw).
- Texts in which no sign has a place of its own. Single signs dealt once among the single-sign places of their text, then the registered test: some sign under 0.025 before a number in 100 of 100 runs (NI in 100, *304 in 78). Dealt once over the corpus: 46 of 100 (the sign that then has the 46 uses passes in 33). The class alone meets the registered prediction in these runs.
- The registered check (all words dealt once first), 200 seeds: smallest family-wise p under 0.025 before goods in 7, before a number in 4, in either role in 11 (5.5 percent, against 5 for two roles). The null is sound for what it deals.

Free choices (role before a number, 10,000 deals):
- Minimum of 3, 6, 8 or 10 uses, a line break ending the search, damaged places skipped: NI and *304 at 0.0001; KA 0.018 to 0.024 (not tested at 10).
- First word of each text kept in place: NI 37 against 28.65, family-wise 0.0010; *304 13 against 7.92, 0.0006; KA 8 against 5.59, 0.043 (0.055 at 20,000 deals). KA fails.
- Haghia Triada alone: *304 12 of 12, 0.0002; NI 26 of 33, 0.0020; KA 7 of 8, 0.028. Without Haghia Triada: NI 11 of 13, 0.0073; the other two are not tested.
- Halves: explore *304 0.0005, NI 0.0090, KA 0.020; confirm NI 0.0009, *304 5 of 5 at 0.026, KA not tested (2 uses).
- Texts as units: NI is in 38 texts, *304 in 12. KA is in 5, and HT11b holds 5 of its 9 uses, all 5 before a number. Without HT11b: 3 of 4, p 0.26. The family-wise p of KA over seeds 1 to 10 at 5,000 deals runs from 0.018 to 0.029.

The Linear B control:
- Role. The control passes adjuncts before goods signs. The Linear A result is in the role before a number. In that role the registered draws pass DI, O and PA, for which nothing was registered.
- Known answer. The seven signs are those that the same test passes on all of Linear B, not a list from outside the test.
- Draws. The pool of the selector is 343 documents with 581 single-sign words. A draw of 336 is 58 percent of it, and two draws share 61 percent of their documents (52 to 68). 333 of the 581 single signs are in the Knossos D series. KI is only there (64 uses); KU is only in Thebes Of (28 uses in 12 documents).
- E and MA. E has 14 uses in two documents: LB1547 (7, all before a goods sign) and LB1395 (7, none). MA has its 8 uses in LB1547. Over 40 draws E passes in 9, exactly the draws with LB1547 in and LB1395 out; MA passes in 3, all with LB1547. MI, one of the seven, has 7 uses in 3 documents. The miss is in the list (the test's own output) and in the unit (uses inside one document count as separate). It is not noise.
- Thirty more draws (seeds 11 to 40, 2,000 deals): KI, PA, PE in 30, KU and O in 29, MI 16, NE 12, E 6, MA 3. A sign outside the seven passes in 9 of 30.
- Dealt once, ten deals for each of the ten draws: under 0.025 in 1 of 100 runs.
- The role of the Linear A result. Linear B read as the Linear A reader reads (a sign of the syllabary that stands alone as a logogram becomes a one-sign word; 953 such tokens): before a number SA and ZE pass in 10 of 10 draws, ME in 9, NI in 8, DA and PA in 5. The registered control did not run this. It shows the same thing as the Linear A run: the test sorts logograms from words.

Script: no coding bug in `tools/word_before.py`.

Strongest objection that remains: the test measures the class "one sign standing alone", which the reader builds and which was seen before registration. Inside that class NI, *304 and KA are not set apart.

## R2 (H0050, H0051; H0024) the formula-order control

Commands: the registered ones, `tools/formula_control.py --unit entry --learner pairwise --salt formula-control-v<k>: --perms 1000` for k = 13 to 24 and with `--learn-pairs 21` for k = 25 to 36, each also with `--shuffled`; `tools/adversary/b6_r2.py --part describe`, `repro`, `ties`, `size`, `long`, `grid`, `unit`, `slots`, `series`, `copies`; `tools/adversary/b6_r2b.py --part genres`, `bands`, `random --sets 300`, `grown`, `other`, `la --perms 5000`, `laentry --perms 20000`. 200 samples and 1,000 shuffles a sample; in the decoy runs of `b6_r2b.py` with documents as units 60 to 100 samples and 200 to 300 shuffles, and for the random sets with entries 100 samples and 500 shuffles.

Reproduced: H0050 84, 84, 85, 88, 88, 90, 90, 95, 97, 98, 98, 100 percent, the listed order learned on 12 of 12 splits. H0051 80, 84, 84, 84, 85, 86, 86, 88, 89, 90, 93, 93 percent. Shuffled, all 24 splits: 0 to 7 percent (H0050) and 2 to 6 (H0051). `b6_r2.py` returns the same figures draw for draw.

The material: 456 entries hold a formula word, 418 of them at Pylos; scribes 1 and 41 wrote 287. 235 entries hold two or more slots, 57 hold all six, and 51 of those are the same six words in the same order.

The `--learn-pairs` code:
- The halves are split by document. 1 to 6 test entries a split (of 80 to 136) occur word for word in the learning half.
- Tie rule. Slots that tie on wins and net count keep the order of `SLOTS`. 0.64 of the 15 slot pairs of a learning set fall to that rule at 21 learning pairs, 1.27 at 8. Tie rule random or reversed: medians 86 and 86 percent at 21 pairs (registered 86), 84 and 82 at 8 (registered 84). No effect.
- Sizes. Entries are drawn until the size is reached. The learning sets hold 21 to 233 pairs (mean 30.9), the test samples 16 to 228 (mean 25.2). With never more pairs than the size: 82 to 94 percent, median 90. No effect.
- Slots not seen get rank 0 and are not tested; all six are seen in 96 to 100 percent of learning sets. The p value is `p_value()` on the sample, as in `tools/formula.py`.

Sizes, median over splits v25 to v36 of the percent of samples under 0.05 (test pairs 8, 12, 16):

| Learning pairs | registered sampling | never more pairs than the size |
|---|---|---|
| 8 | 76, 82, 84 | 64, 79, 86 |
| 12 | 79, 84, 85 | 68, 82, 86 |
| 16 | 80, 84, 86 | 75, 85, 88 |
| 21 | 80, 84, 86 | 74, 88, 90 |
| 30 | 80, 85, 86 | 78, 90, 90 |

The lowest single split is 58 percent (12 learning pairs, exactly 8 test pairs).

One text carrying a sample:
- Linear A, confirm half: IOZa2 gives 10 of the 16 pairs. Without it 6 of 6, p 0.020. The entry unit of the control gives the same five units on Linear A, 16 of 16.
- Linear B: a complete entry is in 80 percent of the samples, and the fullest entry of a sample gives a median of 75 percent of its pairs. Samples without a complete entry: under 0.05 in 77 percent. Test entries of at most three slots: 82 to 98 percent, median 93. Exactly 6 pairs from such entries (the size of the Linear A test without IOZa2): 58 to 78 percent, median 66, 4 of 12 splits at 70.

Slots and series (21 learning pairs, medians):
- One slot left out: 83 (PE-MO) to 92 percent. DA-MO and PE-MO left out: 86. O-NA-TO and PE-MO left out: 84. Only O-NA-TO, PA-RO, PE-MO: 98.
- Series as halves: learn on Eb and Ep, test on En and Eo 98 percent; the reverse 92; Eb to Ep 88; Ep to Eb 93; tested on Ea 70 to 73. Learned on Ea the order is another (O-NA-TO, PA-RO, KE-KE-ME-NA, KO-TO-NA, DA-MO) and Eb with Ep gives 58 percent (86 with all of Ea as learning side).

The unit:
- Whole text as unit, order from the learning half (splits v13 to v24): 4, 4, 6, 16, 28, 47, 48, 50, 50, 52, 53, 66 percent. No split reaches 70; the kill line of H0050 is 8 of 12. The listed order is learned on 2 of 12 splits; 50 to 56 percent of the pairs of the test half stand in the learned order.
- Whole text as unit, 21 learning pairs (v25 to v36): 34 to 52 percent, median 42; the kill line of H0051 is a median of 50. Shuffled: 0 to 5.
- The setting of H0050 is the third tried (H0036 whole texts, H0037 entries, H0050 entries with the pairwise learner). On the Linear A formula inscriptions both units give the same five texts.

Decoys in Linear B, slots chosen by rule on the learning half (the six words held by most units), entry unit, splits v25 to v30:
- The land-tenure series themselves (Pylos Eb, Ep, En, Eo): the rule picks E-KE, KO-TO-NA, O-NA-TO, PE-MO, TE-O-JO, TO-SO-DE; 91 percent of pairs in order; median 95 percent of samples, 92 from 21 learning pairs. The hand-made list is not what makes the control pass.
- Outside the Pylos E series every series or group that can be tested: 13 of 13 at a median of 70 percent or more, lowest 84 (lowest 86 from 21 learning pairs). Inside it, series by series: Ep 96, Eb 99, En 100, Eo 100, Ea 76 and Es 47; from 21 learning pairs Ea falls to 58 and Es stands at 63. Eight of them do not overlap: Pylos An, Cn, Jn, Ta, Ad, the Pylos N and M series, Knossos Ak, Knossos Sd. Pylos Jn, Knossos Ak and Knossos Sd stand at 100.
- All of Linear B by rank of frequency: ranks 1 to 6 median 96, ranks 7 to 12 median 96, ranks 13 to 18 median 83. The top six without the six registered words (E-KE, KO-WA, KO-WO, TE-O-JO, TO-SO, TO-SO-DE): 98.
- 300 random sets of six from the 60 most frequent words outside the registered six: 36 have 16 or more test pairs, and 31 of the 36 reach 70 percent (median 100). Without the Pylos E series 1 of 300 can be tested with entries (100 percent) and 33 with whole texts, of which 15 reach 70.
- Sets grown by co-occurrence from each of the 60 most frequent words, Pylos E series left out: 12 of 12 testable sets at 100 percent with entries, 8 of 15 at 70 or more with whole texts.
- With whole texts as units the rule passes 7 of 15 series or groups outside Pylos E, and the land-tenure series themselves stand at a median of 31.

Other controls with the same rule:
- Cuneiform accounts as a decoy language (600 texts a draw, ten draws): entries, 8 of 9 testable draws at 70 percent or more, median 99 (96 from 21 learning pairs); whole texts, 8 of 10, median 76 (1 of 10, median 62, from 21 pairs).
- Grammarless synthetic language, whole texts, 20 seeds: median 2 percent, and 4 from 21 learning pairs; none above 10.

Linear A with slots made by rule (words with the same first two signs, sets of five grown on the explore half, order learned there, tested on the confirm half):
- Off the administrative supports the rule finds the formula: A-TA-, JA-SA-, U-NA-, I-PI-, SI-RU- in that order, confirm 16 of 16, p 0.0004. The result of H0024 does not hang on its hand-made patterns.
- With the formula words taken out no set has a single slot pair in the confirm half. Nothing else recurs on these supports, so no decoy can be run where H0024 was run.
- On the administrative supports 18 sets have four or more confirm pairs and 12 are under 0.05. The best is 8 of 8, p 0.017, from 2 texts; the six best all hold KI-RO-, KU-PA3-, PA-TA- and KU-RO-. With the same word as slot: 0 of 11.

Script: the tie rule and the lower-bound sizes are faults of `tools/formula_control.py` that do not change a figure.

Strongest objection that remains: nearly every word set that could be tested passes this control with entries as units (13 of 13 series outside Pylos E, 31 of 36 random sets, 12 of 12 grown sets, 8 of 9 cuneiform draws), so passing it shows only that recurring words of a record stand in a customary order. That is what 16 of 16 says of the five Linear A slots, and 10 of those 16 pairs are one inscription.

## R3 (H0046) five consonant changes

Commands: `tools/series_shift.py --corpus la --perms 2000 --sets 5000`; `tools/adversary/b6_r3.py --part what`, `counts`, `seeds`, `choices`, `targets --sets 5000`, `synsize`, `decoys --perms 500 --n 40`, `decoys --perms 500 --n 40 --three`, `nelex --nelex-dir sources/lexica/northeuralex --perms 500`, the same with `--three`. 2,000 nonsense lists unless noted.

Reproduced: exact 5 against 2.19, p 0.083; twin 21 against 12.66, p 0.0175 (0.016 to 0.020 over seeds 1 to 10); random sets of five at 0.047; T to K 10 against 4.07, family-wise 0.24. `b6_r3.py` uses the same nonsense lists and returns the same pooled figures.

What the 21 are:
- 21 pairs of a word and a change, from 17 words, all of three signs. A-DA-RA, A-DA-RO, SI-DA-RE and SI-DA-RO count twice each. Words of 4+ signs: 0 matches against 0.31.
- 13 different first two signs. SI-DA- gives 5 of the 21 and A-DA- gives 4. Without the three words in SI-DA-: 16 against 11.53, p 0.13. Without SI-DA- and A-DA- (seven words): 12 against 10.82, p 0.39.
- 15 Linear B targets. A-TA-RA or A-TA-RO is hit three times; A-SA-RO, TA-TA-RO, SI-RA-RO and SI-TA-RO twice each.
- 7 of the 17 words are from Haghia Triada. Haghia Triada alone: 8 against 6.28, p 0.30. Without it: 13 against 6.18, p 0.0095.

Counting:
- The twin rule cannot tell SI-DA-RE from SI-DA-RO, yet both count. The Linear A list holds 7 words that are a final-vowel variant of another word; nonsense lists hold 1.9 on average. With a word and its variants counted once per change: 16 against 12.44, p 0.18 (0.16 to 0.19 over ten seeds).
- Each word once, under whatever number of changes: 17 against 11.36, p 0.049 (0.039 to 0.053 over ten seeds).
- The null keeps the count of every sign at every position of every word length by construction, and it mixes: 40 sweeps of swaps instead of 8 give 21 against 12.72, p 0.022.

Halves and other choices (twin count):
- Explore half 10 against 6.79, p 0.15. Confirm half 11 against 6.83, p 0.09.
- Linear B of Knossos alone 13 against 8.20, p 0.07; of the mainland alone 10 against 5.80, p 0.06.
- One sign changed at a time: 22 against 12.86, p 0.015. Words of 2+ signs: 73 against 59.2, p 0.017, and 53 against 52.0, p 0.45, with variants counted once.

The changes:
- The two changes named in both directions (T to D, D to T) give 12 of the 21: 12 against 6.09, p 0.018. The three named one way (D to R, D to S, Z to K): 9 against 6.58, p 0.20. Their mirror images, which the set does not name (R to D, S to D, K to Z): 6 against 2.01, p 0.015. All five turned round: 18 against 8.10, p 0.001.
- Sets with the same five sources and random targets reach the p of the named set in 1.9 percent of draws; any five changes in 5.2 percent.
- No change at all: 10 Linear A words are Linear B words as they stand, against 2.10; 26 up to the last vowel, against 11.05 (both p 0.0005). The two lists are near each other before any change is made.

Decoys in place of the Linear A list (500 nonsense lists each, twin count, bar 0.025):
- Grammarless lists with the Linear A length profile: 0 of 40. Linear A signs redealt (`mix`): 1 of 40. The null is sound for lists without structure.
- Linear A words with their own signs shuffled (`shuf`): 3 of 40.
- Linear B documents against the rest of Linear B, cut to the Linear A profile: 10 of 40, and 16 of 40 on the exact count. 9 of 40 reach the p of Linear A.
- Dictionary lists of NorthEuraLex languages spelled by the Linear B rules, 229 three-sign words each as in Linear A (where the three-sign words alone give 21 against 12.27, p 0.0135): 7 of 76 under 0.025 and 13 under 0.05. 14 lists have 21 or more matches. 5 reach 0.0175 (Armenian 22 against 12.6, Bulgarian and Slovenian 21, Russian 20, Telugu 31 against 20.6). Plain CV spelling: 5 of 61 under 0.025, 4 at 0.0175.
- With the whole length profile only 34 and 11 languages have enough long words: 1 of 34 and 0 of 11 under 0.025, 6 of 34 under 0.05.

Script: no coding bug in `tools/series_shift.py`; the fault is the counting rule (bug 1 above).

What is left: Linear A words of three signs lie nearer to Linear B words than nonsense does. The count without any change shows that already (the ten of H0010), and real word lists of unrelated languages show it at more than three times the nominal rate (7 of 76 and 5 of 61 against 2.5 percent). Nothing is left that belongs to the five named changes.

## Files

- Scripts: `tools/adversary/b6_r1.py`, `b6_r2.py`, `b6_r2b.py`, `b6_r3.py`.
- Outputs: `out/adversary/b6/b6_r1_*.txt`, `b6_r2_*.txt`, `b6_r2b_*.txt`, `b6_r3_*.txt`, and the reruns of the registered scripts (`r1_la_anon.txt`, `r1_lb_seed<s>.txt`, `r1_lb_seed<s>-dealt.txt`, `r2_h0050_v<k>.txt`, `r2_h0051_v<k>.txt` with their `-shuffled` twins, `r3_la_sets.txt`).

## Notes added by the statistician (pass 3)

Not the adversary's text. Two places where the report and its own outputs differ; neither changes a verdict.

- R1, "MA passes in 3" of 40 draws: the separate runs give 2 (draws 1 to 10, 5,000 deals) and 3 (draws 11 to 40, 2,000 deals), so 5. E agrees at 9. MA sits near the bar of 0.025.
- R2, "18 sets have four or more confirm pairs and 12 are under 0.05; the best is 8 of 8, p 0.017": this is the run with the formula words removed. With them left in the figures are 19, 13 and p 0.015.

## Second pass by the adversary

Written after the notes above. Every figure of the report was checked against its output file, and the listed free choices that had not been run were run. No verdict changes.

Sentences corrected in place, because they said more than the outputs:
- Verdict table and R2 decoys. The first version said that the most frequent words of "every testable Linear B series" pass. The 13 of 13 are the series and groups outside the Pylos E series. Inside it Es stands at 47 percent (three splits) and Ea falls to 58 from 21 learning pairs. `ledger/ledger.md` (row H0050) and `docs/verdict.md` quote the first wording.
- R2, strongest objection. "No word set that could be tested failed" is now "nearly every": 5 of 36 random sets (0, 21, 34, 56, 59 percent) and the two series above did.
- R1. "The registered prediction could hardly fail" is now the count itself (100 of 100 and 46 of 100 runs).
- R2, Commands. The smaller sample counts belong to the decoy runs of `b6_r2b.py` only; `b6_r2.py --part unit` ran 200 samples and 1,000 shuffles.

The two notes of the statistician are right:
- MA. `--part lbdoc` ran all 40 draws at 5,000 deals: 3. `--part lb` ran draws 11 to 40 at 2,000 deals: 3 there, where the run at 5,000 deals has 1. MA has 7 of its 8 uses before a goods sign in one document and stands at family-wise 0.020 to 0.034 in the four draws of the first ten that hold it.
- Linear A, administrative supports. 18, 12 and p 0.017 are with the formula words taken out; 19, 13 and p 0.015 with them left in. The six best sets of either run all hold KI-RO-, KU-PA3-, PA-TA- and KU-RO- and come from 2 or 3 confirm texts, so this is one finding and not twelve.

R1, added:
- Commands: `tools/adversary/b6_r1.py --part damaged --perms 10000`; `tools/word_before.py --corpus mix:<s> --min-len 1 --max-len 1 --perms 2000`, also `shuf:<s>` and `syn:<s>`, s = 1 to 5; `--part survey` again.
- The registered free choice on damaged words (not a place, kept in the stream), set to its alternatives. Taken out of the stream: NI 0.0003, *304 0.0001, KA 0.021. Counted as places (289 texts, 40 signs): NI 42 of 53, 0.0001; *304 13 of 14, 0.0001; KA 11 of 17 against 7.74, family-wise 0.38. A third way in which KA fails.
- The usual controls are blind to single signs. `lab.shuffled_within` and `lab.redealt` change only words of two or more signs: on five seeds each the registered test returns NI 37 of 46 and *304 13 of 14 (family-wise 0.0005). `syn` has no single sign with four uses. The texts dealt once are the only negative control H0049 and H0052 had, and that deal is the null of the test: it removes the class too.
- The class without the three signs: the other single signs stand before a number in 171 of 267 places (64 percent), against 49 percent for longer words.
- Pointwise p under the class null over the corpus: *304 0.034, NI 0.037 (family-wise 0.19 and 0.21 over 33 signs).
- I and TE before goods (the lead of H0053) pass only under that null, which does not keep the text: family-wise 0.0007 and 0.0066. With the text kept: I 6 of 7 against 4.33, 0.17; TE 6 of 16 against 4.83, 0.54. Under the registered null: 0.028 and 0.23.
- Linear B read the Linear A way, said more exactly: before a number the logograms SA and ZE pass in 10 of 10 draws, ME in 9, NI in 8, DA and PA in 5 each, and the adjunct PA in 5; before goods PE in 10, KU in 7, KI and PA in 6.
- Smaller points. Tablets only: NI and *304 0.0001, KA 0.019. Without their three fullest texts: NI 31 of 39 (p 0.0001), *304 8 of 9 (p 0.006). In the ten dealt files the smallest family-wise p is 0.19 before goods and 0.050 before a number. Under the class null in the text MI also passes in 1 Linear B draw.

R2, added:
- Commands: `tools/formula_control.py --unit document --learner pairwise --salt formula-control-v13: --perms 1000`, the same for v14, and with `--learn-pairs 21` for v25; `tools/adversary/b6_r2.py --part describe` again.
- The registered script itself with whole texts as units: 4 percent on v13 (2390 of 4795 pairs in the learned order), 52 on v14, 39 on v25 from 21 learning pairs. These are the figures of `b6_r2.py`. A sample of "about 16" pairs then holds 218 pairs on average and a learning set 264.
- The six words stand in `SLOTS` in the order of the formula and were taken from the handbooks (Free choices of H0036). That does not make the control easy: chosen by rule, the words of the land-tenure series give 95 and 92 percent.
- How well each decoy series is covered. Of the eight that do not overlap, Jn, Ak and Sd can be tested on six splits and Ta on five (Jn 70 to 100 percent, Ak 98 to 100, Sd 45 to 100, Ta 0 to 100; medians 100). An, Cn, Ad and the N and M series can be tested on one or two.
- Frequency ranks. Ranks 1 to 6 and 7 to 12 hold three registered words each. Ranks 13 to 18 hold none: median 83, 56 to 100 over five splits.
- The random and the grown sets were run on split v25 only. The 12 grown sets are three groups of overlapping sets: 5 around KO-WA and KO-WO, 5 around KA-KE-WE and A-TA-RA-SI-JO, 2 around I-QI-JA. With only Eb, Ep, En, Eo left out: 14 of 18.
- With whole texts as units the decoys fall as the formula does: by rule 7 of 15 series or groups outside Pylos E at 70 or more (Mycenae as a group, left out of that count, 0); ranks 1 to 6 of all Linear B 42; random sets 13 of 73.
- Series as halves, one more: learned on Ea and tested on En with Eo, 94 percent.
- The 418 entries at Pylos are now printed by `--part describe` (Pylos 418, Knossos 26, Thebes 12).

R3, added:
- Bug 1, said more exactly. The sum over the changes is the registered statistic (Test section of H0046), so a word under two changes counts twice by design. What is wrong is the wording "21 of them", and that final-vowel variants count as separate hits while the nonsense lists hold a quarter as many.
- Figures that speak for the claim and were not in the first version. Words of 2+ signs: exact 22 against 13.66, p 0.013; each word once 50 against 42.0, p 0.043. Without Haghia Triada: exact 5 against 1.16, p 0.009; with variants counted once 11 against 6.06, p 0.047. Explore half: exact 4 against 1.26, p 0.05.
- Other counts. One sign at a time with variants counted once: 17 against 12.63, p 0.12. All eleven changes of D: 31 against 28.47, p 0.36. All 132 changes: 251 against 205.4, p 0.010.
- The dictionary lists measured at the p of Linear A itself. 3 of 76 reach the 0.0135 of the three-sign words (Armenian, Bulgarian, Slovenian), 2 of 61 with CV spelling, and 1 of 34 reaches the 0.0175 of the whole list with the whole length profile. About 3 to 4 percent of unrelated lists do as well as Linear A; the bar is 2.5.
- Ratio of the twin count to the nonsense count: Linear A 1.66, dictionary lists 1.16 at the median, Linear B against the rest of Linear B 1.52.

New outputs in `out/adversary/b6/`: `b6_r1_damaged.txt`, `r1_shuf_mix_syn.txt`, `r2_h0050_v13-document.txt`, `r2_h0050_v14-document.txt`, `r2_h0051_v25-document.txt`, `b6_r3_synsize.txt`; `b6_r1_survey.txt` and `b6_r2_describe.txt` were written again with one more line each. `b6_r1.py` (part `damaged`, one line in `survey`) and `b6_r2.py` (one line in `describe`) changed after the commit of the first version.

## Third pass by the adversary

Written after the second pass was committed. R3 only. One listed free choice of H0046 (words of 3+ signs) was set to its alternative, and one choice the author did not list (the site) was tried. No verdict changes: R1 Weakened, R2 Weakened, R3 Broken. The registered claim is about words of 3+ signs on the whole list, and the figures of the first pass on that list stand.

Commands: `tools/series_shift.py --corpus la --min-len 2 --perms 2000 --sets 5000`; `tools/adversary/b6_r3.py --part what`, `counts`, `choices`, `targets --sets 5000`, each with `--min-len 2`; `what`, `counts` and `targets` also with `--site not-ht` (at `--min-len 2` and `--min-len 3`) and with `--site ht --min-len 2`; `--part subsets --min-len 2`; `--part nulls`; `--part backwards --perms 1000 --n 20` with `--min-len 2`, with `--min-len 2 --site not-ht` and with `--min-len 3`; `--part decoys --perms 1000 --n 40 --site not-ht --min-len 2 --lens 2,3 --ref-exact 0.001 --ref-twin 0.002`; `--part nelex --nelex-dir sources/lexica/northeuralex --perms 500 --min-len 2 --lens 2,3 --ref-exact 0.013 --ref-twin 0.017`; the same with `--site not-ht --perms 1000 --ref-exact 0.002 --ref-twin 0.004`; `--part shufshare --min-len 2`; `--part randsplit --perms 300 --n 300 --min-len 2`. 2,000 nonsense lists unless noted.

The registered list (3+ signs, all sites), two more controls:
- Nonsense that keeps more of each word. Signs change places only with signs of the same vowel: twin 21 against 13.97, p 0.044; exact 5 against 2.51, p 0.12. Both are above the bar of 0.025. Only with signs of the same consonant series: twin 21 against 13.80, p 0.020; exact 5 against 2.52, p 0.11.
- The order of the signs destroyed (1,000 nonsense lists). Every word backwards: twin 5 against 6.88. The signs of each word in another order, 20 lists: median 9 against 8.5, none under 0.05. The registered null gives no false excess on words without their order.

Words of 2+ signs, all sites (584 types against 3,681 of Linear B):
- The registered script: exact 22 against 13.66, p 0.013; twin 73 against 59.20, p 0.017. The exact count is under the bar here. Random sets of five reach these in 2.5 and 6.5 percent of draws. Best single change D to T, 9 against 4.07, family-wise 0.39.
- The 22 are 17 words, and 17 of the 22 come from two-sign words. KA-DI, MA-DI, PA-DA, PA-DE and PU-DE count three times each. Each word once: 17 against 11.94, p 0.06 (exact); 50 against 41.98, p 0.043 (twin). Variants once: 53 against 51.98, p 0.45.
- Without the one, two and three words with most exact matches: p 0.045, 0.11 and 0.17.
- Halves: explore 13 against 6.69, p 0.018; confirm 13 against 9.20, p 0.13.
- Nonsense with the vowels kept: exact 22 against 14.90, p 0.035; twin 73 against 62.22, p 0.057. With the consonants kept: exact 22 against 17.92, p 0.13; twin 73 against 68.86, p 0.24.
- The changes: the three named one way 11 against 8.34, p 0.21; their mirror images 11 against 4.43, p 0.003; all five turned round 22 against 9.75, p 0.0005. With the five sources kept and the targets random, 6.8 percent of draws reach the p of the named set.
- No change at all: 28 against 19.13, p 0.016; up to the last vowel 93 against 75.06, p 0.003. All 132 changes: 319 against 281.1, p 0.012.
- Dictionary lists cut to 194 two-sign and 229 three-sign words (500 nonsense lists): 4 of 71 reach the 0.013 of Linear A on the exact count (tat, sqi, dar, tam) and 11 of 71 are under 0.05; with CV spelling 1 of 60 reaches it.
- `shuf` is no control at this length. It leaves 52 percent of the two-sign words and 18 percent of the three-sign words as they stand, and 19 of 40 `shuf` lists of two- and three-sign words are under 0.025 on the exact count (1,000 nonsense lists). `mix`: 0 of 40.
- So the alternative of this free choice passes the registered bar on the pooled exact count. It does not pass with each word counted once, with the consonants kept in the nonsense, or in the confirm half.

The site, a choice the author did not list (words of 2+ signs unless noted):
- Haghia Triada, 290 types: exact 6 against 7.01, p 0.70; twin 32 against 32.00, p 0.54. The other sites, 310 types: exact 17 against 7.18, p 0.001; each word once 13 against 6.30, p 0.0025; twin 45 against 30.04, p 0.002; variants once 37 against 27.84, p 0.028. The excess of the whole list lies outside Haghia Triada.
- At 3+ signs outside Haghia Triada: exact 5 against 1.16, p 0.009, from three words (each word once p 0.08; without the words in A-DA- and SI-DA- 0 against 0.81); twin 13 against 6.18, p 0.0095; variants once 11 against 6.06, p 0.047.
- The adversary chose this cut after the first pass had shown the line "Without it: 13 against 6.18". The list was cut two ways by length and three ways by site, and four counts were read on each.
- The cut against random cuts of the 1,391 texts into parts of 506 and 885 texts (300 cuts, 300 nonsense lists per part, the count measured in nonsense standard deviations). By site the exact count stands at 3.65 outside Haghia Triada and at -0.37 inside. A part at 3.65 or more comes in 2 of 300 random cuts, a gap as wide in 2 of 300. Each word once: 0 and 0 of 300. Twin: 5 and 9 of 300. The smaller part of a random cut holds 244 types at the median, the list outside Haghia Triada 310.

Attacks on the figure outside Haghia Triada (exact count, 2+ signs):
- One of the five largest other sites left out at a time: p 0.0005 to 0.0045. Explore half 9 against 3.43, p 0.011; confirm half 8 against 4.05, p 0.049. Administrative supports 14 against 5.36, p 0.0015; other supports 3 against 1.96, p 0.30.
- Words left out. Without the one, two and three words with most exact matches: 15 against 7.20 (p 0.0035), 13 against 6.65 (p 0.013), 11 against 6.05 (p 0.038). Without the words in I-DA-, KA-DI- and A-DA-: 11 against 5.59, p 0.0245.
- Nonsense with the vowels kept: 17 against 7.77, p 0.004. With the consonants kept: 17 against 11.07, p 0.018; each word once 13 against 9.13, p 0.042; twin 45 against 39.26, p 0.07.
- The order of the signs destroyed (1,000 nonsense lists). Every word backwards: 7 against 5.03, p 0.25. Another order, 20 lists: median 7 against 5.1, none under 0.05.
- Decoy lists cut to the 94 two-sign and 101 three-sign words of this list (1,000 nonsense lists, 40 lists of each kind). Grammarless: 3 of 40 under 0.025, none at 0.001. Linear B documents against the rest of Linear B: 1 of 40 (twin 0 of 40), median ratio to nonsense 1.04.
- Dictionary lists at the same profile (1,000 nonsense lists): 7 of 106 under 0.025 with Linear B spelling (lowest 0.004), 1 of 105 with CV spelling (0.009). None reaches 0.002. On the twin count 2 of 106 and 4 of 105 are under 0.025; 0 and 2 reach 0.004.
- The changes. The 17 are 13 words, and 12 of the 17 come from two-sign words: D to T 8, D to R 4, D to S 3, Z to K 1, T to D 1. T and D both ways: 9 against 2.95, p 0.001. The three named one way: 8 against 4.23, p 0.042. Their mirror images: 3 against 1.77, p 0.26. All five turned round: 12 against 4.71, p 0.0005. Any five changes reach the p of the named set in 0.6 percent of draws (twin 1.7); with the five sources kept and the targets random, 4.9 percent (twin 15.8). All eleven changes of D: 31 against 17.99, p 0.011. All 132: 166 against 141.4, p 0.019. No change at all: 13 against 8.28, p 0.048; up to the last vowel 46 against 36.81, p 0.020.
- At Haghia Triada the directions are the other way round. The three named one way: 4 against 4.36, p 0.66. Their mirror images: 9 against 3.31, p 0.004 (twin 26 against 15.47, p 0.001). The same word up to the last vowel without any change: 54 against 43.44, p 0.014.

What the third pass changes: no verdict. For the registered claim it adds one more failure (with the vowels kept in the nonsense both counts are above 0.025: 0.044 and 0.12) and one sound control (words without their order show no excess). Of the figures on lists the author did not test, the one at 2+ signs on the whole list does not hold. The one outside Haghia Triada was not removed by the attacks above: 17 against 7.18 at 2+ signs, 8 of the 17 being D written as T, with nothing at Haghia Triada. It was found after the counts were seen, on a cut made by the adversary, and the three one-way changes run in the named direction outside Haghia Triada and in the other direction inside.

New outputs in `out/adversary/b6/`: `r3_la_sets_minlen2.txt`, `b6_r3_what_*.txt`, `b6_r3_counts_*.txt`, `b6_r3_choices_minlen2.txt`, `b6_r3_targets_*.txt`, `b6_r3_subsets_minlen2.txt`, `b6_r3_nulls.txt`, `b6_r3_backwards_*.txt`, `b6_r3_decoys_notht_minlen2.txt`, `b6_r3_nelex_minlen2.txt`, `b6_r3_nelex_notht_minlen2.txt`, `b6_r3_shufshare.txt`, `b6_r3_randsplit_minlen2.txt`. `b6_r3.py` changed after the commit of the second pass: options `--min-len`, `--site`, `--lens`, `--ref-exact`, `--ref-twin`; parts `subsets`, `nulls`, `backwards`, `shufshare`, `randsplit`; one more count (each word once on the exact count). The first line of `--part nulls` gives the registered figures again (exact 5 against 2.19, p 0.083; twin 21 against 12.66, p 0.0175). In `decoys` the option `--site` sets the length profile only: the grammarless and the Linear B lists are cut to it, the `mix` and `shuf` lists hold all two- and three-sign words of all sites.

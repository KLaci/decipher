# Adversary report, batch 4

24 December 2026. Five claims (P1 to P5), each given as a claim and its script. Not read: the Reading lines of the hypothesis files, `docs/verdict.md`, `ledger/ledger.md`, the other reports, anything under `locked/texts/`, any upstream Linear A file. Data came through `tools/corpus.py` and `tools/lab.py`, lexica through `tools/lexica.py` and `tools/vessel_names.py`. No existing file was edited. Every registered command was run again and gave the claimed numbers; saved outputs under `out/` were only compared. `K` below is `~/.local/share/decipher/upstream/kaphtor/data`. All commands start with `.venv/bin/python -I`.

## Verdicts

| Claim | Verdict | What fell | What stands |
|---|---|---|---|
| P1 final-vowel twins | Weakened | The relabel and order baselines: lists from Akkadian, Hittite and Luwian dictionaries pass both in 47 to 81 percent of draws, nonsense lists in 36 to 68 percent. The count as such: those dictionaries give 11 to 15 twins. The reading (names, changed final vowel, mostly -O): no script tests it, the first sign shows the same relative excess, the -O share is the chance share. | An excess over the final-sign redeal (16 against 8.9, p about 0.01; 0.04 to 0.08 with the conservative statistic), present in both halves, reached by 1 to 6 percent of decoy and nonsense lists. |
| P2 A and JA | Weakened | "3 new cases with two shared signs": one is a pair of otherwise equal words, two are different words. Whole words give 1 new case, p 0.22. With the second sign held fixed, p 0.10 and 0.08. The registered kill condition is met. | A ~ JA is the top pair in the confirm half taken alone (family-wise 0.001 and 0.006), carried by the formula words already known. Nonsense text gave it in 0 of 80 corpora. |
| P3 vessel names | Stands, last sentence weakened | "Cannot settle it either way": a positive was within reach (5 of 6 matches pass the bar in Proto-Semitic and Akkadian, 4 in Hebrew; planted vessel words pass in 83 to 96 percent of plants at 4 of 6). | No excess under any null or statistic tried (best family-wise 0.15). Words for tools and weapons match the six labels as well as vessel words do. |
| P4 no second accounting word | Weakened | "No word": when a single sign is counted together with the one word that begins with it, S103-S133 passes the registered rule (4 hits in 4 of 13 documents, family-wise 0.015 to 0.050 in three runs). This choice is mine and post hoc. | As registered nothing passes (best other 0.33 to 0.39 over three seeds). Planted words with 5 to 10 true cases are found (84 of 84 plants at 1000 shuffles, 18 of 18 at 5000). |
| P5 fraction values | Stands | The counts: of the 8 sums, 4 cannot close for any candidate values and 1 closes for all values; 3 carry information. The corpus values close 1 of those 3, another assignment 2. | No sign is fixed under any variant tried. The solver is not blind at this size. |

## Script faults that touch a number

1. `tools/acct_words.py`, family-wise p. The data use `(1 + k) / (1 + n)`, the shuffles use `k / n`:
   `p_real[j] = (1 + n - np.searchsorted(s, real[j], "left")) / (1 + n)` and `p_null[:, j] = (n - np.searchsorted(s, null[:, j], "left")) / n`.
   A value above every shuffle gets 1/(n+1), which no shuffle can reach, so its family-wise p is printed as 1/(n+1) however many tests there are. The more tests per shuffle, the more false passes: on accounts with random numbers (`acct-null:1` to `20`, about 203 live tests) the script reports a passing pair in 5 of 20 corpora at 200 shuffles and in 0 of 20 at 1000; on all of Linear B at 300 shuffles (1721 live tests) it puts 8 rows at the floor, 6 of them passing, where up to 1721 / 301 = 5.7 are expected by chance, so those passes cannot be read. At the registered setting (291 live tests, 5000 shuffles) at most 291 / 5001 = 0.06 such rows are expected by chance: a printed 0.0002 is a floor and means "under about 0.06". No pass or fail in this batch at 1000 shuffles or more turns on it, and P4, a negative, is not changed.
2. `tools/initial_alt.py` compares word heads cut to 1 + share signs, while its docstring speaks of "otherwise equal words". Two of the three new cases of P2 are different words.
3. `tools/names_stem.py` drops exact matches that the redeal creates (the author's own `names_stem_check.py` shows it): 0.011 becomes 0.042. Both are in the claim.
4. `tools/vessel_names.py` was changed after the registered run (commit 092664e adds the Hebrew letter rules). Registered output `out/H0029-la.txt`: best p 0.043 (Hebrew, lenient). Current script: 0.058 (Proto-Semitic, strict), the number in the claim. Neither is near the bar.
5. `tools/acct_fractions.py` keeps the first value it meets for a glyph (`given.setdefault`). F12 has two values in the corpus (1/16 in 18 tokens, 1/10 in 1). F12 is in no sum, so nothing changes.

## P1. Final-vowel twins

Commands: `tools/names_near.py`, `tools/names_stem.py`, `tools/names_stem_check.py` with `--corpus la`, `la-explore`, `la-confirm`; `tools/adversary/b4_p1.py --kaphtor $K --n 2000 --seed 4`; `tools/adversary/b4_p1b.py --kaphtor $K --draws 100 --seed 4`; `tools/adversary/b4_p1c.py --n 2000 --seed 4`.

Reproduced: 16 twins; relabel 1.02, order 7.11 (p 0.0005 both); redeal 8.86, p 0.0114; exact or twin 10.47, p 0.0418. Over seeds 1 to 5: 0.006 to 0.010 and 0.038 to 0.044.

Nonsense and decoys. All 16 twins sit in the 291 types written in plain grid signs, so decoy lists have that size and those lengths. H0031 rule = relabel and order both under 0.05. Redeal columns: twin and no exact (registered) / exact or twin (the check).

| Word list (100 lists) | Twins | Lists with 16 or more | H0031 rule passes | Redeal p under 0.05 |
|---|---|---|---|---|
| Akkadian dictionary, Linear B spelling | 11.4 | 0.08 | 0.47 | 0.04 / 0.02 |
| Hebrew | 7.8 | 0.00 | 0.03 | 0.05 / 0.00 |
| Hittite | 12.9 | 0.21 | 0.55 | 0.13 / 0.06 |
| Hittite, 1936 glossary | 14.5 | 0.39 | 0.81 | 0.05 / 0.00 |
| Luwian | 12.6 | 0.11 | 0.48 | 0.06 / 0.01 |
| Nonsense, Linear A positional sign frequencies (390 types) | 9.7 | 0.05 | 0.36 | 0.03 / 0.01 |
| Nonsense, Linear A bigram chain, real words barred (390) | 13.6 | 0.27 | 0.68 | 0.11 / 0.04 |
| Greek word list (greek-substrate-words) | 15.2 | 0.43 | 0.73 | 0.63 / 0.02 |
| Linear B cut to Linear A size, 20 seeds | 16.4 | 0.60 | 0.95 | 1.00 / 0.70 |
| Linear A, plain types | 16 | | passes | p 0.012 / 0.056 |

- With 2000 nonsense lists: positional 10.3 twins (p of 16: 0.0495), bigram chain 14.3 (p 0.35). Exact matches 2.2 to 3.8, as the other adversary found. Of the 14.3, 4.3 stand on stems of the real matches (the chain reuses them); without those, 10.0.
- So the relabel null (1.0) and the order null (7.1) are not chance levels. Chance for a list with Linear A sign statistics is 10 to 14, and unrelated dictionaries give 8 to 15 (Hebrew 8, the other four 11 to 15).
- The redeal is the one baseline that decoys do not beat: a redeal p as small as that of Linear A comes up in 1 to 5 percent of decoy lists (registered statistic). The check statistic is weak: it fires on 2 percent of lists of real Greek words and 70 percent of Linear B cuts, where the registered statistic fires on 63 and 100 percent.
- Real Linear A words against decoy reference lists: Linear B stems with finals redealt 8.8 twins, Linear B positional nonsense 9.4, bigram 10.6 (p of 16: 0.010, 0.015, 0.030).
- Redeal with other fair choices (twin and no exact / exact or twin): inside length classes 0.006 / 0.044; inside classes of the sign before the last 0.023 / 0.081; inside classes of its vowel 0.010 / 0.055; plain types only 0.012 / 0.056.
- Halves: explore 10 twins against 5.2 (p 0.020; check 0.078), confirm 10 against 4.5 (p 0.007; check 0.018). Six twins are in explore only, six in confirm only, four in both.
- Other positions, same redeal at that position: first sign vowel 8 against 4.3 (p 0.054), first sign consonant 14 against 9.9 (p 0.070), final consonant 11 against 12.2 (p 0.73), second sign 10 against 7.7 and 18 against 15.6 (p 0.22, 0.26). The ratio at the first sign vowel (1.85) equals that at the final vowel (1.79).
- Length: 15 of the 16 are words of three signs. Four or more signs: 1 twin against 0.13 (p 0.13).
- "Mostly -O": 12 of 16 real twins have an -O partner (0.75); twins made by the redeal have one in 0.73.
- Site: Knossos-only reference 10 against 6.1 to 7.0 (p 0.07 to 0.14); mainland-only 6 against 2.7 to 3.4 (p 0.05 to 0.12). No concentration on Crete.

Script: no locked data read. H0031 and H0033 were run on the whole open split after the pattern had been seen there; the halves above are the only split available.

Strongest objection that remains: one p near 0.01 from a null chosen after the count was known, resting on about 7 words in excess, all of three signs, with nothing in the scripts that ties them to names or to the final vowel in particular.

## P2. A and JA at the start of words

Commands: `tools/initial_alt.py --corpus la --drop-seen la-explore --share 3` and `--share 2`; `tools/adversary/b4_p2.py --perms 2000 --seed 1`; `tools/adversary/b4_p2b.py --perms 5000 --seed 1`.

Reproduced: share 3: 1 case, p 0.0275, family-wise 0.916. Share 2: 3 cases, p 0.0060, family-wise 0.122. Seeds 2 to 5: p 0.004 to 0.007 and 0.025 to 0.031.

- H0025 registered as its kill condition "family-wise p is 0.025 or more in both runs". Both are (0.92, 0.12).
- The three new cases at share 2: A-PA-RA-NE (HT96a, HT96b) and JA-PA-RA-JA-SE (SYZa9); JA-SA-MU (ZA15a) and A-SA-MU-NE (ZAZb3); A-WA-PI (KNZf31) and JA-WA-PI (PEZb7). Only the last is a pair of otherwise equal words. SA-MU also follows a third sign, *333.
- Whole words equal but for the first sign: 3 in the open split (SA-SA-RA, SA-SA-RA-ME, WA-PI; p 0.012, family-wise 0.07). After dropping what alternates in explore: 1 new case (WA-PI), p 0.22, family-wise 1.0.
- The new case at share 3: A-TA-I-*301 begins a word in 10 documents, 3 of them in explore; JA-TA-I-*301 in one document (APZa1, JA-TA-I-*301-U-JA). It is a word of the same formula as the two cases seen in explore. If continuations that explore already has after A or JA are dropped, share 3 has 0 cases and share 2 has 2 (p 0.003, family-wise 0.56).
- Null with the second sign held fixed (first signs dealt only among heads with the same second sign): registered drop, share 2: 3 against 1.36, p 0.097; share 3: 1 against 0.08, p 0.081. The whole open split keeps p 0.0016 and 0.0014 under this null.
- The per-pair p is cheap: at share 2, 14 of the 36 pairs with a new case have p under 0.03 and 6 under 0.01. It means something for A ~ JA only because that pair was fixed beforehand.
- Not broken: clean words only 3 cases, p 0.003, family-wise 0.057. Confirm half alone: 4 cases at share 2 (p 0.0005, family-wise 0.001), 2 at share 3 (p 0.001, family-wise 0.0055); these are SA-SA, TA-I, SA-MU, WA-PI. Halves swapped: 3 cases, p 0.007. No document holds both a seen and a new share-2 word (17 and 6 documents).
- Nonsense: the two-step procedure (best pair of explore, then that pair on the rest after the drop) on 40 corpora shuffled inside words and 40 redealt: the pair had 2 or more new cases in 0, per-pair p under 0.05 in 0.

Script: no locked data. The null is slightly hard on the claim (a deal can make alternations inside explore, the data after the drop cannot).

Strongest objection that remains: on new words the evidence is one pair of equal words, one variant of a known formula word in a single document, and two pairs of different words.

## P3. Vessel names

Commands: `tools/vessel_names.py --kaphtor $K --perms 10000` (seeds 1 to 3) and `--control 300`; `tools/adversary/b4_p3.py --kaphtor $K --perms 2000 --plants 200 --seed 4`; `tools/adversary/b4_p3b.py --kaphtor $K --draws 20000 --seed 4`; `tools/adversary/b4_misc.py`.

Reproduced: Proto-Semitic strict 4 against 1.91, p 0.0585 (seeds 2, 3: 0.058, 0.053); Hebrew 0.118 and 0.107; Akkadian 0.48 and 0.57; Syriac 1.0. The script's control on ordinary words: p under 0.05 in 0.0 to 3.0 percent of sets.

A fair look for the effect, all negative:
- Null drawn with the skeleton lengths of the vessel words: Proto-Semitic 0.077, Hebrew 0.105 and 0.080.
- The four labels of three consonants only: Proto-Semitic 2 of 4, p 0.18; Hebrew 1, p 0.30.
- Family-wise p of the best of the 8 tests by permutation instead of Bonferroni: 0.149.
- Chance that a random draw matches each label in Proto-Semitic: K-P 0.58, S-P 0.46, K-R-P 0.51, S-P-R 0.26, P-T-K 0.04, D-R-P 0.06. Three of the four matches are with skeletons that half of all draws hit.
- Ten other gloss classes against the same six labels: tool and weapon words do as well or better (Proto-Semitic strict 4, p 0.057, lenient 5, p 0.017; Hebrew strict 3, p 0.037, lenient 4, p 0.035). Syriac building and place words: p 0.03.

Is the test blind? No.
- With the six real labels, matches needed to pass the bar of 0.00625 (strict): 5 in Proto-Semitic (p 0.0033) and Akkadian (0.0015), 4 in Hebrew (0.0009), 3 in Syriac. Proto-Semitic had 4.
- k of the 6 labels replaced by skeletons of real vessel words of the lexicon, the rest ordinary Linear A words, 200 plants: under the bar at k = 4 in 0.83 (Akkadian), 0.96 (Hebrew), 0.86 (Proto-Semitic); at k = 5 in 0.98 to 1.00; at k = 3 in 0.43 to 0.58; at k = 2 in 0.12 to 0.17; at k = 0 in 0.00 to 0.01 (Syriac, with 7 vessel skeletons, passes sooner).
- So the six labels could have settled a positive. They cannot exclude one to three true matches.

Script: no locked data, no upstream Linear A file. See fault 4 for the post hoc change. Not listed as free choices: five of the six labels stand on one tablet (HT31), the sixth on HT38; the lexica lose vessel words that have fewer than two readable consonants (the hypothesis file counts 65, 39, 16, 81 vessel glosses, the script uses 62, 37, 9, 77).

Strongest objection that remains: only exact consonant series are compared (strict, or one consonant more at the end). A looser sound correspondence is not tested by this script.

## P4. No second accounting word

Commands: `tools/acct_words.py --corpus la@anon --perms 5000` (seeds 1 to 3); `tools/adversary/b4_p4.py --perms 1000 --seeds 4`, `--perms 5000 --seeds 3 --kinds subtotal,deficit-top --configs 3:0,5:0,5:10,10:10` and `--perms 20000 --seeds 1 --kinds deficit-top,subtotal --configs 5:10`; `tools/adversary/b4_p4b.py` (`--perms 5000 --seed 1` and `2`, `--perms 20000 --seed 3`, `--detail S103-S133`, `--corpus` with the two halves and three Linear B cuts); `tools/adversary/b4_p4c.py --seeds 20 --perms 200,1000`; `tools/acct_words.py --corpus lb` and `lb-cut:1` to `3` with named signs; `tools/adversary/b4_misc.py`.

Reproduced: 48 words, 432 tests, best pair without the total word S050 minus_run, 1 hit, family-wise 0.33 (seeds 2, 3: 0.34, 0.39).

Power, planted in memory into the open split, the registered script run unchanged. k true cases in k documents, m more documents where the word stands before an unrelated number.
- 1000 shuffles, 4 plants each: with 5, 7 or 10 true cases every plant is found (84 of 84), also with as many or twice as many noise documents. With 3 true cases: subtotal 7 of 8, deficit with the amount at the top of the tablet 4 of 8, deficit next to the total 8 of 8.
- 5000 shuffles, 3 plants each: subtotal found in 12 of 12 (3 true; 5; 5 with 10 noise documents; 10 with 10). Deficit with the amount at the top found in 9 of 9 with 5 or 10 true cases, and in 1 of 3 with 3 true cases (family-wise 0.23, 0.36, 0.034).
- Nearly every found plant lay above all shuffles, where the printed family-wise p is the floor of fault 1. The check: at 20000 shuffles a subtotal plant and a deficit plant, each with 5 true cases and 10 noise documents, are still above every shuffle (per-test p 0.00005). In the pooled run below a per-test p of 0.0007 goes with a family-wise p of 0.027, so these plants pass a valid correction as well.

Limits of the negative:
- 454 words stand before an exact number; 48 are tested (3 or more documents), 406 are not (353 in one document, 53 in two).
- Linear B with named signs, where the answer is known: on three cuts of Linear A size TO-SO passes once (cut 3, by multiple_prev, 5 hits in 4 of 6 documents) and the single sign O, the usual short form of the deficit word, never; on all of Linear B (300 shuffles) TO-SO does not pass. A deficit reckoned per commodity across lines, the Linear B way, is none of the nine relations.

A fair look that finds a word. In the registered top rows S103 (5 documents) and S103-S133 (8 documents) both show adjacent_diff with 2 hits. I then fixed one rule and ran no other: a single sign standing as a word is counted with the only multi-sign word of 3 or more documents that begins with it. Five pairs are pooled.
- S103-S133 with S103: adjacent_diff 4 hits in 4 of 13 documents, shuffle mean 0.50. Family-wise p 0.0148 and 0.0498 (5000 shuffles, seeds 1 and 2), 0.0269 (20000 shuffles, per-test p 0.0007). The registered pass rule (under 0.05, 3 hits, 2 documents) is met in all three runs.
- The four hits: O0196 (5, 4, then 1), O0615 (10, 6, then 4), O0916 (6, 7, then 1), O1191 (100, 70, then 30). Two are written with the single sign, two with the word. Three are in explore, one in confirm.
- By half: explore 3 hits in 3 of 8 documents, family-wise 0.06; confirm 1 hit in 5 documents, not among the best rows.
- The same pooling on three Linear B cuts: no pass (best family-wise 0.09).
- The rule was chosen after seeing the registered output, so the family-wise p does not pay for it. It was the only rule I ran.

Script: no locked data. Fault 1 (a floor, not a p, for values above all shuffles; quiet at 1000 shuffles and more).

Strongest objection that remains, against the negative: it depends on treating S103 and S103-S133 as two words. Against my finding: post hoc, near 0.05, two of the four hits are differences of 1, and it does not hold in the confirm half alone.

## P5. Fraction values

Commands: `tools/acct_fractions.py --corpus la@anon --perms 200`; `tools/acct_detail.py`; `tools/adversary/b4_p5.py --seed 4 --perms 200`.

Reproduced: 8 sums in 7 documents; corpus values close 2; best 3, reached by 296 assignments (a brute-force search gives the same 296); F07 in {1/2, 2/3, 3/4}, the other four glyphs free.

What the 8 sums are:
- 4 cannot close for any of the 13 candidate values (O0027:17, O0300:11, O0810:6, O1048:9; misses under the corpus values of about 36, 42 1/4, 1/2 and 17 1/2).
- 1 closes whatever the values (O0371:12: the glyphs cancel).
- 3 constrain a value: O1142:3 (1 = 2 F07), O0024:7 (2 = 2 F07 + F10), O0371:13 (1 = F05 + 2 F10 - F15 + F18).
- The corpus values close O1142:3 and the free one. They miss O0024:7 by 3/4 and O0371:13 by 1/4. O1142:3 and O0024:7 cannot both close.
- The third sum of the best assignments is O0371:13, with four glyphs; 259 of the 28561 value combinations of those four close it. Two of the 296 best assignments differ from the corpus values in one glyph (F10 = 1/8, or F18 = 1/2).

Is the solver blind at this size? No.
- Best case: every total rewritten so that its sum closes under the corpus values. The solver then returns 8 of 8 with 2 maximal assignments: F07 = 1/2, F10 = 1/4, F18 = 3/4 fixed; F03, F05, F15 left at 1/6 or 1/5.
- Synthetic accounts with planted values 1/2, 1/4, 3/4: with 9 documents (7.0 checkable sums on average) all three values are fixed and right in 29 of 40 seeds; with 12 documents (9.0 sums) in 31 of 40; with 6 documents (4.7 sums) in 15 of 40.
- So eight true sums would fix values. These eight do not, because four are broken and the informative three disagree.

A fair look for a fixed value, all negative:
- One value per glyph, no two glyphs alike: best still 3, 70 assignments, F07 in {1/2, 3/4}.
- Candidate item sets widened by every run of 2 or more entries directly above the total (46 sets instead of 9): corpus values still 2, best 3, nothing fixed; shuffle p 0.010 and 0.020.
- Leave one sum out: F07 = 1/2 becomes the only value when O0024:7 is left out, and F07 is 2/3 or 3/4 when O1142:3 is left out. In both cases one sum decides.

Script: no locked data. Fault 5 changes nothing. The baseline has the same freedom as the claim (the best assignment is searched again on each shuffle).

Strongest objection that remains: F07 = 1/2 is supported by one sum and contradicted by one sum whose miss is the size of a fraction sign (3/4). If that sum holds a slip, one sum fixes F07, which the registered rule calls weak.

## Files

- Scripts: `tools/adversary/b4_p1.py`, `b4_p1b.py`, `b4_p1c.py`, `b4_p2.py`, `b4_p2b.py`, `b4_p3.py`, `b4_p3b.py`, `b4_p4.py`, `b4_p4b.py`, `b4_p4c.py`, `b4_p5.py`, `b4_misc.py`.
- Raw outputs, gitignored, in `out/adversary/b4/`: `reg_*.txt` (the registered commands), `p1.txt`, `p1b.txt`, `p1c.txt`, `p1_halves.txt`, `p2.txt`, `p2b.txt`, `p3.txt`, `p3b.txt`, `p3_control.txt`, `p3_seeds.txt`, `p4.txt`, `p4_5000.txt`, `p4_20000.txt`, `p4_seeds.txt`, `p4b.txt`, `p4b_20000.txt`, `p4b_detail.txt`, `p4b_controls.txt`, `p4c.txt`, `p4_lb_named.txt`, `p5.txt`, `misc.txt`.
- Seeds: 4 for the b4 scripts unless the command says otherwise; 1 where a registered script is rerun; plant seeds 1 to 4.

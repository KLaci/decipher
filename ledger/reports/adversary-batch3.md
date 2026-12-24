# Adversary report, batch 3: the four negative results

Date: 2026-12-24. Scope: claims N1 to N4 as handed over, claim text and script only. Not read: the Reading lines of the hypothesis files, docs/verdict.md, ledger/ledger.md, the other reports. Data only through tools/corpus.py, tools/lab.py and tools/lexica.py. Nothing under locked/texts/ and no upstream Linear A file was opened. No existing file was edited, nothing was committed.

A negative result is broken when Linear A shows the effect under a fair look, or when the test could not have seen the effect. Both were tried on every claim. Seeds are 1 unless stated.

## Verdicts

| Claim | Verdict | What fell | What stands |
|---|---|---|---|
| N1 glide spelling | Weakened: the W half | For U+W the registered test is blind: Linear B at Linear A size shows it in 0 of 30 seeds under the label null. Under frequency-aware nulls Linear A has 6 U+W pairs against 2.4 to 3.9 expected (6 of 13 W signs follow a U-vowel sign, base rate 18 percent, p 0.02). | The I+J half, firmly: 9 against 13 to 14 under five nulls, Linear B z +5.5 to +17 in 30 of 30 seeds under every null. |
| N2 paradigms | Weakened: the power statement and the breadth of the conclusion | "Linear B shows it" holds at p < 0.01 in 15 of 40 cuts (18 with an exact null), and Linear B itself meets the kill condition in 16 or 17 of 40. Statistics that see Linear B more often give Linear A p 0.03 (same-series ending pairs) and p 0.005 (triangles of endings, post hoc). | The count: 29 stems, 35 pairs, no pair twice, 0 against 0.6. A zero is rare in Linear B cuts (2 of 40). |
| N3 sign values | Stands | Only the positive fragment: "8 of 49, p 0.015" is matched by text with the signs shuffled inside each word in 6 of 20 seeds, drops to p 0.11 at 10 minimum uses, and is not from neighbours (neighbours only: 4 of 49, p 0.36). | No value can be given to an unread sign. Linear A is below all 40 Linear B cuts on consonant and vowel, also with a stronger model. |
| N4 more text | Weakened: the lexical half | "More text would not be enough" is true of the Modern Greek list only. The 3,288-form list of substrate words in Greek, not built from the tablets, goes from z +2.4 and +3.8 at 810 words to +6.6 and +6.1 at 6,400 and is then first of 118 lists. The flat Modern Greek curve is a ceiling of a 1,153-form list. | The sign half as a ceiling of the method: consonant top-1 0.27 at 400 words, 0.41 at 3,200 and 6,400, 0.39 on all 9,904. Modern Greek stays under 6 even on all of Linear B (+4.6 to +5.1). |

## Bugs and discrepancies

1. `tools/grid_test.py`, label null, statistic C. It deals the I, U, J and W labels to signs of average frequency. W signs are rare in Linear A (WA and WI, 14 uses each on average against 34 for a grid sign) and U-vowel signs are rare in Linear B (14 against 29). The null therefore expects too many U+W pairs: 9.7 in Linear A where four frequency-aware nulls expect 2.4 to 3.9, and 12.4 in a Linear B cut where they expect 7.1 to 9.5. Changes a result: the sign of the U+W half in Linear A (z -0.65 becomes +1.3 to +2.5) and the visibility of U+W in Linear B. It does not change the pooled verdict (15 against 15.7 to 17.3) or the I+J half (label 13.0, others 12.7 to 14.2).
2. `tools/affix_stats.py`, part 5, lines 185 to 197. After 50 failed tries the loop scores the last, partial deal. At Linear A size this almost never happens (0 of 2,000 deals for Linear A, 64 of 40,000 over 40 Linear B cuts), so N2 is unchanged. On larger corpora every deal fails: for lb-size:3200:1, lb-size:6400:1 and lb the script gave up on 200 of 200 deals and its null mean is 1.6, 0.9 and 0.9 where the true null mean is 159, 868 and 2,132. The saved out/curve/af-3200-*.txt and af-6400-*.txt (z +79 to +489) are artefacts; the true z is +13.7 and +15.3. At 1,600 words 47 of 200 deals are partial.
3. The saved curve outputs were not made with the stated command. out/curve/lm-*.txt match 60 pseudo lexica exactly (replay in out/adversary/b3/facts.txt: 60 draws give the saved 56.15, 18.30 and 2.92), not `--perms 200`. out/curve/sp-*.txt have a p floor of 0.0244, so 40 permutations. No verdict changes: with 200 draws Modern Greek at 1,600 words is +3.30 instead of +3.33, the oracle +21.1 instead of +19.6.
4. `tools/lang_match.py`: the z of the Modern Greek list depends on which 800 of its 1,153 forms the seed keeps. Cut seeds 1, 2, 3 give +2.08, +1.22, +3.75 at lb-size:810:1; +1.60, +0.05, +1.05 at 810:2; +4.02, +2.56, +4.21 at 6400:1. The registered "+2 to +4" is cut seed 1. Still under 6 in every cut.
5. `tools/sign_predict.py` uses only the same coordinate of the context signs (consonants to predict a consonant, vowels to predict a vowel). Not a bug, a blind spot: adding the other coordinate lifts the Linear B vowel from 0.32 to 0.47 at Linear A size and from 0.41 to 0.64 at 6,400 words. Linear A does not move (0.245, p 0.26).
6. The two seeds of the curve are not independent at the top: the 6,400-word cuts of seeds 1 and 2 share 4,232 of 6,404 words and 2,098 of 2,693 types (Linear B has 9,904 clean words in all).

## N1. Glide spelling

Commands: `tools/grid_test.py --corpus la` (out/adversary/b3/repro_grid_la.txt), then `tools/adversary/b3_n1.py --perms 1000 --lb-seeds 30 --seed 1` (out/adversary/b3/n1.txt).

Reproduced: 15 pairs, label null 22.9 (z -0.89, p 0.82), order null 16.8 (z -0.54, p 0.76).

Five nulls: the script's label null; the label null inside frequency strata of 7 signs; the script's order null; a slot null (signs permuted among words inside each word-length and position slot, so every sign keeps its positional profile); all signs redealt. Linear A, types, null mean with z:

| count | observed | label | stratified | order | slot | redeal |
|---|---|---|---|---|---|---|
| pooled | 15 | 22.8 (-0.90) | 17.2 (-0.33) | 16.6 (-0.52) | 15.7 (-0.21) | 17.3 (-0.60) |
| I+J | 9 | 13.0 (-0.61) | 13.5 (-0.69) | 12.7 (-1.32) | 13.4 (-1.37) | 14.2 (-1.53) |
| U+W | 6 | 9.7 (-0.65) | 3.8 (+1.29, p 0.16) | 3.9 (+1.37, p 0.14) | 2.4 (+2.53, p 0.024) | 3.1 (+1.75, p 0.084) |

Linear B cut to Linear A size, seeds 1 to 30, z as min / median / max, with the number of seeds at p < 0.01 in brackets:

| count | label | stratified | order | slot | redeal |
|---|---|---|---|---|---|
| pooled | +6.1 / +8.1 / +10.4 [30] | +5.3 / +7.3 / +9.4 [30] | +9.5 / +11.7 / +14.9 [30] | +8.9 / +12.2 / +16.0 [30] | +14.1 / +17.8 / +23.5 [30] |
| I+J | +8.9 / +10.6 / +13.7 [30] | +5.5 / +7.3 / +9.8 [30] | +9.4 / +11.8 / +14.6 [30] | +11.1 / +13.5 / +17.2 [30] | +17.4 / +20.5 / +25.5 [30] |
| U+W | -0.8 / +0.3 / +1.6 [0] | -0.5 / +1.2 / +2.3 [0] | +0.3 / +2.9 / +5.8 [17] | -0.6 / +1.5 / +4.1 [5] | +0.1 / +2.6 / +5.6 [9] |

- I+J stands. In Linear A 9 of 61 J signs with a grid sign before them follow an I-vowel sign (15 percent) against 26 percent for other signs: a deficit. In Linear B cuts the share is 63 to 64 percent against 12 percent. The Linear B excess is not only the final -I-JO and -I-JA: pairs before the last position pass the slot null in 30 of 30 seeds and the label null in 23 of 30.
- U+W falls. The "z +8 to +12" of the positive control is all I+J. For U+W the control fails under the registered label null in 30 of 30 seeds, and on all of Linear B as well (116 against 98.1, z +0.38). In Linear B a W sign follows a U-vowel sign 13 to 14 percent of the time against a base of 8 percent, a weak habit that this test cannot see at this size.
- Linear A on U+W: 6 of 13 W signs with a grid sign before them follow a U-vowel sign (46 percent) against 18 percent for other signs, hypergeometric p 0.018; on tokens 7 of 14, p 0.007; both halves point the same way (3 of 5 and 3 of 8). The six words: *903-I-DU-WI, A-SU-PU-WA, DU-RU-WI, KO-A-DU-WA, NU-WI, TI-MA-RU-WI-TE. Corrected for the split into two halves the best p is about 0.04, and it ranges up to 0.16 across nulls. This is not a finding. It is enough to take "a W sign does not follow a U-vowel sign more often than chance" out of the claim.
- Controls: shuf, mix and syn, three seeds each under five nulls: 2 of 45 pooled tests fall below p 0.05, both on syn:3 (z +2.2, p 0.02, order and redeal nulls). The most extreme half on a control is I+J on syn:3 (6 of 16 J signs after an I-vowel sign against a base of 18 percent, p 0.06). A half at p 0.02 is therefore not far outside what grammarless text gives.
- Tokens instead of types: same picture (pooled 17 against 18.2 to 28.6).

Strongest objection that remains: the U+W excess rests on six words and on nulls chosen after the split was seen, and one synthetic control comes close to it; if it is chance, what is left of the weakening is only that the W half was never tested by a test that can see it. Separately, the test cannot tell "no glide spelling" from "few vowel sequences to spell": Linear A also avoids a plain vowel sign after an I or U sign (6 against 16.3 under the slot null, z -3.5), as Linear B does.

## N2. Paradigms

Commands: `tools/affix_stats.py --corpus la` (out/adversary/b3/repro_affix_la.txt), `tools/adversary/b3_n2.py --nelex sources/lexica/northeuralex/forms.csv --perms 2000 --lb-seeds 40 --seed 1` (n2.txt), `tools/adversary/b3_n2b.py` with the same arguments (n2b.txt).

Reproduced: 29 stems, 35 pairs, 5a 0 against 0.6, 5b 0 against 0.7, p 1.0. An exact edge-swap null gives the same (0.64).

Power of the registered test. Linear B cut to Linear A size, seeds 1 to 40: 18 to 36 stems and 22 to 49 pairs, so the same opportunity as Linear A. 5b is 0 / 6 / 19 (min / median / max).

| 5b on 40 Linear B cuts | script's null | exact swap null |
|---|---|---|
| p < 0.01 (the prediction) | 15 | 18 |
| p < 0.05 | 23 | 24 |
| p at or above 0.05 (the kill condition) | 17 | 16 |
| no recurring pair at all | 2 | 2 |

The "p 0.002 to 0.004" in the claim are seeds 1 and 2. Seed 3 has no recurring pair and p 1.0. So the test that killed the Linear A hypothesis also kills Linear B in four cuts of ten. What does separate the two scripts is the zero itself: 38 of 40 Linear B cuts have at least one recurring pair.

Free choices, Linear A:

| variant | stems, pairs | 5b against null | p |
|---|---|---|---|
| stem = word minus last two signs | 11, 17 | 0 against 0.00 | 1.0 |
| empty ending counted when the stem is a word | 55, 77 | 28 against 24.1 | 0.25 |
| mirror image, first sign on the rest of the word | 25, 30 | 4 against 1.14 | 0.036 |

The mirror result is A/JA on three remainders (SA-SA-RA, SA-SA-RA-ME, WA-PI) and A/SI on two. Two of the three A/JA items are one word with and without a final ME, and the mirror statistic fires on 17 of 90 dictionary lists at p < 0.05, so it carries no weight.

Other eyes for the same thing (b3_n2b.py, same stems, same null, 2,000 samples). T counts triangles in the graph of ending pairs (three endings that alternate pairwise: what a paradigm of three endings looks like when each stem is attested in two forms). S counts ending pairs inside one consonant series. 5c is 5b on classes of pairs (same consonant with vowels v1/v2, or same vowel with consonants c1/c2).

| statistic | Linear A | Linear B, 40 cuts: p < 0.05, p < 0.01 | shuf, mix, syn, 60 runs at p < 0.05 | 90 dictionary lists: p < 0.05, p < 0.01 |
|---|---|---|---|---|
| 5b | 0 against 0.64, p 1.0 | 24, 18 | 0 | 12, 5 |
| S | 7 against 2.94, z +2.49, p 0.029 | 37, 34 | 0 | 11, 3 |
| 5c | 3 against 0.94, z +1.78, p 0.087 | 38, 32 | 0 | 28, 16 |
| T | 7 against 3.55, z +4.73, p 0.005 | 1, 0 | 0 | 6, 1 |

- S and 5c see the Linear B paradigms in 37 or 38 of 40 cuts where 5b sees them in 24. On Linear A, S gives p 0.029 and 5c gives p 0.087. Neither reaches 0.01.
- T: the Linear A endings RA, RE, RO, TE, TI form a closed cluster on six stems (SI-DA with RE, RO, TE; A-DA with RA, RO; DA-TA with RA, RE; TA-NA with TE, TI; MA-TE with RE, TI; SA-MA with RO, TI): 8 of the 10 possible pairs, each once, so 5b is blind to it. T was defined after I had looked at these stems. Corrected for the seven looks taken here it is 0.035, and it is post hoc. Linear B does not show triangles (it has a two-ending system), so T has no positive control.
- Dictionary lists of citation forms pass 5b at p < 0.05 in 12 of 90 cases (Modern Greek: 17 against 7.9, p 0.016), so 5b is not specific to inflection in running text. Linear B at 24 of 40 is well above that rate.

Script bug: the 50-try cap (bug 2 above). No effect at this size.

Strongest objection that remains: no alternative reaches p < 0.01 except the post hoc one; S passes 12 percent of dictionary lists at 0.05; six short stems carry the cluster. If those are chance, the plain reading stands: Linear A lacks the two-ending system that Linear B shows in 38 of 40 cuts.

## N3. Sign values from distribution

Commands: `tools/sign_predict.py --corpus la` (repro_sp_la.txt), `tools/adversary/b3_n34_signs.py --sections ABCDEFG --lb-seeds 40 --seed 1` (n34_signs.txt, n34_signs_G.txt). The second script is the same model in matrix form; section A shows it gives the registered numbers exactly (0.163 and 0.163, null mean 0.057, p 0.0149, outside signs Z, S, J, K).

The negative holds.

| | Linear A | Linear B at Linear A size |
|---|---|---|
| consonant top-1, registered | 0.163 | 0.175 / 0.342 / 0.473 over 40 seeds, none at or below 0.163, p < 0.05 in 40 |
| vowel top-1, registered | 0.163, p 0.67 | 0.211 / 0.327 / 0.518, p < 0.05 in 18 of 40 |
| vowel top-1, cross-axis evidence added | 0.245, p 0.26 | 0.379 to 0.561 over 10 seeds, p < 0.05 in 10 of 10 |
| consonant top-1, cross-axis evidence added | 0.204, p 0.004 | 0.352 mean over 10 seeds |

- The registered vowel test has 45 percent power on its positive control, so "p 0.69" alone says little. With the other coordinate of the neighbours added, the control passes in 10 of 10 seeds and Linear A still gives nothing. The vowel negative is now backed by a test that can see.
- Outside check. In Linear B cuts the same check on out-of-grid signs with a known value is right 44 times in 105 (0.42; PU2 7 of 11, RA2 7 of 11). Four misses in a row then have probability 0.11, so the check is not blind and the four Linear A misses count a little. Read leniently TA2 into the J series is half right (tja). With neighbours only or mates only the four are still wrong.
- For signs as rare as the unread ones (*301 16 uses, *21F 9, *118 8, *306 8) Linear B itself is right 13 percent (5 to 9 uses) and 18 percent (10 to 19 uses) of the time. The method cannot place such signs in either script at this size.

The positive fragment "8 of 49, p 0.015" is weaker than stated.

| look | consonant top-1 | p |
|---|---|---|
| registered, 1,000 permutations | 0.163 | 0.017 |
| 200 permutations, seeds 2, 3, 4, 5 | 0.163 | 0.050, 0.025, 0.015, 0.015 |
| label null inside frequency strata | 0.163 | 0.032 |
| minimum uses 10 (a listed choice) | 0.119 on 42 signs | 0.11 |
| neighbours only (left, right) | 0.082 | 0.36 |
| mates only (signs of the same word) | 0.184 | 0.008 |
| each half of the corpus | 0.044 and 0.116 | not computed |
| signs shuffled inside each word, 20 seeds | mean 0.127, 0.061 to 0.245 | 6 of 20 at or above 0.163 |
| all signs redealt, 20 seeds | mean 0.055 | 0 of 20 at or above 0.163 |

The eight signs are KA, KI, KU, MU, O, RI, TO, TU; three of them have 7 or 8 uses, where Linear B is right 13 percent of the time. The signal is which signs share a word, which a shuffle inside the word keeps, and not "the signs it stands next to". In Linear B the real order adds 0.135 over the shuffle (0.314 against 0.179); in Linear A it adds 0.036, inside the spread of the shuffles.

Script bug: none. Blind spot 5 above.

Strongest objection that remains: this is one family of model, built on Linear B (seven relation subsets were looked at there), so the Linear B range is in-sample for the design. "Cannot be determined by this method" is shown; "from distribution" in general is not.

## N4. More text would not be enough

Commands: section E and F of `b3_n34_signs.py`; `tools/adversary/b3_n4_lang.py` (the registered lang_match pipeline, unchanged, on disjoint chunks through a selector `lb-part:<n>:<seed>:<k>`; outputs lm-part-*.txt and lm-whole-6400-*.txt), and its `--scale` mode (lm-scale-*.txt); `tools/adversary/b3_facts.py` (facts.txt). For the 800-form curve I used the saved outputs after showing how they were made (bug 3).

Sign half, ten seeds per size instead of two:

| clean words | consonant top-1 mean (range) | top-2 | same signs as at 400 words | cross-axis model | vowel, registered | vowel, cross-axis |
|---|---|---|---|---|---|---|
| 400 | 0.267 (0.204 to 0.373) | 0.427 | 0.267 | 0.297 | 0.307 | 0.433 |
| 810 | 0.314 (0.175 to 0.473) | 0.500 | 0.331 | 0.352 | 0.318 | 0.470 |
| 1,600 | 0.351 (0.271 to 0.448) | 0.528 | 0.393 | 0.396 | 0.381 | 0.575 |
| 3,200 | 0.412 (0.339 to 0.508) | 0.605 | 0.464 | 0.441 | 0.383 | 0.603 |
| 6,400 | 0.414 (0.373 to 0.458) | 0.615 | 0.460 | 0.417 | 0.408 | 0.639 |
| all 9,904 | 0.390 | 0.593 | | 0.407 | 0.441 | 0.661 |

The consonant plateau is real and is a ceiling of the model, not of the data: nothing is gained from 3,200 words to 9,904. So the sentence holds as "by this method". Two limits on it: with cross-axis evidence the vowel of two signs in three is recovered at 6,400 words, so "most signs unplaced" is true of the consonant series only; and the curve is Linear B's. Linear A's own curve is 0.102, 0.095, 0.124, 0.163 at 200, 400, 600 and 810 words.

Lexical half. The registered numbers hold: Modern Greek, 800 forms, cut seed 1, +2.2 and +1.4 at 400 words up to +3.8 and +4.1 at 6,400. More runs:

| corpus | Modern Greek, 800 forms, cut seeds 1, 2, 3 | Modern Greek, all 1,153 | substrate words in Greek, all 3,288 | Hittite, all 9,072 |
|---|---|---|---|---|
| lb-size:810, seeds 1 and 2 | +2.1 +1.2 +3.8 and +1.6 +0.1 +1.1 | +3.0 and +1.1 | +2.4 and +3.8 | +0.4 and -0.3 |
| lb-size:1600 | +3.3 +2.1 +3.5 and +2.3 +0.5 +2.2 | +3.8 and +1.9 | +2.9 and +4.4 | +0.4 and -0.4 |
| lb-size:3200 | +3.6 +2.8 +4.1 and +4.0 +1.7 +3.8 | +4.2 and +3.5 | +4.6 and +5.5 | +1.4 and +0.3 |
| three disjoint 3,200-word chunks | | +4.2, +3.3, +3.8 | +4.5, +5.9, +4.5 | |
| lb-size:6400 | +4.0 +2.6 +4.2 and +4.3 +2.3 +4.1 | +4.3 and +4.0 | +6.6 and +6.1 | +1.3 and +1.1 |
| all of Linear B | +4.5 +2.9 +4.9 | +4.8 | +7.0 | +1.2 |

- Modern Greek never reaches 6, not even on all of Linear B, twelve times Linear A. That part of the claim stands.
- Why it is flat: the null is a set of pseudo lexica, and its spread grows with its mean (sd over mean 0.23, 0.18, 0.15, 0.13, 0.12 from 810 words to the whole corpus) while the excess stays near 0.6 of the null. z is their ratio, so for a list of 1,153 forms it tops out near 5 whatever the size of the text. The curve measures the list as much as the distance of the language.
- The counterexample: the list of substrate words in Greek from the same source directory (3,288 forms in Greek letters, not drawn up from the tablets; in the registered 810-word run with the 800-form cut it sits at -0.14, rank 80, and over six cuts at -0.2 to +3.1) crosses the registered bar when text is added. In the registered pipeline with whole lexica at 6,400 words it scores +6.35 and +6.10 and is first of the 118 lists once the oracle is set aside; Modern Greek is next at +4.29 and +3.85; no other list passes +3.5. Lists two to three times larger from unrelated languages (Hittite 9,072 forms, Akkadian 6,226) stay between -1.1 and +1.5, so list size alone does not do it. For this list eight times the text is exactly what was missing.
- Rank instead of the bar: in six disjoint 1,600-word chunks (registered cut) Modern Greek is first or second of the 118 non-oracle lists every time (z +3.2 to +3.7; best decoys Veps +4.28, Ossetian +4.07) and first in three disjoint 3,200-word chunks, by margins of 0.01 to 0.05. Under cut seed 2 the same list scores +0.5 to +2.8 at these sizes, so this rank belongs to the cut and I give it no weight. It supports the claim that Modern Greek is not robustly recognised.

Script bugs: 3, 4 and 6 above; none changes the Modern Greek numbers by more than the noise between cuts.

Strongest objection that remains: the crossing of the substrate list rests on two 6,400-word cuts that share two thirds of their words, plus the whole corpus (+6.7 to +7.4 over three chain seeds); the disjoint 3,200-word chunks are at +4.5 to +5.9. And it is one language pair. What is shown is that the conclusion depends on the age and size of the list, not that Linear A has such a list waiting.

## Files

Scripts (all new, nothing else touched):
- tools/adversary/b3_n1.py
- tools/adversary/b3_n2.py
- tools/adversary/b3_n2b.py
- tools/adversary/b3_n34_signs.py
- tools/adversary/b3_n4_lang.py
- tools/adversary/b3_facts.py

Raw outputs, in out/adversary/b3/ (gitignored): repro_grid_la.txt, repro_affix_la.txt, repro_sp_la.txt, n1.txt, n2.txt, n2_first_run_partial.txt (first run, stopped by me when the rejection null stalled on all of Linear B), n2b.txt, n34_signs.txt, n34_signs_G.txt, lm-part-1600-1-0.txt to lm-part-1600-1-5.txt, lm-part-3200-1-0.txt to lm-part-3200-1-2.txt, lm-whole-6400-1.txt, lm-whole-6400-2.txt, lm-scale-seed1.txt, lm-scale-seed2.txt, lm-scale-parts.txt, lm-scale-lb.txt, facts.txt.

Not done: the registered lang_match was not rerun at every size with 200 pseudo lexica (the saved 60-draw outputs were used for the 800-form curve); T, S and 5c were not tried on the locked set, and must not be before they are registered.

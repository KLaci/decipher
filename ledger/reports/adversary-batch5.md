# Adversary report, batch 5 (H0034 to H0042)

24 December 2026. Claims and scripts only; no hypothesis prose beyond Prediction, Test and Kill condition was read. All runs from the repo root with `.venv/bin/python -I`. Own scripts: `tools/adversary/b5_*.py`. Raw outputs: `out/adversary/b5/`. Nothing under `locked/texts/` and no upstream Linear A file was opened.

## Verdicts

| Claim | Verdict |
|---|---|
| Q1 H0039 shared stems | Weakened. The count stands (z +4.2 and +4.3; the null mixes and is calibrated). The reading fell: the suffix side is absent among types used once (38 against 33.5), at Haghia Triada alone and in the confirm half alone; the prefix side also fires in suffixing Linear B and in 90 of 93 dictionary word lists, so "front as often as end" carries no information. |
| Q2 H0034, H0038 word for all | Weakened. Rarity stands (0.6 to 2.0 percent under every class choice). The figures 0.017 and 0.4 fell: 0.033 and 0.63 under the rule the Arabic form needs, 0.07 to 0.09 and 0.9 with the meaning widened. Under the Linear B spelling rules no Semitic form fits at all. |
| Q3 H0040 fraction order | Weakened. A counts 8 repeats of five whole compounds as independent (p 1.0 with the compound as unit, 0.13 with the site as unit). "Never in both orders" is false once the composite sign JE is opened: J E 19 times, E J once. B is 7 of 10 compounds, p 0.17, and missed its own prediction. |
| Q4 H0042 word before goods | Weakened. 12 of 14 against 8.0 stands; the family-wise p is 0.011 (the two quoted figures are Monte Carlo draws of the same number). With the first word of each text kept in place: p 0.059, family-wise 0.11. Neither half passes alone. The same test misses KU-RO before numbers (0.054). |
| Q5 H0035 failed control | Stands. A line reader and the damage rule of the Linear A reader do not rescue it (0, 0 and 1 of 40 draws). The false words (dates) are the reader's doing; the miss is the statistic's and the texts'. |
| Q6 H0037 formula control | Weakened. 55 percent is one draw from 18 to 96 percent over 12 splits (6 of 12 under the kill line) and 46 to 55 over 5 seeds. The cause is the order learner: with pairwise learning or the order as listed, 76 to 99 percent. |

Bugs that change a result:

1. `tools/fraction_order.py` counts the composite sign JE (code point U+10755, value 3/4) as one glyph. This hides the one reversal in the corpus (E J at Zakros) and leaves 19 J E pairs out of both tests.
2. `tools/formula_control.py` learns the slot order from mean relative position. That learner returns six different orders over 12 splits; pairwise majority returns the order listed in the script on 6 of 6 splits. The failed point 1 of H0036 and the 55 percent of H0037 are products of the learner.
3. `tools/word_before.py` at 5,000 deals: family-wise p of SA-RA2 moves from 0.0088 to 0.0190 over seeds 1 to 10. The anon and named figures do not differ in substance.

Bugs that do not change a result: `tools/build_cdli.py` turns inline ATF comments into words (`($`, `blank`, `space`, `$)`, up to 11 sum hits each in one draw) and reads an ordinal such as `1(disz@t) de6-a-am6` as a count (P020180, where it breaks a true sum of 310); `tools/total_etym_asjp.py --list` prints the first form of a language, not the form that fits; `tools/spell.py` sends transliterated h-dot to K but IPA pharyngeals to nothing, so the ancient lists get a wider K than the living languages; `lab.synthetic` yields 244 to 258 types, not the 584 of Linear A.

## Q1 (H0039) shared stems

Commands: `tools/stem_share.py --corpus la` (also `la@anon`, `la-explore`, `la-confirm`, `lb-cut:1..4`, `mix:1..3`, `syn:1..3`, `shuf:1..2`, `--seed 2`); `tools/adversary/b5_q1.py --nelex-dir sources/lexica/northeuralex --procs 5`; `tools/adversary/b5_q1b.py --procs 8`.

Reproduced: suffix side 77 against 49.0, z +4.21, p 0.001; prefix side 63 against 37.5, z +4.26. Seed 2: z +3.92 and +4.33.

The swap null:
- Mixing: 0.4 percent of types are unchanged after the registered 8 sweeps; 40 sweeps give 77 against 50.1 and 63 against 37.0.
- Calibration on grammarless synthetic lists of 584 types (280 seeds): 38 of 560 side tests under 0.05 (6.8 percent), 6 under 0.01 (1.1 percent), largest z +4.13. Signs redealt (`mix`, 40 seeds): 2 of 80 under 0.05, none under 0.01. Sound at 0.01, slightly loose at 0.05.
- Tighter: swaps that keep the vowel of every sign give z +3.74 and +4.07; swaps that keep the consonant, z +3.26 and +3.43. Neighbouring signs share a vowel 288 times against 290.7, so vowel harmony is not behind it.

Where the count comes from:
- Stem length: two-sign stems 66 against 48.1 (z +2.71) and 55 against 37.0 (z +3.05); longer stems 11 against 0.9 and 8 against 0.5. Five of the 11 and five of the 8 are on non-administrative supports.
- Use of the two types (suffix side): both used once 38 against 33.5 (z +0.75, p 0.24); one used once and one recurring 37 against 14.1 (z +6.09); both recurring 2 against 1.4. In six Linear B cuts the pairs of once-used types alone give z +3.7 to +8.4. 480 of the 584 Linear A types are used once, and among them the suffix side is at chance.
- Sites and supports: Haghia Triada alone, suffix 21 against 16.1 (z +1.29, p 0.13), prefix z +3.59; without Haghia Triada z +4.59 and +3.12; administrative supports +3.44 and +3.39; tablets +4.08 and +2.72; other supports +4.35 and +5.74.
- Halves: explore +4.18 and +3.00; confirm, suffix 22 against 17.2, z +1.25, p 0.13 (the registered kill line is 0.05), prefix +4.01. The registered test ran on both halves together.
- Readings and spellings do not carry it: no dotted readings +4.04 and +4.36; star signs out +3.59 and +3.67; sign variants merged +4.93 and +4.45; initial JA read as A +3.60 and +3.65. Pairs that differ only in the vowel of the last sign: 7 against 1.7.

Decoys:
- Linear B, 8 cuts: suffix z +7.7 to +12.0; prefix z +1.2 to +4.5, under 0.05 in 6 cuts and under 0.01 in 5. A language that inflects at the end fires on the prefix side at the strength of Linear A.
- NorthEuraLex dictionary forms spelled by the Linear B rules, 584 types each, 93 languages: suffix side under 0.01 in 72, median z +5.32; prefix side under 0.01 in 90, median z +7.22. With the plain CV spelling (84 languages): 59 and 70, medians +3.95 and +6.26. Linear A lies below the median word list on both sides.
- Synthetic lists with no families, where a syllable repeats the vowel before it with probability 0.3: under 0.05 in 6 of 8 seeds on both sides; with 0.5, 8 of 8, median z +6.5.

Script: no bug that changes the result.

Strongest objection that remains: the statistic counts shared first or last signs, and any ordinary word list has them. It does not separate families from the make-up of a lexicon, and its prefix side does not show prefixes. What is specific to Linear A is small: 11 and 8 pairs with stems of three or more signs, and 37 pairs that join a recurring word to a word used once.

## Q2 (H0034, H0038) a word for all with K then R or L

Commands: `tools/total_etym.py --nelex-dir sources/lexica/northeuralex --kaphtor ~/.local/share/decipher/upstream/kaphtor/data --list`; `tools/total_etym_asjp.py --asjp-dir sources/lexica/asjp --list`; `tools/adversary/b5_q2.py --asjp-dir sources/lexica/asjp --nelex-dir sources/lexica/northeuralex`.

Reproduced: NorthEuraLex core meanings 1 of 105 (Kazakh); ASJP 24 of 1,402 (1.7 percent) outside Afro-Asiatic, Semitic 2 of 4, other Afro-Asiatic 3 of 22, 15 of 228 families.

How the ASJP rate moves (share outside Afro-Asiatic; in brackets the chance over thirty languages):

| Rule | all | all or many | all, many or full |
|---|---|---|---|
| exactly K, R (registered) | 1.7 (0.40) | 3.6 (0.66) | 4.2 (0.72) |
| exactly K, R and first vowel U or O | 0.9 (0.23) | 1.4 (0.35) | 1.6 (0.39) |
| two signs K?-R? by the Linear B spelling rules | 1.1 (0.28) | 2.2 (0.49) | 2.6 (0.55) |
| K, R and at most one consonant after | 2.2 (0.49) | 5.2 (0.80) | 6.1 (0.85) |
| K, R and at most one consonant before or after | 3.3 (0.63) | 7.1 (0.89) | 8.6 (0.93) |
| K next to R anywhere | 4.6 (0.76) | 9.5 (0.95) | 12.0 (0.98) |

- Consonant classes, registered rule, meaning all: K as k, g, q only 1.4; K as k only 1.1; R as l only 1.1; R as r only 0.6 (no Semitic fit then); h and glottals counted as consonants 1.4. Any doculect of a language instead of the first: 2.0. Six of the 24 fits are of the shape kul or kol (Berta, Brahui, Fur, Gula Iro, Kazakh, Seeku), so the rate without likely loans is nearer 1.3.
- NorthEuraLex, core meanings: 1 of 105 under the registered rule, 14 with a consonant allowed after, 21 (20 percent) with one before or after. The wide meaning list of the author's script gives 15 of 105.
- The Semitic side. ASJP has four Semitic languages with the word: Tigre kul fits; Modern Hebrew hakol fits only because h is dropped (with h counted, Semitic is 1 of 4); Standard Arabic alkull does not fit; Amharic hulu does not fit. NorthEuraLex: Arabic alkull no, Hebrew hakol yes. Arabic, the language of kull, fits only under "one consonant before or after", where the baseline is 3.3 percent.
- Under the Linear B spelling rules of `tools/spell.py`: no Semitic form is two signs K?-R? (0 of 4 in ASJP, none in NorthEuraLex, "spelled no" for every ancient list in the author's output). A final l is not written; the O of KU-RO has no counterpart.
- With a dictionary instead of one word: the author's own table gives a chance of 0.40 to 0.77 per ancient list, and one Hittite list fits.
- Family as unit: 15 of 228 families have a fit (6.6 percent); of the 50 families with four or more languages, 11 (22 percent).

So 0.017 holds for one rule, one meaning and one word per language. Under the rule that lets the Arabic form in, 0.033 and 0.63; with "many" or "full" allowed as well, 0.07 to 0.09 and about 0.9.

Strongest objection that remains: the fit is defined on consonants alone. Every rule that respects how the script writes words removes the Semitic fit.

## Q3 (H0040) fraction signs in fixed order

Commands: `tools/fraction_order.py --corpus la`; `--lb`; `tools/adversary/b5_q3.py`; `tools/adversary/b5_q3b.py`.

Reproduced: A 28 of 28, p 0.0037; B 10 of 13, p 0.046; Linear B 280 of 280.

- The 28 pairs are 20 kinds. The 8 repeats are J+B x3, E+L2 x3, JE+L2 x3, E+F x2, K+L2 x2: the same compound again, on 2 or 3 documents. No kind of pair occurs in two different compounds.
- A with other units turned together: one compound spelling, p 1.0; one kind at one site, p 0.126; one kind in one document, p 0.004; each compound spelling counted once, 20 of 20, p 1.0. Explore half alone 14 of 14, p 0.25; confirm half alone p 0.12.
- The composite sign JE occurs 16 times alone and 3 times in JE+L2, with the value 3/4 = 1/2 + 1/4. One compound at Zakros is E+J. Opened: J before E 19 times, E before J once; A is 46 of 47 (p 0.00001 as registered, 0.016 by site, 0.25 by compound spelling).
- B by compound spelling: 7 of 10 descending, p 0.17 (with JE opened 9 of 12, p 0.073). Two-sided p of the registered count 0.092. Explore half 3 of 6, confirm half 7 of 7. The registered prediction (at least 80 percent, p under 0.01) was not met: 77 percent, p 0.046.
- The values are those of the upstream transliteration: A and H both 1/6, K 1/16 (once 1/10). All three ascending pairs involve B (1/3) or E+J.
- Not an encoding artefact: 19 of 28 pairs are in code point order, 9 are not.

Strongest objection that remains: the evidence is that five compounds are each written one way. Whether the order of the parts is what stands on the clay or the editors' name for the compound cannot be told from the corpus file.

## Q4 (H0042) the word before goods signs

Commands: `tools/word_before.py --corpus la@anon`; `--corpus la`; `tools/adversary/b5_q4.py`.

Reproduced: 12 of 14, expected 8.02, family-wise 0.0086 (anon) and 0.0190 (named). 143 texts, 16 types.

- Exact pointwise p (hypergeometric per text, convolved): 0.0073. Family-wise with 100,000 deals: 0.0107.
- All 14 uses are on Haghia Triada tablets, one per text. SA-RA2 is the first word in 3 of the 14.
- First word of each text kept in place, the rest dealt: expected 9.85, exact p 0.059, family-wise 0.108 (50,000 deals). Most of the excess is that SA-RA2 is seldom the heading.
- Halves: explore 4 of 4, expected 2.42, p 0.083; confirm 8 of 10, expected 5.59, p 0.059.
- Other free choices (seed 1): minimum uses 3, 5, 6 unchanged; words of 1+ signs 13 of 15 against 5.56, family-wise 0.0002; a line break ending the search, damaged places skipped: unchanged; a single sign after the word counted as goods 13 of 14 against 8.92, family-wise 0.025; faces joined 12 of 15, family-wise 0.018; tablets only 0.011.
- The registered control (deal once first, 40 seeds): smallest family-wise p under 0.025 in 0, under 0.05 in 2. The null is sound.
- The known answer inside Linear A: KU-RO before a number 22 of 29, expected 18.3, exact p 0.026, family-wise 0.054 (100,000 deals). Not found at 0.025.
- Linear B: PE-MO passes in 4 of 4 cuts (24 of 25, 27 of 27, 18 of 18, 12 of 12). On all of Linear B at least 14 types pass, among them PA-RA-JO, WE-TE-I-WE-TE-I, DO-SO-MO, KO-RE-TE, PO-RO-KO-RE-TE and O-A-KE-RE-SE; by the handbook glosses (my recollection, not a script) these are an adjective, an adverb, a transaction term, two titles and a verb, so passing does not show a name of goods.

Script: no bug. The registration says the word and the role were seen in a table first; there is no unseen data behind this test.

Strongest objection that remains: with headings held fixed the result is p 0.059 from 14 texts of one site.

## Q5 (H0035) the total-word method on solved accounts

Commands: `tools/adversary/b5_q5.py --procs 3` (2,000 shuffles, seeds 1 to 20, two selectors); `tools/adversary/b5_q5b.py sources/controls/cdli/cdliatf_unblocked.atf`; `tools/adversary/b5_q5c.py sources/controls/cdli/cdliatf_unblocked.atf`; `tools/acct_totals.py --corpus lb --perms 500`; `--corpus la --perms 500`.

Reproduced: as built, the total word is the most hit word in 0 of 40 draws; another word passes family-wise 0.01 in 9 + 17 = 26 draws (mu, u4, iti, ki). `build_cdli.py` with the dump reproduces `cun.json` exactly (2,841 texts, same tokens). Linear B: TO-SO-DE 4 of 99, family-wise 0.82.

Fair readers, same statistic, same shuffles:
- Line reader (the words of a line belong to the number on that line; lines without a number and inline comments left out): the date words vanish. The total word is most hit in 1 of 40 draws and reaches family-wise 0.05 in none. The goods word udu now passes family-wise 0.01 in 25 of 40 draws.
- Three spellings counted as one word: no change.
- Damage rule of the Linear A reader (a damaged but read number counts): 417 more exact counts, 2,867 texts. Registered criterion met in 0 of 40 as built and 1 of 40 with the line reader.

Why (all 2,841 texts, 1,407 lines with a total word and an exact count):
- 357 have fewer than two entries above; 444 have a damaged number above; 176 have a measured quantity or a numeral the reader does not count; 430 have only exact counts above.
- The statistic hits 116 of the 1,407 (8 percent); with quantities shuffled 67. The sum of the entries with the same goods word since the last total hits 118, shuffled 8.
- Of 1,585 sum hits in the corpus, 404 are on a bare number and 542 have a date word in the entry as built.
- Of all numerals 58.5 percent are exact counts, 35.3 percent are undamaged but measured or outside the count series, 6.2 percent damaged.

Linear B, measures joined: of 175 entries with a form of the total word and an exact quantity, 46 have two or more entries above, 9 are statistic hits (shuffled 3.4), 12 are sums under any of three definitions. The five forms counted as one word: 9 of 175, pointwise 0.031, family-wise 0.038 on all of Linear B. Plain `lb`: TO-SO-DE 7 of 108, family-wise 0.99.

The stated reasons: "number before its words" is not the cause (the line reader removes it and the miss stays); "goods written as words" and "bare totals after the date" are confirmed as the source of the false words; "few Linear B tablets sum their own entries" is confirmed.

For H0001: the Linear A p value is untouched (within-document shuffle; KU-RO is the only clean word in 23 of its 26 entries and in all 6 hits; rerun here 6 of 26, family-wise 0.004 at 500 shuffles). But the method has no known-answer control on either solved script, and on Sumerian it gives family-wise p under 0.01 to words that do not mean total in 25 or 26 of 40 draws under either reader. The statistic certifies "stands on lines that are sums", not "means total".

Strongest objection that remains: a reader of measured quantities (capacity, weight, the older count series) was not built; it could recover at most the 176 lines lost to that cause.

## Q6 (H0037) formula-order control by entry

Commands: `tools/formula_control.py --unit entry`; `--unit entry --shuffled`; default unit; `tools/formula.py --corpus la-confirm`; `tools/adversary/b5_q6.py --procs 3` (1,000 shuffles per sample unless noted).

Reproduced: 745 of 1,017 pairs (73 percent), 55 percent of samples under 0.05, shuffled 4 percent, whole tablet p 0.24.

- Seeds 1 to 5, registered split: 55, 50, 51, 46, 54 percent.
- Twelve splits (salt v1 to v12): 55, 85, 45, 30, 46, 18, 83, 54, 24, 21, 96, 82 percent. Six are under the 50 percent kill line. The learned order of the first three slots takes six different forms; KO-TO-NA, DA-MO, PE-MO stay last.
- Pairwise majority learner, splits v1 to v6: the order O-NA-TO, KE-KE-ME-NA, KO-TO-NA, PA-RO, DA-MO, PE-MO every time, 86 to 92 percent of pairs in order, 99, 88, 76, 97, 96, 92 percent of samples under 0.05. That order is the one listed in the script.
- Sample size, registered learner: about 8 pairs 26 percent, 32 pairs 90, 64 pairs 96. A sample of 16 pairs is a median of 2 to 3 entries; the Linear A confirm test had 16 of 16 pairs from 5 inscriptions.
- Slots: without DA-MO 7 percent, without PE-MO 1, without O-NA-TO 94, without PA-RO 95.
- Series: learn on Eb+Ep, test on En+Eo: 93 percent of pairs, 100 percent of samples; the reverse: 62 percent of pairs, 0 percent of samples.
- Whole tablet as unit: p 0.24, 0.004 and 0.27 on splits v1 to v3.
- Shuffled, 7 splits: 2 to 9 percent. This control is the null of the test itself and cannot fail.

Strongest objection that remains: H0037 is a second attempt with the unit changed after H0036 failed, and its own prediction (70 percent) was missed. The number it reports measures the learner, not the test.

## Files

- Scripts: `tools/adversary/b5_q1.py`, `b5_q1b.py`, `b5_q2.py`, `b5_q3.py`, `b5_q3b.py`, `b5_q4.py`, `b5_q5.py`, `b5_q5b.py`, `b5_q5c.py`, `b5_q6.py`.
- Outputs: `out/adversary/b5/b5_q1.txt`, `b5_q1b.txt`, `b5_q2.txt`, `b5_q3.txt`, `b5_q3b.txt`, `b5_q4.txt`, `b5_q5.txt`, `b5_q5b.txt`, `b5_q5c.txt`, `b5_q6.txt`, and the reruns of the registered scripts (`q1_*.txt`, `q2_*.txt`, `q3_*.txt`, `q4_*.txt`, `q5_lb_plain.txt`, `q6_*.txt`).

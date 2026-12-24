# Adversary report, batch 1: H0001, H0002, H0003, H0005, H0006, H0007, H0010

Date: 2026-12-24. Registered scripts at commit 46a9dff (unchanged at HEAD except a new selector in `tools/lab.py`). Hypothesis files as appended at 7ce51df. Data read: `data/corpus/open.json`, `open_anon.json`, `lb.json`. Nothing under `locked/texts/`, no upstream corpus, no anonymisation key.

My scripts are in `tools/adversary/`. Raw outputs of every run quoted here are in `out/adversary/` (ignored by git). All commands run from the repo root as `.venv/bin/python -I <script> ...`.

## How the verdicts are used

- PASS: the registered result survives everything I tried.
- WEAKENED: the registered statistic survives, but a named part of the claim does not.
- KILL: the registered result is reproduced from nonsense text, or is gone under a baseline that has the same freedom as the claim.

## Verdicts

| Id | Verdict | In one line |
|---|---|---|
| H0001 | PASS | KU-RO, 6 sum hits, survives harder nulls (p 0.0002), seeds, leave one out. Haghia Triada only, and the method has no working positive control |
| H0002 | KILL (registered primary statistic and the vowel half) | "Either" passes on nonsense text in 57 to 89 percent of runs. Under frequency-fair baselines p is 0.02 to 0.30. Same vowel: z 0.0. The same-consonant count, registered as secondary, is not reproduced by any nonsense (p 0.001 to 0.008), but it leans on one frame of two-sign words (without it p 0.016) |
| H0003 | KILL | 262 same-vowel neighbours against 258 to 261 in nonsense text with the same sign frequencies. The registered label null passes on shuffled text in 19 of 20 runs. Linear B survives the same baselines in 10 of 10 cuts |
| H0005 | PASS | A first, RE and TE in the top six, robust under z ranking. Initial A is a property of the script (10 of 10 Linear B cuts, same z). Two of Davis's four final signs come out, NE is as strong and is not on his list |
| H0006 | WEAKENED | Only E in final position carries it. O: z +0.2. Penultimate position: z -1.7 (a deficit). Three of the four cells of the claim are empty |
| H0007 | WEAKENED | Carried by RE, TE, NE (68 percent of the excess). S series: z -0.8. N, R, S, T signs with vowels A, I, U: z +0.6. Without RE, TE, NE: p 0.027 |
| H0010 | PASS | 10 matches against 2.0 to 3.5 in the hardest nonsense baselines (p 0.0005 to 0.0025). The registered relabel null is passed by nonsense words in 10 to 69 percent of runs, so that half of the prediction carries no weight |

## Findings that cut across the batch

1. **The label-permutation null of `tools/grid_test.py` is not valid on Linear A.** It treats the 49 grid signs as exchangeable. They are not: the A column holds 40.5 percent of all grid sign uses, O holds 3.5 percent, and 8 of the 12 most used signs have the vowel A (`sign_freq.py`). Two different signs drawn by use share a vowel with probability 0.254; drawn with equal weight, 0.198. The registered null mean for H0003 is 204.3 of 1,030, which is 0.198. The observed 262 of 1,030 is 0.254. The whole "excess" is the difference between weighted and unweighted sign frequency. The same artefact feeds the "same vowel" and "either" counts of H0002: the registered null mean for "either" is 198.4 of 755, which is 0.263 (0.198 plus 0.065 for a shared consonant); sign use alone gives 0.325 (0.254 plus 0.071); observed 0.331.
2. **The synthetic control could not have caught it.** `lab.synthetic` shuffles the syllable list before it hands out the Zipf weights, so sign frequency is independent of the grid by construction (same-vowel chance 0.179 by use against 0.188 unweighted in `syn:1`). On nonsense built from the synthetic language the registered test passes at p below 0.01 in 0 to 5 percent of texts. On nonsense built from Linear B cuts: "either" in 3 to 8 percent (sign frequencies kept) and 7 to 51 percent (positional frequencies kept), same-vowel neighbours in 7 to 26 and 1 to 15 percent. On nonsense built from Linear A: "either" in 56 to 89 percent, same-vowel neighbours in 88 to 95 percent.
3. **The project's own shuffled-text selectors are not reported for H0002, H0003 and H0010.** Their Controls and Outcome sections list Linear B and the synthetic language only. `shuf:<seed>` and `mix:<seed>` reproduce H0002 and H0003 (numbers below). The protocol asks that a method "come back empty on shuffled text".
4. **H0005, H0006 and H0007 are one finding counted three times.** The final-position excess of the N, R, S, T signs is +51.7, of the E and O signs +48.7, and the signs that are in both classes account for +46.7 of each. RE, TE and NE alone are +35.0. Outside that overlap there is nothing: N, R, S, T with A, I, U +5.0 (z +0.62); E and O with other consonants +1.9 (z +0.53).
5. **Nothing here is out of sample.** H0001 (KU-RO), H0002 (Packard), H0003, H0005, H0006, H0007 (Davis) and H0010 (the standard argument) were all formed by their authors on the whole corpus, of which the open split is four fifths. A pass is a reproduction on the same data, not a confirmation on new data. The locked fifth was part of those authors' data too.
6. Housekeeping. The registered runs happened after the registration push (push 23:37:28, first output 23:37:37). No id of `locked/ids.txt` is in the open files (0 of 1,391 records, checked against the list and against `tools/lock.py`). All registered numbers reproduce exactly. `acct_totals.py` and `name_match.py` print tied rows in an order that changes between runs (set iteration under hash randomisation); the numbers do not change.

---

## H0001: a total word from arithmetic alone

**Verdict: PASS.**

### Commands

```
tools/acct_totals.py --corpus la@anon --perms 2000            (also la-explore@anon, la-confirm@anon, --by-doc)
tools/acct_totals.py --corpus {shuf,mix}:{1..3} --perms 1000
tools/acct_totals.py --corpus {syn,syn-total}:{1..8} --perms 1000
tools/acct_totals.py --corpus lb-cut:{1..10} --perms 1000
tools/acct_totals.py --corpus lb --perms 500
tools/adversary/h0001_checks.py {hits,seeds,grid,variants,more,nulls,decoy,maxhit,loo,halves} --corpus la[@anon]
tools/adversary/h0001_checks.py bigperm --corpus la@anon --perms 30000 --seed 11
tools/adversary/h0001_checks.py plant --perms 500
tools/adversary/h0001_lb_entries.py
```

### Numbers

- Rerun: identical. S156-S133, 6 hits in 26, family-wise p 0.0010; explore 2 in 15 (p 0.22); confirm 4 in 11 (p 0.0020); faces joined 6 in 27 (p 0.0005). Run on `la` without anonymisation the same row is KU-RO, 6 in 26.
- Seeds 1 to 10: family-wise p 0.0005 to 0.0015. With 30,000 shuffles: 0.0008 (22 shuffles reach 6).
- Listed free choices, all 12 cells (run rule x faces x exactness): 10 pass at p below 0.01 (0.0005 to 0.0020, 4 to 8 hits). 2 fail: faces joined with "all preceding entries", 2 hits, p 0.0775 (exact) and 0.0755 (inexact). Under that pair of listed choices the registered kill condition is met.
- Unlisted choices: credit only the last word of an entry 6 in 25, p 0.0010; only the first word 6 in 24, p 0.0010; multi-sign words only 6 in 26, p 0.0010. Entries with a fraction made unusable: 5 in 22, p 0.0025; fractions dropped: 6 in 26, p 0.0005. Only sums of 10 or more counted as hits (in the data and in every shuffle): 4 hits, p 0.0045; of 20 or more: 4, p 0.0010; of 50 or more: 3, p 0.0070. Two of the six hits are sums of ones (5 and 6).
- Harder nulls. X: the word keeps its place and its own quantities, but they are permuted among its entries across documents: 6 against a mean of 0.83, maximum 5, p 0.0002. Y: the word keeps its quantities, every other quantity is redrawn from the corpus pool: 6 against 0.24, maximum 3, p 0.0002. So the hits do not come from the word carrying large numbers late in the list.
- Position decoy: a label on the last quantified entry of every document gets 10 hits in 144; without the KU-RO entries 5 in 134, family-wise p 0.49. The largest quantity of a document is a sum hit in 12 of 144 documents against 7.1 in the shuffle (p 0.027); with the KU-RO entries blanked 7 of 142 against 6.8 (p 0.54). No sign of totals under another word.
- With KU-RO removed no other word has more than 1 hit.
- Leave one hit document out: 5 hits, family-wise p 0.0020 to 0.0045 in all six cases.
- One site: all 6 hits and 22 of the 24 documents that carry the word are from Haghia Triada. Without Haghia Triada (58 documents) no word has more than 1 hit. Haghia Triada alone: 6 in 24, p 0.0010.
- Halves: the explore half fails on its own (2 hits, p 0.22). Under the shuffle KU-RO is the unique top word of the explore half in 9.1 percent of runs and of the confirm half in 12.2 percent, so "same top word in both halves" has a chance level near 0.011; it is met, but by the most frequent multi-sign word of the accounts.
- Shuffled text: `mix` (3 seeds) nothing above 1 hit. `shuf` is not a negative control here: it leaves a two-sign word as itself or its mirror, and the two spellings share the hits (3 and 3, 4 and 2, 4 and 2; family-wise p of the larger part 0.075, 0.009, 0.010).
- Synthetic: without totals nothing passes in 8 seeds (smallest family-wise p 0.089). With the registered plant the planted word comes out in 8 of 8.
- Linear B, where the total word is known: all of Linear B, TO-SO 5 hits in 66 entries (per-word p 0.54), TO-SO-DE 7 in 108 (0.89), family-wise p 0.99 or more; sum-hit entries 164 against 198.6 in the shuffle, fewer than chance. Ten cuts: no word passes (smallest family-wise p 0.30).

### Script

No bug found. The null shuffles quantities inside a document and keeps words in place, which is the right exchange for this statistic. On Linear B the entry splitter cuts one measured quantity into several entries: the measure signs V, T, Z, M, N alone make 656 one-logogram entries, so the Linear B failure is partly a parsing artefact and not only the reason given in the hypothesis file.

### Strongest objection that remains

The method has no working positive control. On Linear B it does not return the known total word. The synthetic plant validates it at 29 to 43 true totals with a 100 percent hit rate; at the real strength it does not: with a planting rate that yields 5 to 15 true totals the planted word is detected in 2 of 8 seeds, at 2 to 10 true totals in 1 of 8, at 2 to 8 in 0 of 8. In the 12 runs that left 6 to 8 planted totals, every one of them a hit, the family-wise p was 0.030 to 0.41. The controls are also not matched to the Linear A accounts: in the synthetic accounts the null maximum of any word is 4.6 to 7.5 hits on average against 1.7 in Linear A, and the Linear B cuts hold 41 to 55 documents with three or more exact quantities against 144. The Linear A result is 6 exact sums out of 26 entries of the word, on six tablets of one site, and the word was known beforehand.

---

## H0002: the grid is real inside Linear A (minimal pairs)

**Verdict: KILL of the registered result (primary statistic "either") and of the vowel-column half of the claim. The same-consonant count, which the registration calls secondary and not decisive, survives every baseline I built.**

### Commands

```
tools/grid_test.py --corpus la --perms 5000                    (also la-explore, la-confirm, --min-len 3)
tools/grid_test.py --corpus {shuf,mix,syn,lb-cut}:{1..10} --perms 5000
tools/adversary/summarise_grid_runs.py <dir of saved outputs> shuf mix syn lbcut
tools/adversary/h0002_checks.py repro   --corpus la --perms 5000
tools/adversary/h0002_checks.py listed  --corpus la --perms 5000
tools/adversary/h0002_checks.py unlisted --corpus la --perms 5000
tools/adversary/h0002_checks.py strat   --corpus la --perms 5000
tools/adversary/h0002_checks.py decoy   --corpus la --perms 2000 --samples 300
tools/adversary/h0002_checks.py text    --corpus la --samples 1000
tools/adversary/h0002_checks.py drivers --corpus la --perms 5000
tools/adversary/h0002_checks.py battery --corpus {la, la --min-len 3, la-explore, la-confirm, lb-cut:{1..10}, syn:{1..5}}
tools/adversary/h0002_frames.py --corpus la
tools/adversary/h0002_frame_boot.py --corpus {la, lb-cut:1, lb-cut:4, lb-cut:6}
tools/adversary/h0002_survivor.py --corpus la
tools/adversary/h0002_cross_site.py --corpus la
tools/adversary/sign_freq.py --corpus la
```

Nonsense texts are built at type level by swapping signs between slots while every type stays distinct (`gridlib.redeal`): `mix` keeps sign frequencies and word lengths only; `pos` keeps first, middle and last frequencies; `pos-len` the same per word length; `col-len` per position index and word length.

### Numbers

- Rerun: identical. 755 minimal pairs, either 250 against 198.4 (z +4.21, p 0.0002), same consonant 77 against 48.8 (z +4.30), same vowel 173 against 149.6 (z +2.02, p 0.031).
- **Shuffled text, the project's own selectors, registered script, 10 seeds each.** `mix`: either p below 0.01 in 9 of 10, below 0.05 in 10 of 10 (z +2.28 to +5.39, mean +4.00; the real text has +4.21). `shuf`: p below 0.01 in 6 of 10, below 0.05 in 10 of 10. Synthetic: 0 of 10.
- **Nonsense at type level, 300 texts per kind, registered label test on each.** "Either" passes at p below 0.01 in 57 percent (signs shuffled inside words), 76 percent (`mix`), 89 percent (`pos`), 60 percent (`pos-len`), 59 percent (`col-len`). Nonsense reaches or beats the real z in 1.3, 12.7, 30.0, 3.3 and 6.0 percent of texts.
- **Label permutation that moves labels only between signs of similar frequency** (real text): either p 0.041 (strata of 3 signs), 0.085 (5), 0.022 (7), 0.018 (10), 0.067 and 0.058 (frequency bands crossed with positional lean). Below 0.01 in none; at or above the registered kill line of 0.05 in three of six.
- **Real labels on nonsense text (1,000 texts per kind).** Share of minimal pairs that are "either": 0.331 real against 0.319, 0.323, 0.312, 0.311; p 0.25, 0.30, 0.13, 0.11.
- Same vowel: z -0.25 to +0.19 under every frequency stratification (p 0.44 to 0.61); share 0.229 against 0.233 to 0.248 in nonsense (p 0.58 to 0.88). Nothing is there. On Linear B the same-vowel count is not significant either (p below 0.05 in 1 of 10 cuts under the registered null), so this statistic cannot see vowel columns at this size even where they exist.
- Same consonant: survives. Frequency strata p 0.0048, 0.0048, 0.0012, 0.0010, 0.0028, 0.0034. Share 0.102 against 0.071 to 0.078 in nonsense, p 0.003 to 0.008 (as a raw count 77 against 49.9, 66.3, 51.6, 51.9: p 0.001, 0.12, 0.002, 0.002; the 0.12 is the `pos` nonsense, which makes 846 minimal pairs where the real text has 755). Nonsense reaches the real z in 0.0 to 0.3 percent of texts. Leave one consonant series out: z +3.59 to +4.59. With the five pure vowels no longer counted as one "series" (an unlisted choice: `lab.cv` gives them the same empty consonant): 68 against 42.4, z +3.86.
- Where the consonant result lives: 66 of the 77 same-consonant pairs and 682 of the 755 pairs come from two-sign words, where a "minimal pair" is two words that share one sign. With words of 3+ signs the same-consonant count has p 0.044, 0.023 and 0.10 under the frequency-fair label nulls. In the explore half alone: 0.063, 0.026, 0.073.
- How much it leans on few frames (`h0002_frames.py`, `h0002_frame_boot.py`): 44 of the 131 frames hold a same-consonant pair, and one frame, the two-sign words that begin with A (16 of them), holds 14 of the 77. Without that frame: 63 against 49.3 under frequency strata of 5, p 0.016; without the three richest frames p 0.057 (this removal selects on the outcome, so it measures concentration and is not a test). Frames resampled with replacement, 400 times: under frequency strata of 5 the count reaches p below 0.01 in 20 percent of resamples and stays at or above 0.05 in 45 percent (registered null: 70 and 8 percent). Three Linear B cuts under the same resampling: below 0.01 in 72, 30 and 88 percent. Resampling with replacement repeats pairs and widens the null in both scripts, so the comparison is like for like and the rates are not the power of the test.
- The same-consonant count under its free choices, with the three frequency-fair label nulls (`h0002_survivor.py`): undotted words only p 0.0008, 0.0012, 0.0014; extended grid 0.011, 0.002, 0.004; tokens 0.012, 0.004, 0.0002; two-sign types alone 0.002, 0.005, 0.014; tablets alone 0.007, 0.006, 0.052; without tablets (113 pairs) 0.21, 0.25, 0.22. Split by site it reaches 0.05 nowhere: Haghia Triada alone p 0.12, 0.15, 0.25; the rest 0.10, 0.057, 0.25. The share of same-consonant pairs is 0.089 inside Haghia Triada, 0.098 outside, and 0.116 in the 285 pairs that join a word found only at Haghia Triada with a word found only elsewhere (`h0002_cross_site.py`).
- The halves under the frequency-fair label nulls, "either": explore p 0.032, 0.062, 0.26; confirm 0.062, 0.048, 0.12.
- Listed free choices under the registered null, 16 cells (length x dotted x types or tokens x grid): either p below 0.01 in 11, between 0.01 and 0.05 in 4, 0.082 in 1 (two-sign minimum, undotted, tokens, plain grid). The token count is dominated by one pair of frequent words (weight 434 of 2,904).
- Other unlisted choices under the registered null: one frame holds 16 fillers (120 of the 755 pairs), the 10 largest frames hold 376; with each frame down-weighted, either z +4.09. Haghia Triada alone p 0.049, without it 0.0052, without tablets 0.22.
- Linear B cuts under the registered null (10 seeds): either p below 0.01 in 9 of 10, same consonant in 10 of 10. Under frequency strata of 5: either 8 of 10, same consonant 9 of 10. Against `pos-len` nonsense the Linear B "either" is reached by nonsense in 0 to 41 percent of texts (below 5 percent in 5 of 10 cuts), so at this size "either" does not separate a known grid from positional nonsense reliably even in Linear B.

### Script

No arithmetic bug. The flaw is the baseline (finding 1 above): labels are permuted among signs as if all signs were alike, while in Linear A a sign's frequency predicts its vowel. The synthetic control is blind to this by construction (finding 2).

### Strongest objection to what survives

The same-consonant excess is a statement about two-sign words that share a first sign and end in signs of one series (R 16, D 8, S 6, T 5 of the 47 final pairs). It was registered as a secondary statistic, it is the stronger of two looks at the same table, it loses the 0.01 level when one frame is taken out, it does not reach 0.05 inside either part of a split by site, and with words of three or more signs it does not hold at 0.01 under a fair null.

---

## H0003: neighbouring signs share a vowel

**Verdict: KILL.**

### Commands

Same runs as H0002 (statistic B is in every output), plus `tools/adversary/h0003_redup.py --corpus la`.

### Numbers

- Rerun: identical. 262 of 1,030 against a label-null mean of 204.3 (z +3.19, p 0.0020); order null 262.3 (z -0.04).
- **Shuffled text, registered script, registered label null**: `shuf` p below 0.01 in 10 of 10 seeds (z +3.33 to +4.50); `mix` 9 of 10 (z +2.36 to +4.36). The real text has z +3.19. Type-level nonsense, 300 texts per kind: passes in 94, 90, 88, 93 and 95 percent; nonsense reaches the real z in 62 to 78 percent of texts.
- **Real labels on nonsense text**: 262 against 258.0 (`mix`), 259.1, 260.1, 261.4; z +0.05 to +0.29, p 0.41 to 0.49.
- **Label permutation inside frequency strata**: z -0.37, -0.19, -0.22, +0.22; p 0.67, 0.60, 0.61, 0.42. Frequency bands crossed with positional lean: p 0.29 and 0.078. The registered kill condition (p at or above 0.05 under the label-permutation null) is met as soon as the labels may only move between signs of similar frequency.
- Arithmetic of the artefact: 0.254 expected from sign use alone, 0.254 observed, 0.198 assumed by the registered null (`sign_freq.py`).
- Listed choices: identical neighbours kept in adds the same 26 pairs to the real count and to every permuted count, so the label-null z cannot move; order null z +0.58 (p 0.31). Across the 16 cells of length, dotted readings, types or tokens and grid, the registered label null gives p below 0.01 in 14 (the other two 0.013 and 0.015), for the same reason the main run does.
- Linear B, where the answer is known: registered label null and order null pass in 10 of 10 cuts (order z +2.84 to +5.05). Frequency strata pass in 10 of 10 (largest p 0.0048). Nonsense built from each cut reaches the real z in 0 to 4 percent of texts. The harder baselines keep the true effect and remove the Linear A one.
- The reading added in the Outcome ("words tend to be built from signs of one vowel column") fails as well: a corpus-wide redeal of signs gives 258.0 against 262.

### Strongest objection

None needed. The prediction asked for both nulls and got one; the one it got is the null that nonsense passes.

---

## H0005: the affix signs of Davis as positional outliers

**Verdict: PASS**, as a description of positions. It says nothing about affixes.

### Commands

```
tools/affix_stats.py --corpus la --perms 2000
tools/affix_stats.py --corpus {shuf,mix,syn,lb-cut}:{1..10} --perms 1000
tools/adversary/h0005_checks.py {ranks,signs,dedupe} --corpus la --perms 2000
tools/adversary/h0005_words.py
```

### Numbers

- Rerun: identical. A first (68 of 79, z +12.4); RE first, TE second, NE third, RO seventh, TI twelfth.
- Controls (`summarise_affix_runs.py`): the registered prediction is met in 0 of 10 `shuf`, 0 of 10 `mix` and 0 of 10 synthetic seeds; the largest z of any sign in either table is +3.47. For `shuf` this is true by construction: the null of the test is the same shuffle.
- Linear B cuts, 10 seeds: A first in 10 of 10 with z +11.5 to +14.8 (Linear A +12.4), E second in 10 of 10. JO first at the end in 10 of 10. RO in the top six in 9 of 10, RE and TE in none. So the initial half of the prediction is passed by Linear B at the same strength in every cut, and the final half in none: it is specific to Linear A.
- Listed choices, z ranking: 2+ signs met (3 of RE, RO, TE in the top six); tokens with 3+ signs met (3 of 3); tokens with 2+ signs NOT met (RE 2, TE 9, RO 13), which is the registered kill condition under that pair of choices. The Packard index with its iterated correction was not rebuilt (I do not have its definition).
- Unlisted choices, z ranking: signs with 1+, 3+, 10+, 20+ uses met; 4+ signs met; undotted only met (3 of 3); each half met; Haghia Triada alone met, the rest met; tablets alone met; without tablets (124 types) NOT met: RE is third and TE fifth, but only one of the two has p below 0.05 (the kill condition, which is on ranks alone, is not met there). Word types one sign apart merged into families (390 types, 307 families): met, RE 1, NE 2, TE 3.
- Unlisted ranking by the share of a sign's uses that are final, 5+ uses: RE 5, RO 7, TE 9, NOT met; with 10+ uses RE 3, RO 4, TE 5, met. Over the 18 variants the share ranking meets the prediction in 9 and fails it in 9, the registered setting among the failures; the z ranking meets it in 16. The z ranking favours frequent signs, the share ranking rare ones; the result needs the first or a higher frequency cut.
- NE is in the top three finals in 15 of the 17 variants of the `ranks` run and first or second in 10. It is not one of Davis's signs.
- The types behind the outliers are spread over sites and are not variants of a few words: 27 types end in RE (12 of them at Haghia Triada), 23 in TE (5 at Haghia Triada), 68 begin with A (14 at Haghia Triada).

### Strongest objection that remains

Half of the prediction (initial A) is passed by any text in a syllabary with pure vowel signs, as the hypothesis file says itself. The informative half rests on two signs, RE and TE, and those two signs are also the whole of H0006 and most of H0007. Of Davis's four final signs two come out (RE, TE) and two do not (RO seventh, TI twelfth).

---

## H0006: E and O signs pile up in the last two syllables

**Verdict: WEAKENED. Falls: O, and the penultimate position. Stands: E-vowel signs in final position, and only those with an N, R, S or T consonant.**

### Commands

```
tools/affix_stats.py --corpus la --perms 2000            (and the control loops of H0005)
tools/adversary/h0005_checks.py split   --corpus la --perms 2000
tools/adversary/h0005_checks.py freedom --corpus la --perms 2000
tools/adversary/h0005_checks.py split   --corpus lb-cut:{1..3} --perms 1000
```

### Numbers

- Rerun: identical. 163 against 124.1, z +5.83.
- Controls: `shuf` z -1.63 to +1.62, `mix` -1.38 to +0.77, synthetic -1.72 to +1.05 (10 seeds each, none below p 0.05). Linear B cuts z +3.88 to +6.69 in 10 of 10.
- Taken apart (registered setting, 2,000 shuffles):

| Cell | Observed | Shuffled mean | z | p |
|---|---|---|---|---|
| E, final | 98 | 51.1 | +8.28 | 0.0005 |
| O, final | 13 | 11.2 | +0.67 | 0.30 |
| E, penultimate | 42 | 51.1 | -1.63 | 0.96 |
| O, penultimate | 10 | 11.2 | -0.44 | 0.73 |
| E and O, penultimate | 52 | 62.3 | -1.71 | 0.97 |
| O, last two | 23 | 22.4 | +0.21 | 0.48 |
| E and O final, consonant not N R S T | 21 | 19.1 | +0.53 | 0.34 |

- The same split in nine settings (2+, 3+, 4+ signs, each half, Haghia Triada, the rest, tablets, the rest): O in the last two z -1.62 to +1.35, never significant; E and O penultimate z -2.66 to +0.35, below -1.4 in five of nine.
- Freedom given to the null: of the 10 pairs of vowels E and O is the best pair (z +5.74), and every pair that contains E is positive (+3.51, +2.99, +2.64). Against the best pair of each shuffle p 0.0005. The pooled statistic is real; it is E.
- Linear B (3 cuts taken apart) passes the pooled statistic through other cells: O final z +9.7 to +14.1, E final z -3.5 to -4.4, E penultimate z +1.9 to +4.6. The pooled count cannot tell these two patterns apart, so the Linear B control does not validate what the statistic measures.
- Families of near-identical types merged: z +4.61.

### Strongest objection that remains

What is left is statistic 3b restricted to E, and inside it only the signs RE, TE, NE, SE: the same signs as H0005. H0006 adds no cell of its own.

---

## H0007: N, R, S, T consonants at the word end

**Verdict: WEAKENED. Falls: the S series, and the claim as a claim about consonant series (it does not hold for their signs with A, I, U). Stands: the pooled count, carried by RE, TE and NE.**

### Commands

As H0006, plus `tools/adversary/h0005_checks.py signs --corpus la --perms 2000`.

### Numbers

- Rerun: identical. 217 against 165.3, z +5.92 (z +6.09 with my seed).
- Controls: `shuf` z -1.17 to +1.61, `mix` -1.20 to +1.52, synthetic -0.30 to +2.16 (one seed at p 0.023). Linear B cuts, 10 seeds: z -1.79 to +2.48; one cut passes at p 0.009, where the hypothesis file reports two seeds and concludes that Greek does not show it.
- By series: N 55 against 32.5 (z +4.87), R 67 against 48.8 (z +3.30), T 63 against 48.3 (z +2.64, p 0.005), S 32 against 35.7 (z -0.75, p 0.81). S is never above z +0.15 in nine settings.
- Crossed with the vowel: N, R, S, T with E or O 90 against 43.3 (z +9.16); N, R, S, T with A, I, U 127 against 122.0 (z +0.62, p 0.29; in nine settings z -0.92 to +1.81, never below p 0.01).
- Without the three signs RE, TE, NE: 154 against 137.3, z +2.00, p 0.027; in the halves p 0.070 and 0.053; with 4+ signs p 0.23; below 0.01 only with 2+ signs (p 0.0025) and on tablets alone (p 0.006), two of nine settings.
- Per sign: RE +14.6, TE +12.2, NA +11.4, NE +8.2, SE +6.4, TI +5.8, RO +5.2, RA +4.8; SA -8.2. 11 of the 18 N, R, S, T signs have a positive final excess, against 23 of all 49 grid signs.
- Freedom given to the null: of the 715 sets of four consonant series the registered set ranks 13 (z +6.09); J N R T (+8.07), M N R T (+7.37), N R T Z, N R T W do better, each by dropping S. Against the best set of each shuffle p 0.0005. Labels permuted among signs: p 0.0017 for the excess, 0.016 for the ratio.
- Families merged: z +5.57. Listed alternatives: 2+ signs z +6.44, 4+ signs z +3.98.

### Strongest objection that remains

The effect does not follow the consonant: it is absent for S and absent for N, R, T signs with the vowels A, I, U taken together. It follows three signs. That is H0005 again.

---

## H0010: Linear A words recur in Linear B

**Verdict: PASS** for the count. The relabel half of the prediction has no evidential weight, and the chance level is 2.0 to 3.5 matches, not the 0.23 (relabel) and 1.44 (order) of the registered nulls.

### Commands

```
tools/name_match.py --corpus la --perms 2000                  (also --min-len 4)
tools/name_match.py --corpus {shuf,mix,syn}:{1..5} --perms 500
tools/name_match.py --corpus lb-cut:{1..3} --exclude-target-docs --perms 300
tools/adversary/h0010_checks.py nulls   --corpus la --perms 2000
tools/adversary/h0010_checks.py choices --corpus la --perms 1000
tools/adversary/h0010_checks.py words   --corpus la
tools/adversary/h0010_falsepos.py --perms 2000 --samples 1000
```

### Numbers

- Rerun: identical. 10 matches; relabel null 0.23 (maximum 3), order null 1.44 (maximum 7).
- Shuffled text, registered script. `mix` (5 seeds): 3, 0, 0, 3, 3 matches; relabel p 0.004, 1, 1, 0.002, 0.006; order p 0.086 or more. Random signs pass the relabel null in 3 of 5 seeds. Synthetic: 0, 0, 2, 0, 1 matches, nothing passes.
- Why the relabel null is too easy: it permutes names among all 86 Linear A signs of these words, 31 of which never occur in a Linear B word, so a frequent sign is often sent to a name that cannot match anything. Permuting among the 55 shared signs gives a mean of 0.65; inside frequency strata 1.19 to 1.27 (maximum 6 to 8).
- Harder baselines for the real count of 10 (2,000 runs each unless noted):

| Baseline | Mean | 95th pct | Max | p |
|---|---|---|---|---|
| registered relabel | 0.23 | 1 | 3 | 0.0005 |
| relabel among shared signs, frequency x position strata | 1.25 | 3 | 8 | 0.0005 |
| registered order | 1.43 | 3 | 6 | 0.0005 |
| nonsense words, sign frequencies kept | 1.15 | 3 | 7 | 0.0005 |
| nonsense words, positional frequencies kept (three variants) | 2.03 to 2.21 | 4 to 5 | 7 to 8 | 0.0005 |
| nonsense words from a bigram model of the Linear A types | 3.48 | 7 | 12 | 0.0015 |
| nonsense Linear B lexicon of the same size (400 lexicons, two variants) | 3.01 to 3.05 | 6 | 8 to 9 | 0.0025 |

- False pass rate of the registered test (it passes from 5 matches on: the order null needs 5 for p below 0.01, the relabel null 3): 0.3 percent on `mix` nonsense, 5.2 to 6.6 percent on positional nonsense, 23.5 percent on bigram nonsense. The relabel null alone (3 matches needed): 10, 33 to 39 and 69 percent.
- Listed choices against positional nonsense: 2+ signs 28 matches against 18.7, p 0.010 (two-sign words alone 18 against 16.6, p 0.38); 3+ signs p 0.001; 4+ signs 2 against 0.04, p 0.002; three-sign words alone 8 against 2.1, p 0.003; undotted only 9, p 0.001; damaged words kept 12 against 3.1, p 0.001.
- Unlisted choices against positional nonsense: every Linear B site 10, same; Knossos alone 6 against 1.04, p 0.002; mainland alone 4 against 1.21, p 0.032; Linear B words written twice or more 2 against 0.47, p 0.085; Linear A from Haghia Triada alone 4, p 0.014; without it 6, p 0.001. Explore half 3 matches (order p 0.064, positional p 0.12); confirm half 8 (p 0.001). The count is carried by the confirm half.
- The matched forms: 8 of the 10 occur once in Linear B; two are frequent (38 and 15 times, both Knossos). The 10 stand in 13 Linear A documents: five sites and one object without provenance.
- Positive control: a Linear B cut against the rest of Linear B, 226 to 247 of 403 to 459 types (3 seeds).

### Script

The reference set called "any Linear B" is Knossos plus ten mainland sites; Khania and the inscribed vases are left out (no effect on the count). The relabel null is biased low as described. The order null is mildly biased low (it destroys positional preferences).

### Strongest objection that remains

Between 2 and 3.5 of the 10 are expected from nonsense, and the test cannot say which. The mainland lexicon, where no survival of Minoan names is in question and where at least two of the four matches are ordinary Greek words by the hypothesis file's own note, passes both registered nulls at p 0.0005 on its own; among three-sign words Knossos and the mainland match equally often (4 and 4). So the count supports "more shared strings than nonsense gives" and nothing about whose words they are.

---

## Files

- `tools/adversary/gridlib.py`: matrix versions of the grid statistics, stratified label nulls, nonsense text generators
- `tools/adversary/h0001_checks.py`, `h0001_lb_entries.py`
- `tools/adversary/h0002_checks.py`, `h0002_frames.py`, `h0002_frame_boot.py`, `h0002_survivor.py`, `h0002_cross_site.py`, `h0003_redup.py`, `sign_freq.py`, `summarise_grid_runs.py`, `summarise_battery.py`
- `tools/adversary/h0005_checks.py`, `h0005_words.py`, `summarise_affix_runs.py`
- `tools/adversary/h0010_checks.py`, `h0010_falsepos.py`
- `tools/adversary/corpus_stats.py`: split sizes and the lock check

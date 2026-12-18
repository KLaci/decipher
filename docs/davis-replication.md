# Davis 2026: replication targets

What a re-implementation of the two methods must reproduce, and what the book leaves for the implementer to decide. Page numbers are printed pages of Davis 2026. The figures in the two result tables were checked against the book text; the rest is from a close reading that has not been checked line by line.

The undecided points matter as much as the targets. Each one is a free choice, and our replication has to report how much the results move when it is set differently.

## Syllabotactic analysis of Linear A (chapters 6 and 7)

**Signs.** The 50 main-series syllabograms that Linear A and Linear B share (Table 7.1, p. 236), the same set in every run.

**Unit.** Unique word-internal sign pairs. A word ABCD gives AB, BC, CD. Duplicates are not counted. Pairs with a sign outside the 50 are dropped (p. 237).

**Whole-corpus check (p. 230).** Of 2,500 possible pairs, Linear B attests 1,527, Linear A 841, both 607. Our first untuned count is in [sources.md](sources.md).

**Linear A texts (pp. 237 to 238).** All Cretan sites, split into five regions by palatial watershed, from Younger's transcriptions. Unique pairs: South Central 522 (the benchmark, includes Haghia Triada), West 118, North Central 239, East Central 74, East 262 (the targets).

**Linear B texts (pp. 245 to 253).** Size-matched by number of unique pairs, from DAMOS. Benchmark: Pylos tablets up to 522 pairs. Targets: Mycenae 118, Thebes 239, Knossos 262, other sites 74. Pairs with dotted (uncertain) signs are ignored. Some Pylos and Knossos names without a plausible Greek equivalent are left out. Linear B is otherwise treated as undeciphered.

**Score.** The number of the target's pairs that also occur in the benchmark, carried across scripts by the shared-sign table.

**Null.** Take the signs that occur in the target's pairs, permute them among themselves at random, rewrite the target pairs, rescore against the unchanged benchmark. 1,000,000 permutations. Mean and sample standard deviation (pp. 256 to 260).

**Decision rule.** Significant when the score is at least 2 standard deviations above the permutation mean. The one-sided p is the share of permutations scoring at least as high.

### Control experiment (pp. 260 to 281)

| Target against benchmark | Score | Chance mean | SD | Above mean | p |
|---|---|---|---|---|---|
| Mycenae, Linear B | 73 of 118 | 31.541 | 5.007 | 8.28 SD | 0.0000 |
| Thebes, Linear B | 143 of 239 | 55.071 | 7.512 | 11.70 SD | 0.0000 |
| Other sites, Linear B | 41 of 74 | 18.527 | 3.714 | 6.05 SD | 0.0000 |
| Knossos, Linear B | 149 of 262 | 61.023 | 7.671 | 11.47 SD | 0.0000 |
| Mycenae, Linear A | 34 of 118 | 29.730 | 5.018 | 0.85 SD | 0.2237 |
| Thebes, Linear A | 53 of 239 | 52.746 | 7.574 | 0.03 SD | 0.5047 |
| Other sites, Linear A | 22 of 74 | 16.498 | 3.592 | 1.53 SD | 0.0851 |
| Knossos, Linear A | 70 of 262 | 58.135 | 7.701 | 1.54 SD | 0.0728 |

### Main experiment (pp. 289 to 310)

| Target against benchmark | Score | Chance mean | SD | Above mean | p |
|---|---|---|---|---|---|
| West, Linear B | 33 of 118 | 23.644 | 4.871 | 1.92 SD | 0.0393 |
| North Central, Linear B | 58 of 239 | 48.573 | 7.339 | 1.28 SD | 0.1142 |
| East Central, Linear B | 22 of 74 | 16.647 | 3.758 | 1.42 SD | 0.1016 |
| East, Linear B | 70 of 262 | 56.025 | 7.781 | 1.80 SD | 0.0449 |
| West, Linear A | 57 of 118 | 28.184 | 5.348 | 5.39 SD | 0.0000 |
| North Central, Linear A | 111 of 239 | 51.755 | 7.580 | 7.82 SD | 0.0000 |
| East Central, Linear A | 37 of 74 | 21.737 | 4.004 | 3.81 SD | 0.0002 |
| East, Linear A | 124 of 262 | 57.746 | 7.891 | 8.40 SD | 0.0000 |

### Things to watch

- West against Linear B misses the 2 SD line by less than one pair (line at 33.386, score 33). The "not Greek" reading of that row hangs on one pair.
- West and East against Linear B have p under 0.05 and still count as not significant under the 2 SD rule. The two criteria disagree here.
- All eight cross-script scores sit above the chance mean. The null may be too easy to beat for any two texts written in related syllabaries, which is what a decoy-language run would show.
- Part II of the book reports 44 such tests and applies no correction for their number.

### Left to the implementer

- Which site belongs to which region. The assignment is given as a map only.
- What ends a Linear A word: dividers, line breaks, and whether a logogram, a numeral or a sign outside the 50 between two signs breaks the pair.
- How damaged or restored Linear A signs are treated. The dotted-sign rule is stated for Linear B only.
- Whether a doubled pair such as ka-ka counts. The figure of 2,500 possible pairs implies it does.
- Exactly which Pylos and Knossos names were left out, and the order in which tablets were added up to the size cap.
- Which snapshot of Younger and of DAMOS was used.
- Random number generator and seed.

## Affix statistics (chapter 4)

**Signs.** Main-series syllabograms: 5 vowels by 13 consonant series (p. 174).

**Corpora.** Linear B control: the 3,762 unique word forms of the Ventris and Chadwick glossary, 13,534 signs (p. 182). Linear A: 907 sequences from Younger, 2,599 signs (p. 197).

**Global step (pp. 174 to 181).** Count every sign into a vowel by consonant table. Expected count = row total times column total over grand total. For signs that do not exist, an iterated correction replaces the empty cell by its expected value and recomputes, twelve times, and keeps the resulting expected counts. Deviation index = (expected minus actual) squared over expected, negative when the sign is rarer than expected.

**Position step (p. 187).** For words of three or more syllables, count each sign in final, penultimate, initial and second position. Expected count = corrected global expected, scaled by the share of signs that stand in that position. A sign is "superfrequent" in a position when its deviation index is at least 2 SD above the mean of that table.

**Sieve (p. 195).** Keep signs that are superfrequent in the same position in more than one run (all words, then words of exactly 3, 4, 5 syllables and so on).

**Check values.**

- Linear B, highest global deviation indices: u 220.6, jo 151.2, si 115.3 (p. 186). Threshold of the all-words final table: 347.47.
- Linear B outcome: initial a, e, a-pi, e-pi; final jo, ja. Five of the six are real Greek affixes.
- Linear A totals by vowel: a 1,047, e 362, i 673, o 79, u 438 (p. 198). Highest global deviation indices: re 29.2, ku 27.4, ja 19.3 (p. 197).
- Linear A outcome of the sieve: initial a; final re, ro, te. The prefix i and the suffix ti in hypothesis D23 are added from earlier scholarship, not produced by the sieve (p. 201).

### Left to the implementer

- The Linear A position tables are not printed, and the word counts per length are given in figures only.
- Whether each run has its own mean and SD, which cells enter them, and whether the SD is the sample or the population one.
- What happens to a sequence that contains a damaged, unread or non-main-series sign: drop the sequence or skip the sign.
- What counts as a Linear A sequence in Younger's files, and whether repeated sequences are counted once.
- Whether the all-words run counts as one of the "more than one" runs in the sieve.

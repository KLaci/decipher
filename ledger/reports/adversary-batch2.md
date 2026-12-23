# Adversary report, batch 2 (claims C1 to C7)

24 December 2026. Claim and script only; no hypothesis file and no other report was read. Open split only, through `tools/corpus.py` and `tools/lab.py`. The lexica were read only through `tools/lexica.py`. Nothing was committed.

| Claim | Verdict |
|---|---|
| C1 formula order | Stands. The confirm p of 0.0002 falls to 0.02 under any one of three handicaps, to 0.5 under two |
| C2 closing word | Stands. One site carries it; with single signs counted as words the family-wise p is 0.014 |
| C3 regions against lexica | Stands for west, north-central, east. Broken for east-central, so "each region" is false |
| C4 false match rate | Stands. "About 70 percent" is 62 under convention lb and 43 under cv |
| C5 roots | Stands as a description. It is not evidence about Semitic: the statistic does not flag 40 percent planted Semitic word types from outside the sampled forms, and does not single out Greek in Linear B |
| C6 profile | One Hittite list nearest: stands. "Two Hittite lists": weakened, the second depends on a spelling bug |
| C7 no shared vocabulary | Broken as worded. The test returns the same on a corpus that is 40 percent planted words and on Linear B against Greek |

Two bugs in `tools/spell.py` that change a result are under C5 and C6.

## C1. Formula order

Ran: `tools/formula.py` on la-confirm, la-explore, shuf:1, mix:1, syn:1, lb-cut:1; `tools/adversary/b2_c12.py --part c1` (exact enumeration of every order of the slot words in place of the 20000 shuffles).

- Reproduced: confirm 16 of 16, exact p 1.74e-4; explore 21 of 21, exact p 1.09e-5.
- Slot patterns are not loose. On administrative supports they catch two tokens in the whole open split (SI-RU, SI-RU-MA-RI-TA2). S3 of any length, S1 as any word with *301, and every support included: still 16 of 16.
- Order is not forced. Of the 120 orders of five slots one reaches 21 on explore; on confirm it alone reaches 16, the next best 15.
- No document has records in both halves. No formula inscription is split across halves.
- One inscription carries it. The confirm half has 5 inscriptions with two or more slots; IOZa2 gives 10 of the 16 pairs. Without IOZa2: 6 of 6, p 0.021. Without the site Iouktas (3 of the 5): 4 of 4, p 0.083. One inscription per site: 14 of 14, p 6.9e-4.
- Damaged readings carry it. With damaged words not counted (in IOZa2 the S2 and S3 words are flagged damaged): confirm 6 of 6, p 0.021; explore 13 of 13, p 8.7e-4.
- The null has less freedom than an editor. If the starting point of each text is free (the best rotation is taken for the real text and for every shuffle): confirm p 0.021, explore p 0.0069. Damaged words out and free start together: confirm p 0.5.
- The shuffled control does not test this script: `shuf:1` leaves damaged words alone and `formula.py` counts them, so it returns 7 of 7, p 0.011.

Verdict: stands. No pair out of order under any variant, 37 of 37 over both halves. The strength claimed for the confirm half is weakened: p 0.0002 needs the damaged readings, IOZa2 and a fixed starting point all at once.

## C2. Closing word S156-S133

Ran: `tools/word_roles.py` with min-len 2 and 1; `tools/adversary/b2_c12.py --part c2` (exact tail of the shuffle null per type, Bonferroni over types and roles, variants, controls, and the script's own family-wise procedure on 200 word-order shuffles).

- Reproduced: 15 of 21 texts, expected 4.27. Exact p 2.3e-7, Bonferroni over 18 types and 2 roles 8.2e-6.
- The family-wise procedure is calibrated: on 200 word-order shuffles the smallest family-wise p was at or under 0.05 in 6 (first) and 11 (last).
- min-len 1: 11 of 25, expected 4.4; script p 0.0012, family-wise p 0.0138; Bonferroni over 51 types 0.13.
- Damaged words keep their place: 14 of 21, p 6.7e-7. Records merged by doc: 13 of 19, p 3.0e-6. Texts of 2+, 5+, 8+ words: 19 of 26, 9 of 14, 4 of 7 (p 2.1e-7, 2.2e-5, 5.0e-3).
- Halves: explore 6 of 12, p 0.016, Bonferroni 0.19; confirm 9 of 9, p 2.1e-7, Bonferroni 3.4e-6.
- One site: 20 of the 21 texts are from site P41 (14 of 20 last there). Elsewhere the type stands in one text of 3+ words.
- "Last word" is not "end of text": in 9 of the 15 only numbers follow; in 6 further single signs, logograms or damaged words with numbers follow. Where it is not last (6 texts) one word follows in 5.
- Controls: syn:1 to 3 nothing (Bonferroni 0.94 or more); syn-total:1 and 2 find the planted word; lb-cut:1 to 3 each show a closing type (Bonferroni 5.6e-3, 6.0e-5, 2.0e-2).

Verdict: stands. Weakened under min-len 1 (family-wise p 0.014 instead of 0.0002) and it is a fact about one site. `tools/word_roles.py` was edited by someone else during this run (roles and max-len options); the defaults are unchanged.

## C3. Regions against lexica

Ran: `tools/syllabotactic.py --mode la` with seeds 1 to 5 under lb and cv; `tools/adversary/b2_c34.py --part c3` with seeds 1 to 3 (shared word types removed, signs redealt, administrative supports only, Linear B sites at Linear A sizes).

- Reproduced (seed 1, lb): west +5.78 against a highest lexicon of +3.04, north-central +6.14 against +4.63, east-central +3.27 against +3.27, east +7.97 against +4.44.
- Ten runs of the claim's own script (seeds 1 to 5, lb and cv): west, north-central and east have 0 lexica at or above in 10 of 10. East-central has 1 to 3 lexica at or above in 6 of 10 (lb seeds 3, 4, 5; cv seeds 2, 4, 5). Seed 1 under lb is a tie to two decimals.
- Word types shared with the benchmark region removed from the target (6, 3, 3, 10 types; the same filter on the lexica), 6 runs: west +3.9 to +4.1, north-central +5.2 to +5.5, east +6.3 to +6.5, all with 0 lexica at or above. East-central +2.2 to +2.3 with 2 to 11 lexica at or above in 6 of 6.
- Signs redealt inside each region (same signs, same word lengths, 30 redeals a run): real shared pairs exceed the redeals by +3.5 to +5.2 SD (west), +3.5 to +5.5 (north-central), +2.3 to +3.4 (east-central), +5.7 to +9.2 (east). With shared types out: +2.2 to +3.7, +2.8 to +3.7, +1.7 to +2.2 (1 to 3 of 30 redeals at or above in 5 of 6 runs), +4.2 to +5.9.
- Administrative supports only on both sides: west 60 pairs +4.7 to +5.0, east 132 pairs +7.1 to +7.5, both 0 lexica at or above. North-central 42 pairs +2.1 to +2.3 with 6 to 15 lexica at or above in 6 of 6.
- Known answer, Pylos cut to 353 pairs: at 175 pairs Knossos +6.6 to +6.9, Mycenae +9.8 to +10.1, Thebes +10.4 to +10.8, 0 lexica at or above. At 47 pairs (east-central size) Knossos +1.7 to +1.8 with 32 to 59 lexica at or above, Mycenae +2.9 to +3.0 with 4 to 17, Thebes +5.9 with 0. The method fails its known answer at that size for 2 of 3 sites.
- Wrong answer: Linear B sites against the Linear A benchmark -0.3 to +1.4 SD, 23 to 115 lexica at or above. Linear A regions against Pylos +2.3, +1.9, +2.2, -0.4, 15 to 116 lexica at or above.
- Region table: names in REGIONS that match no open-split site: Trypiti, Armenoi, Zominthos, Anemospilia, Sitia. 14 sites with 34 word tokens are in no region (Thera 9, "Crete" 7, Miletos 4 and smaller).

Verdict: stands for west, north-central and east. Broken for east-central (22 word types, 47 pairs). North-central weakened: on administrative supports alone it does not stand out.

## C4. False match rate of the 2 SD rule

Ran: `tools/syllabotactic.py --mode control` (lbg, lb); `tools/adversary/b2_c34.py --part c4` (4 conventions, 5 seeds, both benchmarks, drivers).

- Reproduced: Pylos 83 of 117 (lbg), 78 of 117 (lb); Linear A benchmark 42 of 116 (lb), 46 of 116 (cv).
- Percent of lexica at 2 SD over 5 seeds. Linear A benchmark: lb 37 to 44, cv 32 to 43, echo 37 to 46, lbg 39 to 47. Pylos: lb 57 to 69 (mean 62), cv 39 to 46 (mean 43), echo 69 to 72, lbg 68 to 73.
- Not an artefact of the permutation: signs of each lexicon relabelled at random give 2 to 4 percent. Signs redealt across forms (sign frequencies only) give 12 to 22 percent.
- Not the vowel signs: without pure vowel signs Pylos 70 to 73, Linear A 30.
- Not the sign set: when targets keep signs the benchmark lacks the rate rises (Pylos 72 to 74, Linear A 58 to 60).
- Size: Pylos 43 to 50 percent at 60 pairs, 81 to 85 at 240. Linear A 11 to 16 at 60 pairs, 48 to 56 at 240.
- Cap: Pylos uncut (1495 pairs) 65 to 72. The cap keeps the first pairs met, which are the common ones; one random draw of 522 of the 1495 gave 19 (lb) and 52 (lbg).

Verdict: stands. "36 to 40" is 32 to 47 over seeds and conventions. "About 70" holds for lbg and echo, is 62 for lb and 43 for cv.

## C5. Roots

Ran: `tools/lang_match.py` on la and on lb-cut:1 to 4; `tools/adversary/b2_c567.py --part plant` (word types replaced by spelled forms of a donor list, length matched, 3 plants per cell; my rerun of the unplanted corpus equals the script to the digit); `--part spell`; `tools/adversary/b2_extra.py`; `tools/adversary/b2_heb.py`.

- Reproduced: 87 of 120 lexica at z 2 or more, median +2.75, top +5.40 (nelex:bsk). Semitic lists rank 19 to 102 (akkadian +3.98, syriac +3.96, hebrew +3.06).
- Plant, roots z of the donor (its ranks among 120). A planted language has to pass about +5.5 to lead.

| Donor and source of planted forms | 5% | 10% | 20% | 40% |
|---|---|---|---|---|
| hebrew, among the 800 forms the test sees | +3.5 (11 to 32) | +4.5 (4 to 16) | +4.8 (1 to 7) | +7.6 (1) |
| hebrew, rest of the list | +3.4 (26 to 47) | +3.6 (24 to 37) | +3.9 (5 to 47) | +4.9 (3 to 13) |
| akkadian, among the 800 | +4.9 (4 to 11) | +5.4 (3 to 8) | +7.4 (1) | +9.4 (1) |
| akkadian, rest of the list | +3.8 (19 to 22) | +4.6 (5 to 15) | +4.8 (7 to 18) | +5.5 (2 to 16) |
| nelex:arb, among the 800 | +3.6 (20 to 42) | +3.8 (13 to 44) | +5.7 (1 to 2) | +8.9 (1) |
| nelex:arb, rest (pool of 146) | +2.9 (49 to 63) | +3.0 (38 to 72) | +3.1 (43 to 70) | +3.6 at 32% (29 to 52) |

- Spelled with every consonant written (echo) and drawn from the rest of the list: hebrew 20% +4.6 (ranks 8 to 23), 40% +5.0 (1 to 42); akkadian 40% +6.6 (rank 1).
- Other Semitic lists do not pick up planted Hebrew: best other Semitic rank 7 to 32 at 20%, 1 to 15 at 40%.
- Known answer: on Linear B cuts 1 to 4 nelex:ell has roots rank 7, 49, 7, 16. The top lexicon is Icelandic, Norwegian, Yakut, Khanty.
- Gutturals: reading them as silent takes the third consonant from 16% (proto-semitic), 31% (aramaic-roots#), 31% (nelex:arb), 19% (nelex:heb), 9% (syriac), 2% (akkadian) of the forms that would have three. With every guttural read as the K series the Semitic lists rank 21 to 99; with het left out like the others they rank 19 to 89. No Semitic list comes near the top either way.
- Bug: the kaphtor Hebrew list is in plain letters with no mark for aleph or ayin: h follows c 1519 times, s 1517, p 625, k 508, in 8724 forms. `tools/spell.py` TRANSLIT has `"c": "Z"` and `"h": ""`, so every ch is read as the Z series. Given the separate kh, ch is most likely het, for which the same table has the K series. With ch read as het: hebrew roots z +3.51, rank 31 (was +3.06, rank 42); lexical z +0.22, rank 39 (was +1.17, rank 11). The conclusions do not change.

Verdict: stands as a description. It carries no weight against a Semitic component: a corpus with 40% Hebrew or Akkadian word types from outside the sampled forms scores +4.9 and +5.5, inside the range of unrelated languages, and the statistic does not single out Greek in Linear B.

## C6. Profile

Ran: `tools/profile_check.py`; `tools/adversary/b2_c567.py --part profile` (10 draws of every lexicon, 7 views, 6 conventions and sizes, 500 resamples of the corpus word types, Linear B cuts, redealt and synthetic corpora); `tools/adversary/b2_extra.py --part profile-h`.

- Reproduced: hittite 0.169, hittite-1936 0.177, then amarna-canaanite 0.195.
- Stable to sampling: hittite rank 1 and hittite-1936 rank 2 in 10 of 10 draws. Corpus resampled: a Hittite list nearest in 500 of 500, both as the nearest two in 479. Conventions cv, echo, lbg and sizes 200, 400, all: hittite rank 1 in all six, hittite-1936 rank 2 to 4.
- Not an outlier: robust z of hittite +1.7 to +2.1; lead over the best other list 0.005 to 0.027.
- Pure vowel signs dropped: hittite rank 1 in 10 of 10; hittite-1936 ranks 2 to 8.
- Cuneiform habit: with O read as U on both sides hittite is nearest in 4 of 10 draws and nelex:bsk in 6; hittite-1936 ranks 2 to 10. With E read as I as well, nelex:spa is nearest in 6 of 10.
- Consonant series only: nelex:arb nearest in 8 of 10, hittite ranks 3 to 12. Vowel only: nelex:lav nearest in 9 of 10, hittite ranks 2 to 5.
- Bug: the two Hittite lists, Luwian and Amarna write the laryngeal as plain h (2679 times in 9068 hittite forms, 555 in 1515 hittite-1936 forms, 461 in luwian, 63 in amarna-canaanite). `tools/spell.py` TRANSLIT `"h": ""` deletes it, while the same table sends h with breve below to the K series. With h read as K in those four lists: hittite rank 1 in 9 of 10 draws (rank 5 once); hittite-1936 ranks 2, 2, 3, 3, 3, 4, 5, 6, 7, 8; both lists as the nearest two in 319 of 500 resamples (was 479).
- Sign frequency only: a corpus with all signs redealt across words (mix:1, mix:2) is as near to hittite (0.174, 0.177) as the real one. Synthetic corpora put hittite at rank 81 to 92.
- Known answer: for Linear B cuts 1 to 5 the nearest lexicon is nelex:spa in 5 of 5; nelex:ell is rank 2 or 3.

Verdict: "few O, many A, I, U" and "one Hittite list is nearest" stand. "Two Hittite lists" is weakened: the second holds rank 2 in 2 of 10 draws once the laryngeal is kept. Nearness says nothing beyond sign frequencies, and on Linear B the same measure points at Spanish.

## C7. No shared vocabulary

Ran: `tools/lang_match.py` on la and lb-cut:1 to 4; `tools/adversary/b2_c567.py --part plant` with donors hebrew, akkadian, nelex:arb, nelex:heb, hittite, nelex:ell.

- Reproduced: best lexical z +3.12 (nelex:lbe, 10 against 3.58).
- Lexical z of the donor after planting, donors in the order hebrew, akkadian, nelex:arb, nelex:heb, hittite, nelex:ell.

| Planted forms | 5% | 10% | 20% | 40% |
|---|---|---|---|---|
| among the 800 forms the test sees | +10.5, +7.0, +6.5, +7.4, +4.0, +7.7 | +15.3, +13.0, +9.1, +14.7, +8.4, +12.2 | +23.0, +19.7, +13.4, +19.6, +16.5, +18.4 | +32.1, +31.1, +19.9, +31.6, +28.2, +29.5 |
| from the rest of the same list | +1.3, +1.4, +1.0, +0.8, +0.1, +1.0 | +1.7, +1.2, +1.2, +0.7, -0.2, +1.3 | +1.0, +1.2, +1.9, +1.1, -0.1, +2.1 | +3.5, +1.7, +1.6, +1.3, +1.2, +2.4 |

  In the last cell nelex:arb and nelex:heb ran out of forms at 32% and 27%.
- The test finds a language only when the corpus words are among the 800 sampled forms: rank 1 at 5% for every donor, hittite below the threshold of 6 until 10%. With words of the same language from outside the sample, 40% of the corpus gives +1.2 to +3.5, the same as the real result.
- Known answer: on Linear B cuts 1 to 4 nelex:ell scores +2.26 (rank 5), +1.64 (rank 11), +3.67 (rank 3), +2.90 (rank 1). greek-substrate-words: -0.05, +1.63, +0.19, +2.55. The top lexicon is nelex:ita, nelex:kpv, hattic (+5.13), nelex:ell. Greek never reaches 6.
- The exact section gives robust z of +5.0 to +8.8 to wrong lists in Linear B (nelex:pbu three times, nelex:ron once). The +7.16 of nelex:lbe for Linear A is in that range.

Verdict: broken as worded. What the output supports is that no 800-form sample contains 5% or more of the Linear A word types. It does not support "no lexicon shares vocabulary": the test does not recover Greek from Linear B at Linear A size.

## Scripts

All under `tools/adversary/`, run as `.venv/bin/python -I tools/adversary/<script> ...` from the repo root.

- `b2_c12.py --part c1|c2`
- `b2_c34.py --part c3|c4 --nelex FORMS --kaphtor DIR [--seed N]`
- `b2_c567.py --part plant|spell|profile --nelex FORMS --kaphtor DIR [--donor NAME ...] [--plant-conv lb echo]`
- `b2_extra.py --part digraph|profile-h|roots-g|roots-hd --nelex FORMS --kaphtor DIR`
- `b2_heb.py --nelex FORMS --kaphtor DIR`

# Linear A: verdict after the first full pass

24 December 2026. Based on the open four fifths of the corpus: 1,391 records, 810 clean words of two or more signs, 584 different words. 52 hypothesis files were written: 46 tests, each registered and pushed before it ran, and 6 leads registered for text that nobody has looked at. Six adversary passes then tried to break every result that mattered, and a statistician fixed the status of each claim in the ledger (`ledger/ledger.md`). At the end the surviving claims were scored once on the locked fifth of the corpus, 328 records that no script and no agent had read (see The test on the locked fifth). The ledger now holds 2 claims as Solid, 10 as Probable, 13 as Open and 27 as Dead. The words Solid, Probable, Open and Dead below are the ledger's.

## The short answer

Linear A is not deciphered here. No word is translated, no grammar is shown, and no language is identified or excluded. I can make no further progress with the texts and the comparison material that exist, and the pass gives measured reasons why: for each main question there is a control on a solved script that shows what the method would have seen, and what it cannot see.

What the pass does establish is small and mostly known to scholars already. Its value is that each item now has a chance level and has survived an attempt to break it.

- One word, KU-RO, is the last word of the accounts of Haghia Triada. Found on signs without names.
- The recurring words on the stone vessels stand in one order, on inscriptions set aside before the order was defined.
- Three signs, RE, TE and NE, prefer the end of words. A stands at the start, as a plain vowel sign does.
- Ten Linear A words recur sign for sign in Linear B, more than nonsense gives. Two are the Cretan place names Phaistos and Setoia.
- The west, north centre and east of Crete share a stock of spellings with the south.
- Two popular kinds of argument do not work. Matching sign pairs "2 standard deviations above chance" is passed by a third to a half of unrelated languages. Matching Semitic roots "above chance" is passed by 87 of 120 word lists of any language.

Everything else is either an open lead or dead. That includes the best known result of all: six of the numbers after KU-RO are exact sums of the entries above, far beyond chance, but the method that counts them failed on solved accounts, so by the project's own rule it stays Open.

The last step was a test on text that nobody had looked at, a fifth of the corpus locked away before the work began. Of 20 tests, 11 held, 1 failed and 8 had too little text to say. What held: the places of the signs A, RE, TE and NE in words, the sums after KU-RO, the words shared with Linear B, and the stems that words share. What failed: a set of five endings, which is now dead. Nothing rose in status. For the established claims a pass confirms and no more, and none of the nine open leads passed after the correction for nine tests.

The same methods, run on Linear B cut down to the size of Linear A, find recurring endings, Linear B's spelling habits and the consonant row of one sign in three. On Linear A they find nothing comparable. The limit is not only the size of the corpus. It is the lack of anything to compare it with: no bilingual, and no word list of a close relative.

## The test on the locked fifth

Before any analysis a fifth of the documents was set aside by a hash of the document id: 328 records, among them the ivory sceptre of Knossos. No script and no agent read them. On 24 December 2026 they were scored once.

- **How.** One script, `tools/score_locked.py`, with 20 tests for the 19 claims that the locked texts can bear on. Each test, its pass line, and what a pass or a miss does to the status of the claim were written down and pushed before the texts were built (`locked/scoring.md`). The adversary and the statistician reviewed the plan twice. It was changed where they found faults: the chance level of one lead was too generous, one test could have stopped the run, and one counted repeats of the same compound as independent cases.
- **What was seen.** Counts and chances only (`ledger/reports/locked-score.txt`). The script prints no word and no text, and no agent has opened the file. The locked fifth can therefore still serve a new registered test.
- **How much text.** 218 clean words of two or more signs, 178 different words, 131 of them not in the open part. That is little, and it was known to be little: on parts of the open split of the same size many tests gave no answer more often than a pass. So each test has three answers: held, failed, or too little text to say.

**Held: 11 tests.** A new word is a word of the locked fifth that the open part does not have.

| Claim | On the locked fifth | Expected by chance | Chance |
|---|---|---|---|
| A stands first in the word | 10 of the 11 new words that hold A | 3.1 | 0.00002 |
| RE and TE stand last | 11 of the 15 new words that hold them | 4.9 | 0.0009 |
| Signs with the vowel E stand last | 21 of 32 | 11.2 | 0.0002 |
| NE, RE and TE stand last | 13 of 18 | 6.0 | 0.0005 |
| The number after KU-RO is the sum of the entries above | 2 of the 4 totals that can be checked | 0.08 | 0.0015 |
| The same by the second audit (whole document, goods columns allowed) | 2 of 5 | 0.06 | 0.0005 |
| New words that are Linear B words, sign for sign | 3 of 93 | 0.4 | 0.008 |
| New words share a stem with another word | 31 pairs | 19.3 | 0.007 |
| New words with a Linear B twin that differs in the last vowel | 7 of 90 | 3.2 | 0.02 |
| I and U stand first in new words | 10 of 19 uses | 5.8 | 0.034 |
| I and TE, written alone, stand before a goods sign | 3 of 9 uses | 0.9 | 0.045 |

- Rows two to four share words and are one finding counted three ways. The two KU-RO rows draw on the same totals.
- The first eight rows belong to claims that were established before, or that are held at Open by a rule that this score cannot lift. Their chances are not corrected for the number of tests. Six of the eight are below 0.0045, the line for eleven tests at once; the Linear B words and the shared stems are not.
- The last three rows are open leads. Corrected for the nine lead tests they stand at 0.18, 0.27 and 0.31, so none is confirmed. For I and TE there is a second doubt: against the other words of their own texts the chance is 0.125.

**Failed: 1 test.** The closed set of endings. Twelve new stems take two or more endings, and not one pair of their endings lies inside the set RA, RE, RO, TE, TI, where chance gives 0.4. The lead said that unseen text would show the set again. It did not, and the lead is dead. (H0043)

**Too little text: 8 tests.**

| Claim | On the locked fifth |
|---|---|
| KU-RO is the last word of its text | 2 of 3 texts where chance gives 0.44 (chance 0.052). A hair over the line, and under 8 texts a miss does not count |
| The formula words keep their order | 2 pairs of slots, both in order |
| Totals that miss by one | none of 5 |
| Compound fractions keep their sign order | all 6 pairs in the order of the open part, but they are three kinds of pair, and three cannot go below a chance of 0.125 |
| SA-RA2 stands before a goods sign | 3 of 3 uses where its texts give 1.5 (chance 0.125) |
| A W sign follows a U sign | 4 W signs, 1 of them after a U sign |
| KI-RO and KI stand before a difference | 1 entry that can be checked |
| D signs for T signs outside Haghia Triada | 1 match among 47 new words where nonsense gives 0.09 (chance 0.09) |

What this changes:

- One status. The closed set of endings goes from Open to Dead.
- It removes one way of being wrong. The claims about sign positions, the sums after KU-RO, the shared words and the shared stems hold on text that this project had never looked at, so the tests were not fitted to the open part. It does not remove the other way: the scholars who first proposed the total word, the final signs and the shared names had the whole corpus, the locked fifth included.
- The sums after KU-RO stay Open although the arithmetic held again. What keeps them there is the control that failed on solved accounts, and more Linear A cannot repair a control.
- The locked fifth is now spent for these 20 tests. It cannot confirm them a second time.

## Where each layer stands

| Layer | Question | Answer |
|---|---|---|
| Sound values | Can the signs be read aloud? | Only by borrowing the values of Linear B, and Linear A alone cannot prove them. In their favour: the shared words, the sign A at the word start, and pairs of words that differ within one consonant row (open). Signs without a Linear B twin stay unread, and the method that should place them cannot. |
| Accounting | Is the bookkeeping understood? | The closing word at one site, yes, and six of its numbers are sums. Signs written alone stand before numbers as often as the goods signs do. A deficit word and the fraction values are not shown. |
| Words | Is any word translated? | No. KU-RO stands where a total stands, which is a function and not a translation. PA-I-TO and SE-TO-I-JA are spelled as two Linear B place names. |
| Grammar | Are there endings or paradigms? | Three signs prefer the word end, and words share stems. No pair of endings repeats on two stems, where Linear B at the same size almost always shows one. |
| Language | Which language is it? | Unknown. The tests built here can neither name a language nor exclude one. |

## Solid

Shown by the texts, survived the adversary, and the method has a control that tells signal from nonsense.

1. **KU-RO is the last word of the accounts it stands in.** On signs without names, one word is the last word of 15 of its 21 texts where chance gives 4.3 (chance of any word doing this: 1 in 20,000 or less). The same test on Linear B finds the Greek closing words. 20 of the 21 texts are from Haghia Triada, so this is a fact about one archive. (H0028) On the locked fifth: 2 of 3 texts, too few to say.
2. **The "2 standard deviations" rule cannot show that two texts are in one language.** Davis 2026 calls two texts the same language when their sign pairs overlap 2 standard deviations above a random relabelling. Against the Linear A benchmark 36 to 40 percent of 116 word lists of unrelated languages pass that rule (32 to 47 percent over reruns), and against a Linear B benchmark 39 to 73 percent. The book's conclusions for the Phaistos Disc, Cretan Hieroglyphic and Cypro-Minoan rest on this rule and should not be taken as shown. (H0027)

## Probable

Passes, but on one line of evidence, with a thin margin, or after the adversary removed part of it.

3. **The recurring words on the stone vessels stand in one order.** Five word slots were defined on one half of the data. On the other half all 16 testable pairs of slots stand in that order (p 0.0002), and 37 of 37 over both halves. Slots picked by a rule, not by hand, give the same 16 of 16. One long inscription gives 10 of the 16 pairs; without it the result is 6 of 6 and p 0.02. The words: A-TA-I-*301-WA-JA, JA-SA-SA-RA-ME, U-NA-KA-NA-SI, I-PI-NA-MA, SI-RU-TE, each with variants. The locked fifth has two pairs of slots, both in order: too few to say.
   - The control: on Linear B the same test, with the order learned from about as few pairs as Linear A offers, finds the order of the land-tenure formula in 80 to 93 percent of samples of this size, and in 2 to 6 percent when the words are shuffled.
   - What the control cannot do: nearly any set of recurring words passes it. The six most frequent words pass in 13 of 13 testable Linear B series outside the group that holds the formula (inside that group one series fails and one is borderline), 31 of 36 random sets of frequent words pass, and so do cuneiform accounts (8 of 9 draws). It also fails when whole tablets, not entries, are the unit. So the test shows that these words keep a customary order and no more. That they form a religious formula is the reading of the scholars; what they say is unknown.
   - A judgement to know about: the protocol asks that a method come back empty on a decoy language. The statistician lifted the cap because a test of word order must find order in any real text, and wrote that rule into the ledger. Read to the letter, the protocol would keep this item at Open. (H0024, with controls H0050 and H0051)
4. **Three signs close words: RE, TE, NE.** The vowel E stands in final position twice as often as chance (98 against 51). I had counted this three times, as affix signs, as late E and O, and as final N, R, S, T; the adversary showed it is one finding. O does not take part and the S signs do not. RE and TE are two of the four final signs of Davis 2026; NE is as strong and is not on his list; his RO and TI rank seventh and twelfth. These are positions, not proven suffixes. (H0005, H0006, H0007) On the locked fifth all three counts held on new words: RE and TE last in 11 of 15, signs with E last in 21 of 32, NE, RE and TE last in 13 of 18 (chance 0.0009 or less).
5. **A stands at the start of words.** 84 of its 95 uses are in first position, first of 45 signs. This is what a plain vowel sign does in a syllabary, and the Linear B sign does the same, so it supports that one borrowed value and says nothing about a prefix. (H0005; the count is from the run of H0045) On the locked fifth: first in 10 of the 11 new words that hold it (chance 0.00002).
6. **Linear A words recur in Linear B more often than nonsense words do.** Ten words of three or more signs are identical in the two scripts; the hardest nonsense baselines give 2 to 3.5 (p 0.0015 to 0.0025, which does not survive the correction for all tests of this pass). Two are place names of Crete in Linear B (PA-I-TO, SE-TO-I-JA). KU-MI-NA is spelled exactly like the cumin of a Mycenae tablet. Which of the others are more than accident the test cannot say. (H0010) On the locked fifth: 3 of 93 new words are Linear B words where nonsense gives 0.4 (chance 0.008). Which three is not known, because the texts stay unread.
7. **Three regions share a stock of spellings with the south.** Sign pairs of the west, the north centre and the east recur in the Haghia Triada and Phaistos material above every one of 116 word lists of other languages written with the same sign values. The east centre has too little text (47 pairs) and falls. This is the part of Davis's regional result that survives a fair baseline; the claim as I registered it is dead. It shows shared spelling habits and words; one language is the simplest reading and not the only one. (H0026)
8. **A match with Semitic roots "above chance" is evidence of nothing.** 87 of 120 word lists of any language match Linear A words above the same baseline, and the Semitic lists rank 19th to 102nd. The same statistic also fails to notice a corpus that is 40 percent Hebrew or Akkadian, so it cannot speak against Semitic either. (H0023)
9. **Words share their beginnings and endings with other words.** Words that differ only in the last sign, or are another word plus one sign: 77 cases where the positions of the signs give 49 (p 0.0004), and 63 against 37.5 at the front. Linear B cut to size shows the same and redealt signs do not. This is not proof of suffixes or prefixes: 72 of 93 ordinary dictionary lists pass the same test, the excess is absent among words used once (where Linear B has a strong one), and once its eight free choices are counted it does not survive the correction. Specific to Linear A are 11 and 8 pairs with a shared stem of three or more signs where chance gives one. (H0039) On the locked fifth the new words add 31 pairs at the end of the word where nonsense gives 19 (chance 0.007).
10. **A word for "all" that sounds like KU-RO is rare among the world's languages.** 24 of 1,402 languages outside Afro-Asiatic (1.7 percent) have a word for "all" with the consonants k and r or l. This is a fact about languages and not about Linear A; what it means for the Semitic comparison is under Open. (H0038)

## Open

Not shown. Either the evidence is thin, or the method has no control on a solved script.

- **KU-RO stands before sums.** Six of its 26 numbers are the exact sum of the entries above (chance of any word doing this: 0.0008), all at Haghia Triada, and the adversary's harder baselines agree. By the project's own rule this stays Open, because the method failed its known-answer control twice: it does not recover the total word of Sumerian accounts (0 of 40 samples, and it certifies date words and a word for sheep instead) or of Linear B (where few tablets sum their own entries). The arithmetic shows that the number after KU-RO is a sum. It does not show what the word means. Together with point 1 the plain reading is still "the word that introduces the total". (H0001, H0013, H0035) On the locked fifth 2 of the 4 totals that can be checked are exact sums again, where chance gives 0.08 (chance 0.0015). The status does not move: what holds it at Open is the failed control, not a lack of text.
- **A word for a deficit.** As registered, no second word has an arithmetic function (432 tests). The adversary then counted the single sign KI together with KI-RO: the number after them is the difference of the two numbers above in 4 of 13 documents (chance 0.015 to 0.05, found after the fact). Registered as a lead for unseen text. (H0016, H0047) The locked fifth has one entry that can be checked: no answer.
- **Signs written alone behave like goods signs.** A sign standing alone is followed by a number in 68 percent of its places. The signs that the transcription calls goods signs are in 71 percent, longer words in 49. My test had singled out NI, *304 and KA, but the adversary showed that it compared single signs with whole words: among the single signs themselves none stands out before a number, and KA rests on one tablet. So this is a fact about the class, and partly about how the transcription sorts signs into words and goods signs. A lead came out of the review: two single signs, I and TE, stand before goods signs instead (6 of 7 and 6 of 16 uses, where single signs do so in 8 percent of places). The comparison is across texts; inside their own texts the two do not stand out (p 0.17 and 0.54), so this may be a property of the tablets they stand on. Registered for unseen text. (H0049, H0052, H0053) On the locked fifth I and TE stand before a goods sign in 3 of 9 uses where single signs give 0.9 (chance 0.045, and 0.31 after the correction for nine leads), but against the other words of their own texts the chance is 0.125. The lead passed as registered and the doubt stands.
- **SA-RA2 stands before goods signs.** 12 of its 14 uses, where its texts give 8 (chance 0.011), before grain, cyperus and oil alike, so it is a term of the account and not the name of one product. With the heading of each text held in place the chance is 0.06 to 0.11. One site. (H0042) On the locked fifth: 3 of 3 uses, too few to say (chance 0.125).
- **The consonant rows of the grid.** Words that differ in one sign differ within one consonant row more often than chance: 77 pairs against 49 (p 0.001 to 0.005 under fair baselines), mostly two-sign words. The vowel columns show nothing. What I had registered as the main statistic was broken by the adversary. (H0002)
- **I and U as vowel signs.** U stands first in 19 of 32 uses and I in 31 of 62, second and seventh of 45 signs, where their Linear B twins do not. The registered test failed its bar (p 0.056) because the rare sign E was part of it. Lead for unseen text. (H0045, H0048) On the locked fifth: first in 10 of 19 uses in new words where 5.8 is expected (chance 0.034, and 0.27 after the correction for nine leads). It passed alone and not after the correction.
- **A W sign after a U sign.** Linear A does not write a J sign after an I sign as Linear B does (9 cases, chance 13 to 14; Linear B passes in 30 of 30 cuts). For W after U my test was blind; a fair count gives 6 of 13 against a base of 18 percent (p 0.02, found after the fact). Lead for unseen text. (H0004, H0044) The locked fifth has 4 W signs in new words, one of them after a U sign: too few to say.
- **Names taken over with a changed final vowel.** 16 Linear A words have a Linear B twin that differs only in the last vowel, where redealing the final signs gives 9 (p 0.011, which does not survive the correction). Dictionaries of other languages give 8 to 15 such twins, and the first vowel shows the same excess as the last, so nothing points at names or at endings. Nearly all the pairs are three-sign words. Two sharper forms of the idea are dead: the first test of the twins, and the consonant changes of Davis (see Dead). (H0033) On the locked fifth: 7 new words have such a twin where redealing gives 3.2 (chance 0.02, and 0.18 after the correction for nine leads). It passed alone and not after the correction.
- **D signs for T signs outside Haghia Triada.** The one thing the last adversary pass could not remove. Away from Haghia Triada the five consonant changes of Davis give 17 exact matches with Linear B words where nonsense gives 7 (p 0.001); at Haghia Triada they give 6 where nonsense gives 7. Nine of the 17 are a D sign exchanged with a T sign (nonsense: 3). Linear B cut to the same size, 106 dictionaries of other languages and words with their sign order destroyed do not reach this. But the adversary found it after looking, on one of six cuts of the data, and 12 of the 17 matches are two-sign words. Registered for unseen text as a test of the D and T exchange; the locked fifth is too small to kill it and can only confirm it. (H0054) On the locked fifth: 1 match among 47 new words where nonsense gives 0.09 (chance 0.09). Not a pass, and too little text to kill it, as expected.
- **A and JA at the start of words.** A-SA-SA-RA beside JA-SA-SA-RA, A-TA-I-*301-WA-JA beside JA-TA-I-*301-U-JA. It is the commonest initial alternation in the half of the data that was set aside, but it lives on formula words already known and gave one new pair of equal words. The registered test failed. (H0025)
- **KU-RO and Semitic kull, "all".** The fit is rare (point 10), so it is not the cheap coincidence I had registered it to be, and that claim of mine is dead. But about thirty languages have been tried against Linear A, and the chance that at least one of thirty offers such a word is 0.4 to 0.9 depending on how strictly the fit is defined. Under the spelling rules of Linear B a word kull would be written KU, not KU-RO. One word cannot carry a language. (H0034, H0038)
- **How it sounds.** Linear A has many A, I, U and almost no O. Of 118 spelled word lists a Hittite list is nearest in every resampling. This is a statement about sign frequencies only: the Linear A signs in random order are as near, and for Linear B the same measure points at Spanish before Greek. (H0022)
- **Totals that miss by one**, for example 110 where the entries give 111. Two cases, above chance only before correction. (H0014) None among the 5 totals of the locked fifth.
- **Fraction signs.** Inside a compound fraction two signs keep one order in 46 of 47 cases, but only five compounds are written more than once, so this is weak. The larger value stands first in 7 of 10 compounds (p 0.17). (H0040) On the locked fifth all 6 pairs stand in the order of the open part, but they are three kinds of pair, too few to say. Counted pair by pair, as the hypothesis was first registered, the chance is 0.016, and 0.14 after the correction for nine leads: open either way.

## Dead

Registered, tested, and failed its own kill condition or was broken by the adversary.

| Claim | Result | Id |
|---|---|---|
| Minimal pairs confirm rows and columns of the grid together | broken: nonsense text passes in 57 to 89 percent of runs; only the consonant rows are left (Open) | H0002 |
| Neighbouring signs share a vowel (a trace of cluster spelling) | broken: an effect of sign frequency, 262 against 258 to 261 in nonsense | H0003 |
| Linear A writes a J sign after I as Linear B does | 9 cases against 13 to 14; the W half is open | H0004 |
| TE attaches to stems as a suffix | TE is not among the signs that attach | H0008 |
| Endings alternate in pairs, as in a paradigm | 29 stems with two or more endings, no pair on two stems; Linear B shows one in 38 of 40 cuts | H0009 |
| Five endings (RA, RE, RO, TE, TI) alternate with each other, a lead found after looking on six stems | failed on the locked fifth: 12 new stems with two or more endings and no pair inside the set, where chance gives 0.4 | H0043 |
| Shared words sit at Knossos more than on the mainland | 6 against 4, no power | H0011 |
| Linear A final U becomes Linear B O | 2 cases | H0012 |
| Grand totals add up the totals | none where chance gives 3 | H0015 |
| A second accounting word can be shown by arithmetic | none as registered; see the KI-RO lead | H0016 |
| The sums fix the fraction values | 3 of 8 sums carry information and two of them disagree | H0017 |
| Linear A shares vocabulary with a tested language | best of 118 lists z +3.1, bar 6; the test also misses Greek in Linear B, so this is no evidence of absence | H0021 |
| The registered test of an A and JA alternation | failed; see Open | H0025 |
| All four regions match the south, and none matches Linear B | the east centre fails, and two regions pass the 2 SD rule against Pylos | H0026 |
| The vessel names are Semitic vessel words | no excess; words for tools and weapons match as well; the test would have seen four true matches of six | H0029 |
| Linear B place names recur with a changed final vowel | 0 of 21 | H0030 |
| Final-vowel twins beat a relabelling and a reordering of signs | so do decoy and nonsense lists, in 36 to 81 percent of draws; the weaker excess over redealt final signs is Open | H0031 |
| Words with a Linear B match stand in a special context | no difference | H0032 |
| The fit of KU-RO with a word for "all" is common across languages | false: about 1 language in 60 | H0034 |
| The total-word method recovers the total word of solved scripts | 0 of 40 samples of Sumerian accounts, not in Linear B | H0035 |
| First formula control (whole tablet as unit, order learned from mean position) | 25 percent of samples, 80 predicted | H0036 |
| Second formula control (entry as unit, same learner) | 55 percent, 70 predicted; 18 to 96 percent over other splits, so the number measured the learner | H0037 |
| Signs are doubled inside words more than chance | 29 against 28.6 | H0041 |
| E, I, O and U stand at the word start as a set | p 0.056; I and U are a lead | H0045 |
| The consonant changes of Davis (T to D, D to R, D to T, D to S, Z to K) link more Linear A words to Linear B words | broken: the 21 matches are 17 words; with spelling variants of one word counted once the count is 16 against 12.4 (p 0.18), and neither half of the data passes. What is left outside Haghia Triada is a lead (Open) | H0046 |
| NI, *304 and KA each have a place of their own before numbers | the test compared single signs with whole words; among single signs none stands out. What holds for the class is Open | H0049 |
| At this size the single-sign test finds the known Linear B adjuncts and only them | it finds four of them in every draw, but also two signs that were not on the list | H0052 |

## Cannot be determined from this corpus

Each line rests on a control that shows what the method can do on a solved script.

- **The values of the unread signs.** A sign's consonant row can be guessed from the signs it shares words with for one sign in three on Linear B at this size and for one in six on Linear A, which shuffled text matches in 6 of 20 runs. For signs as rare as *301, *118 or *306 the method is right 13 to 18 percent of the time even in Linear B. No value is proposed for any unread sign. (H0020)
- **The language.** The vocabulary test reacts only when the very words of the texts stand in the word list. It finds Greek in Linear B from a list drawn up from the tablets, and it finds close dialects. It does not find Greek from a Modern Greek list at any size of text, and it does not notice a corpus made 40 percent of Hebrew or Akkadian words that are missing from the sample it holds. Tablets full of names are the worst case for it. So the null result for Linear A excludes no language, tested or not.
- **Grammar.** Linear B cut to the same size shows a recurring pair of endings in 38 of 40 cuts and its own spelling of glides in 30 of 30. Linear A shows neither. Either the language marks grammar differently, or the lists of names that fill the tablets carry little of it. The data cannot tell these apart. Linear A is also the less repetitive text: 59 percent of its words occur once (Linear B cuts: 48 to 57), its words are shorter (3.0 signs against 3.2 to 3.4) and spread over nearly twice as many documents.
- **The fractions.** Eight sums with fractions can be checked. Four cannot close under any values, one closes under all, and of the three that carry information two disagree about the commonest sign. A solver given nine to twelve accounts with clean sums recovers planted values in three runs of four, so new tablets would settle this.
- **What the formula says, and the meaning of any word.** A fixed order and a place in an account are functions. Nothing here turns a function into a meaning.

## What more text would and would not give

The same methods on Linear B at different sizes (adversary's rerun, ten cuts for the signs).

| Clean words of text | Consonant rows recovered (chance 0.06) | Modern Greek list, z (bar 6) | 3,300 words of ancient Greek, z | List drawn up from the tablets, z |
|---|---|---|---|---|
| 400 | 0.27 | +1.4 to +2.2 | | +13 to +17 |
| 810, the size of Linear A | 0.31 | +0.1 to +3.8 | +2.4 to +3.8 | +17 |
| 1,600 | 0.35 | +0.5 to +3.5 | +2.9 to +4.4 | +20 to +21 |
| 3,200 | 0.41 | +1.7 to +4.1 | +4.5 to +5.9 | +24 to +25 |
| 6,400 | 0.41 | +2.3 to +4.3 | +6.1 to +6.6 | +28 |
| all 9,904 | 0.39 | +2.9 to +4.9 | +7.0 | |

- **Sign values:** the method stops at four signs in ten however much text it gets. More text of the same kind would not read the unread signs.
- **Language:** a descendant three thousand years younger is never recognised. A list of 3,300 words of the same language a few centuries younger is recognised once the text is eight times the size of Linear A. A list of the very words is recognised at once. So more Linear A would help only together with a word list of the language or of a close relative, and nobody has one.

## What would change this verdict

1. A bilingual, or a long connected text, would outweigh everything here.
2. A word list of a close relative of the language, of the right period. The test is built and calibrated; it needs the list and more text.
3. New tablets with totals and fractions. A dozen clean sums would fix the fraction signs and test the deficit word.
4. More inscribed stone vessels. The formula is the one place where grammar may show.
5. More unseen text for the leads that passed alone on the locked fifth (the final-vowel twins, I and U at the word start, I and TE before goods signs) and for the tests that had too little of it (SA-RA2, the fraction order, D for T, the deficit word). The locked fifth is spent for the 20 tests that were run on it. It can serve a new registered test, not a second look at an old one.
6. A check of the readings by a specialist. Everything here uses one transcription, with a second as a cross check.

## How the work was checked

- **Adversary, six passes** (`ledger/reports/adversary-batch1.md` to `adversary-batch6.md`, scripts in `tools/adversary/`). Each got the claim and the script, never my reasoning. Of 32 claims put to it, 11 stood, 17 lost a part and 4 were broken. The larger corrections:
  - The grid test and the vowel test were artefacts of sign frequency (batch 1). Three "findings" about endings were one.
  - "Each region" was false for the east centre, and "no shared vocabulary" claimed more than the test can show (batch 2).
  - "More text would not be enough" was true of the Modern Greek list only, and my glide test could not see half of what it tested (batch 3).
  - The final-vowel twins and the fraction order rested on baselines that decoys pass. The search for a second accounting word had left out the single signs (batch 4).
  - My figure for the KU-RO and kull fit depended on one rule; my word families are a property of any word list; my formula control failed because of how it learned the order (batch 5).
  - My single-sign test compared single signs with whole words, so it found the class and not the sign; the repaired formula control is passed by nearly any recurring words; my count of consonant changes took spelling variants of one word as separate matches (batch 6).
- **The locked fifth** (`locked/scoring.md`, `ledger/reports/locked-score.txt`). One script, registered and pushed before the locked texts were built. A seventh adversary pass and the statistician reviewed the plan and the script twice before the run (`ledger/reports/adversary-batch7.md`, `ledger/reports/statistician-locked-plan.md`). The adversary showed that the registered test of one lead (I and TE) passes in one part in ten when its claim is false, that the test of another could stop the run exactly where the lead holds best, and that my sizes for a miss did not follow my own rule. The statistician showed that the fraction test counted repeats of one compound as independent. All of it was repaired before the run, the branch of the script that reads the locked file was tried on a stand-in, and the run was made once.
- **Faults it found in my scripts**, all recorded in the reports: a label permutation that ignored sign frequency; two transliteration rules (Hebrew ch, Hittite h); a family-wise p with a floor that ignored the number of tests; a redeal that silently stopped after 50 tries on large corpora; a fraction reader that took a composite sign for one sign; an order learner that was unstable; a cuneiform reader that took editorial comments for words; a match count that took a word and its variants as separate hits. Each is fixed or noted, and where a fix could move a result the test was rerun. The status of each affected claim follows the corrected number.
- **Accountant** (`ledger/reports/accounting.md`): audited every total. 31 uses of the total word in 23 documents: 4 exact, 1 exact by column, 2 off by one, 2 off by a fraction, 9 damaged, 7 that do not add up.
- **Librarian** (`ledger/reports/librarian.md`): most structural results are in the literature (the total word, the formula order, final RE and TE, the A and JA alternation, no paradigms). It found no published version of: the blind recovery of the closing word, a test for glide spelling, a chance level for the shared words, decoy-language tests of the Semitic match and of vocabulary, and the false match rate of the 2 SD rule. Its search was limited and mostly in English, so "not found" is weaker than "new".
- **Name catalogue** (`ledger/reports/names.md`): the ten exact and sixteen near matches with Linear B, with the kind of evidence for each.
- **Statistician, three passes**: wrote the ledger, with the correction for all 46 tests of the pass (a result passes at p below 0.0011) and for the free choices of each test. It also reran a sample of the tests from the recorded commands.

## The 50 published hypotheses

The starting prior was the 50 hypotheses of Davis 2026 (`priors/davis-2026.yaml`).

| Group | What this pass can say |
|---|---|
| D01 to D14, D16, D17, D20, D21: the sounds of Minoan, argued from how Linear B and Greek spell Minoan names | Not testable from the corpora held. The one test tried, the consonant changes of D03, D05, D06, D10 and D11 between the scripts, found nothing beyond chance on the whole word list (H0046, dead). What is left outside Haghia Triada, mostly D for T, is a lead (H0054) |
| D15: J and W wrote glides | No J after I as in Linear B; W after U is a lead (H0004, H0044) |
| D18: labialised and palatalised series | Not tested |
| D19: E and O arose late and pile up at the word end | Only E, and only in the last position (H0006) |
| D22: N, R, S, T and E, O carry the grammar | The signs RE, TE, NE do stand at the word end; S and O do not (H0007) |
| D23: six affix signs | A, RE and TE come out on top without names; RO and TI rank seventh and twelfth; I is a lead. A at the start is a property of the script, not a prefix (H0005, H0045) |
| D24: final TE is a suffix of origin | TE is not shown to attach to stems (H0008) |
| D25: verb, subject, object | Not testable. The formula words have a fixed order and the first slot carries the A and JA alternation (H0024, H0025) |
| D26: three ways to spell a consonant cluster | No trace: neighbouring signs do not share a vowel beyond chance (H0003) |
| D27 to D31: one language all over Crete, and not Greek | Three of four regions share spellings with the south above every decoy; two regions also pass his rule against Pylos; the rule itself is unsound (H0026, H0027) |
| D32 to D50: Phaistos Disc, Cretan Hieroglyphic, Cypro-Minoan, Eteocypriot | Not tested: the corpora and the sign equivalences are not held. All rest on the 2 SD rule of H0027 |

## Limits of this pass

- **The locked fifth is small, and it is now used.** 218 clean words. Eight of the 20 tests had too little text to give an answer, among them the Solid claim about KU-RO (2 of 3 texts). The passes of the established claims are not corrected for the number of tests: six of the eight are below the line for eleven tests at once, and the Linear B words and the shared stems are not. The texts were scored by script and stay unread, so nobody has checked by eye what the script counted.
- **Little here is out of sample in the strict sense.** The total word, the grid, the endings, the formula and the shared names were all proposed by scholars who had the whole corpus. A pass here is a reproduction with a stated chance level, not a confirmation on new material. The locked fifth changes this only in part: it shows that the tests were not fitted to the open part, but the scholars who made the proposals had those texts too.
- **Several tests were made after looking.** Where a registration says so (H0042, H0045, the six leads), the result is a check of something seen and not a discovery.
- **Seventeen of the 52 files were not put to an adversary** (the ledger lists them). All are dead, open or leads; nothing above Open is unreviewed. For eight of the seventeen, the six leads and the two audits of the KU-RO totals, the seventh pass reviewed the test that was run on the locked fifth.
- **One status rests on a judgement.** The formula order (point 3) is Probable under a rule the statistician wrote down in this pass; by the letter of the protocol it would be Open.
- **One exposure to record.** The agent that searched the literature saw passages of a book kept locally that quote inscriptions, possibly including locked ones. It was used for nothing else, and nothing from it entered any test.
- **The corpus is one transcription** with a flag where a second one agrees. Disagreements between editions were not audited. Damaged words are left out of most tests. Which lone signs count as words and which as goods signs is the transcription's choice, and one result (single signs) turned out to depend on it.
- **The word lists are uneven.** The 107 living languages come from one uniform database. The ancient lists are transliterations of varying quality, and Hurrian (129 forms) and Hattic (299) are too small to carry a test.
- **One solved script is the only control.** A second one was looked for: the Cypriot syllabary set held locally has 273 clean Greek words, too few. Sumerian accounts served for the arithmetic and as a decoy for the formula test.
- **One test was built and dropped.** A test of whether the last sign of a word goes with what follows it (`tools/ending_role.py`) had no power on Linear B at this size, so it was never run on Linear A.
- **Two inputs came from a model's memory** and need checking against the books: the list of Linear B place names of Crete, and the split of sites into regions (five site names in it match nothing in the data).
- **No specialist has seen any of this.**

## Reproduce

```sh
tools/fetch_sources.sh
.venv/bin/python -I tools/build_corpus.py <kaphtor corpus.json> <lineara.xyz LinearAInscriptions.js> sources/controls/damos/damos-corpus.json
.venv/bin/python -I tools/build_cdli.py sources/controls/cdli/cdliatf_unblocked.atf      # control for H0035
.venv/bin/python -I tools/acct_totals.py --corpus la@anon          # H0001
.venv/bin/python -I tools/word_roles.py --corpus la@anon           # H0028
.venv/bin/python -I tools/word_before.py --corpus la@anon          # H0042; with --min-len 1 --max-len 1: H0049
.venv/bin/python -I tools/word_before.py --corpus lb-single:336:1 --min-len 1 --max-len 1 --perms 5000   # H0052
.venv/bin/python -I tools/grid_test.py --corpus la                 # H0002 to H0004
.venv/bin/python -I tools/affix_stats.py --corpus la               # H0005 to H0009
.venv/bin/python -I tools/vowel_signs.py --corpus la               # H0045
.venv/bin/python -I tools/stem_share.py --corpus la                # H0039, H0041
.venv/bin/python -I tools/name_match.py --corpus la                # H0010 to H0012
.venv/bin/python -I tools/series_shift.py --corpus la              # H0046
.venv/bin/python -I tools/sign_predict.py --corpus la              # H0020
.venv/bin/python -I tools/formula.py --corpus la-confirm           # H0024
.venv/bin/python -I tools/formula_control.py --unit entry --learner pairwise --perms 1000 --salt formula-control-v13:                    # H0050
.venv/bin/python -I tools/formula_control.py --unit entry --learner pairwise --perms 1000 --learn-pairs 21 --salt formula-control-v25:   # H0051
.venv/bin/python -I tools/lang_match.py --corpus la --nelex <forms.csv> --kaphtor <data dir>   # H0021 to H0023
.venv/bin/python -I tools/syllabotactic.py --mode la --nelex <forms.csv> --kaphtor <data dir>  # H0026, H0027
.venv/bin/python -I tools/total_etym_asjp.py --asjp-dir sources/lexica/asjp                    # H0038
# the locked fifth: scored once on 24 December 2026; a second run is refused while the report exists
.venv/bin/python -I tools/build_corpus.py --locked <kaphtor corpus.json> <lineara.xyz LinearAInscriptions.js>
.venv/bin/python -I tools/score_locked.py --data locked
.venv/bin/python -I tools/score_locked.py --data split:1    # the same 20 tests on a part of the open split
```

Each hypothesis file in `hypotheses/` names its script, its controls and its outcome. The ledger is `ledger/ledger.md`, the agent reports are in `ledger/reports/`, the adversary's scripts in `tools/adversary/`.

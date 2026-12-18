# Deciphering Linear A with agents and AI

Project brief. Researched 17 December 2026. History, what is already known, the 2026 Cambridge book, the AI attempts so far, honest odds, and a recommended plan.

> **The short version**
>
> - Linear A is not Greek. It is the script of Minoan Crete (about 1800 to 1450 BC) and it writes an unknown language, usually just called Minoan. Its descendant, Linear B, writes Greek and was deciphered in 1952.
> - We can already pronounce most Linear A text roughly, because about two thirds of its syllable signs are shared with Linear B. The unsolved part is the language itself: what the words mean and what, if anything, the language is related to.
> - The whole corpus is tiny: about 1,500 inscriptions and about 7,400 signs, mostly lists of names, goods and numbers. That, not a lack of computing power, is why it is unsolved.
> - The recent Cambridge study is almost certainly Brent Davis, *The Undeciphered Aegean Scripts* (Cambridge University Press, March 2026). It is the best current baseline and gives 50 explicit hypotheses to build on and test.
> - 2026 already saw two public LLM-assisted attempts: one claims a Semitic decipherment (unverified, not peer reviewed), the other concludes "not yet". Both are open enough to learn from, and one is fully open source.
> - My estimate: a full, accepted decipherment from this project is under 1 percent. A real, checkable contribution (cleaner data, tested structure, a replication or refutation of a public claim) is quite achievable, and that is what the plan below aims at.

## 1. A correction first: Linear A is not Greek

It is easy to mix up because both scripts come from Greece and look alike. The difference matters for the whole project.

| Script | Where and when | Language | Status |
|---|---|---|---|
| Linear A | Crete and the Aegean islands, about 1800 to 1450 BC | Minoan, unknown and not Greek | Undeciphered |
| Linear B | Knossos and mainland Greece, about 1400 to 1200 BC | Mycenaean Greek, the oldest written Greek | Deciphered in 1952 |

Linear B was adapted from Linear A so that Greek speakers could keep palace accounts. This is the single most useful fact for the project: Linear B gives us sound values for most Linear A signs, and it is a solved twin on which every method can be tested first.

## 2. Historical context

### Minoan Crete

The Minoans were the Bronze Age people of Crete. The name is modern: Arthur Evans took it from the mythical King Minos. They were not Greeks in the linguistic sense. Greek speakers, the Mycenaeans, took over Knossos only late in the story.

| Period | Approximate dates | What happens |
|---|---|---|
| Early Minoan (Prepalatial) | 3100 to 2100 BC | Farming villages, growing trade, first seals. Just before 2000 BC the short "Archanes formula" appears on seals, the earliest writing on Crete. |
| Protopalatial (Old Palaces) | 1900 to 1700 BC | First palaces at Knossos, Phaistos and Malia. Two scripts in use: Cretan Hieroglyphic (mainly north and east) and early Linear A (first at Phaistos in the south). |
| Neopalatial (New Palaces) | 1700 to 1450 BC | The height of Minoan culture. Linear A is used across Crete and on other islands. The Thera (Santorini) eruption falls in this period, around 1600 BC, exact date debated. |
| Destructions | around 1450 BC | Most palaces and villas burn. The fires baked the clay tablets, which is the only reason we have them. Linear A stops being used for administration. |
| Mycenaean Knossos | 1450 to 1200 BC | Greek-speaking rulers at Knossos. Accounts are now kept in Linear B, in Greek, and full of Minoan personal and place names. |
| Collapse | around 1200 BC | Bronze Age palace system ends. Writing disappears from Greece until the alphabet arrives about 400 years later. |

### The family of Aegean scripts

- **Cretan Hieroglyphic**: about 2000 to 1700 BC, roughly 350 short inscriptions, mostly on seals. Undeciphered. Not related to Egyptian hieroglyphs despite the name.
- **Linear A**: about 1800 to 1450 BC. Undeciphered. The subject of this project.
- **The Phaistos Disc**: one clay disc found in 1908, about 240 stamped signs using 45 different signs. A unique object, undeciphered, and too short to solve on its own.
- **Linear B**: about 1400 to 1200 BC, about 6,000 documents. Greek. Deciphered.
- **Cypro-Minoan**: Cyprus, about 1550 to 1050 BC, about 250 inscriptions. Derived from Linear A. Undeciphered.
- **Cypriot Syllabary**: Cyprus, first millennium BC. Descended from Cypro-Minoan. Deciphered in the 1870s thanks to a Phoenician and Cypriot bilingual. Mostly writes Greek, plus an unknown language called Eteocypriot.
- **Eteocretan**: not a script but a language. A handful of inscriptions from eastern Crete (Praisos, Dreros), about 650 to 200 BC, written in the Greek alphabet in a language that is not Greek. It may be a late descendant of Minoan. We can read every letter and still cannot understand it, which is a sobering preview.

### Discovery

- **1894**: Arthur Evans travels to Crete hunting for engraved seal stones that village women wore as charms. He is convinced Crete had writing before the alphabet.
- **1900**: Evans begins digging at Knossos and finds clay tablets within days. He separates three kinds of writing and names them Hieroglyphic, Linear A and Linear B. "Linear" just means drawn with lines, as opposed to pictures.
- **1902 onward**: Italian excavators at Haghia Triada, near Phaistos, find what is still the largest Linear A archive, about 150 tablets.
- **1909**: Evans publishes *Scripta Minoa I*. He then holds back most of the Linear B tablets for decades, which slows everyone down.
- **1939**: Carl Blegen finds hundreds of Linear B tablets at Pylos on the Greek mainland, a surprise that will later matter.
- **1976 to 1985**: Louis Godart and Jean-Pierre Olivier publish GORILA, the five-volume standard edition of Linear A. It is still the reference numbering today.

### How Linear B was cracked, and why it is the model to copy

The Linear B story is the template for any serious attempt, and the reason is method, not genius.

- **Alice Kober** (1940s) refused to guess the language. Working with hand-cut index cards, she proved from the sign patterns alone that the language was inflected: groups of words shared a stem and changed endings in a regular way. These are still called Kober's triplets. She died in 1950, two years before the solution.
- **Emmett Bennett** established the reliable sign list, the numerals and the measuring systems, and published the Pylos tablets in 1951.
- **Michael Ventris**, an architect, extended Kober's work into a grid of signs that shared a consonant or shared a vowel, still without assigning any sounds. Only then did he try values, anchored on Cretan place names such as Knossos (ko-no-so) and Amnisos (a-mi-ni-so). Greek words fell out, against his own expectation: he had believed the language was Etruscan. He announced it on BBC radio in July 1952 and published with John Chadwick in 1953.
- **The proof** came from outside. In 1953 Blegen read a newly excavated Pylos tablet using Ventris's values. It listed vessels, and next to a drawing of a three-legged cauldron stood the word ti-ri-po-de, next to four-handled and three-handled cups the Greek words for "four ears" and "three ears". A prediction made before the data was seen had come true. That is what a real decipherment looks like.

> **Lessons that carry over directly**
>
> - Structure first, sounds and language last. Kober and Ventris found the grammar skeleton before guessing anything.
> - Proper names are the bridge. Place names gave the first sound values.
> - Confirmation must come from unseen data: a prediction that could have failed.
> - Linear B had three things Linear A lacks: a large corpus, a known underlying language, and long enough words in varied contexts.

### Why every past decipherment worked

| Script | Solved | What made it possible |
|---|---|---|
| Egyptian hieroglyphs | 1822, Champollion | A bilingual (Rosetta Stone), royal names, and a known descendant language (Coptic) |
| Old Persian cuneiform | 1802 to 1840s | Guessed royal names and titles, known related languages |
| Cypriot Syllabary | 1870s | A Phoenician bilingual, and the language turned out to be Greek |
| Ugaritic | 1930, in under a year | Only 30 signs, and the language was Semitic, close to Hebrew |
| Linear B | 1952 | Large corpus, place names, and the language was Greek |
| Maya glyphs | 1950s to 1980s | Living Mayan languages, a colonial-era sign list, calendar anchors |

Every success had either a bilingual text or a known language behind the script, usually both. Linear A currently has neither. The scripts that remain unsolved (Linear A, the Indus script, Proto-Elamite, Rongorongo) are exactly the ones missing both.

## 3. The evidence: what the corpus actually is

In numbers: about 1,500 inscriptions carrying about 7,400 signs in total. Roughly 90 syllable signs are in regular use, about 65 of them shared with Linear B, plus a few hundred logograms (picture signs for commodities) and fraction signs. For comparison, Linear B had several times as much text when Ventris solved it, in a known language.

### What the documents are

- **Clay tablets**: small, palm-sized accounts. A heading, then entries of a word followed by a commodity sign and a number, often ending in a total. This is the bulk of the text.
- **Roundels, nodules and sealings**: clay tokens and seal impressions used for receipts and to secure goods. Very short, often one or two signs.
- **Stone libation vessels**: offering tables and ladles from mountain peak sanctuaries, carrying a repeated religious formula. These are the only texts that look like real sentences, so they carry most of the grammar evidence.
- **Other objects**: gold and silver pins, a gold ring, storage jars, painted cups with text in ink, wall graffiti, and since 2025 an inscribed ivory sceptre from Knossos.

### Where it comes from

Haghia Triada supplies the largest tablet archive, followed by Khania, Zakros, Phaistos, Knossos, Malia, Arkhanes, Tylissos and Petras. Outside Crete, Linear A turns up on Thera, Kea, Melos, Kythera and Samothrace, at Miletus on the Turkish coast, and possibly as far as the Levant. Most tablets date to one moment, the destructions around 1450 BC.

### How the script works

- Written left to right. Words are often separated by dots or small strokes.
- Syllable signs each stand for a vowel or a consonant plus vowel (a, da, ku, ro and so on). Signs are cited by number (AB 08, A 301) or by their Linear B value in capitals (KU-RO).
- Logograms stand for things: grain, wine, olive oil, olives, figs, people, sheep, goats, cattle, pigs, cloth, vessels.
- Numbers are decimal: strokes for units, bars for tens, circles for hundreds, rayed circles for thousands.
- There is a separate system of fraction signs that Linear B dropped.

> **Three properties that make the corpus hard**
>
> - Most words occur only once. There are well under a thousand distinct words, and the majority are single attestations.
> - Most words on tablets are probably personal names and place names, which tell you little about grammar or vocabulary.
> - Many inscriptions are broken, worn or disputed. Editions disagree on individual signs, and digital transcriptions inherit and sometimes add errors.

## 4. What is already known

More than most people expect. Labels: **[Solid]** proven by the texts themselves, **[Probable]** widely accepted with good evidence, **[Open]** plausible but argued, **[Unverified]** a claim without independent confirmation.

| Finding | Confidence | Basis |
|---|---|---|
| The number system is decimal and fully understood | **[Solid]** | Sums on the tablets add up |
| KU-RO means "total" | **[Solid]** | It is followed by the arithmetic sum of the entries above it on many tablets |
| PO-TO-KU-RO means "grand total" | **[Solid]** | It sums the subtotals, for example 31 + 65 + 1 = 97 on one Haghia Triada tablet |
| KI-RO marks a deficit or amount owed | **[Probable]** | Accounting position and arithmetic on several tablets |
| Meaning of the main commodity logograms | **[Solid]** | Pictorial shape and continuity into Linear B |
| Linear B sound values apply, roughly, to shared signs | **[Probable]** | Place names read correctly: PA-I-TO (Phaistos), SU-KI-RI-TA (Sybrita), DI-KI-TE (Mount Dikte), I-DA (Mount Ida), plus personal names that recur in Linear B at Knossos |
| Values of the fraction signs | **[Probable]** | A 2020 computational study by Corazza, Ferrara, Montecchi, Tamburini and Valerio solved them as a constraint problem |
| The language is not Greek | **[Solid]** | No Greek reads out; confirmed statistically by Davis 2026 with Linear B as the control |
| One language across all of Crete | **[Probable]** | Davis 2026: the five palace regions pattern alike, just as five Linear B regions do |
| The language uses prefixes as well as suffixes | **[Probable]** | Statistical work from Packard (1974) to Davis (2026); certain signs pile up at word starts and ends |
| The libation formula has a fixed structure with swappable slots | **[Solid]** | About a dozen versions from different sanctuaries align word for word |
| Verb-initial word order | **[Open]** | Davis argues it from how the formula varies; it rests on one text type |
| Minoan had few or no "o" sounds originally; no r/l contrast in writing | **[Open]** | The o-series signs are rare; Linear B inherited spelling habits that fit Greek badly |
| Cretan Hieroglyphic writes the same language as Linear A | **[Open]** | Davis 2026 reports overwhelming statistical probability; the Hieroglyphic corpus is very small |
| Which language family Minoan belongs to | **[Open]** | No proposal has convinced the field; see the next section |
| Any connected translation of any text | **[Unverified]** | Several exist; none is accepted |

### The libation formula

This is the nearest thing to a Rosetta Stone, except that it has only one side. A typical version, from Mount Iouktas (IO Za 2), reads:

`A-TA-I-*301-WA-JA` `JA-DI-KI-TU` `JA-SA-SA-RA-ME` `U-NA-KA-NA-SI` `I-PI-NA-MA` `SI-RU-TE`

- The first word alternates between sanctuaries (A-TA-I... and TA-NA-I...), which looks like grammar: a verb with different prefixes.
- The second slot changes with the findspot and contains recognisable mountain names (Dikte, Ida), so it is probably a place or the god of the place.
- JA-SA-SA-RA-ME, also written A-SA-SA-RA-ME, is on many vessels and may be a divine name or title.
- The sign *301 has no Linear B counterpart, so its sound is unknown. It sits in the most important word of the most important text, which is why so many attempts start there.

### Evidence from outside the script

These are small but precious, because they are independent of Linear A itself.

- **Minoan names inside Linear B.** The Knossos Linear B tablets record hundreds of non-Greek personal and place names. Some match Linear A words sign for sign.
- **Egyptian records of the "Keftiu"** (the Egyptian name for Cretans): a medical papyrus in London with a spell said to be in the Keftiu language, a school writing board headed "to make names of Keftiu", and a list of Aegean place names (including Knossos, Amnisos and Kydonia) on a statue base of Amenhotep III.
- **Pre-Greek words in Greek.** Greek absorbed many words from earlier Aegean languages: words ending in -nthos and -ssos (labyrinthos, Knossos, hyakinthos, kyparissos) and much vocabulary for plants, the sea and luxury goods.
- **Eteocretan** inscriptions, a thousand years later, as a possible descendant.
- **Ancient DNA.** A 2017 study in Nature (Lazaridis and colleagues) found Minoans descended mainly from early Neolithic farmers of the Aegean and Anatolia, with the Mycenaeans carrying additional ancestry from the north. That fits, but does not prove, a pre-Indo-European language with deep local roots.

## 5. Language hypotheses so far

Nearly every language of the ancient Mediterranean has been proposed. All share one weakness: with short words, a loose spelling system and a free choice of comparison language, chance matches are easy to find.

| Proposal | Main proponents | Best argument | Main problem |
|---|---|---|---|
| Greek or a sister of Greek | Various, early and fringe | Geography | Reading with Linear B values gives no Greek; statistically excluded |
| Anatolian (Luwian, Lycian) | Palmer, Finkelberg, Brown | Near neighbours; place names in -ss- and -nd- on both sides of the Aegean | Few convincing word matches; grammar does not line up |
| Semitic | Cyrus Gordon from 1957, Best, Stieglitz, Di Mino 2026 | KU-RO resembles Semitic kull, "all"; KU-NI-SU next to the grain sign resembles kunnishu, emmer wheat | Commodity words travel as loanwords; consonant-only matching is very permissive; Minoan vowel patterns and prefixes do not look Semitic to most specialists |
| Hurrian | van Soesbergen, Monti | Some affix patterns resemble Hurrian chains | Rests on few forms |
| Tyrrhenian (Etruscan, Lemnian) | Facchetti | A non-Indo-European Aegean family did exist: Lemnian is attested on Lemnos | Etruscan itself is poorly understood, so matches are hard to test |
| Indo-Iranian, Hattic, others | Individual scholars | Isolated resemblances | No following in the field |
| An isolate, or a family that left no other trace | The cautious mainstream; Davis argues that the typological evidence tends to exclude both Indo-European and Afroasiatic (2026, pp. 89 to 91) | Fits the DNA picture and the failure of every comparison | If true, the language can never be identified by comparison at all |

> **Why the last row matters most for this project.** If Minoan has no known relatives, the best possible outcome is the Etruscan situation: every text can be read aloud, and meaning is recovered slowly from context. Etruscan has about 13,000 inscriptions and some bilingual help, and is still only partly understood. Linear A has about a tenth of that and no bilingual.

## 6. The Cambridge study

I could not find a 2026 research announcement from the University of Cambridge itself. The best match for "a recent Cambridge study" is a book published by Cambridge University Press, and it is exactly the right thing to build on.

> **Brent Davis, *The Undeciphered Aegean Scripts: Linguistic Investigations into the Languages They Encode***
>
> Cambridge University Press, online 20 March 2026, hardback 2 April 2026, 530 pages. Davis is at the University of Melbourne. [doi.org/10.1017/9781009562331](https://doi.org/10.1017/9781009562331)

It is not a decipherment and does not claim to be. It is a statistical description of the language behind Linear A, with controls, and the publisher says it includes all the data behind its analyses. What its chapter summaries report:

- **Phonology.** Using Minoan names preserved in Linear B and odd spellings of Minoan loanwords in later Greek, Davis posits 23 sounds for Minoan: 18 consonants and 5 vowels.
- **Morphology.** Refining a statistical method from David Packard in the 1970s, he isolates six signs that are very likely grammatical: two prefixes and four suffixes. One suffix is probably a genitive, an ablative, or a place-name adjective (like the -ish in British).
- **Syntax.** Comparing versions of the libation formula, he finds a high likelihood that Minoan is verb-initial.
- **Spelling conventions.** Central Crete spells in a way closest to Linear B, eastern Crete in a way closest to the Cypriot Syllabary.
- **A new method, syllabotactic analysis.** Every language has its own rules for which syllables may follow which. If two scripts share signs, and those signs combine into words in the same way, the scripts probably write the same language. Controls: five regional Linear B corpora come out as one language (correct, it is Greek), and Linear A against Linear B comes out as two different languages.
- **Results of that method.** Linear A writes one language across Crete. It is not Greek. Cretan Hieroglyphic very probably writes the same language as Linear A. Further chapters test the Phaistos Disc, Cypro-Minoan and Eteocypriot.
- **Appendix A** collects all 50 hypotheses in the book. The epilogue stresses they are "hypotheses, not supposed proof".

### How to use it in the project

1. **As the prior.** Encode the 50 hypotheses as structured, testable statements. They are the current best description of Minoan and the natural starting state for any agent.
2. **As the first replication.** Re-implement syllabotactic analysis and the affix statistics from the published data. If the pipeline cannot reproduce Davis, it is not ready to find anything new.
3. **As a filter.** Any candidate language or reading must be compatible with the phonology, the affixes and the verb-initial order, or explain why not.
4. **As a source of open questions.** Each hypothesis that Davis marks as tentative is a ready-made research task.

The full text is paywalled (about 145 euros). The project now has a copy for private study; it is not in this repository. The structured version of the 50 hypotheses is in [priors/davis-2026.yaml](../priors/davis-2026.yaml) and the replication targets are in [davis-replication.md](davis-replication.md).

### Other Cambridge connections worth knowing

- **Ester Salgarella**, formerly at St John's College, Cambridge: *Aegean Linear Script(s)* (Cambridge University Press, 2020) argues that Linear A and Linear B are two phases of one script tradition, not two scripts. She also co-created SigLA, the open sign database (see section 12).
- **Pippa Steele** and the Cambridge CREWS project worked on how these scripts relate. Steele and Meissner (2017) is the key paper defending the use of Linear B values for Linear A.
- **The Di Mino claim** (next section) was said in press coverage to be under review by linguists at Rutgers and Cambridge. The author's own page and repository say nothing of such a review, and no reviewer or verdict is named anywhere I could find. Treat it as unconfirmed.

## 7. New data, 2024 to 2026

- **The Knossos ivory sceptre.** Found in a shrine in the Anetaki plot at Knossos and published in 2025 by Athanasia Kanta, Dimitri Nakassis, Thomas Palaima and Massimo Perna in the journal *Ariadne*. With about 119 signs it is the longest Linear A inscription known. It is finely carved, religious in context, and has no numerals, so it is real continuous text and not an account. It is the most important new evidence in decades, and for this project it is also the ideal unseen test set.
- **Davis 2026**, described above.
- ***The Wor(l)ds of Linear A***, a research volume edited by Ester Salgarella and Vassilis Petrakis (2025), reported in November 2026 as offering new clues to Minoan grammar. I could not read the report itself, so treat this as a pointer to follow up.
- **Reconciled digital corpora.** For the first time there are machine-readable corpora that merge the printed editions: one in the open-source kaphtor repository (1,719 records from 1,603 documents, reconciled across GORILA, its supplement, SigLA and lineara.xyz), and the pyaegean Python package (1,721 inscriptions).
- **A full review of computational work.** Braovic and colleagues, *Computational Linguistics* 2024, survey every computational attempt on the Aegean scripts and list 15 standing challenges. It is the map of what has been tried.

## 8. Computational and AI attempts so far

### Before LLMs

- **Packard, 1974.** The first computer study of Linear A. Showed statistically that Linear B values carry over and identified affix candidates. Davis still builds on his method.
- **Snyder, Barzilay and Knight, 2010.** A statistical model deciphered Ugaritic automatically by mapping it onto Hebrew. It worked because the related language was known in advance.
- **Luo, Cao and Barzilay, 2019 (MIT).** A neural model that deciphered Linear B into Greek automatically, getting about two thirds of cognates right. Again, the target language was given.
- **Luo and colleagues, 2021.** Extended this to scripts without word dividers and, importantly, to measuring how close an unknown language is to candidate relatives. Applied to Iberian, it found no close relative among the candidates. This "closeness score" idea is the relevant one for Linear A.
- **Corazza and colleagues, 2020 and 2022 (Bologna, the INSCRIBE project).** Solved the Linear A fraction values by constraint search, and used unsupervised deep learning to reclassify Cypro-Minoan signs. Proof that narrow, well-posed sub-problems do yield to computation.
- **Restoration models** such as DeepMind's Ithaca (2022) and Aeneas (2025) restore and date damaged Greek and Latin inscriptions. Impressive, but they work in known languages with huge training sets. That is a different problem from decipherment.

### The 2026 LLM attempts

> **Tom Di Mino: "Linear A is Central Semitic" [Unverified]**
>
> - A self-taught AI engineer, working with Claude Code since January 2026. First reported in June 2026; current write-up "Opening Linear A" on plasma.ai, autumn 2026; grammar preprint titled "Ya Diktu".
> - Starting point: reading the unknown sign *301 as "na", which turns the first word of the libation formula into a form of a Semitic root meaning "to dwell".
> - Current claims: 42 sign values, a lexicon of 736 entries with 530 proposed translations, and translations of the sanctuary prayers. Earlier press reports gave smaller figures (37 to 40 signs, 383 to 408 words), so the numbers have been moving.
> - Validation offered: ten "kernel" tests comparing Linear A against rival languages. By the author's own account, two of the structural tests rank Semitic first but do not survive a permutation test. A "semantic anchors" test gives p = 0.0001 over 10,000 permutations, and the same procedure on Linear B recovers Greek.
> - Everything is open: code, data and the Claude Code skills are on GitHub (plasma-ai/kaphtor), and the author invites challenges.
> - Status: not peer reviewed and not replicated. A review at Rutgers and Cambridge appears only in press coverage, not in the author's own material. It revives Cyrus Gordon's 1957 Semitic theory, which also looked consistent from the inside and did not survive scrutiny. It directly contradicts Davis.
>
> **Woods and Jemelka (LevelHeads Labs): "Not yet" [Careful]**
>
> - Used Claude Code, ChatGPT and Codex as research assistants, under strict rules: write down what would count as failure before each test, check readings against photographs and printed editions, and report negative results in full.
> - What survived: the accounting words (total, grand total), a detector for name-like entries that recovered 10 of 17 known names, and five Linear A name candidates that resemble names on Knossos Linear B rosters.
> - What failed, and they say so: 0 of 28 proposed name links to Cyprus held up, and a broad theory of the accounts was rejected.
> - A data-quality finding: a widely used digital transcription differs from an independent expert sign record in "a material number" of word-level readings. The page gives no count and names neither the transcription nor the expert record. The point stands that errors in shared datasets propagate into every study that uses them, but the size of the problem is not measured there.
> - What is public: a results page only. No data, code or test files are released, so none of the numbers above can be rerun. The method is the model to copy; the results cannot be checked.
> - Conclusion: no new sound values, no language family, no translations. AI helped with the work, not with the insight.

Commentary from a computational linguist (Jane Adkins, The Conversation, 2026) discusses only the Di Mino claim, not the LevelHeads work, but makes the central point for both: AI is a real accelerant, but "statistical pattern matching can't manufacture meaning out of nothing", and with a corpus this small, "almost any hypothesis can find scattered matches to support it".

## 9. What are the chances with LLMs?

These are my own judgements, not measured probabilities. They assume a serious part-time effort over about a year with current frontier models.

| Outcome | My estimate | Why |
|---|---|---|
| Full decipherment that specialists accept | Under 1 percent | No known language, no bilingual, tiny corpus. No script in this position has ever been solved by any method. |
| A language-family identification that convinces the field | 1 to 3 percent | Only possible if Minoan has a surviving, documented relative, which the evidence leans against. |
| One or more new, solid, publishable partial results | 30 to 50 percent | Sub-problems are well posed: accounting terms, name catalogues, affix functions, rare sign values, corpus corrections. |
| A decisive replication or refutation of the Semitic claim | 60 to 70 percent | The code and data are public and the tests are mechanical. Either result is valuable. |
| A useful open dataset, benchmark and toolkit | 80 to 90 percent | Engineering, which agents do well. |

### What works against you

- **Information limits.** About 7,400 signs, mostly names and numbers. For much of the vocabulary there may simply not be enough text to determine meaning, whatever the method. This is a limit of the data, not of intelligence.
- **No ground truth.** There is no answer key. A model can produce a fluent, internally consistent translation of anything. Fluency is the failure mode, not the goal.
- **Memorised literature.** Frontier models have read every Linear A theory ever published, including the wrong ones. Asked about KU-RO or JA-SA-SA-RA-ME, a model recalls; it does not discover. Its "insights" can be echoes of Gordon or of fringe websites.
- **Too many free choices.** Pick a language, pick a segmentation, allow some sound changes, and a match can always be found. The number of choices made on the way to a result has to be counted against it.
- **Agreeable models.** An agent handed a hypothesis tends to return it confirmed. Long agent runs drift toward whatever story they started with.
- **Dirty data.** Transcriptions disagree, and a model cannot see the clay.

### What works for you

- **The sounds are mostly known.** Unlike Ventris in 1951, you start with approximate pronunciation. The problem is one of language, not of code breaking.
- **A solved twin exists.** Linear B is the same script family, the same genre of documents, the same palaces. Any method can be tested on it blind.
- **Agents are tireless at exactly the dull part.** Writing analysis code, running thousands of permutation tests, cross-checking editions, reading scholarship in French, Italian, German and Greek.
- **Broad comparative knowledge.** A model knows something about Hurrian, Hattic, Luwian, Etruscan, Egyptian, Ugaritic and Sumerian at once. No single human specialist does.
- **New material.** The sceptre, the 2026 book and the reconciled corpora did not exist three years ago.
- **The field is open to it.** Two public attempts exist, one fully open source, and the standard for doing it well has been spelled out by the careful one.

## 10. The best approach

> **The core idea:** do not build a system that proposes decipherments. Build a system that can tell a true decipherment from a false one, prove that on solved scripts, and only then point it at Linear A. Hypotheses are cheap. A trustworthy judge is the scarce thing, and it is what both Kober and the tripod tablet supplied in the Linear B story.

### Seven rules

1. **Controls before claims.** Every method must first recover Greek from Linear B when Linear B is cut down to Linear A size (about 7,400 signs, same mix of accounts and short texts, same level of damage). It must also come back empty on nonsense: shuffled text, a synthetic language, and a decoy language with no possible link, such as Gothic or Hungarian. A method that finds Hungarian in Linear A is a broken method.
2. **Anonymise the signs.** For discovery work, replace every sign with an opaque ID (S017, S042) and strip site names. The model then has to reason from the patterns and cannot lean on what it has read about KU-RO. Use the same trick on Linear B for the control runs. Reveal the real identities only when scoring.
3. **Write the failure condition first.** Each hypothesis gets a committed file stating the prediction and what result would kill it, before the test runs. Git history is the pre-registration.
4. **Keep a locked test set.** Hold back about a fifth of the documents, chosen at random, plus the Knossos sceptre. Nothing that generates hypotheses ever sees them. A hypothesis earns belief only by predicting something there.
5. **Count the free choices.** Score every reading against a permutation baseline that had the same freedom: same number of candidate roots, same allowed sound changes, same segmentation options.
6. **Separate three layers.** Data (what is on the clay), structure (patterns that hold whatever the language is) and interpretation (what it means in language X). Agents working on interpretation may not edit data or structure.
7. **The model writes code, the code makes the claim.** An LLM saying "this means wine" is worth nothing. An LLM writing a test that shows a word appears only with the wine sign, across three sites, beating the null, is evidence.

### The agent team

| Agent | Job | Output |
|---|---|---|
| Corpus keeper | Merge GORILA, SigLA, lineara.xyz, Younger and kaphtor. Record every disagreement between sources. Use a vision model on photographs to flag doubtful signs for a human. | One versioned dataset with a confidence value per sign, plus site, date, object type and parsed numbers |
| Accountant | Check the arithmetic of every tablet. Find totals, subtotals and deficits. Solve units and fractions as constraints. | A list of function words proven by the numbers |
| Structuralist | Language-blind statistics on anonymised signs: sign positions, affix candidates, Kober-style triplets, formula alignment, syllabotactics. | A grammar sketch with no meanings attached, compared against Davis |
| Name finder | Classify each word as person, place, commodity or transaction term from its context. Match against Linear B Knossos names, later Cretan place names and the Egyptian Keftiu lists. | A catalogue of names, which are the best anchors for sound values |
| Proposer | Generate candidate readings: values for unknown signs, functions for affixes, meanings from context, and cognates from a named language. | Hypothesis files with predictions and failure conditions |
| Adversary | Try to get the same result from a decoy language or shuffled data. Try to break each hypothesis. Runs in a fresh context without the proposer's reasoning. | A pass or a kill, with the numbers |
| Statistician | Run permutation tests, correct for multiple comparisons, score against the locked test set. Deterministic code, no LLM judgement in the loop. | The evidence ledger: Solid, Probable, Open, Dead |
| Librarian | Search the scholarship to see whether an idea is new, already published or already refuted. | Citations, and a guard against rediscovering old mistakes |

You are the ninth member: you choose which track to pursue, read the ledger, and decide when something is worth showing to a specialist.

### Research tracks, easiest first

1. **Corpus reconciliation and error audit.** Almost certain to produce something useful. The careful 2026 study found that shared transcriptions contain errors, and nobody has published a full sign-level comparison of all the digital sources.
2. **The decipherability curve.** Run the blind pipeline on Linear B, the Cypriot Syllabary and Ugaritic at shrinking corpus sizes, and plot how much can be recovered at each size. This answers in numbers the question nobody has answered: is 7,400 signs enough in principle, and for what? Publishable on its own, whatever happens with Linear A.
3. **Replicate Davis.** Rebuild syllabotactic analysis and the six-affix result from the book's data.
4. **Replicate or refute the Semitic claim.** Clone kaphtor, rerun the kernel tests, then stress them: Who chose the semantic anchors, and before or after seeing the data? Does the result survive a decoy language with a root dictionary of the same size? Does it survive the locked test set and the sceptre? A clean answer either way would be the most visible result the project could produce in its first months.
5. **Full accounting audit.** Every tablet's arithmetic, every transaction term classified by behaviour. Extends the three proven words to perhaps a dozen functional terms.
6. **Names.** A complete cross-script catalogue of Linear A names against Linear B, Egyptian and later Greek sources. Names give sound values and regional patterns without needing the language.
7. **Grammar of the libation formula.** Align all versions, model the slots, test Davis's verb-initial reading and the prefix alternations.
8. **Unknown sign values.** For signs without a Linear B twin, such as *301, predict the sound from how the sign behaves next to known signs. Validate by hiding known signs and checking that the method recovers them.
9. **Language affinity, last.** Only once the controls work: compare the structural profile of Minoan with candidate families, with the null baselines above. Expect "no relative found" as the most likely honest answer.

### Two methods, and which to prefer

The field distinguishes the **combinatorial** method (work out meaning from context inside the texts: what stands next to what, what adds up, what repeats) from the **etymological** method (assume a related language and look for words that match). Etruscan studies made real progress only after abandoning the second for the first. Do the same: tracks 1 to 8 are combinatorial and safe. Track 9 is etymological and is where almost every failed decipherment has gone wrong.

### Practical setup

- **Stack.** Python for the analysis, a git repository as the lab notebook, Claude Code with subagents for the roles above. The strongest model for the proposer and adversary; cheaper models for bulk classification.
- **Start from what exists.** Fork or read kaphtor for its reconciled corpus and its Claude Code skills, and lineara.xyz for inscription images and transcriptions. Check licences first: SigLA is CC BY-NC-SA 4.0. kaphtor's own additions are CC BY 4.0, but its corpus builds on SigLA and so carries CC BY-NC-SA 4.0 as well (see [sources.md](sources.md)).
- **Keep context clean.** The adversary and the statistician must not see the proposer's reasoning, only its claim. This is the main defence against agents agreeing with each other.
- **Talk to specialists early.** A short, modest note with a replication result will get more attention than a claimed decipherment. Brent Davis, Ester Salgarella, Silvia Ferrara's INSCRIBE group in Bologna and the Aegeanet mailing list are the natural audience.
- **Budget for a null result.** Decide in advance that "we showed rigorously that X cannot be determined from this corpus" counts as success. It does, and it is the most likely kind.

## 11. Roadmap checklist

**Phase 0: Ground work**

- [ ] Get the Davis 2026 book and note its 50 hypotheses
- [ ] Read Chadwick on Linear B, the Braovic review and the LevelHeads report
- [ ] Create the repo with the three layers: data, structure, interpretation
- [ ] Check the licences of SigLA, lineara.xyz and kaphtor

**Phase 1: Corpus**

- [ ] Merge the digital sources into one dataset with per-sign confidence
- [ ] Publish the list of disagreements between sources
- [ ] Set aside the locked test set (a random fifth plus the sceptre)
- [ ] Build the sign anonymiser for Linear A and Linear B

**Phase 2: Controls**

- [ ] Blind run on Linear B cut down to Linear A size
- [ ] Null runs: shuffled text, synthetic language, decoy language
- [ ] Plot the decipherability curve across corpus sizes

**Phase 3: Replications**

- [ ] Rediscover KU-RO and PO-TO-KU-RO from arithmetic alone
- [ ] Reproduce the Davis affix and syllabotactic results
- [ ] Rerun and stress-test the kaphtor Semitic kernel tests

**Phase 4: New work**

- [ ] Full accounting audit and transaction-term classification
- [ ] Cross-script name catalogue
- [ ] Grammar model of the libation formula
- [ ] Predict values for signs with no Linear B twin
- [ ] Language affinity tests with full null baselines

**Phase 5: Out into the world**

- [ ] Score surviving hypotheses on the locked test set, once
- [ ] Write up results, including the negative ones
- [ ] Send to a specialist for review before any public claim

## 12. Data sources and reading list

### Data and code

- [SigLA](https://sigla.phis.me): the Signs of Linear A, an open palaeographic database by Ester Salgarella and Simon Castellan with drawings of each sign on each document.
- [lineara.xyz](https://lineara.xyz) and its [GitHub repository](https://github.com/mwenge/lineara.xyz): an explorer for the whole corpus with images, transcriptions and word searches. The data sits in one JavaScript file.
- [plasma-ai/kaphtor](https://github.com/plasma-ai/kaphtor): the open repository behind the Semitic claim. Reconciled corpus, lexicon, the kernel tests and Claude Code skills. Useful as data even if the thesis is wrong.
- pyaegean on PyPI: a Python toolkit that bundles the GORILA-based corpus.
- John Younger's Linear A pages (University of Kansas): long the only full online transliteration, with commentary on each text.
- GORILA: Godart and Olivier, *Recueil des inscriptions en lineaire A*, five volumes, 1976 to 1985. The printed standard, with photographs and drawings. Scans are online.
- For controls: DAMOS (the Oslo database of Linear B) and the published Cypriot Syllabary and Ugaritic corpora.

### Read first

- Brent Davis, *The Undeciphered Aegean Scripts*, Cambridge University Press, 2026. [doi.org/10.1017/9781009562331](https://doi.org/10.1017/9781009562331)
- Braovic, Krstinic, Stula and Ivanda, "A Systematic Review of Computational Approaches to Deciphering Bronze Age Aegean and Cypriot Scripts", *Computational Linguistics* 50(2), 2024. [aclanthology.org/2024.cl-2.7](https://aclanthology.org/2024.cl-2.7)
- Woods and Jemelka, ["Can AI Decipher Linear A? Evidence and Limits"](https://levelheads.net/labs/linear-a/), 2026. The model for how to work. Results page only; no data or code released.
- Tom Di Mino, ["Opening Linear A"](https://www.plasma.ai/research/linear-a), 2026. The claim to test.
- Jane Adkins, ["Cracking the code: can AI help us decipher ancient languages?"](https://theconversation.com/cracking-the-code-can-ai-help-us-decipher-ancient-languages-288238), The Conversation, 2026. On the Di Mino claim only.

### Background

- John Chadwick, *The Decipherment of Linear B*, 1958. Short, and still the best account of how it was done.
- Margalit Fox, *The Riddle of the Labyrinth*, 2013. Restores Alice Kober's part in the story.
- Ester Salgarella, *Aegean Linear Script(s)*, Cambridge University Press, 2020.
- Steele and Meissner, "From Linear B to Linear A: the problem of the backward projection of sound values", 2017.
- Brent Davis, *Minoan Stone Vessels with Linear A Inscriptions*, 2014. The libation formula in full.
- Kanta, Nakassis, Palaima and Perna on the Knossos ivory sceptre, *Ariadne*, 2025. Summary: [Biblical Archaeology Society](https://www.biblicalarchaeology.org/daily/ancient-cultures/longest-linear-a-inscription-found-in-knossos/).
- Corazza and colleagues, "The mathematical values of fraction signs in the Linear A script", *Journal of Archaeological Science*, 2020.
- Luo, Cao and Barzilay, "Neural Decipherment via Minimum-Cost Flow: from Ugaritic to Linear B", 2019, and the follow-up on undersegmented scripts, 2021. Overview: [MIT News](https://news.mit.edu/2020/translating-lost-languages-using-machine-learning-1021).
- David Packard, *Minoan Linear A*, 1974.

## 13. Caveats on this doc

- This brief was first written from the publisher summaries of the Davis book. It was corrected on 18 December 2026 after the full text was read; section 6 may still understate details the summaries left out.
- "The Cambridge study" is my best identification. If you meant a different one, tell me which and I will rework section 6.
- Figures for the Di Mino claim differ between sources and over time. I used the author's own page for the current numbers. Two Greek Reporter articles on it could not be opened.
- Corrections of 18 December 2026, checked against the live pages: the Rutgers and Cambridge review is unconfirmed, the LevelHeads data-quality finding has no count and no released data, and the Adkins article covers only the Di Mino claim.
- Dates and counts in the history sections are approximate, as they are in the scholarship. Corpus totals differ by edition and by what counts as an inscription.
- The odds in section 9 are my judgement, offered to set expectations, not a calculation.

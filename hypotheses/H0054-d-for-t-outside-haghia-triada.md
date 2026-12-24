---
id: H0054
title: Outside Haghia Triada, Linear A words recur in Linear B with D and T signs exchanged
date: 2026-12-24
layer: interpretation
track: names
builds_on: [H0046]
status: registered
---

## Claim

H0046 is dead: on the whole list the five consonant changes give no more Linear B partners than nonsense does. In its third pass the adversary (batch 6) cut the list by site and found the whole excess outside Haghia Triada. Among 310 word types of 2+ signs there: 17 exact matches under the five changes against 7.18 (p 0.001), and 9 against 2.95 (p 0.001) with D and T exchanged either way, 8 of them a Linear A D sign for a Linear B T sign. At Haghia Triada: 6 against 7.01. The cut was chosen after the counts were seen and 12 of the 17 matches are two-sign words, so this is not evidence yet. If the scribes outside Haghia Triada wrote with D signs what Linear B writes with T signs, new texts from those sites will show the same.

## Prediction

In the locked documents that are not from Haghia Triada, among word types of 2+ signs that do not occur in the open split: the number that become a Linear B word when every D sign is replaced by the T sign of the same vowel, or every T sign by the D sign, is above the nonsense null with p below 0.05.

## Test

- Script: to be written against `tools/series_shift.py --pairs "T>D,D>T" --min-len 2` and the site cut of `tools/adversary/b6_r3.py --site not-ht`, which hold the count and the null used here
- Data: the locked documents. Not available to the agent that wrote this file.
- Statistic: exact matches under the two changes, each word counted once
- Null baseline: nonsense lists that keep the count of every sign at every position of every word length, 2,000 lists

## Kill condition

p at or above 0.05 with 300 or more new word types from sites other than Haghia Triada. With fewer types the lead stays open without a verdict: at the rate seen in the open split a list of that size is the smallest on which a miss would mean something. The locked fifth is expected to hold fewer, so it can confirm this lead but not kill it.

## Free choices

- D and T both ways, pooled, and not the five changes of H0046: 1
- Each word counted once: 1
- Sites other than Haghia Triada, as the adversary cut them: 1
- Only types absent from the open split: 1

## Controls

- From batch 6, third pass, on the open split and for the five changes: Linear B documents against the rest of Linear B at the same length profile pass in 1 of 40 lists; dictionary lists of other languages reach p 0.002 in 0 of 106; words with their sign order destroyed show no excess; a random cut of the texts gives a part as high in 2 of 300 cuts.
- The same pass against the reading: the cut by site was one of six cuts tried, and at Haghia Triada it is the mirror images of the named changes that stand above chance.

## Outcome

- Not run. The test needs the locked documents, which the agent cannot read. It is the owner's to start.
- Adversary verdict, 2026-12-24: not reviewed. The lead is the adversary's own (batch 6, third pass); the attacks listed there are not a review of this file. Note: the 9 and the 17 are sums over changes; with each word once the five changes give 13 against 6.30, p 0.0025, and no such figure is reported for D and T alone.
- Ledger status, 2026-12-24: Open. Not run; it needs the locked documents. As the kill condition stands, the locked fifth can confirm the lead but is not expected to be able to kill it.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): NO VERDICT, status unchanged: size 47 new types outside Haghia Triada, count 1 against 0.09 expected, p 0.0920, Holm p 0.5517; one hit, p not below 0.05, and a miss counts only from 300 types. 102 locked records are not from Haghia Triada by site name and by id. Status after: Open.

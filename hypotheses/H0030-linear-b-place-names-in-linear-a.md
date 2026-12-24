---
id: H0030
title: Linear B place names of Crete stand in Linear A more often than other Knossos words
builds_on: [H0010]
date: 2026-12-24
layer: interpretation
track: names
status: registered
---

## Claim

The toponyms of the Knossos tablets answer to Linear A words more often than other Knossos words of the same length and frequency.

## Prediction

`tools/names_places.py --corpus la`: more listed places match than in decoy lists, p below 0.05.

## Test

- Script: `tools/names_places.py` (rules in `tools/names_common.py`)
- Data: open split, real sign names; Linear A word types of 2+ signs, clean
- List, fixed: ko-no-so pa-i-to a-mi-ni-so ku-do-ni-ja tu-ri-so su-ki-ri-ta se-to-i-ja di-ka-ta u-ta-no ru-ki-to wi-na-to ra-su-to ku-ta-to e-ko-so ti-ri-to pu-na-so a-pa-ta-wa su-ri-mo si-ja-du-we do-ti-ja da-*22-to *56-ko-we tu-ni-ja. Source: J. K. McArthur, Place-Names in the Knossos Tablets (Minos Suppl. 9, 1993). Written from the model's memory of that literature, not checked against the book. Entries absent from the clean Knossos words drop out.
- Rule "near": not an exact match, and some Linear A word has all signs equal except the vowel of the last sign (same consonant). Rule "exact": sign for sign.
- Statistic: number of listed places matching. Primary: near. Secondary: exact, and exact or near.
- Null baseline: 10,000 decoy lists drawn from Knossos word types not on either list, matched in length and token-frequency band
- 2-sign places (da-wo ra-to qa-ra qa-mo e-ra ra-ja) are listed only, with no test

## Kill condition

Near: p at or above 0.05. The near result is the one that decides; the exact result cannot rescue it, because it is not blind.

## Free choices

- List membership: 1 list, fixed before the run
- Rules: 3 run, 1 decides
- Not blind: H0010 already showed that PA-I-TO and SE-TO-I-JA match exactly. H0012 counted final-vowel changes against Knossos without listing the words.

## Controls

- Linear B cuts 1 to 3: exact 15, 12, 15 of 21 (p 0.0001, 0.016, 0.0003), so the test finds places where the answer is known. Near 0, 1, 1: no effect, as Greek place names do not vary their final vowel. The near rule therefore has no positive control.
- Synthetic 1 and 2: 0 matches under every rule

## Outcome

- 2026-12-24, script at commit ff79082, `--corpus la`, 10,000 decoy lists.
- Near (decides): 0 of 21 listed places; decoys mean 0.23, maximum 2; p 1.0. Two matches would have been needed for p below 0.05.
- Exact (not blind): 2 of 21 (PA-I-TO, SE-TO-I-JA); decoys 0.00, maximum 0; p 0.0001. Both were known from H0010.
- Kill condition met. Ledger status (proposed): Dead. The exact count stands as a description, not as a test.
- Adversary verdict, 2026-12-24: not reviewed
- Ledger status, 2026-12-24: Dead, kill condition met

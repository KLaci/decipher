---
id: H0039
title: Linear A words share stems more often than nonsense words do
date: 2026-12-24
layer: structure
track: affixes
builds_on: [H0008, H0009]
status: registered
---

## Claim

No pair of endings recurs on two stems (H0009), but that test never asked whether stems are shared at all. They are: more Linear A word types differ only in their last sign, or are another type plus one final sign, than in nonsense words with the same signs at the same positions.

## Prediction

`tools/stem_share.py --corpus la`: the statistic "suffix side" is above the nonsense null with p below 0.01. The prefix side is reported.

## Test

- Script: `tools/stem_share.py`
- Data: open split, clean word types of 2+ signs
- Statistic: pairs of types of equal length (3+ signs) that differ only in the last sign, plus types (3+ signs) whose first signs without the last are a type themselves
- Null baseline: 1,000 nonsense word lists. Signs are swapped between types of the same length at the same position while all types stay distinct, which keeps the frequency of every sign at every position of every word length.

## Kill condition

p of the suffix side at or above 0.05.

## Free choices

- Types, not tokens: 2
- Shortest stem 2 signs: 2 (1 or 2)
- Null keeps positional frequencies per word length; a looser null would be easier to beat: 1
- Suffix side registered, prefix side reported: 2

## Controls

- Synthetic language with no grammar, 8 seeds, run before registration to check the null: p below 0.05 in 1 of 8 for the suffix side (0.007, an unlucky draw), 0 of 8 for the prefix side.
- Linear B cut to Linear A size, 5 seeds: expected to pass clearly, Greek inflects.
- Linear A with all signs redealt (`mix`), 5 seeds: expected empty.

## Outcome

- 2026-12-24, script at commit 6780f8b, 1,000 nonsense lists. Outputs: `out/H0039/`.
- Linear A, 584 word types: suffix side 77 against a nonsense mean of 49.0 (z +4.21, p 0.0010, the floor). Prediction met.
- Prefix side, reported: 63 against 37.5 (z +4.26, p 0.0010).
- Linear B cut to Linear A size, 5 seeds, 300 lists each: suffix side 49 to 79 against 16.5 to 23.4 (z +8.2 to +12.0) in 5 of 5. Prefix side z +1.4 to +3.7, below 0.01 in 3 of 5.
- Linear A with signs redealt, 5 seeds: suffix side p 0.30 to 0.91 in 5 of 5; prefix side below 0.05 in 1 of 5 (p 0.0066).
- Kill condition not met.
- What the numbers show beyond the prediction (post hoc): in Linear A the two sides are equally strong, and the suffix side is about half as strong as in Linear B. In Linear B the suffix side is three times as strong as the prefix side. Linear A words come in families that differ at the front as often as at the end.
- Adversary verdict, 2026-12-24: WEAKENED (batch 5, Q1): the count stands, the reading as suffixes and prefixes does not
- Ledger status, 2026-12-24: Probable. Shared first or last signs exceed the null, without showing affixes.
- Locked score, 2026-12-24, run at commit ad8200f (report commit a5a8014): PASS, passed on the locked documents (uncorrected, p 0.0068): size 131 new types of 2+ signs, count 31 against 19.30 expected, p 0.0068. Suffix side only. Status after: Probable.

# Statistician: review of the locked scoring plan, before the run

Date: 24 December 2026. Plan and script at commit 1ec7896. Nothing was run on the locked documents and no locked text or upstream corpus was opened.

Check script: `tools/statistician_locked_check.py` (run with `.venv/bin/python -I`). All figures below are its output unless a file is named.

Verdict: the arithmetic and the script are sound. I do not sign the rules until R1 to R4 below are written into the plan.

## Task 1: tails, Holm, mc_p

| Function | Reference | Cases | Largest difference |
|---|---|---|---|
| hyper_sf | scipy hypergeom.sf, population 0 to 30, 200, 1000 | 51,461 | 4.4e-16 |
| binom_tail | scipy binom.sf, n 0 to 200, every k | 20,301 | 7.8e-16 |
| pb_tail | enumeration | 2,685 | 2.2e-16 |
| pb_tail, equal p | scipy binom.sf | 9,150 | 3.7e-15 |
| conv_tail | enumeration | 2,637 | 3.3e-16 |
| holm | own reference and step-down decisions, 20,000 vectors | 20,000 | 0, no decision differs |

Edges: empty population p = 1.0, k above the maximum p = 0, empty pb_tail at k = 0 p = 1.0, binom_tail(0, 0) = 1.0. Hand example [0.01, 0.04, 0.03, 0.005] gives [0.03, 0.06, 0.06, 0.02] by hand and by holm(). mc_p(3, [1,3,5,0]) = 0.6 = (1+2)/5. The smallest Monte Carlo p of every promote test (at most 0.0005) is below 0.05/9 = 0.0056, so shuffle counts do not block a promotion. No fault found.

## Task 2: verdict logic against the plan and the lead files

| Test | Script against plan table | Script against the hypothesis file |
|---|---|---|
| confirm tests, H0033, H0040, H0042 | pass line, minimum hits and NEED match | deviations are the ones the plan lists; see notes |
| H0043 | match | match on kill (p >= 0.05, 3+ stems). See note 1 |
| H0044 | match | match (5+ W signs; doubled signs skipped as in `b3_n1.py`) |
| H0047 | match | match (5+ testable; FAIL at p >= 0.05 or under 2 hits) |
| H0048 | match | match (15+ uses) |
| H0053 | match | match; "texts of 2+ words" comes from `build()` in `b6_r1.py`, not from the file's text |
| H0054 | match | match (PASS at any size; FAIL only from 300 types) |

No mismatch in pass condition, kill condition or no-verdict count. Notes (cases to know, not script faults):

1. H0043 with 3+ stems, p below 0.05 and only 1 pair inside the set is NO VERDICT. The file's prediction (2+ pairs) fails there, and its kill condition is not met. The plan's table does not name this case.
2. H0013 with 13+ entries, 1 hit and p below 0.05 is a FAIL (the plan asks for 2 hits), and FAIL takes H0013 from Open to Dead. This follows the table.
3. H0040's registered kill condition includes p of B (larger value first) at 0.05 or more. The plan reports B without a verdict. The ledger row already says the general order is not shown, so this is acceptable, and the outcome line should say it.

## Task 3: power run

The PASS column and all 60 size percentiles of the plan's table agree with `out/locked/power-400.json`.

Sizes "from which a miss counts". The plan's words are "the smallest size from which at least 80 percent of the parts passed".

| Test | NEED in script | Parts at NEED (passed/all) | Smallest size, all parts at or above it pooled | Smallest size with every exact size above it at 80 percent | Supported? |
|---|---|---|---|---|---|
| H0028 | 8 | 21/23 | 5 | 8 | yes, matches the exact-size reading |
| H0005a | 10 | 13/13 | 4 | 7 | 80 percent holds; not the smallest |
| H0005b | 15 | 29/32 | 6 | 14 | 80 percent holds; not the smallest |
| H0006 | 32 | 17/18 | 17 | 31 | 80 percent holds; not the smallest |
| H0007 | 16 | 19/20 | 9 | 10 | 80 percent holds; not the smallest |
| H0013 | 13 | 7/7 | 12 | 13 | yes; only 17 of 400 parts reach it |
| H0024 | 8 | 20/20 | 3 | 5 | set to 8 on purpose, stated |
| H0040 | 8 | no part has 8 | 5 | 5 | set to 8 on purpose; no part ever reached it (largest size 6) |

Every NEED is at or above the size the data support, so none makes a false FAIL more likely than the rule allows. But the rule as written does not produce 10, 15, 32 and 16 under either reading (R4).

Tests marked "never". Read on sizes with 20 or more parts, none reaches 80 percent (best: H0001 0.69, H0039 0.68, H0042 0.64, H0010 0.61, H0014 0.29, H0033 0.14). In thin tails two do: H0039 at 162 types or more (9 of 11 parts) and H0010 at 130 or more (1 of 1). "Never reach 80 percent" should say "on 20 or more parts". No change of NEED is needed.

## Task 4: multiplicity and status rules

| Question | Answer |
|---|---|
| Are false promotions controlled? | Yes if every promote p is valid. A promotion needs PASS and Holm below 0.05, so promotions are a subset of Holm's rejections over a fixed 9, and the family-wise rate is at most 0.05. NO VERDICT tests keeping their p in the ranking does not break this. H0040's p is not valid (R2). |
| Can a status rise through confirm? | No. Rule 2 gives only unchanged or one step down. The words "confirmed on the locked documents" are a claim made without correction over 11 tests (advised A3). |
| One outcome for every family and verdict? | promote and confirm: yes. H0005: not for all 9 verdict pairs (R3). |
| Agreement with ledger rule (1), known-answer control | Not settled for the promote family (R1). |
| Agreement with ledger rule (2), adversary review | Rule 5 handles it for the six leads. H0013 and H0014 stay capped by rule 3. |
| Agreement with ledger rule (3), other scripts and word lists | No conflict: nothing in the plan caps or raises on that ground. |

Row count: 26 rows Solid, Probable or Open in the main ledger table, 19 scored, 7 not. Agrees.

H0005 cases the plan leaves open: FAIL with NO VERDICT ("cut to the half that held", but no half held), and PASS with NO VERDICT (confirmed or not).

Can one observation promote? H0042 has no minimum: 1 use in a text of 200 words with 1 goods-followed place gives p = 0.005, Holm x9 = 0.045. H0033 has none either. Unlikely, but the rules allow it (A1).

H0040 and dependence. The binomial gives each occurrence its own coin, but the order is a property of a pair of signs. Eight repeats of one pair give p = 0.0039 where one coin gives 0.5. The open split has 28 pairs of 20 kinds, and occurrences and kinds differ in 114 of 400 parts. The adversary found the same at compound level (batch 5: p 1.0).

Chance of a promotion on parts of the open split (upper bounds, p at scale 0.25):

| Test | PASS | PASS and Holm below 0.05 |
|---|---|---|
| H0053 | 0.57 | 0.41 |
| H0048 | 0.57 | 0.31 |
| H0054 | 0.36 | 0.13 |
| H0047 | 0.17 | 0.04 |
| H0033 | 0.13 | 0.02 |
| H0040, H0042, H0043, H0044 | 0.00 to 0.10 | 0.00 |

The plan's "PASS" column overstates the chance of Probable. That is expected, and worth saying in the plan.

## Task 5: false kills the rules accept

Confirm tests, power-run parts at or above NEED that did not pass:

| Test | Parts at or above NEED | Not passed | Share |
|---|---|---|---|
| H0028 | 57 | 3 | 0.053 |
| H0005a | 382 | 0 | 0 |
| H0005b | 273 | 15 | 0.055 |
| H0006 | 272 | 1 | 0.004 |
| H0007 | 327 | 7 | 0.021 |
| H0013 | 17 | 0 | 0 (on 17 parts only) |
| H0024 | 191 | 0 | 0 |
| H0040 | 0 | 0 | unknown, no part that large |

At least one false FAIL among these eight: 0.058 of parts. H0005 loses a step (both halves FAIL): 0 of 400. These are lower bounds for real new text, since the claims were found on the open split.

Leads:

| Lead | FAIL, share of all parts | FAIL, share of parts with a verdict |
|---|---|---|
| H0043 | 399/400 | 399/399 |
| H0044 | 0.14 | 55/70 = 0.79 |
| H0047 | 0.16 | 64/131 = 0.49 |
| H0048 | 0.22 | 88/316 = 0.28 |
| H0053 | 0.07 | 27/256 = 0.11 |
| H0054 | 0 | 0/143 |

The plan's rates for H0048 (22), H0047 (16), H0044 (14) and H0053 (7 percent) agree with the file as shares of all parts. Given that a verdict is reached, they are much higher for H0044 and H0047. "H0043 is killed in every part" is 399 of 400 (the other has no verdict).

## Required before the run

- R1. Say for each of the 9 promote tests whether ledger rule (1) caps it (a method that has not recovered a known answer from a solved script cut to size stays at Open). Plan rule 1 gives Probable on a Holm pass, rule 3 keeps "caps of the ledger", and no lead has a stated cap, so two outcomes are possible. What the files show: H0033 and H0042 have a Linear B pass; H0053 a partial one (4 of 7 known signs); H0043 says it has no positive control; H0047 has a planted synthetic control and an empty Linear B; H0044, H0048, H0054 and H0040 show no recovery of a known answer by this test at size. My reading of the rule as written: only a test with a recorded recovery may go to Probable; the others stay Open with "passed on the locked documents". If the owner wants otherwise, write that exception now.
- R2. H0040: make the unit the kind of pair (one coin per unordered pair of signs; exact tail by conv_tail), or require that version too below Holm 0.05 before a promotion. As scripted the p is not valid for repeated pairs.
- R3. H0005: write the outcomes for FAIL with NO VERDICT and PASS with NO VERDICT. Proposed: FAIL with NO VERDICT keeps the status, cuts the failed half and marks the other "not tested on the locked documents"; PASS with NO VERDICT is "one half confirmed", not "confirmed".
- R4. Correct the text on NEED sizes. State that the table's numbers govern and how they were chosen; 10, 15, 32 and 16 are not the smallest sizes at 80 percent (7, 14, 31 and 10 on the exact-size reading). Keeping the numbers is fine.

## Advised

- A1. Require 2 or more hits for a promotion on H0033 and H0042 (and H0054), as H0001, H0013 and H0047 require for a pass.
- A2. In each FAIL row of a lead give both rates of the table above.
- A3. Write confirm passes as "passed on the locked documents (uncorrected, p = ...)". H0005b, H0006 and H0007 share words; say so in each row, including when they FAIL together.
- A4. State in the plan that H0043 with 1 pair and p below 0.05 is NO VERDICT, and that H0013 with 1 hit at 13+ entries is a FAIL.
- A5. H0053: also report p with single signs dealt inside their own text, without a verdict. Its registered null compares across texts, and neither sign passes the within-text null on the open split.
- A6. H0054 is the adversary's own lead. Say in the row whether the review of the plan was made by a session that did not propose it.
- A7. Removing the deny rule in `.claude/settings.json` is a permission change. The owner should make it and restore it, or the two commands should be run by the owner; an agent message cannot authorise it.
- A8. Record the sha256 of `data/corpus/open.json` in the report head; the commit does not pin it.
- A9. "Never reach 80 percent" should read "on 20 or more parts".

## Reproduction

`--power 400 --scale 0.25` was rerun from an export of commit 1ec7896, with the locally built `data/corpus` linked in (it is not in git). Every size and every p of all 400 parts and 20 tests is identical to `out/locked/power-400.json`. The only differences are 26 verdicts that change from NO VERDICT to FAIL because NEED is now set: H0005b 15, H0007 7, H0028 3, H0006 1. These are the counts of Task 5.

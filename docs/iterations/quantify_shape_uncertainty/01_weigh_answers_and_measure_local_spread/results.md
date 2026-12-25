# Results: weigh the answers and measure the local spread (U1 and U2)

Run of 25 December 2026 on E2's 271 labelled cases, by the [plan](plan.md) at `67f89e52f`, code `d6a4171c9`.
The coordinator's go and its check of the run are in [decision_plan_coordinator.md](decision_plan_coordinator.md).
Everything here is descriptive. **No label, answer or pass line of E2 changes.**

## In short

1. **No pool holds a differing pair of candidates, in family A or in check D.**
   In each of the 160 label pools with a candidate, every candidate is the same point: areas within a factor 1.00005, S within 1e-6.
   The 35 ambiguous cases among them had stored areas 1.30 to 4.74 apart.
2. **This is the work of the outline's description, not of the data alone.**
   In 12 of those 35 cases a stored shape 1.3 away in area fits about as well as the family's answer (within 3.84 in S) or better, and lies outside the family.
   The refit leaves such a shape and runs to the family's one answer. **The rivals were not shown to be unlikely.**
3. **So U1's weights were never put to work:** no pool had two answers to weigh. The source's expected outcome for U1 is **not tested by weights**.
4. **A and D differ in the pairs they find in no case** (both find none). In 14 of the 38 ambiguous cases D has no candidate at all, so it says nothing of a pair there.
5. **Pools:** 144 complete, 24 partial, 103 empty. Rows under the flat density: row 1 none, row 2 none, row 3 five (all FEW), row 4 139, row 5 24.
6. **U2:** the 95% half-width of log area is 1.8% (MANY) and 3.1% (MIDDLE) in the median, and 10.8% on FEW. The whole-curve multiplier is 2.90 to 3.07. Area and permittivity are strongly and negatively correlated.
7. **Cost:** 38.4 core-hours and 7.5 million factorisations, against the 8 core-hours and 2.9 million projected. The run took 2 h 02 min on 20 workers. No fault, nothing parked.

## What was run

| | |
|---|---|
| Launch | 2026-12-25T15:59:19Z, one launch, detached, process 7376, `nice 10`, no stop on time |
| End | 2026-12-25T18:01:15Z, all seven parts with exit 0, no task parked |
| Workers | 20 (plan 02's rule: the other user ran nothing at the launch; about 3 of their threads were seen at 17:57 UTC) |
| Code | `d6a4171c9`, digest `9838eb79…`, pinned in `run.json`; checked at the start of every part |
| Inputs | E2's records, checked against E2's committed digests and tables before every part; nothing written into E2's folder |
| Check D's list | the frozen one, SHA-256 `e6cb67e7…`, committed in the run folder before the launch (`6f324c645`) |
| Tuned after the first answer | nothing |

| Part | Records | Wall | Core-hours | Factorisations |
|---|---|---|---|---|
| `label_refits` | 16,975 ends | 2,866 s | 15.8 | 4,181,510 |
| `rule_refits` | 4,907 ends | 1,060 s | 5.6 | 1,260,431 |
| `settle` (local checks) | 493 | 122 s | 0.6 | 135,490 |
| `family_c` | 133 pools | 408 s | 1.1 | 145,255 |
| `family_d` | 2,179 ends | 2,797 s | 15.2 | 1,764,610 |
| `settle_d` | 24 | 21 s | 0.04 | 7,615 |
| `tables` | | 42 s | | |
| **All** | | **7,316 s** | **38.4** | **7,494,911** |

The report, the only step that reads the truth, was run once after the tables were committed (`402f6918b`).

## Outcomes of the refits in family A

| Ends | Candidate | Edge | Minimum above the pass limit | No allowed start | No minimum |
|---|---|---|---|---|---|
| Label, 16,975 | 16,242 | 270 | 181 | 176 | 106 |
| FEW, 4,199 | 3,699 | 270 | 0 | 124 | 106 |
| MIDDLE, 7,070 | 7,022 | 0 | 0 | 48 | 0 |
| MANY, 5,706 | 5,521 | 0 | 181 | 4 | 0 |
| The rule's other ends, 4,907 | 4,702 | 86 | 38 | 47 | 34 |

- **Every edge and every "no minimum" is on FEW.** Every "minimum above the pass limit" is on MANY.
- **530 candidates moved 1.3 or more in area from their stored end** (FEW 399, MIDDLE 109, MANY 22), all in cases labelled ambiguous.
- **Eight pools have passing ends and no candidate:**
  - FEW 101, 107, 117 (labelled ambiguous). 101 stops at a cusp with S 8.72; 107 runs the full 200 steps to an outline of 1.1 cm² with a slow point; 117 mostly finds no minimum.
  - MANY 132, 154, 299, 328, 351 (E2's labels "Missed", 2, and "Default failed, area agrees", 3). Their family minimum has S 104 to 127, where the stored ends had 92 to 101. The areas agree within about 2%.
    So the 7-number family cannot fit these targets to the noise.

## Pools and rows

| Label pools | FEW | MIDDLE | MANY | All |
|---|---|---|---|---|
| Complete | 18 | 59 | 67 | 144 |
| Partial | 12 | 5 | 7 | 24 |
| Empty (no passing end) | 0 | 16 | 87 | 103 |
| With a candidate | 27 | 64 | 69 | 160 |
| Groups in a pool with a candidate | 1 in all | 1 in all | 1 in all | |
| Trusted | 11 | 55 | 69 | 135 |

Rule pools at 10 / 20 / 40 starts: 152 / 155 / 156 complete, 13 / 17 / 23 partial, 106 / 99 / 92 empty. None holds a pair.

| Row, flat density, fit resolution | FEW | MIDDLE | MANY | All | Of the 38 ambiguous |
|---|---|---|---|---|---|
| 1: a differing pair, both with weight | 0 | 0 | 0 | 0 | 0 |
| 2: a differing pair, one side weak | 0 | 0 | 0 | 0 | 0 |
| 3: no differing pair, wide | 5 | 0 | 0 | 5 | 3 |
| 4: no differing pair, narrower | 13 | 59 | 67 | 139 | 16 |
| 5: no pair found, pool partial | 12 | 5 | 7 | 24 | 19 |
| Empty | 0 | 16 | 87 | 103 | 0 |

- **Row 3:** FEW 119, 126, 128 (ambiguous) and FEW 122, 125 (unique), widths 0.28 to 0.53. None is trusted.
- **The rows are the same** at twice the resolution and under the size-sensitive density. On the common set of 128 pools no row changes under any density or resolution.
- **Simulation density:** 32 pools have no supported answer (FEW 6, MIDDLE 16, MANY 10): their one candidate lies outside the ranges the truths were drawn from.
- **Not trusted:** 25 pools (FEW 16, MIDDLE 9). In all 25 a probe rises outside 0.5 to 2 times the predicted rise; in 7 FEW pools the band passes 30% of the radius.
- **Step 4, the 38 ambiguous:** 19 "no pair, pool complete" (FEW 8, MIDDLE 10, MANY 1) and 19 "no pair found, pool partial" (FEW 12, MIDDLE 5, MANY 2). No weaker side exists, so no weight was compared with 0.05 or 0.01.

Figure: [rows by label](figures/rows_by_label.png). The planned figure of the weaker side is [empty](figures/weaker_side.png), since no case has a pair.

## The stored rivals of the family's answer (made after the run, not in the plan)

Asked by the coordinator after its recount; my own script gives its table exactly.
For each of the 38 ambiguous cases: the stored passing ends whose area is 1.3 or more from the family's answer, and the lowest stored S among them against the answer's S.

| Best stored rival | FEW | MIDDLE | MANY | Cases |
|---|---|---|---|---|
| Fits better than the family's answer | 5 | 2 | 0 | FEW 108, 112, 115, 123, 124; MIDDLE 163, 171 |
| Within 3.84 of it | 4 | 1 | 0 | FEW 104, 105, 106, 128; MIDDLE 177 |
| Within 9.21 | 2 | 3 | 0 | FEW 103, 126; MIDDLE 148, 149, 178 |
| Worse by more | 4 | 6 | 3 | FEW 109, 114, 119, 120; MIDDLE 101, 108, 115, 117, 144, 145; MANY 177, 306, 350 |
| No stored shape 1.3 from the answer | 2 | 3 | 0 | FEW 116, 118; MIDDLE 107, 136, 168 |
| No family answer | 3 | 0 | 0 | FEW 101, 107, 117 |

- **12 of the 35 cases with an answer** have a stored shape of another area that fits about as well or better.
- **What the refit did with the rivals:** of the 677 stored rivals in the 35 cases, 530 ran to the family's one answer, 125 had no allowed start and 22 ran to the edge. None stayed a second answer.
- **The rivals lie outside the family.** On MIDDLE they start 4 to 17 mm from the nearest family outline (median of a case); the other ends 1 to 6 mm.
- **MIDDLE 115:** all 6 rivals have no allowed start. **MIDDLE 117:** 23 of 24. "Partial" is the right word for both.
- **Caution on the stored S:** the stored fits have 34 numbers against 7, and most stopped at the noise level. A lower stored S alone does not make a rival likely.

## The rule read again

The first question of E2's rule became "a differing pair of candidates, both with weight above 0.05". No pool has a pair, so **the rule with weights never answers "measure more" by itself.** It does so only where a partial pool falls back to E2's answer.

| Right answers against E2's labels, all 271 | 10 starts | 20 starts | 40 starts |
|---|---|---|---|
| E2's rule | 257 | 258 | 256 |
| Rule with weights | 242 | 246 | 249 |
| Of the 38 "measure more": E2's rule | 25 | 27 | 27 |
| Of the 38 "measure more": with weights (fallback only) | 9 | 13 | 16 |
| The same without the fallback rows | 0 of 29 | 0 of 25 | 0 of 21 |
| Answers that change against E2's rule | 17 | 16 | 15 |
| of them "measure more" to "stop" / to "compute more" | 10 / 7 | 10 / 6 | 8 / 7 |
| Rows that rest on weights / empty pool / fallback | 152 / 106 / 13 | 155 / 99 / 17 | 156 / 92 / 23 |

- **The middle group** (15 "measure more", 12 needed): E2's rule 6 / 8 / 8, with weights 3 / 5 / 5. Both fail the reading, as in E2.
- **The weighted reference** (the same decision on the label pool, 24 partial pools left out, 247 cases): 185 "compute more", 62 "stop", **no "measure more"**.
  It differs from E2's right answer in the 19 ambiguous cases with a complete pool (12 to "stop", 7 to "compute more").
  Against it the rule with weights is right in 246 / 245 / 245 of 247, E2's rule in 237 / 236 / 234.
- **No answer changes** under the size-sensitive or the simulation density, or at twice the resolution (common sets of 123 / 124 / 126 rows).
- E2's stored rows, costs, failed calls and unknown work were reproduced exactly before the rule was read again; the code refuses otherwise.

**This is no verdict on E2's rule.** The weighted reference is "one answer in the 7-number family", which the section above shows is not "one answer in the data".

## Gaps in S

| Stored end against the lowest stored S of its pool | FEW | MIDDLE | MANY |
|---|---|---|---|
| Ends | 4,199 | 7,070 | 5,706 |
| Above 3.84 | 2,653 | 3,882 | 2,211 |
| Above 15.51 | 79 | 577 | 872 |
| Highest | 23.5 | 34.3 | 43.5 |

- **Among the candidates of a pool the gap is nil** (at most 1.8e-8): they are one point.
- **A stored end against the family's answer** (two spaces): negative for 347 FEW, 1,021 MIDDLE and 567 MANY ends. The stored fit, with more numbers, often lies below the family's minimum.
- So 1,528 of the 16,975 stored passing ends sit more than 15.51 above the best stored end. **Their weights could not be read:** none is a minimum in the family; each refit ran to the pool's one answer or failed.

## Check D (one more outline term) and check C

- **Pairs:** in A only 0, in D only 0, in both 0, in neither 38.
- **D's ends, 2,179:** 1,250 candidates, 799 edges, 124 without an allowed start, 6 without a minimum. 24 of the 38 cases have a candidate, one point each.
- **No candidate in D in 14 cases:** FEW 101, 105, 106, 107, 108, 115, 117, 123, 124; MIDDLE 101, 144, 168, 171, 177. Their ends are edges or have no allowed start; a MIDDLE edge took 20 to 100 s.
- **MIDDLE and MANY, every end read (18 cases):** D's pool is complete in 3 only (MIDDLE 163, 178; MANY 350). D's row agrees with A's in 9.
  - **MIDDLE 163 is wide in D:** width 0.384 against 0.074 in A (row 3 against row 4). It is also one of the 12 cases above.
  - **D is trusted in none** of the 13 MIDDLE and MANY cases where it has a candidate.
- **FEW is sampled** (8 ends a case, 160 in all): 71 candidates, 70 edges. No FEW case is called complete in D.
- **Check C** (133 pools on MIDDLE and MANY): 103 candidates, 28 edges, 2 without a minimum. S is lower by 0.05 to 29.9 (median 2.4); the area stays within 0.92 to 1.02 of A's; the width is 0.98 to 4.1 times A's (median 1.1).

So one more term does not bring back a second answer, but it often has no minimum, and where it has one the spread is wider and not trusted.

## The ends on which a label rests alone

All 12 such ends, in the plan's 11 cases, are candidates and join their pool's one group: MIDDLE 107, 108, 136, 148, 163, 168, 178; FEW 114, 116 (two ends), 118; MANY 350.
Each pool is complete; 10 of the 12 are in trusted pools (not MIDDLE 136 and 148). Nothing is concluded about U4's reasons.

## U2: the local spread at the best candidate

Complete pools; smallest, median and largest.

| | FEW (18) | MIDDLE (59) | MANY (67) |
|---|---|---|---|
| 95% half-width of log area | 0.038 / 0.108 / 0.263 | 0.017 / 0.031 / 0.078 | 0.012 / 0.018 / 0.062 |
| Full 95% width of log area | 0.077 / 0.216 / 0.527 | 0.035 / 0.062 / 0.155 | 0.023 / 0.035 / 0.124 |
| Pools at 0.262 (log 1.3) or more | 5 | 0 | 0 |
| sd of log permittivity | 0.016 / 0.025 / 0.085 | 0.003 / 0.009 / 0.021 | 0.002 / 0.006 / 0.011 |
| Correlation, log area and log permittivity | -0.992 / -0.961 / -0.773 | -0.967 / -0.888 / -0.614 | -0.956 / -0.857 / -0.524 |
| Growth of either spread when the other is free | 1.57 / 3.66 / 7.77 | 1.27 / 2.17 / 3.93 | 1.17 / 1.94 / 3.42 |
| Largest sd of the normal move, over the radius | 0.052 / 0.080 / 0.816 | 0.018 / 0.037 / 0.100 | 0.009 / 0.015 / 0.064 |
| Whole-curve multiplier | 2.90 / 2.94 / 3.07 | 2.93 / 3.01 / 3.06 | 2.92 / 2.99 / 3.06 |
| Share of 20,000 draws inside at the multiplier | 95.4% to 97.3% | 95.3% to 96.8% | 95.3% to 96.9% |
| The same at 1.96 | 59.7% to 68.6% | 56.7% to 65.8% | 55.4% to 64.2% |

- **Against the source's expected outcome:** the half-width is "a few percent" on MIDDLE and MANY, where N is 5 and 10 times p. On FEW (N = 2.5 p) it is 4% to 26%, median 11%.
  The multiplier is near 3 and the correlation strongly negative, as expected.
- **Trusted pools only:** FEW 11 pools, full width 0.077 to 0.237, none at 0.262 or more. MIDDLE 53 and MANY 67 are as above.
- **Partial pools, at the best candidate found:** FEW 9 pools, full width 0.24 to 0.90, 7 at 0.262 or more, none trusted. MIDDLE 5 pools 0.09 to 0.17; MANY 2 pools 0.085.
- **Over all 160 pools with a candidate** the median full width is 0.245 (FEW), 0.066 (MIDDLE), 0.036 (MANY); the coordinator's recomputation from q and H agrees in all 160.
- **The multiplier check** holds in all 160 pools. It checks the formula on the linear model and says nothing about coverage of the true shape.

Figure: [widths by data size](figures/widths_by_data_size.png).

## Beside the truth (description only)

| Data | Area of the candidate over the true area: smallest / quartiles / largest |
|---|---|
| FEW (27) | 0.819 / 0.948 / 0.975 / 1.01 / 1.17 |
| MIDDLE (64) | 0.953 / 0.984 / 0.998 / 1.01 / 1.05 |
| MANY (69) | 0.952 / 0.993 / 0.999 / 1.01 / 1.03 |

No pair exists, so "is the heavier side nearer the truth" has no case.

## Local checks

- **All 493 checks at first members in A and all 24 in D are minima.** So no retry after a failed check ran on real records; that path still rests on planted records and two retries by hand.
- H at twice the resolution agrees within 4.2e-8. The weakest scaled singular value of J is 0.021 at the least (limit 1e-4).
- **J against differences is above 1e-6 at one point:** the answer of FEW 123 (four checks of the same point), 4.8e-6 in the worst outline column. Everywhere else it is below 1e-6. The plan flags this; it changes no outcome.

## Failures and what was not as planned

- **The cost projection was low by a factor of five.** The dry run had no FEW case without a candidate in A and no MIDDLE case with edges only in D.
  - FEW in A cost 15.9 of the 21.5 core-hours of the refits: an end that runs to the edge took 35 s (FEW 101) to 160 s (FEW 107) in the mean, against 1 s for a candidate.
  - D on MIDDLE cost 13.7 core-hours: five cases give edges only.
  - My end times given during the run were too early three times; I corrected each with the coordinator. Nothing was stopped.
- **One refit had failed solves:** 28 calls in one rule end of FEW 117 (an edge). They are counted and priced by E2's own accounting.
- **Eight label pools with passing ends have no candidate**, and 25 pools with a candidate are not trusted (above).
- **Paths that no real record reached:** a differing pair, rows 1 and 2, the weaker side, the heavier-nearer count, and a retry after a failed local check.
- **Not in the plan:** the table of stored rivals, made after the run at the coordinator's request.

## Conclusions

1. **What may be said:** once the outline is held to 7 numbers, the data leave one answer wherever a pool is complete (144 pools, 19 of them labelled ambiguous). One more outline term does not bring a second answer back.
2. **What removes the second answer is the outline's description, not the data alone.** In 12 of 35 ambiguous cases a stored shape of another area fits about as well or better and lies outside the family.
3. **What may not be said:** that E2's labels were wrong, that the rivals are unlikely, or that the data settle the shape.
4. **U1 by weights is not tested.** No pool had two answers, so no weight was ever compared with 0.05 or 0.01, under any density.
5. **U2 holds as a local statement in the family:** a few percent of half-width on MIDDLE and MANY, about 11% on FEW, multiplier near 3, strong negative correlation between area and permittivity.
   On FEW it is trusted in 11 of 27 pools only, and it describes the valley of the family, not the spread over the stored rivals.
6. **The family has limits of its own:** no minimum on three FEW cases, and a minimum above the pass limit on five MANY cases.

## Limits

- E2's cases have all been seen; this is a second reading, not a test. Coverage of the true shape is U5.
- The weights, rows and widths are those of family A. Check D is trusted nowhere and complete in 3 of 18 cases.
- "One answer" is counted only for a complete pool with one group. A partial pool says "no pair found", never "no pair".
- The stored S of a rival comes from a fit with 34 numbers that mostly stopped at the noise level; it is no likelihood.

## Evidence

- Run folder: [`results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/`](../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/)
  - [`summary.md`](../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/summary.md) and `summary.json`: the report, every table by pool, density and resolution.
  - `refits.csv.gz` (24,061 refit lines), `pools.json.gz`, `checks.json.gz`, `spreads.json.gz`, `rule_again.json`, `families.json`, `work.json`.
  - `run.json` (pins), `launch.log`, `launch.state`, `d_list.json`, `local_records.sha256` (digests of the local records, which are not committed).
- Coordinator's recount: `experiments/quantify_shape_uncertainty/coordinator_checks/recount_label_pools.py`.
- My own checks, from the committed tables alone, in `experiments/quantify_shape_uncertainty/investigator_checks/` (argument: the run folder):
  - `agreement_of_candidates.py`: the spread of the candidates inside each pool, without the grouping code;
  - `stored_rivals.py`: the table of stored rivals;
  - `first_counts.py`: outcomes, pools, rows and pairs.
- The run's code pin no longer holds for a relaunch in this folder: check scripts were added to the package after the run ended.
- Reviews: [plan](review_plan_codex.md), [code](review_code_codex.md). Dry runs: `results/shape_uncertainty/2026-12-25_dry_run_throwaway/` and `…_dry_run_2_throwaway/`.

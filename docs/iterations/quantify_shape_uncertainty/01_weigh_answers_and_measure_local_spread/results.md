# Results: weigh the answers and measure the local spread (U1 and U2)

Run of 25 December 2026 on E2's 271 labelled cases, by the [plan](plan.md) at `67f89e52f`, code `d6a4171c9`.
The coordinator's go and its check of the run are in [decision_plan_coordinator.md](decision_plan_coordinator.md).
Revised after [Codex's review of the results](review_results_codex.md) and [the coordinator's decision on it](decision_results_coordinator.md): wording and counts only, no rerun. See [Review](#review).
Everything here is descriptive. **No label, answer or pass line of E2 changes.**

## In short

1. **In the seven-number family A, refitting E2's passing ends found one candidate group in each of 144 complete label pools, including 19 of the 38 labelled ambiguous.**
   The other 19 ambiguous pools were partial. No second group was available to weigh. **The rivals' weights remain unknown.**
   - "Complete" speaks of the passing ends that were tried. It gives no guarantee about other minima, even within A.
   - In each of the 160 label pools with a candidate, all candidates found are one point: areas within a factor 1.00005, S within 1e-6.
2. **FEW 124 shows that another area can fit better inside family A.** There 149 ends reach the candidate (S 22.67, 16.4 cm²), and 49 ends stop at an edge of the family with S 17.40 (17.41 at twice the resolution) and 9.66 cm².
   The edge is 1.70 times smaller in area and fits better at both resolutions. It failed the stationarity and conditioning checks, so it is no candidate and earns no weight. It is a passing shape all the same.
   FEW 103 has one such end (S 25.07 at 11.3 cm², against the candidate's 17.83 at 31.0 cm²). No other pool with a candidate has one.
3. **In 12 of the 35 ambiguous cases with a candidate, a stored shape 1.3 away in area fits about as well as the candidate (within 3.84 in S) or better** (made after the run). Two cautions:
   - All 12 of those stored fits stopped at the noise level, as did 591 of the 677 stored rivals. Further fitting could lower their S, and change their area too.
   - E2's stored outlines are more flexible and can fit noise. Their 34 numbers include freedom to slide points along the outline, so they overstate the count of shape parameters.
     The cuts 3.84 and 9.21 describe gaps across two different models. They give no odds and no confidence level.
4. **The run cannot say what removed the second group.** The family, the projection of each start onto it, and the candidate checks all play a part. The rivals were not shown to be unlikely.
5. **So U1's weights were never put to work.** The source's expected outcome for U1 is **not tested by weights**.
6. **Check D (one more outline term) found no differing pair either.** In 14 of the 38 ambiguous cases D has no candidate at all, so it says nothing of a pair there. A and D differ in the pairs they find in no case.
7. **Pools:** 144 complete, 24 partial, 103 empty. Rows under the flat density: row 1 none, row 2 none, row 3 five (all FEW), row 4 139, row 5 24.
8. **U2**, in the 18 / 59 / 67 complete pools of FEW / MIDDLE / MANY: the median 95% half-width of log area is 10.8% / 3.1% / 1.8%. The whole-curve multiplier is 2.90 to 3.07. Area and permittivity are strongly and negatively correlated.
9. **Cost:** 38.4 core-hours, 4.8 times the 8 projected, and 7,630,996 factorisations in all, against 2.9 million. The plan called its projection a low estimate and set no stop on time. The run took 2 h 02 min on 20 workers. No fault, nothing parked.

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

**Two agreed departures from the source, both in the plan:**
- family A has fixed outline directions (7 numbers and log permittivity), in place of "the normal-move harmonics";
- the two resolutions are E2's (modal cutoff 24 with workspace 48, and 48 with 96), in place of 64 and 128 nodes.

| Part | Records | Wall | Core-hours | Factorisations at the fit's resolution | At twice the resolution |
|---|---|---|---|---|---|
| `label_refits` | 16,975 ends | 2,866 s | 15.82 | 4,181,510 | 87,015 |
| `rule_refits` | 4,907 ends | 1,060 s | 5.64 | 1,260,431 | 25,145 |
| `settle` (local checks) | 493 | 122 s | 0.59 | 135,490 | 7,395 |
| `family_c` | 133 pools | 408 s | 1.08 | 145,255 | 2,225 |
| `family_d` | 2,179 ends | 2,797 s | 15.22 | 1,764,610 | 13,945 |
| `settle_d` | 24 | 21 s | 0.04 | 7,615 | 360 |
| `tables` | | 42 s | | | |
| **All** | | **7,316 s** | **38.39** | **7,494,911** | **136,085** |

That is **7,630,996 factorisations in all**; 28 failed calls are counted apart.
Check C ran on 133 pools, not the 138 projected: five MANY pools have no candidate to start it from.
The report, the only step that reads the truth, was run once after the tables were committed (`402f6918b`).

## Outcomes of the refits in family A

| Ends | Candidate | Edge | Ended above the pass limit | No allowed start | No minimum |
|---|---|---|---|---|---|
| Label, 16,975 | 16,242 | 270 | 181 | 176 | 106 |
| FEW, 4,199 | 3,699 | 270 | 0 | 124 | 106 |
| MIDDLE, 7,070 | 7,022 | 0 | 0 | 48 | 0 |
| MANY, 5,706 | 5,521 | 0 | 181 | 4 | 0 |
| The rule's other ends, 4,907 | 4,702 | 86 | 38 | 47 | 34 |

- **Among the label ends, every edge and every "no minimum" is on FEW, and every end above the pass limit is on MANY.**
  The rule's other 38 ends above the limit are 36 on MANY and two on MIDDLE 129 (`change_0009_extend_nearer`, `change_0027_extend_nearer`).
- **In trusted pools only** (135 pools): FEW 1,125 ends, all candidates; MIDDLE 5,967 ends, 5,958 candidates and 9 without an allowed start; MANY 5,525 ends, 5,521 candidates and 4 without an allowed start.
  The generated summary gives this table over all pools only.
- **530 candidates moved 1.3 or more in area from their stored end** (FEW 399, MIDDLE 109, MANY 22), all in cases labelled ambiguous.
- **Eight pools have passing ends and no candidate:**
  - FEW 101, 107, 117 (labelled ambiguous): the refits found no qualifying candidate. 101 stops at a cusp with S 8.72; 107 runs the full 200 steps to an outline of 1.1 cm² with a slow point; 117 mostly finds no minimum.
  - MANY 132, 154, 299, 328, 351 (E2's labels "Missed", 2, and "Default failed, area agrees", 3): their refits ended at a point with S 104 to 127, where the stored ends had 92 to 101. The areas agree within about 2%.
    This shows only that these refits missed the data limit.

## Pools and rows

| Label pools | FEW | MIDDLE | MANY | All |
|---|---|---|---|---|
| Complete | 18 | 59 | 67 | 144 |
| Partial | 12 | 5 | 7 | 24 |
| Empty (no passing end) | 0 | 16 | 87 | 103 |
| With a candidate | 27 | 64 | 69 | 160 |
| Groups found in a pool with a candidate | 1 in all | 1 in all | 1 in all | |
| Trusted | 11 | 55 | 69 | 135 |

Rule pools at 10 / 20 / 40 starts: 152 / 155 / 156 complete, 13 / 17 / 23 partial, 106 / 99 / 92 empty. No pair was found in any.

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
- **Step 4, the 38 ambiguous:** 19 "no pair, pool complete" (FEW 8, MIDDLE 10, MANY 1) and 19 "no pair found, pool partial" (FEW 12, MIDDLE 5, MANY 2).
  No second group was found, so no weight was compared with 0.05 or 0.01. "No pair" is said of the candidates found among the ends tried.

Figure: [rows by label](figures/rows_by_label.png). The planned figure of the weaker side is [empty](figures/weaker_side.png), since no pair was found.

## The stored rivals of the candidate (made after the run, not in the plan)

Asked by the coordinator after its recount; my own script and Codex's give its table exactly.
For each of the 38 ambiguous cases: the stored passing ends whose area is 1.3 or more from the candidate's, and the lowest stored S among them against the candidate's S.
**The cuts here are the literal 3.84 and 9.21.** They compare two different models and are no odds.

| Best stored rival | FEW | MIDDLE | MANY | Cases |
|---|---|---|---|---|
| Fits better than the candidate | 5 | 2 | 0 | FEW 108, 112, 115, 123, 124; MIDDLE 163, 171 |
| Within 3.84 of it | 4 | 1 | 0 | FEW 104, 105, 106, 128; MIDDLE 177 |
| Within 9.21 | 2 | 3 | 0 | FEW 103, 126; MIDDLE 148, 149, 178 |
| Worse by more | 4 | 6 | 3 | FEW 109, 114, 119, 120; MIDDLE 101, 108, 115, 117, 144, 145; MANY 177, 306, 350 |
| No stored shape 1.3 from the candidate | 2 | 3 | 0 | FEW 116, 118; MIDDLE 107, 136, 168 |
| No candidate | 3 | 0 | 0 | FEW 101, 107, 117 |

- **12 of the 35 cases with a candidate** have a stored shape of another area that fits about as well or better: 9 FEW, 3 MIDDLE, no MANY.
  Nine of these 12 pools are partial. Only MIDDLE 163 is both complete and trusted.
- **What the refits of the rivals did:**
  - all 677 stored rivals in the 35 cases: 530 reached the candidate, 125 had no allowed start, 22 reached an edge;
  - the 113 that fit better or within 3.84: 72 reached the candidate, 21 had no allowed start, 20 reached an edge;
  - the 12 best rivals: 10 reached the candidate; FEW 104 `start_0075` had no allowed start; FEW 124 `start_0196` reached the edge of [In short](#in-short), point 2.
    All 19 close or better rivals of FEW 124 reached that edge.
- **All 12 best rivals stopped at the noise level in E2**, as did 591 of the 677. So their S could go lower, and their area could change.
- **The rivals do not match the fitted family outlines.** On MIDDLE they start 4 to 17 mm from the nearest family outline found (median of a case); the other ends 1 to 6 mm.
  The search for the nearest outline is an iteration; it gives no bound over the whole family.
- **MIDDLE 115:** all 6 rivals have no allowed start. **MIDDLE 117:** 23 of 24. "Partial" is the right word for both.

## The rule read again

The first question of E2's rule became "a differing pair of candidates, both with weight above 0.05". No pair was found, so **the rule with weights never answers "measure more" by itself.** It does so only where a partial pool falls back to E2's answer.
**No rival failed a weight cut.** Codex reproduced all 813 decisions from each budget's own ends, the stored bit of start 0 and E2's fallback, without consulting a weight.

| Right answers against E2's labels, all 271 | 10 starts | 20 starts | 40 starts |
|---|---|---|---|
| E2's rule | 257 | 258 | 256 |
| Rule with weights | 242 | 246 | 249 |
| Of the 38 "measure more": E2's rule | 25 | 27 | 27 |
| Of the 38 "measure more": with weights (fallback only) | 9 | 13 | 16 |
| The same without the fallback rows | 0 of 29 | 0 of 25 | 0 of 21 |
| Answers that change against E2's rule | 17 | 16 | 15 |
| of them "measure more" to "stop" / to "compute more" | 10 / 7 | 10 / 6 | 8 / 7 |
| Complete pools / empty pools / partial pools (fallback) | 152 / 106 / 13 | 155 / 99 / 17 | 156 / 92 / 23 |
| Added factorisations of the refits and checks, all cases | 400,250 | 636,520 | 1,103,016 |

- **The middle group** (15 "measure more", 12 needed): E2's rule 6 / 8 / 8, with weights 3 / 5 / 5. Both fail the reading, as in E2.
- **Price:** at equal prices on E2's pass-line cases the rule with weights costs more than always computing at 20 and 40 starts, and more than always measuring at 40.
- **The weighted reference** is the same decision on the label pool. Its 247 cases are the 144 complete pools and the **103 empty pools, which keep E2's answer**; the 24 partial pools are left out.
  It has 185 "compute more", 62 "stop" and no "measure more". It differs from E2's right answer in the 19 ambiguous cases with a complete pool (12 to "stop", 7 to "compute more").
  Against it the rule with weights is right in 246 / 245 / 245 of 247, E2's rule in 237 / 236 / 234.
  **This agreement measures decisions shared under one definition. It cannot validate the weighting.**
- **No answer changes** under the size-sensitive or the simulation density, or at twice the resolution (common sets of 123 / 124 / 126 rows).
- E2's stored rows, costs, failed calls and unknown work were reproduced exactly before the rule was read again; the code refuses otherwise.

**This is no verdict on E2's rule.** The weighted reference is "one candidate group found in the 7-number family", which the sections above show is not "one answer in the data".

## Gaps in S

Counts above the 95% point of chi-square with 1 degree of freedom (3.8415) and with 8 (15.5073).

| Stored end against the lowest stored S of its pool | FEW | MIDDLE | MANY |
|---|---|---|---|
| Ends | 4,199 | 7,070 | 5,706 |
| Above the point for 1 degree | 2,653 | 3,882 | 2,211 |
| Above the point for 8 degrees | 79 | 577 | 872 |
| Highest | 23.5 | 34.3 | 43.5 |
| Trusted pools only: ends | 1,125 | 5,967 | 5,525 |
| Trusted pools only: above the point for 1 / for 8 | 478 / 8 | 3,235 / 364 | 2,211 / 872 |

- **With the literal cuts 3.84 and 15.51** two counts change: FEW 2,653 becomes 2,655, and MANY 872 becomes 871.
- The generated summary gives the gaps over all pools only; the trusted rows above are from `investigator_checks/review_counts.py` and agree with Codex's.
- **Among the candidates found in a pool the gap is nil** (at most 1.8e-8): they are one point.
- **A stored end against the candidate** (two spaces): negative for 347 FEW, 1,021 MIDDLE and 567 MANY ends. The stored fit, with more freedom, often lies below the candidate.
- So 1,528 of the 16,975 stored passing ends sit above the 8-degree point over the best stored end. **Their weights remain unknown:** none of their refits ended at a second candidate.

## Check D (one more outline term) and check C

- **Pairs found:** in A only 0, in D only 0, in both 0, in neither 38.
- **D's ends, 2,179:** 1,250 candidates, 799 edges, 124 without an allowed start, 6 without a minimum. 24 of the 38 cases have a candidate, one point each.
- **No candidate in D in 14 cases:** FEW 101, 105, 106, 107, 108, 115, 117, 123, 124; MIDDLE 101, 144, 168, 171, 177.
  Of the five MIDDLE cases, three had edges only; 171 and 177 also had 8 and 27 ends without an allowed start.
- **FEW is sampled** (8 ends a case, 160 in all): 71 candidates, 70 edges. 11 of the 20 samples have a candidate. No FEW case is called complete in D.
  **Two samples are trusted in D:** FEW 116 and 118, each with eight candidates of eight ends.
- **MIDDLE and MANY, every end read (18 cases):** 13 have a candidate, and **none of the 13 is trusted in D**.
  - D's pool is complete in 3 only: MIDDLE 163, 178 and MANY 350.
  - D's row agrees with A's in 9. **Seven of the nine are row 5 in both families.** Only two are complete agreements (MIDDLE 178, MANY 350; row 4).
  - **MIDDLE 163, the third complete comparison, changes from row 4 to row 3:** its full width of log area goes from 0.07447 to 0.38420.
    D fails both the probe and the end-point checks there, and its band goes beyond the normal-move limit (30% of the radius). **No physical width follows from that change.**
- **D's width is usually larger than A's:** in 22 of the 24 cases with a candidate. It is smaller in MIDDLE 136 and 148.
- **Check C** (133 pools on MIDDLE and MANY, started only from A's best candidate): 103 candidates, 28 edges, 2 without a minimum. S is lower by 0.05 to 29.9 (median 2.4); the area stays within 0.92 to 1.02 of A's.
  **C's width is usually larger:** 0.98 to 4.1 times A's (median 1.1), smaller in 8 of the 103.

**Neither check rules out rivals.** D found no second group, but it often has no candidate, and where it has one it is trusted in two FEW samples only.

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
- **Trusted complete pools only:** FEW 11 pools, median half-width 0.0948 (against 0.1078 for all 18), full width 0.077 to 0.237, none at 0.262 or more.
  **All five wide complete FEW pools fail trust.** MIDDLE 53 pools (median half-width 0.0304) and MANY 67 are as above.
- **Partial pools, at the best candidate found:** FEW 9 pools, full width 0.24 to 0.90, 7 at 0.262 or more, none trusted. MIDDLE 5 pools 0.09 to 0.17; MANY 2 pools 0.085.
- **Over all 160 pools with a candidate** the median full width is 0.245 (FEW), 0.066 (MIDDLE), 0.036 (MANY); the coordinator's and Codex's recomputations from q and H agree in all 160.
- **The multiplier check** holds in all 160 pools. It checks the formula on the linear model and says nothing about coverage of the true shape.

Figure: [widths by data size](figures/widths_by_data_size.png).

## Beside the truth (description only)

| Data | Area of the candidate over the true area: smallest / quartiles / largest |
|---|---|
| FEW (27) | 0.819 / 0.948 / 0.975 / 1.01 / 1.17 |
| MIDDLE (64) | 0.953 / 0.984 / 0.998 / 1.01 / 1.05 |
| MANY (69) | 0.952 / 0.993 / 0.999 / 1.01 / 1.03 |

No pair was found, so "is the heavier side nearer the truth" has no case.

## Local checks

- **All 493 first members in A and all 24 in D passed the local checks.** So no retry after a failed check ran on real records; that path still rests on planted records and two retries by hand.
  Passing shows a nearly stationary, well-conditioned point with no descent at the small steps tried. It does not exclude a saddle or another minimum.
- H at twice the resolution agrees within 4.2e-8. The weakest scaled singular value of J is 0.021 at the least (limit 1e-4).
- **J against differences is above 1e-6 at one point:** the candidate of FEW 123 (four checks of the same point), 4.8e-6 in the worst outline column. Everywhere else it is below 1e-6. The plan flags this; it changes no outcome.

## Failures and what was not as planned

- **The cost was 4.8 times the projection** (38.39 core-hours against 8). The dry run had no FEW case without a candidate in A and no MIDDLE case with edges only in D.
  - FEW in A cost 15.92 of the 21.46 core-hours of the refits: an end that runs to the edge took 35 s (FEW 101) to 160 s (FEW 107) in the mean, against 1 s for a candidate.
  - D on MIDDLE cost 13.66 core-hours. Its 729 edges alone took 12.29 of them; 77 took over 100 s, the longest 440 s.
  - My end times given during the run were too early three times; I corrected each with the coordinator. Nothing was stopped.
- **One refit had failed solves:** 28 calls in one rule end of FEW 117 (an edge). They are counted and priced by E2's own accounting.
- **Eight label pools with passing ends have no candidate**, and 25 pools with a candidate are not trusted (above).
- **Paths that no real record reached:** a differing pair, rows 1 and 2, the weaker side, the heavier-nearer count, and a retry after a failed local check.
- **Not in the plan:** the table of stored rivals, made after the run at the coordinator's request.
- **Promised and not generated:** the plan promises all and trusted versions of every table. The summary splits rows, rule scores and U2 so, but gives outcomes and gaps over all pools only; their trusted counts are added above by hand.

## Conclusions

1. **What the run found:** in family A, the refits of E2's passing ends ended at one candidate group in each of 144 complete label pools, 19 of them labelled ambiguous. Check D found no second group either.
2. **What it did not establish:** that the answer is unique, even within A. In FEW 124 a passing shape of another area, inside A, fits better than the candidate; it sits at an edge and earns no weight.
3. **What it cannot isolate:** the effect of the outline's description alone. The family, the projection of the starts and the candidate checks all matter.
   In 12 of 35 ambiguous cases a stored shape of another area fits about as well or better; those fits stopped at the noise level and come from a more flexible model.
4. **What may not be said:** that E2's labels were wrong, that the rivals are unlikely, or that the data settle the shape.
5. **U1 by weights is not tested.** No second group was available, so no weight was ever compared with 0.05 or 0.01, under any density. The rivals' weights remain unknown.
6. **U2 holds as a local statement at the candidates found in A:** a few percent of half-width on MIDDLE and MANY, about 11% on FEW, multiplier near 3, strong negative correlation between area and permittivity.
   On FEW it is trusted in 11 of 27 pools only, and it describes the valley around one candidate, not the spread over the stored rivals.
7. **The refits in A have limits of their own:** no qualifying candidate on three FEW cases, and an end above the pass limit on five MANY cases.

## Limits

- E2's cases have all been seen; this is a second reading, not a test. Coverage of the true shape is U5.
- The weights, rows and widths are those of family A. Check D is complete in 3 of 18 cases and trusted in two FEW samples only.
- "One group" is counted only for a complete pool, and "complete" speaks of the ends tried. A partial pool says "no pair found", never "no pair".
- The stored S of a rival comes from a more flexible fit that mostly stopped at the noise level; it is no likelihood.

## Review

Codex's [review of the results](review_results_codex.md) (`156771f7b`) said "fix the report"; the coordinator [accepted all five items and the suggestions](decision_results_coordinator.md) (`c39916336`). No rerun.
I recounted every number of the review from the committed tables with `investigator_checks/review_counts.py`; all agree.

| Item | What changed here |
|---|---|
| 1. Limit the finding to the candidates found | Codex's paragraph is the headline. "One answer", "are minima" and "the data leave one answer" are gone; "complete" speaks of the ends tried. FEW 124's better-fitting edge inside A, and FEW 103's, stand in the first lines. The five MANY and three FEW failures are worded as what the refits did. |
| 2. Keep the 12 of 35 and correct what happened to the rivals | The table stays, with its split 9 FEW / 3 MIDDLE / 0 MANY and "nine of 12 pools partial". Added: the 113 close or better rivals split 72 / 21 / 20; of the 12 best, 10 reached the candidate, one had no allowed start, one reached the edge. Both cautions stand near the headline: all 12 stopped at the noise level in E2 (591 of 677), and the cuts cross two models. |
| 3. Check D's trust and width | Two trusted FEW samples (116, 118); 11 of 20 FEW samples and 13 of 18 full cases with a candidate, none of the 13 trusted; seven of the nine agreeing rows are row 5 in both; MIDDLE 163's width 0.07447 to 0.38420 with no physical width concluded; "usually larger" for D (not in 136, 148) and for C (not in 8 of 103); C kept apart from D's trust. |
| 4. Total work and two counts | 7,494,911 factorisations at the fit's resolution plus 136,085 at twice = 7,630,996; the column is labelled. 4.8 times the projection; 15.92 and 13.66 core-hours; D's 729 MIDDLE edges 12.29 hours. "Above the pass limit is on MANY" now speaks of label ends; the rule's other 38 are 36 MANY and 2 on MIDDLE 129. |
| 5. The rule comparison and U2's counts | "Complete pools" in place of "rows that rest on weights"; no rival failed a weight cut; the weighted reference's 247 cases named as 144 complete and 103 empty, and its agreement said not to validate the weighting. U2's headline names the 18 / 59 / 67 pools; trusted FEW median 0.0948 against 0.1078. |
| Suggestions | The two agreed departures from the source are named; the 133 against 138 starts of check C are explained; trusted counts of outcomes and gaps are added and the missing generated tables named; the gap counts name the percentiles, with the two counts that the literal cuts change. |

## Evidence

- Run folder: [`results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/`](../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/)
  - [`summary.md`](../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/summary.md) and `summary.json`: the report, every table by pool, density and resolution. Its wording is the generated one; where it says "are minima" read "passed the local checks".
  - `refits.csv.gz` (24,061 refit lines), `pools.json.gz`, `checks.json.gz`, `spreads.json.gz`, `rule_again.json`, `families.json`, `work.json`.
  - `run.json` (pins), `launch.log`, `launch.state`, `d_list.json`, `local_records.sha256` (digests of the local records, which are not committed).
- Coordinator's recount: `experiments/quantify_shape_uncertainty/coordinator_checks/recount_label_pools.py`.
- My own checks, from the committed tables alone, in `experiments/quantify_shape_uncertainty/investigator_checks/` (argument: the run folder):
  - `agreement_of_candidates.py`: the spread of the candidates inside each pool, without the grouping code;
  - `stored_rivals.py`: the table of stored rivals;
  - `first_counts.py`: outcomes, pools, rows and pairs;
  - `review_counts.py`: the numbers of Codex's review of the results (it also reads E2's `fits.csv.gz` for how the stored fits stopped).
- The run's code pin no longer holds for a relaunch in this folder: check scripts were added to the package after the run ended.
- Reviews: [plan](review_plan_codex.md), [code](review_code_codex.md), [results](review_results_codex.md). Dry runs: `results/shape_uncertainty/2026-12-25_dry_run_throwaway/` and `…_dry_run_2_throwaway/`.

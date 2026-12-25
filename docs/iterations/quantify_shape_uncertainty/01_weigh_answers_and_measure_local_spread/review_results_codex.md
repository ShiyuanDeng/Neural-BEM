# U1 and U2 results review

**Verdict — fix the report.** The main counts hold. The search found
one candidate group in each complete A pool. It did not establish
uniqueness, even within A. No new fit is needed for these corrections.

Reviewer-codex, 25 December 2026. I checked [results.md](results.md)
at `684114f89` against the [plan](plan.md) at `67f89e52f`, the
[tables][run] at `402f6918b` and the [coordinator’s check][decision].
I read the committed tables directly, without running the project’s
checks, fitting a case or using a GPU. Line numbers refer to the reviewed text.

## Must fix

### 1. Limit the finding to the candidates found

[Lines 9–16](results.md#in-short), 61, 89–91, 148, 161, 202, 206 and
[223–236](results.md#conclusions) go beyond the [plan, lines 124 and 207–212](plan.md#what-an-answer-is-decided).
I would also narrow the coordinator’s wording “the data leave one answer”.

> In the seven-number family A, refitting E2’s passing ends found one
> candidate group in each of 144 complete label pools, including 19 of
> the 38 labelled ambiguous. The other 19 ambiguous pools were partial.
> No second group was available to weigh. The rivals’ weights remain unknown.

“Complete” accounts for the passing ends tried. It gives no guarantee
about other minima. Use “passed the local checks” for the 493 A and 24 D
checks. Even the five MANY failures show only that these refits missed
the data limit. The three FEW failures found no qualifying candidate.

**FEW 124 shows why this matters.** In [refits.csv.gz][refits],
A’s `start_0196` ended at area 9.656 cm² and S 17.400 / 17.412 at the
two resolutions. A’s candidate has area 16.426 cm² and S 22.669.
The candidate has 1.70 times the area of the edge, which fits better
at both resolutions.

That edge failed the stationarity and conditioning checks. It earns
no weight. All 49 A label edges in FEW 124 and one in FEW 103 meet
both misfit limits and differ in area from A’s candidate by at least 1.3.
The family, the start projection and the candidate checks all matter here.
The run cannot isolate the effect of the outline description alone.

### 2. Keep the 12 of 35 table and correct what happened to those rivals

[Lines 12–14 and 93–111](results.md#the-stored-rivals-of-the-familys-answer-made-after-the-run-not-in-the-plan).
The post-run label is clear. I get the same cases and all six rows
in order, **7, 5, 5, 13, 5, 3**. Seven fit better, five more lie
within 3.84. That makes 9 FEW, 3 MIDDLE and 0 MANY. Nine of the 12
A pools were partial. Only MIDDLE 163 was both complete and trusted.

- Across the 35 pools, 677 stored rivals split into 530 candidates,
  125 without an allowed start and 22 edges. Among the 113 ends
  fitting better or within 3.84, the split is **72 / 21 / 20**.
- Of the 12 best rivals, **10** reached the candidate. FEW 104
  `start_0075` had no allowed start. FEW 124 `start_0196` reached
  the edge above. All 19 close or better rivals in FEW 124 reached edges.
- I joined the stored start indices to [E2’s fits][fits]. **All 12 best
  rivals** stopped at the noise level, as did 591 of 677 rivals overall.
  Further fitting could lower S, possibly changing area too. Conversely,
  E2’s more flexible outlines can fit noise too. The 34 stored numbers
  include freedom to slide points along the outline. They overstate
  the number of independent shape parameters.

Give both cautions near the headline. The 3.84 and 9.21 cuts describe
gaps across different models. They give no calibrated odds or confidence
level here. The recorded distances support a mismatch with the fitted
family outlines. The nearest-outline iteration gives no global bound.

### 3. Correct D’s trust and width claims

[Lines 152–161 and 234](results.md#check-d-one-more-outline-term-and-check-c).
[D’s groups][families] show **two trusted samples**, FEW 116 and 118.
Both have eight candidates in eight sampled ends. Neither is complete.
Of 20 FEW samples, 11 have a candidate. Of 18 fully searched MIDDLE
and MANY pools, 13 have one and zero of those 13 are trusted.

Only MIDDLE 163, 178 and MANY 350 are complete in D. Of the nine
matching rows, **seven are row 5 in both families**. Only two are
complete agreements. The remaining complete comparison, MIDDLE 163,
changes from row 4 to row 3. Its full log-area width goes from
**0.07447 to 0.38420**. D fails both probe and endpoint checks and
exceeds the normal-move limit. No physical width follows from that change.

D is narrower in MIDDLE 136 and 148. C is narrower in 8 of 103
comparisons and starts only from A’s best candidate. Say “usually wider”
and keep the D trust findings separate from C. Neither check rules out rivals.

### 4. Correct total work and two counts

[Lines 19, 33–42, 56, 154 and 212–216](results.md#what-was-run).
[work.json][work] gives **7,494,911** factorisations at fit resolution
plus **136,085** at fine resolution, hence **7,630,996** in total,
with 28 failed calls separate. Label the existing column and include
the fine work. The [generated table][cost] already separates them.

The 38.39 core-hours are 4.8 times the 8 projected. The plan called
that a low estimate and set no time stop. A’s FEW refits used 15.92
core-hours and D’s MIDDLE refits 13.66. D’s 729 MIDDLE edges alone
used 12.29 hours, with 77 over 100 seconds and a maximum of 439.54.
Of the five MIDDLE cases without a D candidate, three had only edges.
171 and 177 also had 8 and 27 ends without an allowed start.

“Every minimum above the pass limit is on MANY” applies only to
label ends. The rule’s other 38 split into 36 MANY and two MIDDLE 129
ends, `change_0009_extend_nearer` and `change_0027_extend_nearer`.

### 5. Explain the rule comparison and the U2 denominators

[Lines 115–135](results.md#the-rule-read-again). Replace “rows that rest
on weights” with “complete pools”. I reproduced **all 813 decisions**
using each budget’s own ends, the stored start 0 bit and E2’s fallback,
without consulting a weight. All changes remove “measure more” because
no differing candidate pair survived. No rival failed a weight cut.

The weighted reference’s 247 cases include **103 empty label pools**
that keep E2’s answer. The other 144 are complete. The 24 partial
pools are excluded. Its high agreement measures shared decisions under
this definition. It cannot validate the weighting method.

[Lines 18 and 185–190](results.md#u2-the-local-spread-at-the-best-candidate).
Name the 18 / 59 / 67 complete pools beside the headline medians.
All five wide complete FEW pools fail trust. The 11 trusted complete
FEW pools have a median half-width of 0.0948 versus 0.1078 for all 18.
The text correctly limits the draw check to the linear model. I found
no claim of measured coverage.

## Independent recount

I matched all 16,975 A label ends by case and start to E2’s passing
records. I split [refits][refits] by family and pool membership, counted
each outcome and compared candidate area extremes before using the saved
groups. The largest A label ratio was 1.0000494.

| Ends | Candidate | Edge | Above limit | No allowed start | No minimum |
|---|---:|---:|---:|---:|---:|
| A label | 16,242 | 270 | 181 | 176 | 106 |
| A other rule | 4,702 | 86 | 38 | 47 | 34 |
| D, matching the frozen list | 1,250 | 799 | 0 | 124 | 6 |

I computed the log-area gradient from the signed Fourier area and used
a Cholesky solve with each saved H. All 160 full widths agree with
[spreads][spreads] within 0.000000086 despite H rounding. The flat and
size-sensitive rows agree at both resolutions. The simulation density
leaves 32 pools with candidates unsupported.

| A label pools | Complete | Partial | Empty | Trusted | Rows 3 / 4 / 5 | Median full width, all with candidates |
|---|---:|---:|---:|---:|---:|---:|
| FEW | 18 | 12 | 0 | 11 | 5 / 13 / 12 | 0.24539 |
| MIDDLE | 59 | 5 | 16 | 55 | 0 / 59 / 5 | 0.06595 |
| MANY | 67 | 7 | 87 | 69 | 0 / 67 / 7 | 0.03632 |

The 38 ambiguous cases split 3 / 16 / 19 across rows 3 / 4 / 5.
All 160 multiplier checks exceed 94.5% in the saved draws. I also
recomputed the 24 available D widths from the extra harmonic and H.

| Budget | Complete / partial / empty | E2 correct | Revised correct | Measure more, all fallback | Changed | Added factorisations |
|---|---|---:|---:|---:|---:|---:|
| 10 | 152 / 13 / 106 | 257 | 242 | 9 | 17 | 400,250 |
| 20 | 155 / 17 / 99 | 258 | 246 | 13 | 16 | 636,520 |
| 40 | 156 / 23 / 92 | 256 | 249 | 16 | 15 | 1,103,016 |

Scores use E2’s 271 labels. I matched each [rule row][rule] to the
factorisations of its refits and first-member checks at both resolutions.
The added work is per budget across all cases. At equal prices on
E2’s pass-line cases, the revised rule costs more than always computing
at 20 and 40 starts, and more than always measuring at 40.

## Suggestions and plan differences

- Name the two agreed source changes in the results. A uses fixed
  outline directions and E2’s modal resolutions 24/48 and 48/96.
  The plan explains both. The post-run table and cost miss are disclosed.
  The 133 C starts instead of 138 projected follow from the five MANY
  pools without a candidate. I found no reason to rerun.
- [Plan line 170](plan.md#definitions) promises all and trusted versions
  of every table. The summary splits rows, rule scores and U2, but
  shows outcomes and gaps only overall. Add the trusted counts or name
  the omission. For example, above the eight-parameter cut I get
  8/1,125 FEW, 364/5,967 MIDDLE and 872/5,525 MANY stored passing
  ends in trusted label pools.
- Use the exact percentile names for the planned gap counts. The
  displayed 3.84 and 15.51 are rounded. Literal cuts change FEW’s
  2,653 to 2,655 and MANY’s 872 to 871. Keep the separate post-run
  table’s literal thresholds explicit.

## Advice on U3 to U8

Prioritise U5 for coverage with fresh noise, including a missing harmonic.
U3 can proceed independently on measured errors before U8.
U4’s stuck cases remain open. The weight-based reason to search for
rare rivals is undecided. U1 and U2 give no test of U6 or U7.

[decision]: decision_plan_coordinator.md#check-of-the-run
[run]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/
[refits]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/refits.csv.gz
[fits]: ../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/fits.csv.gz
[families]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/families.json
[work]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/work.json
[cost]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/summary.md#8-new-work
[spreads]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/spreads.json.gz
[rule]: ../../../../results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/rule_again.json

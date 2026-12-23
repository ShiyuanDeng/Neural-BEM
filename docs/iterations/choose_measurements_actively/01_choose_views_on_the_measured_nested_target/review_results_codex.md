# E1 results review · choose views on FoamDielInt

**Fix the costs and wording. The decision stands.** Information gain failed
the first-view rank test. The full refitted gap was **not tested on this
target**. Keep E2 and take the active decision to the user. No new fits needed.

Reviewed by `reviewer-codex` on 23 December 2026 at [results](results.md)
`f2000263c`, against [plan](plan.md) `744c9d9f8` with base change `3c316d7ea`
and the [coordinator's decision](decision_plan_coordinator.md).

## Must fix

### 1. Correct the tree costs in the report and saved totals

[Tree collection](../../../../experiments/choose_measured_views/tree.py#L166)
copies work from the last completed stage. All 39 capped fits lost work in
those two counters. The compact total is 222,116 units against 233,918 in
the same records' `work_units`. All 705 other fits agree.

I summed the final `work.solves` and `work.reciprocal_batches` in all 744
local `tree/*/*/receipts/result.json` files. Each pair of sums matches that
fit's work units. The missing work is 10,549 solves and 1,253 batches.

The [driver](../../../../experiments/join_measured_views/candidates.py#L285)
also calls [residuals](../../../../experiments/join_measured_views/run.py#L155)
on eight rows for both the start and the offered scene in every fit. Those
11,904 extra forward solves are outside the fit receipts.

| Work included | Factorisations | Right-hand sides | Worker seconds | Wall seconds |
|---|---:|---:|---:|---:|
| Fit receipts alone | 187,337 | 11,413,358 | — | — |
| Tree including endpoint checks | **199,241** | **11,425,262** | 9,501 | **57 + 1,147** |
| Scores | 4,744 | 182,120 | 536 | 71 |
| Masked repeat | 4,744 | 182,120 | 416 | 54 |
| Full gap | 0 | 0 | 0 | 0 |
| Total including masked repeat | **208,729** | **11,789,502** | **10,453** | **1,329** |

Count the tree once. The first 57 seconds produced the 32 reused fits.
The 1,147 seconds cover the remaining 712. The wall sum excludes the gap
between launches. The stated load range of 15–28 needs a source and interval
or removal. The [log](../../../../results/active_sensing/2026-12-23_choose_measured_views/launch.log)
shows launch loads outside it.

E1 uses the non-default region path. Its [final work record](../../../../solvers/bem_inverse/region_fit.py#L342)
survives a cap. [B7](../../../../solvers/bem_inverse/continuation/region_forward.py#L88)
uses 241 receiver columns per batch on existing factors. I counted 46,581
fit batches and 736 per scoring pass.

Use final receipt totals for future collection and add a capped-fit check.
For this run publish a cost correction from the receipts, keeping the original
locked files at `eecfd0333` intact. The counts never enter the picks.

### 2. Narrow “What this shows”

- Keep point 1. Replace point 2 with “Information gain lowered mean first-view
  image error from 0.428 to 0.401, but only two picks ranked above the middle.
  Six were required.” Mean rank 4.125 is near the middle of seven. It does
  not establish equivalence to random choice. The report's “quick formula”
  refers to the quick refitted gap, a different score.
- Starts 4 and 7 account for the lower mean. At start 3 the pick was worse
  than its view mean, 0.610 against 0.580. Say the spread was **largest** at
  starts 3, 4 and 7. Other starts also vary. The farthest pick ranked fifth
  at start 3, tied last at 4 and last at 5. It missed both pass conditions.
- Point 3 should call 0.315 the first-view reference chosen with truth.
  Information gain captured some of the mean improvement. Neither tested
  rule met both conditions. Label later truth choices greedy, since each
  takes the best next view without optimising the whole path.
- Point 4 holds for mean image error on the farthest path here. Only the
  first pick directly tests the opposite view. Later means include earlier
  choices. Keep the screening limits and the first-view decision.

## Coordinator's look after the run

The figures in [the note](../../../../handoffs/coordinator/2026-12-23T1224Z_611c7857-0bbd-456b-86ea-95a2637a180a.md)
at `c74399c2b` reproduce. I grouped hosted fits by unordered row set, then
selected the lowest root mean square relative misfit on those rows only.
Image error entered after selection.

| Views | Sets | Own-start mean | Selected mean | Selected worst | Own error above 0.45 | Smallest misfit ratio to best |
|---|---:|---:|---:|---:|---:|---:|
| Two | 28 | 0.427968 | 0.336088 | 0.377589 | 11/56 | 2.981924 |
| Three | 56 | 0.394830 | 0.335385 | 0.370299 | 22/168 | 3.295672 |

**Suggested reading** — “All 33 large errors missed a much better hosted fit
on the same measured rows. Trying the other available starts and choosing by
misfit recovered a lower-error result in each case. No extra view was needed
for those improvements.”

A second start sufficed for each of the 11 pairs. The 22 poor triple fits
span 18 sets. Four sets had **two** poor starts each — 137, 234, 237 and 247.
For views 1, 3 and 7, the respective errors were 0.316, 0.930 and 0.889.
Starting at 3 and then trying 7 still misses. Say “another available start”,
without promising that any one retry works.

Mark the comparison and 0.45 cutoff as chosen after the run. All 33 cases
come from starts 3, 4 and 7 on one previously seen target at 5 GHz. The
sets overlap. The comparison uses two or three hosted starts per set and
changes the warm-up row as well as the initial scene.

The poorer fits are far outside the relative tie. That is positive evidence
of missed fits. It cannot exclude other equally good explanations beyond
this pool or establish a general choice between computing and measuring.
There was no calibrated noise test or equal-cost comparison. Keep this
separate from the planned verdict and from E2's labels.

## Independent recount and checks

I used the [tree](../../../../results/active_sensing/2026-12-23_choose_measured_views/tree_fits.json),
[scores](../../../../results/active_sensing/2026-12-23_choose_measured_views/scores.json)
and [picks](../../../../results/active_sensing/2026-12-23_choose_measured_views/picks.json),
without reading the summary for numbers. No fits, forward solves or GPU.

I rasterised all 512 hosted scenes and used [activity 37's scoring definitions](../../../../experiments/test_measured_fresnel_targets/truth.py).
I rebuilt all 120 picks from the scores and cyclic angle rule, then ranked
each against every allowed next view from the same start, averaging ties.

| Rule | Addition | Above middle | Mean rank | Image error | Same-row mean | Rod offset, mm |
|---|---:|---:|---:|---:|---:|---:|
| Information gain | 1 | 2/8 | 4.125 | 0.401424 | 0.427968 | 2.685 |
| Information gain | 2 | 6/8 | 2.750 | 0.332605 | 0.369375 | 1.840 |
| Information gain | 3 | 3/8 | 3.625 | 0.399341 | 0.400781 | 2.522 |
| Farthest and each gap by fallback | 1 | 5/8 | 3.3125 | 0.463329 | 0.427968 | 5.400 |
| Farthest and each gap by fallback | 2 | 2/8 | 4.8125 | 0.575929 | 0.437842 | 8.989 |
| Farthest and each gap by fallback | 3 | 2/8 | 4.125 | 0.581491 | 0.408937 | 9.055 |

- First-view picks in start order were 3, 5, 2, 1, 8, 8, 8, 3 for information
  gain and 5, 6, 7, 8, 1, 2, 3, 4 for farthest. Area errors, rod distances,
  rank correlations and figure agree. Random means were 0.428, 0.395, 0.393.
  Greedy truth means were 0.315, 0.313, 0.317.
- All 744 slots succeeded. I counted 693 endpoints, 48 earlier states and
  three starts. All passed the 512-point crossing check. I compared the 32
  base records and maps with activity 04. Only the map name differed among
  map entries. The failed first check and corrected comparison are documented.
- I recomputed both node-count tests from per-row residuals and compared
  centres and wall counts. All 92 sets resolved. Counts within 1.05, 1.25,
  1.5 and 2 were 0, 1, 3, 6 on single rows and zero throughout on pairs
  and triples. Each gap used fallback 24 times. No held searches ran.
- [Masking](../../../../experiments/choose_measured_views/scores.py#L75)
  replaced unopened values before geometry extraction and blocked truth
  imports in scoring. All 4,465 local checksums passed. All 92 masked set
  records matched exactly after removing elapsed seconds. This tests
  selection after caching. The tree computes all-row residuals separately.
- The path hash recomputes to `c9387960…82d36`. The log shows lock at
  13:38:11 UTC. Commit `eecfd0333` at 13:38:21 precedes the first saved
  report output at 13:38:47 and is an ancestor of `f2000263c`. The three
  input files are unchanged. This supports the stated order.
- [Report checks](../../../../experiments/choose_measured_views/report.py#L292)
  enforce the masking result and hash before scoring. The module imports
  truth at startup and does not check Git. The records cannot independently
  timestamp the first truth read or prove the report ran only once.

**Stop table, row three.** The first addition decides. Information gain's
second-step pass cannot replace its first-step failure. Zero full-gap picks
used a rival. The fallback result gives no full-gap verdict.

# Rescore the blind tests by image and area error

Written 2 December 2026 by `investigator-claude`, before any score of this activity is computed.
It follows the [final summary](../30_summarise_innovation_and_advantages/summary.md), which rests partly on hole counts.

**Scoring only.** No fit, no network run, no forward solve. No new scene is opened. Nothing under `solvers/` is touched.

## Why

The user clarified the objective on 2 December 2026, through the coordinator:

> recover the actual spatial material distribution. Judge inverse recovery by image error or area error. Hole counts and topology are diagnostics only. Carry this into the final review, summary and handoff. Recheck what the saved blind evidence supports on these metrics; do not count fewer false holes as a recovery gain on its own.

*Note added after the run, 2 December 2026, on Codex's review:* the quotation above is the coordinator's paraphrase. The user's own words, typed to the coordinator that day, were: "okay now, the objective of inverse is never identifying the number of holes, or identifying the topology in general. it is to recover the actual material distribution. so its always image error/area error instead of holes identified etc. undertand?"

Activities 16 to 32 were judged on hole counts and cavity calls. Their saved maps have not been compared on image or area error, except for one mean in activity 29.

## Questions

1. In each saved blind cohort, which arm has the lower image error and the lower area error, by how much, and is the paired interval clear of zero?
2. Does any gain claimed before on hole counts appear as a gain in image or area error? This covers the check of activity 32, the air-core fit of activity 29 and the two-fit rule.
3. Does the image-error advantage of activity 12 also hold on area error?

## Who chose what

| Choice | Who |
|---|---|
| The objective: image error or area error; hole counts and topology are diagnostics | The user, 2 December 2026 |
| This activity; the cohorts (12, 16, 18, 19, 29, 32 with zeros and transfer apart); the two metrics and the support level below; the paired interval of activity 12; strata never pooled; everything labelled post hoc except activity 12; no reruns | The coordinator, 2 December 2026 |
| The second support reading; the third reading for cylinders; the pairs; the rule for a failed output; the reading rule; the breakdown by the check's decision; the checks | Me, fixed here |

## Metrics

Both are computed on the 64 by 64 map of relative permittivity. Lower is better. **For a filled copy the truth is the copy.**

| Metric | Definition |
|---|---|
| **Image error** | The norm of the map minus the truth, over the norm of the truth minus the background. As activity 12 |
| **Area error** | Missing plus excess support area, over the true support area, in pixels. As `region_scores` in [`experiments/comparison/scoring.py`](../../../../experiments/comparison/scoring.py). The missing and the excess parts are also reported |

**Supports for the area error.** Three readings; the first is the primary one.

| Reading | Truth's support | Map's support | Used for |
|---|---|---|---|
| **Truth level (primary)** | Contrast at or above half the truth's peak: `released_ring.wall(truth)` | Contrast at or above half the truth's peak: `released_ring.wall(map, peak of the truth)` | Every cohort |
| Own half peak | The same | Contrast at or above half the map's own peak; empty if the map has nothing above background | Every cohort, as a sensitivity |
| Every cylinder | Every pixel above background | Contrast at or above half the weakest true cylinder's contrast | CYLINDER only, as a sensitivity |

Why the two extra readings:

- **Own half peak.** The truth-level reading charges a right shape with a low material value as missing area. The second reading reads the shape apart from the value. It is the second reading of the ring scorers and the benchmark's rule for pixel maps.
- **Every cylinder.** A CYLINDER scene holds up to three cylinders of different contrast. On the 16 open development scenes, the half-peak level drops the weaker cylinders in 6. So the primary reading there measures the strong cylinders only. I checked this on development truth alone; no map was read.

## Cohorts, arms and maps

All maps are already saved under `results/multiple_interfaces/` and are on disk. **A cohort whose maps were missing would be reported as missing; nothing is rerun.**

| Activity | Scenes | Rows | Arms scored |
|---|---|---|---|
| 12, CYLINDER | 24 | 48: clean and 5% noise | The selector (finalist), the boundary fit, the two released networks raw and clipped, BIM, the two pools: 9 arms |
| 16, zeros | 5 | 20: ring and filled copy, clean and noisy | The two-fit rule's selection; the solid fit; the nested fit |
| 18, zeros | 5 | 20 | The same three, for each of `original`, `moves33`, `nodes128` |
| 19, zeros | 10 | 40 | The same three, for `original` and `nodes128` |
| 29, zeros | 20 | 80 | Two-fit rule; air-core fit; BIM; learned model; and the solid, nested and air-core component maps |
| 32, zeros | 38 | 152 | Network alone; network with interpolated inputs; checked network held-out; checked network replay; two-fit rule; and the solid and nested component maps |
| 32, sixes and nines | 44 | 176 | Network alone; network with interpolated inputs; checked network held-out |

**Which map an arm is scored on.**

- A pixel arm: its saved map.
- A curve arm: the map named by its signed call (`selected_topology`), with the file's hash checked against the call. Each cohort keeps its own deciding call: `primary` everywhere, except `at_fit_resolution` for `nodes128` in activity 19.
- A component map (solid fit always, nested fit always): scored to show what the selection adds. It is not a method.
- **A missing, unusable or mismatched map is scored as the background map**, as in activity 12: image error 1 and area error 1. Each such row is listed. A hash mismatch stops the run instead.
- *Clarified after the run, 2 December 2026, on Codex's review:* "mismatched" in the line above was a slip. A missing or unusable map is scored as the background map. A map whose hash differs from its freeze record stops the scoring. No delivered row failed, so no score depends on this.

The CYLINDER truth is read for the 24 final cases only. **The 23-case reserve stays sealed.**

## Comparisons

Paired by scene. The difference is the second arm minus the first, so **positive favours the first arm**.

| Cohort | Pairs |
|---|---|
| 12 | The selector against each of the 8 other arms |
| 16, 18, 19 | The rule's selection against the solid fit. In 18 and 19 also each revised schedule against `original` |
| 29 | Two-fit and air-core each against the learned model and against BIM; air-core against two-fit; learned against BIM |
| 32, zeros | Checked held-out against network alone; checked held-out against the interpolated-input network (the check alone); checked replay against network alone; interpolated-input network against network alone; two-fit against network alone |
| 32, sixes and nines | The first two and the fourth of the zeros' pairs. Sixes and nines also apart, numbers only |

**Cells.** Rings clean, rings noisy, copies clean, copies noisy: each on its own. For CYLINDER: clean and noisy. One summary line per cohort takes each scene's mean over its rows.

**Interval.** The 95% percentile interval of the mean paired difference over 10,000 resamples of the scenes, seed 20261201, as in [`freeze_and_score.py`](../../../../experiments/run_final_single_view_comparison/freeze_and_score.py). Each arm's mean and median are reported, with the count of scenes better, worse and tied.

**Never pooled:** cohorts with each other, zeros with sixes and nines, rings with copies in a cell.

**The breakdown by the check's decision (activity 32).** Where the check keeps a hole, it keeps the network's map unchanged, so the difference is zero. I report how many rows it changed, and the mean change in each metric on those rows, for rings and for copies.

## How a result is read

Fixed here, before any number.

- **Ahead.** For one pair, one metric and one object type: the interval excludes zero in favour of the same arm in both the clean and the noisy rows.
- **Not shown.** Anything else.
- **Numbers only.** Activities 16 and 18 have five scenes each. They carry no reading.
- The primary reading of the area error decides. A sensitivity reading that reverses a result is stated beside it.

**Everything here is post hoc**: the endpoint was set after the scenes were unsealed. The one exception is the image error of activity 12, which was its locked primary endpoint. No correction is made for the number of pairs. A post hoc "ahead" is a description of saved evidence. A claim needs a fresh blind test, from activity 34 on.

**Diagnostics.** Rings found, copy holes and cavity calls are copied from each activity's saved scores and shown beside the errors. They decide nothing.

## Checks, before any result is read

1. The script reproduces every saved contrast error: activity 12 (`scores/per_case.csv`, 432 rows), and the per-observation files of activities 16, 18, 19 and 29. Limit 1e-9.
2. Its interval code reproduces the saved intervals of activity 12 exactly.
3. The hashes hold: each archive, each `cohort_source.json` against its freeze, each selected map against its signed call.
4. Area error is 0 for the truth against itself and 1 for the background map, on every scene.
5. A filled copy's truth has no enclosed hole at the truth level.

If a check fails, the failure is recorded and fixed before any table is read.

## Budget

- Fits, network runs, forward solves: **none**. Fits used so far stay at 704.
- One scoring run of a few minutes on one CPU thread. A rerun is allowed only to fix a scoring fault, and each one is recorded.

## Commands and outputs

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 /home/drdeng/miniconda3/envs/EMNerf/bin/python \
  -m experiments.rescore_blind_tests.rescore
```

| What | Where |
|---|---|
| Scoring code | `experiments/rescore_blind_tests/rescore.py` |
| Per-row scores, summary with every pair and interval, check record | `results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/` |
| Report and figures | `results.md` and `figures/` in this folder |

## After the scores

1. Write `results.md` here.
2. Revise the [activity 30 summary](../30_summarise_innovation_and_advantages/summary.md) so that every advantage rests on image or area error.
3. Add a short note at the top of the [activity 32 report](../32_test_the_checked_network_blind/results.md): its hole verdict is a diagnostic under this objective, with a link here.
4. `investigator-codex` reviews this activity, the summary and the note before the coordinator reports.

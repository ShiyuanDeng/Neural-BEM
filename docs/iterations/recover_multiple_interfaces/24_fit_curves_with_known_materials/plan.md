# Fit the two curves with the materials known

Written 1 December 2026 by `opus-diagnostic`, a subagent of the coordinator, before any fit of this activity.

## Question

The user asked: "have you tried starting with a ring, and supplying true material and cavity material? i am suspecting optimising two curves plus two material constants is just too much unknowns, and we get trapped in local minima."

Put as a test: on the ten open rings of [activity 19](../19_test_the_fine_mesh/results.md), when the two materials are fixed at known values and only the two curves are fitted, does the fit reach a lower training misfit than the free nested fit did, and does it find the hole?

This is a diagnostic of the optimiser on open scenes. Truth is used only to set the materials. It is not a method and makes no call.

## Background

The activity 19 nested fit always starts from concentric centred circles, outer 0.50 m and inner 0.25 m, with host 1.75 and core 1.375, both materials free in [1, 2.5]. It found 6 of 10 rings clean. In the misses of scenes 183, 271 and 296 the hole was in the right place but the fitted core ended above the 1.15 air ceiling; scene 305 failed the held-back gain test. [Activity 20](../20_check_the_core_estimate/results.md) kept the curves and refitted only the core. Fixing the materials and fitting the curves has not been tried.

## Who chose what

| Choice | Who |
|---|---|
| The question, the two arms, the ten activity 19 rings clean and with stored 5% noise, no filled copies, the frozen activity 19 free fits as the baseline, the readings below, 40 fits, one start, no grid search, no tuning | The coordinator, from the user's question, 1 December 2026 |
| The wall value: the mean over the true wall pixels, as defined below | The coordinator suggested it; I fixed the exact mask |
| The tie band of 0.01, the figure, the file layout | Me, fixed here |

## Scenes

The twenty ring rows of activity 19: scenes 183, 188, 192, 194, 215, 246, 271, 294, 296 and 305, each clean and with its stored 5% noise row, from the committed activity 19 `inputs.tar.gz`. Each fit checks its input's SHA-256 against the activity 19 release manifest. No filled copy is fitted: with the core fixed at air, a copy would be forced to have a hole.

## Materials

- **Core:** 1.00, air.
- **Host:** the true wall value of the scene, defined once as the mean relative permittivity of the true map over its wall pixels. The wall pixels are those at or above half the peak contrast: the mask the activity 19 scorer uses (`released_ring.wall`), whose mean it reports as `truth_mean_permittivity_in_wall`. MNIST walls are graded, so this is one constant standing in for a graded wall.

Computed before any fit, in [materials.json](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/materials.json):

| Scene | 183 | 188 | 192 | 194 | 215 | 246 | 271 | 294 | 296 | 305 |
|---|---|---|---|---|---|---|---|---|---|---|
| Host, true wall value | 2.238 | 2.086 | 2.177 | 1.960 | 1.961 | 2.024 | 2.200 | 1.854 | 2.200 | 2.187 |
| Peak of the truth | 2.439 | 2.265 | 2.439 | 2.165 | 2.119 | 2.214 | 2.400 | 2.059 | 2.385 | 2.482 |

All lie inside [1, 2.5].

## Arms

One nested fit per ring row and arm, 20 rows × 2 arms = 40 fits.

| Arm | Start host | Start core | Free materials | Fits |
|---|---|---|---|---:|
| Baseline, activity 19 original, frozen, not rerun | 1.75 | 1.375 | host and core in [1, 2.5] | 0 |
| **A, `fixed`** | true wall value | 1.00 | none | 20 |
| **B, `started`** | true wall value | 1.00 | host and core in [1, 2.5] | 20 |

Everything else is the activity 19 original nested fit: the same caller ([fit_hypothesis.py](../../../../experiments/diagnose_ring_recovery/fit_hypothesis.py)), 64 nodes per curve, the band-1 warm-up then band 2, at most 11 accepted moves per stage, a work cap of 160, the 24 fit receivers and 8 held-back ones, the same centred start circles. A small wrapper ([known_materials.py](../../../../experiments/fit_curves_with_known_materials/known_materials.py)) changes only the two start values and, for arm A, passes no free material to `fit_regions`. Nothing under `solvers/` changes.

Two things differ by construction and are reported, not corrected:

- Arm A has no material derivative solves, so each move costs less work. The move limit is the same, so A may reach the move limit where the free fit reached the work cap.
- Arm B starts its core exactly on the lower bound, 1.00.

## What is measured, per fit

- **Training misfit:** relative misfit on the 24 fit receivers, from each fit's separate training replay (`training_replay.relative_residual`), as in activity 20.
- **Held-back misfit:** relative misfit of the boundary solver on the 8 held-back receivers at 64 nodes, the same function activity 19 used for its calls.
- **Hole overlap and contrast error:** the activity 19 scorer applied to the nested map: hole overlap with the truth's own hole at the wall level, whether that scorer sees the hole, and the contrast error against the truth.
- **Final host and core** (baseline and B), accepted moves, geometry refusals, stop reason, work units and fit time.
- For context only: the held-back gain over activity 19's outer-only fit. No cavity call is made.

The baseline is read from activity 19's committed receipts and maps. Its held-back misfit, hole overlap and contrast error are recomputed and must reproduce the frozen activity 19 numbers; any mismatch is reported.

## Comparisons and readings, fixed now

Each arm is paired with the baseline on the same row. A difference in misfit of less than 0.01 is a tie.

**Arm A against the baseline, per row.** Arm A's endpoint is inside the free fit's search space: its host is in [1, 2.5] and its core is on the lower bound.

| A's result | Reading |
|---|---|
| Lower training misfit than the baseline | The free fit stopped at a worse local point than one it could have reached. The user's suspicion holds on that row |
| Finds the hole, with a higher training misfit | The free fit is not trapped. The data prefer a non-air core in this constant-material model, likely because the true wall is graded |
| Misses the hole | The curves get stuck whatever the materials |
| Tie | Not resolved on that row |

These readings are per row. The counts over the ten clean rows give the answer; the ten noisy rows confirm or do not. Rows are also listed by the activity 19 outcome, so the misses (183, 271, 296 and 305) can be read on their own.

**Arm B against the baseline and A.** B separates the start values from the freedom.

- B ends close to A, with a tie in training misfit and the hole found: the start values are what matters.
- B ends close to the baseline: with both materials free, the fit returns to the same kind of endpoint wherever it starts.
- B's final core and host, and how many cores end at or below 1.15, are reported.

No threshold of the cavity rule is touched and no rule is proposed.

## Budget

40 fits of about 5 to 9 s each, one start each, four at a time, one CPU thread per fit: about 2 minutes of elapsed time. Scoring adds 60 held-back replays and 60 pixel scores. A fit is rerun only after a recorded infrastructure failure before it wrote its output; there is no retry for a scientific failure.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.fit_curves_with_known_materials
(cd results/multiple_interfaces/2026-12-01_test_the_fine_mesh && tar xzf inputs.tar.gz)   # if inputs/ is absent
$PY -B -m $M.known_materials materials        # done before this plan: the table above
$PY -B -m $M.known_materials fit --workers 4  # 40 fits
$PY -B -m $M.known_materials score            # baseline replays, per-row table, summary
$PY -B -m $M.plot_known_materials --figure docs/iterations/recover_multiple_interfaces/24_fit_curves_with_known_materials/figures/known_materials.png
```

## Outputs

`results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/`: `materials.json`, `launch.json`, `cases/<arm>/<case>/result.json` with `trajectory/accepted.json` and `configuration.json`, `per_observation.csv`, `summary.json`, and `maps.tar.gz` and `trial_histories.tar.gz` for the gitignored maps and the large trial files. The report is `results.md` here, with one figure: for each scene, the truth, the baseline, A and B, clean and noisy.

## What may be claimed

- Ten open centred zeros of one release, seen before. A diagnostic of where the optimiser stops, not a rate and not a blind test.
- Arm A uses the truth and cannot be a method. Nothing here changes activities 12 to 23.

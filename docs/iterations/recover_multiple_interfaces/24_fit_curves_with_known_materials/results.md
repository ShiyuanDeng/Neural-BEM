# Fitting the two curves with the materials known

Run on 1 December 2026, 18:48 to 18:49 UTC, by `opus-diagnostic`, a subagent of the coordinator. [Plan](plan.md), pushed at `91d038c6d` before any fit. All 40 fits ran at that commit.

This is a diagnostic of the optimiser on ten open rings. Truth only sets the materials. It is not a method and makes no cavity call.

## Answer

**On most rings the user's suspicion holds.** Fixing both materials (core at air, host at the true wall value) and fitting only the two curves gave a lower training misfit than the free fit on **6 of 10 clean rings** and **7 of 10 noisy ones**. It saw the hole in 10 of 10 clean rows and 9 of 10 noisy ones. The free fit could have reached this endpoint, so on these rows it stopped at a worse point.

- **The free fit had stalled, not run out of moves.** On all six clean rows where arm A did better, the free fit's last stage found no step that lowered the misfit, or its last three moves lowered it by 0.0024 or less. Scene 271 shows it most clearly: a training misfit of 0.12 against 0.42, and hole overlap 0.87 against 0.67.
- **The extra freedom traps the fit, not the start values.** Arm B started from the same known values with both materials free, and tied the free fit's training misfit on 7 of 10 clean rows. In its first three moves, while the curves were still close to the start circles, the host fell by 0.15 to 0.41 on nine rows. The fit then ended where the free fit had ended.
- **On 3 of 10 rings (192, 296 and 305) the free fit is not trapped.** Fixed materials fit worse there, and arm B moves back to the free fit's values. On 192 and 305 the data prefer a lower host with the core still at air. Only on 296 do they prefer a core that is not air: about 1.2, with the host at the 2.5 limit.

![Per scene: truth, the free fit, arm A and arm B, clean and noisy](figures/known_materials.png)

*Each row is one ring. "train" is the misfit on the 24 fit receivers, green when lower than the free fit by at least 0.01 and orange when higher. "overlap" is hole overlap with the truth. Dashes mark the true air region.*

## What was run

| | Free fit, baseline | A, `fixed` | B, `started` |
|---|---|---|---|
| Start host, core | 1.75, 1.375 | true wall value, 1.00 | true wall value, 1.00 |
| Free materials | host and core in [1, 2.5] | none | host and core in [1, 2.5] |
| Fits | 20, frozen activity 19, not rerun | 20 | 20 |

Everything else was the activity 19 original nested fit: the same caller, 64 nodes per curve, band-1 warm-up then band 2, at most 11 moves per stage, work cap 160, the 24 fit and 8 held-back receivers, and centred start circles of 0.50 and 0.25 m. The true wall value is the mean of the true map over its wall pixels, those at or above half the peak contrast. It runs from 1.85 to 2.24; see [materials.json](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/materials.json).

All 40 fits returned a usable endpoint and none was rerun. The 20 baseline replays reproduced activity 19's frozen held-back misfit to 1e-9, and its hole overlap and contrast error exactly. Training misfit comes from each fit's separate training replay. A difference under 0.01 counts as a tie, as fixed in the plan.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
M=experiments.fit_curves_with_known_materials
python -B -m $M.known_materials materials; python -B -m $M.known_materials fit --workers 4
python -B -m $M.known_materials score;     python -B -m $M.known_materials stalls
python -B -m $M.plot_known_materials --figure docs/iterations/recover_multiple_interfaces/24_fit_curves_with_known_materials/figures/known_materials.png
```

## Paired counts

| | Clean | 5% noise |
|---|---|---|
| **A lower training misfit than the free fit** | **6**: 183, 188, 194, 246, 271, 294 | **7**: 183, 188, 194, 215, 246, 271, 294 |
| A tie | 1: 215 | 0 |
| A higher | 3: 192, 296, 305 | 3: 192, 296, 305 |
| A sees the hole | 10 | 9; 192's hole is misplaced |
| Free fit sees the hole | 9; not 305 | 9; not 305 |
| B sees the hole | 9; not 305 | 9; not 305 |
| A lower held-back misfit than the free fit | 7 (tie 1, higher 2) | 5 (tie 1, higher 4) |
| B against the free fit, training: lower, tie, higher | 1, 7, 2 | 3, 6, 1 |
| B against A, training: lower, tie, higher | 4, 1, 5 | 4, 0, 6 |
| Final core at or below 1.15: free fit, B | 7, 7 | 6, 8 |

On scene 305 the free fit and B end with a host of 1.69 to 1.71. That is below the scene's half-peak level of 1.74, so the activity 19 scorer finds no wall in their maps and therefore no hole. Arm A's host of 2.19 is above that level.

Mean over the ten clean rows:

| | Free fit | A | B |
|---|---:|---:|---:|
| Training misfit | 0.416 | 0.365 | 0.437 |
| Held-back misfit | 0.524 | 0.440 | 0.562 |
| Hole overlap | 0.58 | 0.62 | 0.51 |
| Contrast error | 0.81 | 0.80 | 0.88 |

The contrast error barely changes. A constant host cannot match a graded wall, and that error dominates the contrast error whichever curves are fitted.

## Per scene, clean rows

| Scene | Training: free, A, B | Held back: free, A, B | Hole overlap: free, A, B | Free fit host, core | B host, core | Geometry refusals: free, A, B | Moves: free, A, B | Reading of A |
|---|---|---|---|---|---|---|---|---|
| 183 | 0.492, **0.387**, 0.358 | 0.580, 0.492, 0.459 | 0.53, 0.47, 0.43 | 1.85, 1.42 | 2.50, 1.00 | 113, 0, 0 | 18, 22, 22 | lower: stopped worse |
| 188 | 0.323, **0.312**, 0.314 | 0.371, 0.400, 0.404 | 0.67, 0.63, 0.60 | 2.21, 1.10 | 2.25, 1.00 | 32, 0, 0 | 22, 22, 21 | lower by 0.011, just past the tie band |
| 192 | 0.383, 0.397, 0.379 | 0.503, 0.475, 0.511 | 0.53, 0.59, 0.52 | 1.88, 1.02 | 1.84, 1.00 | 0, 0, 0 | 22, 22, 22 | higher: prefers other materials |
| 194 | 0.392, **0.293**, 0.395 | 0.531, 0.351, 0.528 | 0.65, 0.72, 0.67 | 1.98, 1.01 | 2.00, 1.01 | 52, 0, 57 | 18, 22, 18 | lower: stopped worse |
| 215 | 0.234, 0.235, 0.352 | 0.346, 0.345, 0.482 | 0.77, 0.74, 0.64 | 2.01, 1.00 | 2.03, 1.04 | 0, 0, 64 | 22, 22, 20 | tie |
| 246 | 0.431, **0.389**, 0.675 | 0.453, 0.568, 0.789 | 0.75, 0.56, 0.40 | 2.09, 1.03 | 1.67, 1.32 | 57, 0, 87 | 20, 22, 7 | lower: stopped worse |
| 271 | 0.415, **0.124**, 0.415 | 0.554, 0.153, 0.561 | 0.67, 0.87, 0.68 | 2.07, 1.16 | 2.09, 1.16 | 170, 0, 116 | 17, 22, 17 | lower: stopped worse |
| 294 | 0.438, **0.287**, 0.430 | 0.590, 0.356, 0.571 | 0.67, 0.75, 0.68 | 1.71, 1.00 | 1.71, 1.00 | 129, 15, 117 | 22, 22, 22 | lower: stopped worse |
| 296 | 0.370, 0.409, 0.373 | 0.524, 0.501, 0.518 | 0.54, 0.55, 0.55 | 2.50, 1.26 | 2.50, 1.22 | 0, 0, 0 | 22, 22, 22 | higher: prefers other materials |
| 305 | 0.678, 0.815, 0.684 | 0.792, 0.760, 0.797 | 0.00, 0.30, 0.00 | 1.71, 1.00 | 1.70, 1.00 | 93, 94, 95 | 9, 8, 9 | higher: prefers other materials; only A's host is above the scorer's wall level |

## Per scene, 5% noise

| Scene | Training: free, A, B | Held back: free, A, B | Hole overlap: free, A, B | Free fit host, core | B host, core | Geometry refusals: free, A, B | Moves: free, A, B | Reading of A |
|---|---|---|---|---|---|---|---|---|
| 183 | 0.536, **0.378**, 0.363 | 0.606, 0.468, 0.473 | 0.46, 0.46, 0.42 | 1.80, 1.42 | 2.50, 1.00 | 167, 0, 0 | 18, 22, 22 | lower |
| 188 | 0.347, **0.305**, 0.319 | 0.385, 0.379, 0.384 | 0.64, 0.67, 0.59 | 2.17, 1.15 | 2.27, 1.00 | 55, 0, 0 | 15, 22, 21 | lower |
| 192 | 0.380, 0.437, 0.380 | 0.523, 0.670, 0.535 | 0.52, 0.00, 0.51 | 1.88, 1.00 | 1.86, 1.00 | 0, 0, 0 | 22, 22, 22 | higher, and A's hole is misplaced |
| 194 | 0.388, **0.246**, 0.397 | 0.513, 0.245, 0.507 | 0.65, 0.79, 0.66 | 1.94, 1.01 | 1.95, 1.01 | 60, 0, 62 | 18, 22, 18 | lower |
| 215 | 0.300, **0.290**, 0.334 | 0.411, 0.445, 0.466 | 0.65, 0.68, 0.64 | 1.95, 1.06 | 1.95, 1.10 | 76, 0, 66 | 22, 22, 20 | lower |
| 246 | 0.522, **0.390**, 0.509 | 0.461, 0.580, 0.494 | 0.65, 0.57, 0.65 | 2.13, 1.13 | 2.10, 1.12 | 53, 0, 29 | 18, 22, 18 | lower |
| 271 | 0.422, **0.121**, 0.421 | 0.560, 0.176, 0.563 | 0.68, 0.86, 0.68 | 2.12, 1.15 | 2.14, 1.16 | 122, 0, 125 | 18, 22, 18 | lower |
| 294 | 0.438, **0.267**, 0.439 | 0.604, 0.299, 0.598 | 0.67, 0.79, 0.67 | 1.70, 1.00 | 1.69, 1.00 | 120, 11, 147 | 22, 22, 22 | lower |
| 296 | 0.372, 0.417, 0.376 | 0.526, 0.539, 0.522 | 0.55, 0.57, 0.57 | 2.50, 1.17 | 2.50, 1.16 | 0, 5, 0 | 22, 22, 18 | higher |
| 305 | 0.692, 0.823, 0.700 | 0.794, 0.783, 0.798 | 0.00, 0.29, 0.00 | 1.70, 1.00 | 1.69, 1.00 | 96, 90, 270 | 9, 7, 20 | higher; as clean |

The noisy rows repeat the clean pattern: the same three rings are higher, and scene 215 moves from a tie to lower.

## Did the free fit stall, or run out of moves?

This check was added after the run. It reads the saved move histories and runs no solve ([stall_check.csv](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/stall_check.csv)).

| Scene, clean | How the free fit's stages ended | Drop in training misfit over its last three moves | A's training misfit below the free fit's |
|---|---|---:|---:|
| 183 | no decreasing step, then the move limit | 0.0000 | 0.105 |
| 188 | move limit, move limit | 0.0024 | 0.011 |
| 194 | move limit, then no decreasing step | 0.0022 | 0.099 |
| 246 | move limit, then no decreasing step | 0.0186 | 0.042 |
| 271 | no decreasing step, then the move limit | 0.0000 | 0.291 |
| 294 | move limit, move limit | 0.0000 | 0.151 |

In scene 271 the free fit's misfit reaches 0.4148 after three band-2 moves and stays there for its last eight. So on these rows the free fit had stopped at a worse point within the move budget A had. More moves would not obviously have helped.

The geometry refusals point the same way. These are trial steps rejected because the curves became invalid. Over the ten clean rows the free fits had 646 of them and arm A had 109, 94 of those on scene 305. With the materials free, the fitting steps keep pushing the curves into invalid shapes.

## What arm B shows

Arm B starts at A's materials and lets them move. Within three warm-up moves the host fell by 0.15 to 0.41 on nine of ten clean rows, and the core rose to 1.02 to 1.30 on nine. At that point the curves are still close to the start circles, so the materials are absorbing the shape error. B then ends:

- **at the free fit's endpoint** on 194, 271 and 294, the stalled rows. Its training misfit matches the free fit's to within 0.01, and its materials to within 0.02. Scene 271 ends at 0.415 in both fits, with core 1.16;
- **worse than the free fit** on 215 and 246. Scene 246 stopped after 7 moves at 0.675, with core 1.32;
- **better than both** only on 183, at 0.358, with the host at the 2.5 limit and the core at air.

So the start values alone do not fix it. With both materials free, the fit leaves the true values early and settles where the free fit settled.

## The activity 19 misses

| Scene | Activity 19 outcome, clean | A against the free fit | Reading |
|---|---|---|---|
| 183 | core 1.42, above the 1.15 ceiling | training 0.387 against 0.492, held back 0.492 against 0.580, overlap 0.47 against 0.53 | Stalled at a worse point. Known materials fit better, with the hole in about the same place |
| 271 | core 1.16, above the ceiling | training 0.124 against 0.415, held back 0.153 against 0.554, overlap 0.87 against 0.67 | Stalled at a much worse point. The clearest case |
| 296 | core 1.26, above the ceiling | training 0.409 against 0.370; held back 0.501 against 0.524 | Not trapped. On training the data prefer a core near 1.2 with the host at 2.5. Activity 20 also found that air helps the held-back receivers here |
| 305 | failed the held-back gain test | training 0.815 against 0.678; overlap 0.30 against 0.00 | Not trapped by training misfit. The data prefer a host of 1.71, which is below the scorer's wall level of 1.74, so no hole can be scored. With the host fixed at 2.19, A's hole overlaps the true one by 0.30, but this constant-material model fits worse |

## Costs

| Clean rows, 10 fits | Free fit | A | B |
|---|---:|---:|---:|
| Fit time | 39.5 s | 22.6 s | 38.5 s |
| Work units | 1,097 | 711 | 1,076 |
| Fits ending at the work cap | 0 | 0 | 1 |

With 5% noise: 39.0, 21.0 and 47.8 s; 1,064, 673 and 1,298 units; 0, 0 and 3 fits at the cap. A costs less per move because it has no material derivative solves. The 40 new fits took 130 s summed and 44 s elapsed, four at a time, one CPU thread each.

## Failures and departures

- No fit failed and none was rerun. Four B fits ended at the work cap of 160 on a valid accepted scene, as in activity 19: 188 both rows, 215 noisy and 246 noisy.
- **Departure:** the stall check and the materials after three moves were added after the run. They read the saved histories and run no solve.
- The figure was redrawn once to wrap its subtitle. No number changed.

## Limits

- Ten open, centred zeros of one release, seen before, one start and one noise draw each. This describes where this optimiser stops; it is not a rate.
- Arm A uses the truth. Its host is one constant for a graded wall, defined over the half-peak wall pixels. Another constant could change the three "higher" rows. A tie band of 0.01 decides close rows; scene 188 clean lies just past it.
- The comparison is at equal move limits. A used all 22 moves on 9 of 10 clean rows, so it might go lower with more moves. The free fit had stalled on the six rows it lost.
- Nothing here changes activities 12 to 23 or the cavity rule.

## Evidence

- Code: [known_materials.py](../../../../experiments/fit_curves_with_known_materials/known_materials.py), [plot_known_materials.py](../../../../experiments/fit_curves_with_known_materials/plot_known_materials.py). It wraps the pinned [activity 15 caller](../../../../experiments/diagnose_ring_recovery/fit_hypothesis.py) and changes no solver file.
- Per row: [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/per_observation.csv). Counts: [summary.json](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/summary.json). Launch record: [launch.json](../../../../results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/launch.json).
- Fit receipts are in `cases/<arm>/<case>/result.json`, with `trajectory/accepted.json` and `configuration.json` under `results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials/`. Arm A's `configuration.json` records `free_materials: []`. The maps are in `maps.tar.gz` and the full trial histories in `trial_histories.tar.gz`, both committed.
- Inputs are activity 19's committed `inputs.tar.gz`, and each fit checked its input's SHA-256. The baseline is activity 19's `cases/original/<case>/outer_plus_nested/`.

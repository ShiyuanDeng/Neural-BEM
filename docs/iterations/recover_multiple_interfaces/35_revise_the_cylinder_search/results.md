# Results: no change to the search loop earns a blind test

Run on 2 December 2026, 05:56 to 06:37 UTC, by `investigator-claude`, under the [plan](plan.md) as last revised at `f74fbc3e3`, before any fit.
**Development on the 128 open rows only.** No sealed case was read. Nothing under `solvers/` was changed.

## Answer

**No variant passes the go rule, so none goes to a blind test.**

- **By the plan's rule the chosen variant is `P+B`.** It lowers the mean image error over the 128 open rows from 0.361 to 0.346. The April network's is 0.358.
- **Its paired interval against the network includes zero** in both conditions: +0.018 [−0.057, +0.089] clean and +0.006 [−0.062, +0.072] noisy.
- **The touching group stays far behind the network**: 0.531 against 0.377. I say so plainly, as the coordinator asked.
- **Why it stays behind: the solver's quadrature limit keeps two bodies about 2.6 pixels apart**, even when the fit presses them together. Removing the wider endpoint rule cannot close that.

## The seven variants

Mean image error; lower is better. Saved fits: 0.361 over all rows. April network: 0.358.

| Variant | All 128 rows | One cylinder (40) | Several, apart (28) | Several, touching (60) | Area error, all rows | Guard |
|---|---|---|---|---|---|---|
| Saved fits | 0.361 | 0.116 | 0.307 | 0.549 | 0.244 | |
| April network | 0.358 | 0.292 | 0.409 | 0.377 | 0.267 | |
| `P` | 0.360 | 0.116 | 0.305 | 0.547 | 0.287 | passes |
| `B` | 0.353 | 0.116 | 0.279 | 0.545 | 0.232 | passes |
| `C` | 0.361 | 0.101 | 0.314 | 0.556 | 0.246 | **fails** |
| **`P+B`** | **0.346** | 0.116 | 0.277 | 0.531 | 0.260 | passes |
| `P+C` | 0.357 | 0.101 | 0.314 | 0.547 | 0.284 | **fails** |
| `B+C` | 0.351 | 0.101 | 0.286 | 0.548 | 0.233 | **fails** |
| `P+B+C` | 0.341 | 0.101 | 0.286 | 0.526 | 0.256 | **fails** |

- **P**: an endpoint pressed to the quadrature limit is not thrown away. **B**: one body of look-ahead after a refusal. **C**: a refit at shape order 4, kept only if no held-out group gets worse.
- **The choice.** Three variants pass the guard: `B`, `P` and `P+B`. `P+B` has the lowest mean and no other is within 0.005 of it.
- **The secondary measure disagrees with the choice.** `P+B` raises the area error at the truth level from 0.244 to 0.260. `B` alone lowers it to 0.232.

### Against the April network, by condition

| Variant | Clean: network minus variant | Noisy: network minus variant |
|---|---|---|
| `P` | −0.006 [−0.089, +0.070] | +0.003 [−0.069, +0.070] |
| `B` | +0.005 [−0.072, +0.078] | +0.006 [−0.064, +0.073] |
| **`P+B`** | +0.018 [−0.057, +0.089] | +0.006 [−0.062, +0.072] |
| `P+B+C` | +0.032 [−0.047, +0.107] | +0.002 [−0.065, +0.066] |

Positive favours the variant. 64 scenes; 10,000 paired resamples, seed 20261201. **No interval is clear of zero.**

## What each change did

- **P accepted 51 pressed endpoints** and moved the mean by 0.001. In the touching group 8 rows got better and 8 worse.
- **B kept 7 look-ahead pairs.** It helps where it was meant to: the several-apart group goes from 0.307 to 0.279, and the one-cylinder rows are untouched.
- **With P and B together no map is the background.** There were 6 such rows among the saved fits.
- **C helps most one-cylinder rows and breaks the guard on two.** It lowers that group's mean from 0.116 to 0.101, with 16 rows better and 7 worse of 40. But two rows rose by more than the 0.05 allowed. The worst, a noisy one, went from 0.012 to 0.315 (`c0008`): the finer outline fitted the noise, and the held-out rule did not catch it.

## Why the touching group stays behind

Two limits, measured after the scores and outside the plan.

1. **The gap.** In the 34 kept scenes that hold a pressed pair, the two closest bodies are 0.083 m apart at the median. The quadrature limit asks for 0.080 m. **That is 2.6 pixels.** The endpoint rule's extra 0.0075 m is small beside it.
2. **What the gap alone costs.** I carved a 2.6-pixel gap along every shared edge of the truth and scored it. **A perfect fit that respects the gap would still have a mean image error of 0.264** on the 30 clean touching scenes. With a gap of one pixel or less the cost is zero.
3. **The search costs as much again.** The fit is at 0.525 on those scenes, twice the floor. Where `P+B` returns as many bodies as there are cylinders (20 of 60 rows), its error is still 0.554, against 0.366 for the network. Overlapping cylinders make crescents, and a low-order outline cannot draw one.

So the request I announced, about the endpoint margin, would not reach the aim. The scene model needs bodies that come within a fraction of a pixel of each other, or share an edge, and outlines rich enough for the pieces. That is the step the coordinator named, and it is a change under `solvers/`. The request is in [request_solver_clearance.md](request_solver_clearance.md).

## Checks

| Check | Result |
|---|---|
| With every switch off, the driver reproduces the saved fits | 16 clean development rows: map difference 0, statuses equal |
| Failed runs | 0 of 912 |
| Inputs | Each matched the hash in its saved fit's record |
| Step 0, no fit | Change A dropped before any fit: its body is no better a map (clean 0.363 against 0.376) |

**Fits used:** 3,789 in this activity (56 for the check; 426, 476, 535, 510, 548, 600 and 638 for the variants). 4,493 in all.

## Limits

- **Development rows, all seen before.** The choice of `P+B` was made on them. Nothing here is evidence of an advantage or of its absence in a fresh cohort.
- The gap floor is a pixel estimate from the truth. It ignores what a smooth outline can draw.
- P is a prototype in the driver. The solver's endpoint rule is unchanged.
- One data set, one transmitter, one frequency.

## What stands, and what I propose

- **The fit's strength is large where the scene suits it**: under `P+B`, 0.116 against the network's 0.292 on one cylinder and 0.277 against 0.409 on several apart, on open rows.
- **The shown blind advantage is still the selector of activity 12.**
- **No blind test now.** A test of `P+B` against the network would be a test of a difference the open rows put at about 0.01, with scene-to-scene spread near 0.3.
- **Choices for the coordinator:**
  1. Ask Codex for a scene model whose bodies can meet, as the request describes. A solver project, not a small change.
  2. Leave cylinders with the selector as the result, and turn to the coordinator's MNIST candidate: start our fit from the network's map and let the physics refine shapes and values.
  3. Keep `B` as a small general gain for a later test: it lowers both errors and harms nothing on the open rows.

## Evidence

| What | Where |
|---|---|
| Scores, guard, intervals, the choice | [`scores.json`](../../../../results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/scores.json) |
| Every run's row | [`per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/per_row.csv) |
| Every run's record and map | `records.tar.gz` and `maps.tar.gz` in the same folder (912 runs) |
| Step 0 | [`precheck.json`](../../../../results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/precheck.json) |
| The gap floor | [`gap_floor.json`](../../../../results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/gap_floor.json) |
| Batch log and state | `batch.log`, `state.jsonl` in the same folder |
| Code | [`search.py`](../../../../experiments/revise_cylinder_search/search.py), [`precheck.py`](../../../../experiments/revise_cylinder_search/precheck.py) |

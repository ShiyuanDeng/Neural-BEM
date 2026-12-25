# Brief for `builder-opus`: the outline family, its refit, J, H and the probes (U1 and U2)

Written 25 December 2026 by `investigator-fable` (`wE:p1`). You are `builder-opus`, Claude Opus, in pane `wE:p2`, a fresh session.
You report to me, not to the coordinator: `herdr agent prompt investigator-fable "builder-opus: ..."`.

## What this is

The user's instructions U1 and U2: weigh the answers of E2's cases, and measure the spread near one answer.
Read first, in this order:
1. `AGENTS.md`, `handoffs/README.md`, your last note `handoffs/builder-opus/2026-12-23T1604Z_8ee005df-6826-4eb4-bdc5-7817739777a4.md`.
2. [The plan](01_weigh_answers_and_measure_local_spread/plan.md) (`4c0c40577`): "What the development seeds showed", "What an answer is", "Definitions", "Part A".
3. My check scripts in `experiments/quantify_shape_uncertainty/development_checks/`: `wider_family.py` is the nearest to what you write; `probe_family.py` and `check_family_jacobian.py` show the probes and the J check.

**The coordinator allowed this part now. The readings (weights, tables, the rule read again, the report) are not allowed yet: do not write them.**

## Hard limits

- **Development seeds only: seeds below 100.** Use `results/active_sensing/2026-12-23_dry_run_series_budget_throwaway/` (seeds 0 to 2, six cases with passing ends: FEW 0 and 1, MIDDLE 0 and 1, MANY 1 and 2).
  **Do not read, fit or refit anything under `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`.** Your code must refuse a seed of 100 or more unless a flag says the run is allowed; no test or timing sets that flag.
- Nothing under `solvers/` changes. Nothing in `experiments/tell_missed_from_ambiguous/` changes; import it.
- `experiments/quantify_shape_uncertainty/development_checks/` is mine: read it, do not edit it.
- No Git branch or worktree. Stage by path only, your own files. Commit and push as you go.
- One thread a worker, `nice -n 10`, at most 8 workers for timing, the memory guard of `experiments/fit_space_time_shapes/parallel.py`. Another user's jobs run on this machine.
- Free disk is 14 GB. Write only small files. Under 4 GB, tell me at once and delete nothing.
- Keep a note in `handoffs/builder-opus/`, "Continues from" your last one.
- If something in this brief cannot be done as written, tell me; do not choose another definition.

## Your task

A package `experiments/quantify_shape_uncertainty/` (yours; I read it whole and do not edit it), with tests.

### 1. The family (`family.py`)

- An outline family is a tuple of Fourier orders, with c_1 real (the start point is fixed):
  **A = (0, 1, -1, -2)**, 7 outline numbers; **C = A + (2,)**; **D = A + (-3,)**, 9 numbers each.
  q = (x0, y0, r, then real and imaginary part of each further order, in the family's order, in metres), then log permittivity last.
- `state(q, family)` gives E2's `line_scene.State`; `numbers(state, family)` the way back, after turning the start point so that c_1 is real.
- **Two starts from a stored end** (a band-8 state), neither with a solve:
  `nearest`: the family outline nearest to the stored outline (closest points, then least squares, repeated; my `wider_family.nearest`), with the largest gap in metres;
  `cut`: the stored coefficients of the family's orders.
- `slowest(q)`: the smallest speed of the outline's point over its mean speed (near 0 at a cusp).
- `normal_moves(q, family)`: the normal move of each outline number at 512 nodes. Their rank, and the smallest over the largest singular value, measured along the arc length (weights by arc length). On a circle the ratio is 0.71 for A.
- `log_area_gradient(q, family)`: exact, from the area of a Fourier outline (pi times the sum of k |c_k|^2).

### 2. S, J and the refit (`refit.py`)

- `evaluate(q, family, case, fine=False, jacobian=True)`: S, the residual in noise units, J (N by p, real parts then imaginary parts), and the work.
  S must equal E2's `line_fit.misfit` of the same state to 1e-9: same physics, same resolution, `fine` = twice the resolution.
  J's outline columns: the solver's reciprocal derivative with the family's coefficient directions (as in `wider_family.evaluate`). The permittivity column: a central difference in log permittivity.
  **Work is counted from the solver's own counters** (factorisations, forward and reciprocal right-hand sides), as `line_fit` does it. Not by my rough count of 5 a call.
- `minimise(q, family, case)`: a damped Gauss-Newton loop on S, as in `wider_family.minimise`: accept a step only if the state is allowed (`line_scene.state_problem`) and S falls; at most 200 steps.
  The predicted further drop of S is `g^T H^-1 g`, computed by least squares on J itself. Stop at 1e-8, or when no step decreases S.
  Keep the path: for each step S, the damping, the step's length in standard deviations, refused trials.
- **The outcome, one of five** (plan, "Definitions"): answer; a minimum that fails the check; edge; no minimum; no allowed start.
  - Minimum: predicted drop at most 1e-6, and the weakest singular value of J with unit columns above 1e-4.
  - The data check is E2's `checks`: allowed state, and S at most c95(N) at the fit's resolution and at twice it.
  - Edge: no minimum, and the last step was refused as not allowed, or `slowest` is below 0.05.
- `refit_end(case, record, family)`: start from `nearest`; if that is not an allowed state, from `cut`. If the first allowed start does not end in an answer, run the other start too. Return both, and which outcome counts (an answer first, else the first start's).
- One JSON line an end, small: seed, layout, index, the stored S, area and permittivity, the start used and its gap, the outcome, q, S at both resolutions, area, permittivity, steps, the work, seconds.

### 3. The local check at an answer (`local.py`)

- H = J^T J (noise units), no damping. Stored with the answer.
- **J against central differences** of the residual in all p columns (step 1e-6 m for the outline numbers). The largest relative difference of a column. My check found 1e-8 for the outline columns.
- **S and H at twice the resolution.**
- **16 probes:** 2 standard deviations each way along the principal axes of H with unit diagonal (as in `probe_family.py`). For each: allowed or not, and the rise of S over the predicted 4.
- **4 probes** at the 95% end points (1.96 standard deviations) of log area and of log permittivity, along `C g / sd`: allowed or not, the rise over the predicted 3.84, and the area and permittivity actually reached.
- Standard deviations of log area and log permittivity, their correlation; the standard deviation of the normal move at 512 nodes; the largest of them over the mean radius (the radius of the circle of the same area).
- The normal moves' rank and ratio; `slowest`.
- All of it one JSON record an answer, with its work.

### 4. Tests (`test_*.py`, pytest, fast)

Use the development folder above and synthetic outlines. At least:
- q to state and back; c_1 real after both starts; `nearest` of a family outline gives it back; the area gradient against differences.
- `evaluate` against `line_fit.misfit` at both resolutions; J against central differences below 1e-6 in every column, for A and D.
- **The minima I found, from three different stored ends each, to 1e-4 in S:** family A: MIDDLE seed 0, 30.4295; FEW seed 0, 11.5621; FEW seed 1, 10.0693; MANY seed 1, 84.6704. Family D: MIDDLE seed 0, 28.0972.
- Family D on FEW seed 0 ends as "edge", not as an answer.
- The five outcomes on made-up inputs. The work adds up.
- The guard: a seed of 100 or more is refused.

### 5. Timing on the six development cases

Tell me **as soon as one refit and one local check run**: seconds and factorisations each.
Then all 208 passing ends in A and in D, 8 workers: wall time, outcomes in counts, answers a case, seconds and work by layout. One local check at each distinct answer of A.
Write the lines under `results/shape_uncertainty/2026-12-25_development_checks/` (small, compressed) and commit them.

## Not yours

- Weights, priors, w2, the tables, the rule read again, the report, the launcher: they wait for the review.
- Any choice of definition. Ask me.

## When you report

Commit and push by path, then one message: the commit, what runs, the timings, anything that did not behave as this brief says.

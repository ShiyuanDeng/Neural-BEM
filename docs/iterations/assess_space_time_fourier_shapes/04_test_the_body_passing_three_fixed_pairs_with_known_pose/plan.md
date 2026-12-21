# Does the joint table follow a pulsing body that passes three fixed antenna pairs, and does turning help its far side? (E3, setting C, pose known)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1). **Revised after the review** by
`investigator-codex` ([review](review_plan_codex.md), commit `8dcac2552`: hold, three must-fix items, all accepted
by the coordinator). **Not run.** The coordinator gives the go, once activity 03 has ended and the driver change is pinned.
Activity 04 of the investigation "assess space-time Fourier shapes". It reuses the port of activity 01
([plan](../01_test_the_moving_antenna_pair_on_the_project_solver/plan.md),
[results](../01_test_the_moving_antenna_pair_on_the_project_solver/results.md)) and follows the pattern of
[plan 02](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md) and
[plan 03](../03_sweep_the_noise_on_the_fixed_antenna_array/plan.md). The instructions are
[E3 of the experiment instructions](../source_experiment_instructions.md).

Nothing here has been fitted. The checks below ran on the CPU while activity 02's fits ran; they call no inversion.

## The review and what changed

Codex's [review](review_plan_codex.md) asked for three fixes and gave notes. The coordinator accepted all of them. One line each:

**Must fix**
1. **The same far side across the two cases.** Resolved in rules 5 and 6: the judged comparison uses one split for
   both cases, the direction to the middle of the antennas in the case that does not turn, so both fits are scored
   on the same true points. The body-fixed halves and each case's own direction at each time are kept as supporting
   readings. All three splits are labelled. The 0.74 and 1.00 of the checks are now called a coverage estimate.
2. **Paired draws, and a clear change in either direction.** Resolved in rule 6 and in "What this cannot show":
   the two cases are paired by seed. The rule is Codex's: the ratio of the two six-draw means with six paired
   changes of one sign; a clear benefit, clear harm, a small mean change, or unclear. All 40 frames must be finite
   on the judged side, read from the frame arrays.
3. **The coordinator's decisions in the launch steps.** Resolved in "Budget and run": the two smoke runs in
   series, each checked; the four-hour rule per case; no shortening and no stop on time. Open questions 1 to 3 are closed.

**Notes**
- **Rule 2's band** (question 5): kept, 0.07 to 0.11 with both ends included, as a description. Values below 0.07 are reported too.
- **Rule 3's lines:** at most 0.016 is "at or better than the toy's level"; the 0.03 line includes 0.03.
- **Cosine counts** (question 6): 4, 6, 8 and 10 stay. The count is chosen apart for each set of time functions, case and draw.
- **Fixed settings** (question 7): the toy's choices stay. The fixed "frame after frame" differs in steps between
  the cases, so the same step count in both cases is also shown, from the grid.
- **The toy's 1.14 and 1.15** are one-way, body-fixed scores. They are set only beside the project's one-way, body-fixed scores.
- **Driver:** the tests Codex lists are in "Code changes"; the summaries of B, D and every level of A are replayed before the pin.
- **Budget:** 336 tasks; the total may pass ten hours. E4's measured timing is in "Budget and run".
- **Outputs:** the figures show the direction to the antennas and the side labels; the polygon score stands beside small differences.

## Questions

The instructions' words for E3:

> **Do.** Setting C, body 2, 5% noise, turns = 0 and turns = 1. Normal processing here is one rigid shape for the whole pass.
> **Expected.** Rigid assumption about 0.09 in both. Table 0.014 to 0.016 in the toy; with real physics up to 0.03.
> The toy shows almost no difference between turning and not turning, because in single scattering a view from
> behind equals a view from the front. The project solver should show a clear difference on the far side.

So three questions, each for the project solver:

1. Does one rigid shape for the whole pass score about 0.09, turning or not?
2. Does the joint table reach 0.03 or better in both cases?
3. Is the half of the body that points away from the antennas recovered clearly better when the body turns?

## Scene: the same exception to the TG-002 rule

As in activities 01 to 03, the scene is the instructions' own and not a TG-002 scene. The user chose this
investigation; the coordinator approved the exception for it. Everything else follows the default method:
`modal_muller` and the slider for the fits, real data only in the sense of the instructions (synthetic data from
the nodal Kress solver at a finer discretisation), contrast known, CPU only.

| | Setting C |
|---|---|
| Body | body 2: pulses twice in the window; exact curve, not a truncated fit |
| Frames | 40, at t = (f + 0.5)/40 |
| Antennas | three fixed pairs: transmitters at x = -0.8, 0, +0.8; receivers 0.3 to the right; all at y = 3.2 |
| Motion | the body's reference point goes from x = -5.85 to +5.85 at y = 0 (the frame times of a pass from -6 to +6) |
| Turning | angle 2 pi turns t: none (turns 0), or 4.5 to 355.5 degrees (turns 1) |
| Pose | given to the solver in every frame |
| Data per frame | 3 traces x 3 wavenumbers = 9 complex numbers (18 real), against 13 normal-move amplitudes |
| Wavenumbers | k_e a = 1.5, 3.0, 4.5 |
| Noise | 5% of the rms scattered field at each wavenumber over all frames; six draws (0 to 5) |
| Start | circle of radius 1.0 at the body's reference point |

The pose is used by solving in the body's own frame with the antennas moved there (`Frame.acquisition()`).
The two cases are run as two settings, `C_turns0` and `C_turns1`, with their own truth data, records and summary.

## Truth data (done)

| Case | Frames | N512 against N1024, largest relative difference | Result | File |
|---|---|---|---|---|
| turns 0 | 40 | 8.19e-15 | passed (limit 1e-8) | `results/bem/space_time_shapes/2026-12-21/setting_C_turns0/truth_data.json` |
| turns 1 | 40 | 5.50e-15 | passed | `results/bem/space_time_shapes/2026-12-21/setting_C_turns1/truth_data.json` |

Run 2026-12-21 between 09:01Z and 09:08Z, 3 workers, 200 s and 208 s.

## Checks before the fits (done, all passed)

[check_setting_c.py](check_setting_c.py), output [check_setting_c_output.txt](check_setting_c_output.txt). No fit.

| Check | turns 0 | turns 1 |
|---|---|---|
| Antennas the same in every frame; every truth a valid simple curve | yes | yes |
| Pose: body frame with moved antennas against the lab with the moved body (nodal Kress N256, frames 3, 19, 36) | 1.57e-14 | 1.17e-14 |
| Fits' model (modal Müller) against the saved data, largest over 40 frames | 4.22e-14 | 3.76e-14 |
| Noise levels of the ported problem against 5% of rms/sqrt(2) | 1.1e-16 | 2.2e-16 |
| Port's sensitivity against centred differences (frame 30; truth fit and start circle) | 1.69e-9, 1.57e-9 | 1.72e-9, 1.57e-9 |
| Size of a frame's data over the window's rms | 0.43 to 1.65 | 0.33 to 1.66 |
| Direction to the antennas, seen from the body | 28 to 151 degrees (sweeps 123) | 24 to -205 degrees (sweeps 228) |
| Coverage estimate: share of a frozen shape's boundary that faces the antennas for at least one direction of the pass | 0.74 | 1.00 |
| Start circle; band-8 fit of each truth (the sampling floor) | 0.1762; 0.0065 | 0.1762; 0.0065 |
| One true shape for the whole window, best of 41 times (a guide, not a bound) | 0.1014 | 0.1014 |
| One linearization of a frame, one thread, 16 other workers busy | 0.388 s | 0.397 s |

Two things to keep in mind from this table:

- The data are weakest at the ends of the pass (a third to a half of the window's rms) and the noise is the
  same in every frame. So the end frames are the noisiest in relative terms.
- **The 0.74 and 1.00 are a coverage estimate.** Every direction of the pass is applied to each frozen shape; no
  material point is followed. As an estimate: without turning about a quarter of the boundary never faces the
  antennas, and with one turn all of it does at some time.
- Codex's count on the scorer's own 512 true points and normals: of the lower-half points, pooled over time,
  **12.6% face the antennas without turning and 72.6% with turning**. So the body-fixed lower half is not "the far
  side" once the body turns (rule 5).

[check_port_on_toy.py](check_port_on_toy.py), output [check_port_on_toy_output.txt](check_port_on_toy_output.txt):
the ported methods on the toy's own forward model, both cases, seeds 0 to 5, run from a scratch copy of the toy.
Largest difference from the toy as shipped: **0**; tuned settings, term counts and misfits equal; **passed** (83 s).
The toy run here against its saved results: at most 2.7e-15.

## What the toy's own model says

Six-seed means on the toy's model (rows 2 to 4 tuned against the truth, as the toy reports them):

| Case | Rigid shape | Each frame alone | Frame after frame | Change penalty | Two-cycle table (terms) | Cosine table by the misfit rule (terms by seed) |
|---|---|---|---|---|---|---|
| turns 0 | 0.0926 | 0.0390 | 0.0265 | 0.0243 | 0.0158 (6 in every seed) | 0.0301 (8, 10, 10, 10, 8, 10) |
| turns 1 | 0.0901 | 0.0382 | 0.0254 | 0.0256 | 0.0137 (6 in every seed) | 0.0276 (6, 8, 8, 8, 8, 6) |

The cosine table is not in the toy's own run of setting C. The instructions ask for it as a comparison, so the
check ran it with the ported code ([toy_cosine_counts.json](toy_cosine_counts.json)):

| Cosine terms | turns 0: misfit/noise, error | turns 1: misfit/noise, error |
|---|---|---|
| 4 | 7.79, 0.165 | 12.86, 0.104 |
| 6 | 1.32, 0.052 | 1.12, 0.028 |
| 8 | 1.10, 0.043 | 0.97, 0.026 |
| 10 | 0.88, 0.025 | 0.89, 0.022 |

The toy's answer to question 3 (one-way error of the two-cycle table on each body-fixed half, seed means):

| Case | Upper half | Lower half |
|---|---|---|
| turns 0 | 0.0169 | 0.0162 |
| turns 1 | 0.0147 | 0.0142 |

In the toy the lower half is no worse than the upper half without turning, and turning changes both halves
alike (lower half, not turning over turning: 1.14; upper half: 1.15). That is the "almost no difference" of the
instructions, in numbers. These are **one-way, body-fixed** scores (the toy's `side_err`). They are compared only
with the project's one-way, body-fixed scores, which the records hold.

The toy's linear prediction at the truth (its `log_ACD.txt`): table noise part 0.0105 and 0.0110, time floor
0.0081; each frame alone 0.113 and 0.106 with 13 of 13 directions seen. The toy has 24 real data per frame
(four wavenumbers). The project scene has 18 (three wavenumbers).

## The five methods: what differs from activities 01 to 03

Rows 1 to 5 are the instructions' methods, ported in activity 01 and unchanged.

- **Row 1, normal processing:** one rigid shape fitted to all 40 frames together, with the given pose.
- **Rows 2 to 4, fixed settings**, chosen now from the toy's saved results (the setting every one of the six
  seeds chose there), before any fit on the project solver:

| Case | Each frame alone (lam, nit) | Frame after frame (lam, nit) | Change penalty mu |
|---|---|---|---|
| turns 0 | 0.1, 4 | 0.1, 4 | 1e4 |
| turns 1 | 0.1, 4 | 0.1, 2 | 1e4 |

- **Row 5, joint table:** time functions {1, t, cos and sin of 2 pi 2 m t}, m up to 1, 2 and 3: 4, 6 and 8
  terms, the counts the toy ran. Start: the fixed change-penalty solve (mu 1e4) projected on the time
  functions. Count chosen by the misfit rule: the smallest with misfit/noise at most 1.1; if none, the lowest misfit.
- **Beside, never judged:** rows 2 to 4 tuned against the truth over their grids; the cosine table with 4, 6,
  8 and 10 terms, chosen by the same misfit rule; the two-cycle table at its best count against the truth.
  Tuned winners come only from candidates with finite misfit and finite frame errors (plan 03's rule).
- **The term count** is the smallest tried count with misfit/noise at most 1.1, chosen apart for each set of time
  functions, each case and each draw. Every count tried is shown, and a choice by the lowest misfit is flagged.
- **The fixed settings are frozen before any project fit**, and the table always starts from the fixed mu = 1e4
  solve. The truth-tuned grids are kept beside them.
- **"Frame after frame" changes two things between the cases:** the turn and the step count (4 without
  turning, 2 with). So for the comparison across the cases its grid entries with the same steps in both cases
  (lam 0.1 with 2 steps, and with 4 steps) are shown as well. They are in the grid already; no fit is added.
- Legendre functions are not run: the instructions give them to body 1 only.

Tasks of one draw: 1 + 8 + 8 + 4 + 3 + 4 = 28.

## Readings and rules, fixed before any fit

Scores are the E1 score (mean over frames of the two-sided boundary error over the body radius), six-draw
means with the lowest and highest draw. Each case gets its own summary. Every rule reads unrounded scores.

1. **Complete case.** A case is withheld on a missing record, a code error, a stale `no_start`, a smoke-only
   summary or draws other than 0 to 5 each once (plan 03's order). A refusal is a result. A comparison
   without six usable scores on both sides is "unclear" with its count; no ratio from partial means.
2. **Rigid shape (question 1), a description.** "About 0.09" holds for a case when row 1's six-draw mean is from
   0.07 to 0.11, both ends included. The value is reported either way, also when it is better than 0.07.
3. **Table level (question 2).** Row 5's six-draw mean: "at or better than the toy's level" at most 0.016;
   "within the expectation" at most 0.03 (0.03 included); "above the expectation" otherwise.
4. **Table against the other rows (reported, no rule in E3).** Row 5 against row 1: difference, ratio, draws
   won. Row 5 against the lowest six-draw mean of fixed rows 2 to 4, and against the three tuned rows beside:
   the "mean gain" reading of plan 03, with the flag "ahead in every draw".
5. **Three ways to split the boundary, each named in every table and figure.** All use the saved curves, the
   two-sided error of activity 01 and its rule that a point of the fitted curve belongs to the side of its nearest true point.
   - **Matched split (judged).** At each time, the direction from the body to the middle of the antennas **in the
     case that does not turn**, in the body's own frame. The same direction is applied to both cases. The two
     truths are equal at equal times, so both fits are scored on the same true points. "Far (matched)" is the part
     that faces away when the body does not turn; "facing (matched)" is the rest.
   - **Body-fixed halves (supporting).** Straight up in the body's own frame, as the records hold them: "upper
     half" and "lower half". Without turning, the lower half faces away at closest approach.
   - **Each case's own direction at each time (supporting; instructions 0.8).** "Facing now" and "away now". The
     points compared then differ between the cases, so this split alone cannot answer question 3.
6. **Far side (question 3): row 5, the matched split, paired by seed.** Draw n has the same noise pattern in
   both cases, so the cases are compared draw by draw.
   - **The ratio:** the six-draw mean of "far (matched)" without turning, over the same mean with turning.
     Reported with it: both means, the six paired differences and the number of draws in which turning is better.
   - **A clear benefit of turning:** the ratio is at least 1.5 **and** turning is better in all six paired draws.
   - **Clear harm:** the ratio is at most 2/3 **and** turning is worse in all six. It would contradict the expected benefit.
   - **A small mean change:** the ratio is from 0.8 to 1.25. The spread is shown; this band alone does not show
     that the two cases are equal.
   - **Unclear:** anything else.
   - **Needed for any of these:** two complete cases (rule 1), six matched draws, and **all 40 frames finite on the
     judged side in every one of the twelve fits**. This is checked on the frame arrays, because a mean that
     skips missing frames can hide a gap. Empty sides are counted and reported; an incomplete comparison is unclear.
   - **Also reported, no rule:** whether the lowest draw without turning is above the highest draw with turning.
   - **The facing counterpart:** the same numbers for "facing (matched)", side by side with the far side. The
     report says whether the far side gains more than the facing side. If both halve, turning helps everywhere
     and not the far side in particular.
   - **Supporting:** the body-fixed halves and "facing now, away now" for both cases, with the change. The same
     numbers for rows 1 to 4, without a rule. The toy's 1.14 and 1.15 stand beside the project's one-way,
     body-fixed scores only.
7. **E3's three answers stay apart:** rule 2 in each case, rule 3 in each case, rule 6. The expectation as a whole
   holds only if rule 2 holds in both cases, rule 3 gives at most 0.03 in both and rule 6 gives a clear benefit.
8. **The side that faces the antennas at each time (instructions 0.8; reported, no rule).** The third split of
   rule 5, as error against time for both cases.
9. **Also reported:** misfit/noise, chosen counts and every count tried, tuned settings, the table against
   its projected start, refusals by reason, empty sides, run time per method (task wall and CPU time), and the
   polygon score (without the sampling floor) beside small differences.

The instructions say "about" and "clear" without numbers. Rule 2's band is mine, accepted by Codex as a description.
Rule 6's lines and its pairing are Codex's, accepted by the coordinator.

## The added reading at the truth (mine)

`information.py` at the truth for both cases, as in 02 and 03: what each frame alone can see, and the
table's noise part and time floor for the two-cycle functions (4, 6, 8) and the cosines (4, 6, 8, 10).
Never a fit input. It runs after the go, before the smoke runs.

## Code changes before the smoke runs

None is made yet. They are written after plan 03's driver change is pinned, and applied only when no run is
going and activity 03's last summary is committed (the nine hashed modules must not change under a run).

Hashed, `run_setting.py` and its tests only:

- task names for C: `table_four_nt4/6/8` and `table_cos_nt4/6/8/10`. The two-cycle functions are
  `M.four_time(tt, (nt-2)//2, 2)`: 4, 6 and 8 columns are one, two and three pairs of harmonics (already ported
  and checked above against the toy);
- the fixed settings of the two cases (table above); tuned winners by the strict rule;
- the verdict of one case: rules 1 to 4, and the body-fixed halves as they are in the records;
- **tests** (Codex's list): the task names parse; a two-cycle table fits on the stand-in model and its record
  holds the right number of columns; the summary's row 5 is the two-cycle table, never the cosine one; the
  term count is chosen apart for each set of time functions; the new verdict;
- **replays before the pin:** the committed summaries of B, D and every level of A are rebuilt in memory,
  writing disabled, and must stay equal key by key.

Not hashed:
- `information.py`: the two-cycle functions, with a test. It stays out of every fit choice and verdict.
- `tabulate.py`: rows and labels for C, the same-steps entries of "frame after frame", the one-way halves.
- `figures.py`: the four outlines in the body's own frame with the direction to the antennas and the side
  labels marked, and the error against time.
- a new `compare_turns.py` with tests: rules 5 to 8 from the two summaries and the saved curves. It computes
  the matched split and "facing now, away now" from the curves, pairs the draws by seed, checks that all 40
  frames are finite on the judged side, and counts empty sides. No solve.

No change under `solvers/`.

The pin is one commit; I name it to the coordinator and wait for its go.

## Budget and run

One run at a time on 16 CPU workers, no GPU, after activity 03's run ends. Time is a design target: no
running fit is stopped for it.

**Size:** 28 tasks a draw, 168 a case, 336 in all.

**Estimate**, from activity 02's draw 0 (setting D, 24 frames, 30 tasks: 2,628 s; projection for five more draws
5,862 s), scaled by 40/24 frames:

| Step | Estimate |
|---|---|
| Draw 0 of one case | about 1.2 h (the fixed change-penalty solve, then the tables that wait for it) |
| Draws 1 to 5 of one case | about 2.7 h as projected; 3.8 h if it runs 39% over, as in activity 01 |
| Both cases, all six draws | 7.9 h; 10.0 h with the 39%. **It may pass ten hours.** |

This is a rough scaling, not a measurement: setting C has three traces a frame and other step counts.

**Measured since, in activity 02's full run** (setting D, [results](../02_test_the_single_fixed_pair_control_on_the_project_solver/results.md),
"Cost"):

- Draws 1 to 5 took **11,082 s (3.08 h)**, against the 5,862 s projected from draw 0: a factor of 1.9.
- All six draws: 13,710 s (3.81 h) elapsed, 49.5 CPU hours, 304,940 solves.
- A solve cost 0.305 s in draw 0 (6.4 cores busy) and 0.648 s in draws 1 to 5 (14.6 busy).
- A timing check without a fit showed that load slows a solve, for the start circle only: 0.095 s alone,
  0.226 s with 16 processes at once. It does not explain the 1.9. That curves near the antennas slow a solve
  is not shown: the timed curves stay about 2.0 radii from the antennas (Codex's
  [results review](../02_test_the_single_fixed_pair_control_on_the_project_solver/review_results_codex.md) of
  activity 02, `98ec9aeb6`; wording changed here after it).

| Step, scaled from the measured run by 40/24 frames | Estimate |
|---|---|
| Draw 0 of one case | about 1.2 h |
| Draws 1 to 5 of one case | about 5.1 h |
| Both cases, all six draws | **about 12.7 h** |

- So the run may well pass ten hours, if a solve of setting C costs what setting D's did. It may not: why
  setting D's solves were slower is not shown, and in the toy this setting works.
- **A projection from a smoke run was low by a factor of 1.4 in activity 01 and 1.9 in activity 02.** Each
  case's projection is reported as it is, and times 1.4 and times 1.9 as scenarios. Neither factor is an upper
  limit, and neither is tied to a cause. The coordinator's four-hour rule reads the projection as it is.

**The run, in steps** (the coordinator's decisions of 21 December), at the pinned commit:

1. **The added reading**, both cases.
2. **Smoke run of the case that does not turn:** draw 0, detached. I wait for it to end and check its summary,
   its faults and its projection for the other five draws.
3. **Smoke run of the case that turns:** the same, after step 2. The two smoke runs are in series, so each
   projection is measured with nothing else running.
4. **Draws 1 to 5 of the case that does not turn**, then **of the case that turns**, in series. Each case's
   five draws start without asking if **that case's** projection is at most 4 hours. Above that I ask first.
5. **Across the cases:** `compare_turns`, then the tables and figures.

- **16 workers, both cases, every method and every term count, six draws. No shortening.**
- **No stop on time.** No running fit is cut by a clock. A record that exists is never rerun.
- A code error is recovered with `--retry-errors`, which keeps the old records (activity 02's "Recovery").

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
RUN="$PY -m experiments.fit_space_time_shapes.run_setting --noise 0.05 --run-date 2026-12-21"

# done before the go
$PY -m experiments.fit_space_time_shapes.truth_data --setting C_turns0 --run-date 2026-12-21 --workers 3
$PY -m experiments.fit_space_time_shapes.truth_data --setting C_turns1 --run-date 2026-12-21 --workers 3
$PY docs/iterations/assess_space_time_fourier_shapes/04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_setting_c.py

# after the go: the added reading, both cases
$PY -m experiments.fit_space_time_shapes.information --settings C_turns0 C_turns1 --noise 0.05 --run-date 2026-12-21

# the smoke runs (draw 0 of each case) in series, each with its summary and the projection for its other five draws
$RUN --setting C_turns0 --draws 0 --workers 16 --summarise 0 --project 5
$RUN --setting C_turns1 --draws 0 --workers 16 --summarise 0 --project 5

# the other five draws of each case, in series and in the same order; each needs its projection at most 4 h, else I ask
$RUN --setting C_turns0 --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5
$RUN --setting C_turns1 --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5

# across the two cases, then tables and figures
$PY -m experiments.fit_space_time_shapes.compare_turns --run-date 2026-12-21 --noise 0.05
```

Each `run_setting` line is started detached (`setsid nohup`, log beside the records), as in activity 02, and
only after the line before it has ended and its summary is checked.

Outputs: records and summaries in `results/bem/space_time_shapes/2026-12-21/setting_C_turns0/noise_0.05/` and
`.../setting_C_turns1/noise_0.05/`; `compare_turns.json` beside them; `tables.md`, `results.md` and `figures/`
in this folder: one figure per case (the four outlines with the direction to the antennas and the side labels,
and the error against time), one animation, and the three splits of the two cases side by side.

## What this cannot show

- The two-cycle time functions are the ones body 2 was built from: the table is told the period of the
  pulsing. The cosine table beside it is the comparison without that knowledge.
- The pose is exact. E5 (unknown pose) is a later experiment and is not planned here.
- One body, one path, one contrast, 5% noise, six draws: a statement about this scene, not about passes in general.
- The start circle is centred on the body's reference point, which the given pose supplies.
- Truth data and fits use the same physics (nodal Kress against modal Müller, which agree to 4e-14). Model
  error is not tested.
- **The two cases are paired by seed and by nothing else.** Draw n uses the same 40 sets of 18 standard normal
  values in both cases; the fields and the noise levels differ. Rule 6 compares draw by draw for that reason.
- **The matched split is defined by the case that does not turn.** It asks whether turning helps the part that
  would otherwise face away. It does not say which points face away while the body turns; the third split does.
- Six paired draws that agree show a direction. They say little about the size of the effect.

## Who chose what

| Choice | Who |
|---|---|
| E3 after E1, E4 and E2; setting C, body 2, 5% noise, turns 0 and 1, pose known; all methods; six draws | the user's instructions |
| Scene outside TG-002 for this investigation | the user (investigation), the coordinator (exception) |
| Plan 04 written while activity 02 runs; CPU-only checks; the driver change waits for activity 03's pin | the coordinator |
| All three must-fix items and all notes of Codex's review accepted | the coordinator |
| The matched split as the judged comparison; the two supporting splits; the pairing by seed; rule 6's lines (1.5, 2/3, 0.8 to 1.25); the finite-frames check; the toy's 1.14 and 1.15 only beside one-way body-fixed scores | Codex (review), accepted by the coordinator |
| Run order and limits (below) | the coordinator |
| Two settings, one per case; 28 tasks a draw; two-cycle counts 4, 6, 8 (the toy's) | me, from the toy |
| Fixed settings of rows 2 to 4 from the toy's saved results | me (the rule of plans 01 to 03); kept by Codex |
| Cosine counts 4, 6, 8, 10 | me, from the check on the toy's model; kept by Codex |
| The band of rule 2 (0.07 to 0.11) | me; accepted by Codex as a description |
| The body-fixed halves and rule 8, now supporting readings | me |
| The added reading | me |

The coordinator's words:

- On the plan's questions 1 to 3 (21 December): "(1) your default: a case's draws 1-5 start without asking if its
  projection is at most 4 h, else ask; (2) the two smoke runs in series, one run at a time, so each projection is
  measured cleanly; (3) no shortening, as for 03."
- On Codex's review (21 December): "accept all three and all notes; pose, toy settings, cosine counts 4/6/8/10,
  budget and the wait for 03 check out." And for the launch: "draw 0 in series, turns 0 then 1, each checked; then
  each case's draws 1-5 in the same order, started without asking if that case projects to at most 4 h, else ask;
  16 workers, both cases, every method and count, six draws, no shortening, no clock cutoff."
- On Codex's results review of activity 02 (21 December): "Use 1.9 times only as a scenario, also in plans 03 and
  04 where they call it a cause." Wording in "Budget and run" only; no rule, setting or command changed.
- **The user's time limit, 21 December, 12:16 UTC:** "aim to finish experiments in one hr, one and half hour at
  max". The coordinator: it covers E2 and E3, all fits ended by 13:45 UTC at the latest, aim 13:15.
- **The coordinator's cuts for it** (no new Codex plan review; Codex reviews the results): "For 100%, 5%, 60% and
  10% and for E3: run only what the plans' rules judge. Drop the truth-tuned grids and any row that is only shown
  beside. ... Say in each results.md which rows and draws were cut, and why."
  - **What E3 runs** (5 tasks a draw, in place of 28): row 1 (normal processing), the fixed change penalty
    (mu 1e4, the table's start) and row 5 (the two-cycle table at 4, 6 and 8 terms). Six draws, both cases.
  - **Not run:** rows 2 and 3 (rule 4 reports them and has no rule), the tuning grids, and the cosine table.
    Rule 4 can then compare row 5 with row 1 and with the fixed change penalty only. Rules 2, 3 and 6 are read
    as planned.
  - **No smoke run and no draw 0 in series:** both cases and all six draws were started together, at
    12:26:59 UTC, on 12 workers beside activity 03's 30% level (the coordinator's yes to 28 processes on 24
    threads for about 15 minutes). The four-hour rule and the two smoke runs of "Budget and run" fall away.
  - **The driver is not changed.** The plan's change to `run_setting.py` is replaced by
    [`run_judged.py`](../../../../experiments/fit_space_time_shapes/run_judged.py), a new file that is not
    hashed: the task filter, and setting C's table task as a copy of the driver's table branch with
    `M.four_time`. The nine hashed modules stay at `663b401c2`; the launcher's sha256 is written into each
    record. The coordinator's words: "(a) yes: the unhashed launcher with the task filter and setting C's table
    task, the nine hashed modules at 663b401c2 for every run tonight, the launcher's sha256 in each record."
  - **The coordinator's check before the start**, on one worker: the copied branch redid a saved record of
    setting A (30%, draw 0, Legendre, 3 terms) with zero difference in the curves, the errors and the misfit,
    and the same 408 solves ([script](check_launcher_table_branch.py),
    [output](check_launcher_table_branch_output.txt)).
  - **The summary and the verdict of a case** are written after the fits by code that is not hashed
    (`compare_turns.py` and a reader of the judged rows); the driver's `summarise` does not know setting C.

## Open questions

None. The coordinator answered questions 1 to 3 (above). Codex's review answers questions 4 to 7: the matched
split and the paired rule replace my rule 6; the band of rule 2 stays as a description; the cosine counts and the
toy's fixed settings stay.

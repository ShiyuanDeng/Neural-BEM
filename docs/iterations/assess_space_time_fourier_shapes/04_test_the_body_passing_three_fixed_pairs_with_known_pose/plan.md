# Does the joint table follow a pulsing body that passes three fixed antenna pairs, and does turning help its far side? (E3, setting C, pose known)

**Plan, not yet reviewed and not yet run.** Written 2026-12-21 by `investigator-fable` for Codex's review.
Activity 04 of the investigation "assess space-time Fourier shapes". It reuses the port of activity 01
([plan](../01_test_the_moving_antenna_pair_on_the_project_solver/plan.md),
[results](../01_test_the_moving_antenna_pair_on_the_project_solver/results.md)) and follows the pattern of
[plan 02](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md) and
[plan 03](../03_sweep_the_noise_on_the_fixed_antenna_array/plan.md). The instructions are
[E3 of the experiment instructions](../source_experiment_instructions.md).

Nothing here has been fitted. The checks below ran on the CPU while activity 02's fits ran; they call no inversion.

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
| Boundary that faces the antennas in at least one frame | 0.74 | 1.00 |
| Start circle; band-8 fit of each truth (the sampling floor) | 0.1762; 0.0065 | 0.1762; 0.0065 |
| One true shape for the whole window, best of 41 times (a guide, not a bound) | 0.1014 | 0.1014 |
| One linearization of a frame, one thread, 16 other workers busy | 0.388 s | 0.397 s |

Two things to keep in mind from this table:

- The data are weakest at the ends of the pass (a third to a half of the window's rms) and the noise is the
  same in every frame. So the end frames are the noisiest in relative terms.
- Without turning, about a quarter of the boundary never faces the antennas. With one turn, all of it does at some time.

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
instructions, in numbers.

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
- Legendre functions are not run: the instructions give them to body 1 only.

Tasks of one draw: 1 + 8 + 8 + 4 + 3 + 4 = 28.

## Readings and rules, fixed before any fit

Scores are the E1 score (mean over frames of the two-sided boundary error over the body radius), six-draw
means with the lowest and highest draw. Each case gets its own summary.

1. **Complete case.** A case is withheld on a missing record, a code error, a stale `no_start`, a smoke-only
   summary or draws other than 0 to 5 each once (plan 03's order). A refusal is a result. A comparison
   without six usable scores on both sides is "unclear" with its count; no ratio from partial means.
2. **Rigid shape (question 1).** "About 0.09" holds for a case when row 1's six-draw mean is from 0.07 to 0.11.
3. **Table level (question 2).** Row 5's six-draw mean: "in the toy's range" at most 0.016; "within the
   expectation" at most 0.03; "above the expectation" otherwise.
4. **Table against the other rows (reported, no rule in E3).** Row 5 against row 1: difference, ratio, draws
   won. Row 5 against the lowest six-draw mean of fixed rows 2 to 4, and against the three tuned rows beside:
   the "mean gain" reading of plan 03, with the flag "ahead in every draw".
5. **Body-fixed halves.** The records' side split uses the direction straight up **in the body's own frame**.
   Without turning that is the side facing the antennas at closest approach; the labels in the tables are
   "upper half" and "lower half", not "facing" and "far". Each half's error is two-sided, as in activity 01.
6. **Far side (question 3), across the two cases, for row 5:**
   - within the case that does not turn: lower half over upper half (toy: 0.96);
   - **lower half, not turning over turning** (toy: 1.14), and the same for the upper half (toy: 1.15).
   - "Clear difference" holds when the lower-half ratio is at least 1.5 **and** each of the six lower-half
     scores without turning is above each of the six with turning. "No difference" when the ratio is from
     0.8 to 1.25. Anything else is "unclear". The same numbers are listed for rows 1 to 4, without a rule.
7. **E3's expectation** holds only if rule 2 holds in both cases, rule 3 gives at most 0.03 in both cases and
   rule 6 gives a clear difference. Otherwise each part is stated on its own.
8. **Facing side at each time (instructions 0.8; reported, no rule).** From the saved curves, after the run:
   the error on the side that faces the middle of the antennas in that frame, and on the other side.
9. **Also reported:** misfit/noise, chosen counts and every count tried, tuned settings, the table against
   its projected start, refusals by reason, empty sides, run time per method (task wall and CPU time).

The lines in rules 2 and 6 (0.07 to 0.11; 1.5; 0.8 to 1.25) are mine. The instructions say "about" and "clear" without numbers.

## The added reading at the truth (mine)

`information.py` at the truth for both cases, as in 02 and 03: what each frame alone can see, and the
table's noise part and time floor for the two-cycle functions (4, 6, 8) and the cosines (4, 6, 8, 10).
Never a fit input. It runs after the go, before the smoke runs.

## Code changes before the smoke runs

None is made yet. They are written after plan 03's driver change is pinned, and applied only when no run is
going and activity 03's last summary is committed (the nine hashed modules must not change under a run).

Hashed, `run_setting.py` and its tests only:

- task names for C: `table_four_nt4/6/8` and `table_cos_nt4/6/8/10`; the two-cycle functions by `M.four_time`
  with two cycles (already ported and checked above against the toy);
- the fixed settings of the two cases (table above); tuned winners by the strict rule;
- the verdict of one case: rules 1 to 4, and the halves of rule 5 as they are in the records;
- tests for the new verdict; replays of the committed summaries of B, D and A must stay equal, key by key.

Not hashed: `information.py` (two-cycle functions), `tabulate.py` (rows and labels for C), `figures.py`
(outlines in the body's own frame with the direction to the antennas marked), and a new `compare_turns.py`
with tests (rules 6 to 8 from the two summaries and the saved curves). No change under `solvers/`.

The pin is one commit; I name it to the coordinator and wait for its go.

## Budget and run

One run at a time on 16 CPU workers, no GPU, after activity 03's run ends. Time is a design target: no
running fit is stopped for it.

Estimate, from activity 02's draw 0 (setting D, 24 frames, 30 tasks: 2,628 s; projection for five more draws
5,862 s), scaled by 40/24 frames:

| Step | Estimate |
|---|---|
| Draw 0 of one case | about 1.2 h (the fixed change-penalty solve, then the tables that wait for it) |
| Draws 1 to 5 of one case | about 2.7 h as projected; 3.8 h if it runs 39% over, as in activity 01 |
| Both cases, all six draws | about 8 h; up to 10 h |

This is a rough scaling, not a measurement: setting C has three traces a frame and other step counts.
Activity 02's six-draw timing will be put here before the go. Each case's draw 0 gives the measured projection.

Run steps (after the go, at the pinned commit):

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

# the smoke runs (draw 0 of each case), each with its summary and the projection for its other five draws
$RUN --setting C_turns0 --draws 0 --workers 16 --summarise 0 --project 5
$RUN --setting C_turns1 --draws 0 --workers 16 --summarise 0 --project 5

# the other five draws of each case, in series
$RUN --setting C_turns0 --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5
$RUN --setting C_turns1 --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5

# across the two cases, then tables and figures
$PY -m experiments.fit_space_time_shapes.compare_turns --run-date 2026-12-21 --noise 0.05
```

Each `run_setting` line is started detached (`setsid nohup`, log beside the records), as in activity 02.
A code error is recovered with `--retry-errors`, which keeps the old records.

Outputs: records and summaries in `results/bem/space_time_shapes/2026-12-21/setting_C_turns0/noise_0.05/` and
`.../setting_C_turns1/noise_0.05/`; `tables.md`, `results.md` and `figures/` (one figure per case, one
animation, the halves of the two cases side by side) in this folder.

## What this cannot show

- The two-cycle time functions are the ones body 2 was built from: the table is told the period of the
  pulsing. The cosine table beside it is the comparison without that knowledge.
- The pose is exact. E5 (unknown pose) is a later experiment and is not planned here.
- One body, one path, one contrast, 5% noise, six draws: a statement about this scene, not about passes in general.
- The start circle is centred on the body's reference point, which the given pose supplies.
- Truth data and fits use the same physics (nodal Kress against modal Müller, which agree to 4e-14). Model
  error is not tested.
- Rule 6 compares two different data sets with the same seeds; the draws are not paired between the cases.

## Who chose what

| Choice | Who |
|---|---|
| E3 after E1, E4 and E2; setting C, body 2, 5% noise, turns 0 and 1, pose known; all methods; six draws | the user's instructions |
| Scene outside TG-002 for this investigation | the user (investigation), the coordinator (exception) |
| Plan 04 written while activity 02 runs; CPU-only checks; the driver change waits for activity 03's pin | the coordinator |
| Two settings, one per case; 28 tasks a draw; two-cycle counts 4, 6, 8 (the toy's) | me, from the toy |
| Fixed settings of rows 2 to 4 from the toy's saved results | me (the rule of plans 01 to 03) |
| Cosine counts 4, 6, 8, 10 | me, from the check on the toy's model |
| Body-fixed halves for question 3; the lines of rules 2 and 6; rule 8 | me, open to Codex |
| The added reading | me |
| Run order and limits | open, see below |

## Open questions

For the coordinator:

1. **Limit for going on.** My default: after each case's draw 0, start that case's draws 1 to 5 without asking if
   its projection is at most 4 hours; above, stop and ask. Is that the limit you want?
2. **The two smoke runs side by side?** A draw 0 keeps only about 6 of 16 workers busy (it waits on one long
   solve). Running both cases' draw 0 together, 8 workers each, would save about an hour. My default is in
   series, as written, because "one run at a time" is the standing rule. Say if you want them together.
3. **No shortening**, as you decided for plan 03: all methods, both cases, six draws. Confirm it holds here.

For Codex:

4. Are the body-fixed halves the right reading of "a clear difference on the far side", and are the lines of
   rule 6 (1.5 with no overlap; 0.8 to 1.25) fair before the data are seen?
5. Is the band of rule 2 (0.07 to 0.11 for "about 0.09") acceptable, or should rule 2 only report?
6. Cosine counts 4, 6, 8, 10: on the toy's model 4 terms miss the data by far (misfit 7.8 and 12.9). Keep 4
   for the record, or drop it to save about a tenth of the run?
7. The fixed settings come from the toy's tuned winners on its own model (four wavenumbers, single
   scattering). Is that still the right source for setting C on the project solver?

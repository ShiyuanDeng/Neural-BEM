# Does the space-time table beat normal processing for one moving antenna pair, on the project solver? (E1, setting B)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md). Updated the same day with the coordinator's answers, after the toy code arrived. **Revised after the review** by `investigator-codex` ([review](review_plan_codex.md): hold, three must-fix items, all accepted by the coordinator). The coordinator gives the go.

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E1 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **The toy code** is the reference implementation of the methods: `../pitch/spacetime-fourier-pitch/toy-checks/` (`stb.py`, `stlib.py`, `scenes.py`, `verify_settings.py`, `verify_poly.py`, `results/`). It is the coordinator's copy of the user's download and is not committed.
- **Also read, as data:** the earlier report with the derivation (the user's private Claude doc `LzvrGqgw5VQBVPwuq7fKLy`). It is not copied into the repo.
- **Ran before the go** (CPU only): the scene code and its tests, the [one-frame check](check_one_frame.py) ([output](check_one_frame_output.txt)), the truth data, one rerun of the toy code as shipped, and checks 5 to 7 below.
- **One fit ran before the go, as a code check.** While wiring the project model I ran normal processing on pass 1 of draw 0 once (12 frames, 5.6 s, error 0.045). Nothing was saved. Draw 0's records will all come from the smoke run.

## The review and what changed

Codex's [review](review_plan_codex.md) (commit `1f92de664`) asked for three fixes and gave notes. The coordinator accepted all of them. One line each:

**Must fix**
1. **A start that cannot be evaluated.** Resolved in "The port", item 5, and in [`run_setting.py`](../../../../experiments/fit_space_time_shapes/run_setting.py): every start is evaluated before iterating; a refused one is recorded with its frames and reasons, and no fit runs. Tested in [`test_run_setting.py`](../../../../experiments/fit_space_time_shapes/test_run_setting.py).
2. **Two-sided error on each side.** Resolved in "Readings": [`scoring.two_sided_sides`](../../../../experiments/fit_space_time_shapes/scoring.py). The toy's split is kept and labelled one-way. The overall E1 score is unchanged.
3. **Budget and guard.** Resolved in "Budget and run": the totals are estimates, the hard limit is stated with the per-step counts, the time of the other five draws is projected from draw 0's measured task times, and the guard holds the first task and tasks after an idle period ([`parallel.run_tasks`](../../../../experiments/fit_space_time_shapes/parallel.py), with tests).

**Notes**
- **Port:** `linearize` has no default directions any more; the port names the 34 coefficient steps. The solver's slider is asked for by name, in the one-frame check only.
- **Slider:** the toy's settings and the restore's projection are kept as they are. Check 5 (six seeds on the toy's own model) passed.
- **Scene:** the span is the transmitters'; the last receiver is at 5.8.
- **Noise:** per real component, as the toy. Checked against the truth record.
- **Misfit:** data only, without the change penalty.
- **Comparisons:** six-draw means, both limits inclusive. Overlapping ranges make no tie and change no decision.
- **Fixed and tuned:** the tuned winner is the lowest 48-frame mean within each draw; its lam, nit or mu is reported.
- **Which curves count:** the returned frame curves. The score of the curves rebuilt from their time fit is reported apart. Complex counts: 68, 816 and 17 per time term (51 for three).
- **Outputs:** the table's time is split into the fixed-penalty start (counted once), all term counts tried, and the selected fit alone.

**Found on the way: the toy's error measure has a floor.**
- It takes distances to the nearest sample point (256 on the stored curve, 512 on the truth), not to the curve.
- So a perfect fit does not score zero. Each truth of setting B scored against itself gives **0.0061** on average (0.0047 to 0.0073 over the 48 frames).
- The toy's 0.011 for the table sits on that floor. The E1 score stays the toy's measure, as decided.
- Beside it I report the same error with distances to the polygon through the points (`scoring.curve_error`); its floor is 4e-6.

## Questions

On the project solver, with one antenna pair that moves along a line while the body grows, at 5% noise:

1. **E1's pass rule.** Is the joint table's boundary error at most half of normal processing's, and at most 0.025 of the radius? (The toy gave 0.011 against 0.046.)
2. **The ranking.** Where do the other methods land? The instructions expect normal processing 0.04 to 0.06, the change penalty 0.015 to 0.025, the table 0.010 to 0.020, and each frame alone above 0.1.
3. **If the pass rule fails:** is the far side the limit? A large far-side error with a small facing-side error means the views limit the result, not the method.

This activity also builds what E4, E2 and E3 reuse: the scene, the truth data, the one-frame forward model and the port of the methods.

## Scene: an exception to the TG-002 rule

AGENTS.md allows only the TG-002 benchmark. This investigation uses the instructions' scene instead, **by the user's instructions and the coordinator's decision**: settings A to D need a line of antennas above the body, which the TG-002 ring cannot give.

| Item | Value |
|---|---|
| Background | whole space, relative permittivity 6, lossless, no air-ground interface |
| Body | air-filled (permittivity 1), so the solver's contrast k_i²/k_e² is 1/6; **known**, not fitted |
| Length unit | the body's mean radius a = 0.30 m; all lengths below are in units of a |
| Wavenumbers | k_e a = 1.5, 3.0, 4.5 (97.4, 194.8, 292.2 MHz) |
| Antenna line | height 3.2 above the origin; **transmitters** from x = -5.5 to +5.5; each receiver 0.3 beyond its transmitter along +x, so the last receiver is at 5.8 |
| Body 1 (truth) | r(φ, t) = 0.75 + 0.35t + (0.10 + 0.20t) cos(2φ - 0.4) + 0.12 sin(πt) cos(3φ + 1.0) about the centre (-0.3 + 0.15t, -0.1 + 0.25t) |
| Setting B | 48 frames at t = (f + 0.5)/48; one pair; 12 positions; 4 passes back and forth; one trace per frame |
| Data per frame | 1 trace × 3 frequencies = 3 complex numbers (6 real numbers), against 13 unknowns |

Code: [`scene.py`](../../../../experiments/fit_space_time_shapes/scene.py), with [tests](../../../../experiments/fit_space_time_shapes/test_scene.py). It holds settings A, C and D too, for the later activities.

**The truth is exact.** A star-shaped body, centre + r(φ)·exp(iφ) with r a short cosine series, is itself a finite Fourier curve in the polar angle (band 4 for body 1). So the data are generated on the exact curve, not on a fit of it.

**Checked against the toy `scenes.py`:**
- **Positions and pass order** are the toy's (`frames_B`): 12 positions equally spaced from -5.5 to +5.5, ends included; pass 1 left to right, pass 2 back, and so on.
- **The receiver offset is new.** The toy is a far-field stand-in: only directions enter, and the transmitter and receiver share one direction. Here the transmitter sits at the toy's position and the receiver 0.3 further along +x, as the instructions say for the solver.

**Three wavenumbers, not the toy's four** (the coordinator's decision):
- The toy uses four (0.75, 1.5, 2.25, 3.0) for its far-field model. That is the report's "8 numbers per frame".
- The instructions give three for the solver, and E1 uses them: 6 numbers per frame.
- So the report's expected numbers are **a guide, not a target to match**.

## Truth data (done)

- **Generator:** the nodal Kress solver on the CPU (`bem_inverse.continuation.forward.solve`, reference kernels), on the exact curve of each frame, with that frame's antenna pair. Code: [`truth_data.py`](../../../../experiments/fit_space_time_shapes/truth_data.py).
- **Doubling check, like the benchmark's:** N512 against N1024 at every frame and frequency, tolerance 1e-8 relative; N1024 is kept. **Passed: the largest difference is 5.9e-15.**
- **Record:** `results/bem/space_time_shapes/2026-12-21/setting_B/truth_data.json`, with the clean fields, the doubling numbers and the code hashes.
- **Finer than the inversion:** the fits use the modal Müller solver, a different discretisation (Fourier-Galerkin traces, cutoff 64).
- **Noise:** the toy's `Problem` class, ported unchanged:
  - At each wavenumber, the noise level is 5% of the rms of the clean real and imaginary parts, pooled over all 48 frames.
  - Independent Gaussian noise of that size is added to every real and imaginary part.
  - Data and residuals are stored in units of the noise.
  - **Per real component.** The truth record's `rms_field` is the rms of the complex magnitude, which is √2 larger. The noise level is 5% of `rms_field`/√2: 4.61e-4, 4.01e-4 and 2.92e-4. The ported `Problem` gives exactly these.
- **Draws:** 6, with the toy's seeds 0 to 5 (`numpy.random.default_rng(seed)`, frame by frame), the same for every method.

## One frame on the project solver (checked)

The five methods need one thing from the physics: for one stored curve and one frame's antennas, the predicted traces and their sensitivity to a change of the curve. In the terms of the [information chain](../../../reference/inverse_information_chain.md):

- **A1 to A4:** `forward_solve` of `modal_muller`, one solve per frequency. On the default path.
- **B7:** `ModalMuller.derivative`, from the forward factors: one reciprocal solve per frequency serves every direction of change. This is the identity in the instructions' section 0.9; it needs no new code.
- **B6** (which directions of change): here the toy's slider, see "The port".

Code: [`frame_forward.py`](../../../../experiments/fit_space_time_shapes/frame_forward.py). It changes nothing under `solvers/`. The [check](check_one_frame.py) on the CPU, one thread, used the project slider's 13 directions and gave:

| Check | Result |
|---|---|
| Truths | all 48 are valid simple curves; highest point y = 1.06, antennas at 3.2 |
| Kress doubling on 5 frames | N256 vs N512: at most 2.3e-15; N512 vs N1024: at most 1.9e-15 |
| Modal Müller vs Kress N1024 on the truth | at most 2.8e-14 |
| Sensitivity vs centred differences | 9.1e-9 at the truth, 7.0e-10 at the start circle |
| Modal vs nodal (N128) sensitivity | 7.7e-15 |
| One frame, 3 frequencies, forward and sensitivity | **0.18 s** modal Müller; 0.11 s nodal N128; 0.03 s nodal N64 |
| One trial evaluation (no sensitivity) | 0.18 s modal: the forward solve is the whole cost |
| Memory of one process | 0.83 GB |

**What follows from it.** On these smooth shapes at k_e a ≤ 4.5, the generator and the fit's model agree to rounding. So E1 tests the methods under noise and thin data, **not** under model error.

## The five methods, as the toy code defines them

Per frame: a Fourier boundary with K = 8 (17 complex coefficients), moved through the slider with M = 6 (13 normal-move amplitudes). Start: a circle of radius 0.9 at the origin, for every frame.

**Shared by every method (`stb.py`):**
- **Stages:** the lowest two wavenumbers first, then all three. (The toy: two, then four.) No stage on the lowest alone.
- **Damping:** lam times the mean diagonal of the Gauss-Newton matrix, added to its diagonal ("relative damping").
- **Misfit/noise:** the mean of the squared residuals in noise units. It is 1 for a perfect fit. It is a mean square, not its root.

| # | Method (toy function) | What it does | Tuned against the truth |
|---|---|---|---|
| 1 | Normal processing (`run_static`) | One static shape per scan pass: 4 shapes, 12 traces each. Up to 8 steps per stage. | nothing |
| 2 | Each frame alone (`run_alone`) | Every frame from the start circle: nit steps per stage with fixed damping lam. | lam in {0.01, 0.1, 1, 10}, nit in {2, 4} |
| 3 | Frame after frame (`run_sweep`) | Warm start from the neighbour. Three sweeps: forward on two wavenumbers, backward on all, forward on all. The last sweep is kept. | the same grid |
| 4 | Joint, change penalty (`run_penalty`) | All frames free, with the penalty mu·\|c(f+1) - c(f)\|² on the stored coefficients. Up to 12 steps on two wavenumbers, then up to 30 on all. | mu in {1e2, 1e3, 1e4, 1e5} |
| 5 | Joint table (`run_table`) | The normal moves of all frames are a sum of n_t time functions: a(f) = Σ_m Z[f, m]·â(m). One stage on all wavenumbers, up to 40 steps. | nothing |

**Steps of methods 1, 4 and 5:**
- A step is accepted when the cost falls. Then the damping is divided by 3 (floor 1e-6).
- A rejected step multiplies the damping by 4, for up to 8 tries.
- The damping starts at 0.01. A stage stops when a step cuts the cost by less than 1e-5 of it.
- After an accepted step the **speed restore** is tried with factors 1, 0.5, 0.25. It is kept if at least half of the cost decrease survives.

**Steps of methods 2 and 3** (`step_fixed`): no acceptance test. Each step adds the damped step and the full speed restore. A frame stops early if its curve becomes invalid.

**The table (method 5), as `verify_poly.py` and `verify_settings.py` run it:**
- **Time functions:** Legendre polynomials in t with n_t = 2, 3, 4, 5 (the instructions' choice for body 1). Cosines cos(πmt) with n_t = 2 to 6 are also run, for comparison only.
- **Start:** the solution of method 4 at the fixed weight mu = 1e4, projected on the time functions by least squares. Not tuned.
- **n_t:** the smallest value with misfit/noise ≤ 1.1. If none reaches it, the n_t with the smallest misfit. Every n_t tried is reported.
- The stored per-frame coefficients stay the variable. The table is their least-squares transform afterwards.

**The toy's own numbers for setting B** (saved results, six seeds, four wavenumbers): normal processing 0.046, each frame alone 0.173, frame after frame 0.029, change penalty 0.018, cosine table 0.018 (n_t 4 or 5), Legendre table 0.011 (n_t 3).

## The port: what changes and what does not

The coordinator's decision: keep the toy's methods and its slider, and replace only `frame_forward` with the project solver. All new code is under `experiments/fit_space_time_shapes/`; nothing under `solvers/` changes.

**Kept as in the toy:**
- `stlib.py`: the slider with the start pin and the speed restore (pin weight 1e4, speed weight 10, 96 nodes), and the curve helpers.
- `stb.py`: `Problem` (noise, weights by stage), the five solvers, the error measures and the time functions.
- `verify_*.py`: the tuning grids, the projection of the start, the n_t rule.

**Changed:**
1. **`frame_forward`** is the project solver: predicted traces from `modal_muller`, and their sensitivity from `ModalMuller.derivative`.
   - The toy returns the sensitivity to a normal move at each of its 96 nodes, and multiplies it by the normal part of each coefficient step.
   - The project's B7 takes coefficient steps and uses their normal part itself. So the port asks it for the sensitivity to the 34 real coefficients directly.
   - Both give the same thing: the change of the data per unit change of each stored coefficient.
2. **Clean data** come from the truth data above, not from the toy's far-field formula.
3. **Three wavenumbers**; stages (2, 3) for the toy's (2, 4), and (2, 3, 3) for the sweeps' (2, 4, 4).
4. **Curve validity.** The toy only refuses a curve that leaves the scene. The port also refuses a curve that the project's sampled check rejects (`FourierCurve.validate`: not simple, or zero speed), and any evaluation that the solver refuses.
   - A refused **trial** is a failed evaluation, which the toy's methods already handle: a rejected step, or an early stop of the frame.
   - Only these refusals are caught. Any other exception is a **code error**: it is not turned into a rejected step, and its task is recorded as `error` with the traceback.
5. **A start that cannot be evaluated** (review, must-fix 1). The toy has no step to reject there: it fails while unpacking a missing linearization.
   - Before iterating, every start is evaluated on every frame and wavenumber: the start circle, and each projected start of the table.
   - A refused start gives a record `start_refused` with the frames and reasons. No fit runs for that candidate.
   - The joint loops also raise a named refusal if a stage's first cost is not finite.
   - **The table's start is only the fixed change-penalty solve.** If that solve is missing or unusable, the candidate is recorded `no_start`. A tuned solve is never used instead.
   - The summary keeps **every term count tried**, with its status and reason. The term count is chosen only among fits that ran and have a finite misfit.
   - **A draw is never dropped.** If a draw has no usable Legendre table or no static result, it is flagged and the six-draw pass decision is withheld.
6. **Saved work, same numbers:**
   - Every evaluation also returns its sensitivity (1 ms more), so an accepted trial is not solved again for the next step.
   - Frames that share a curve and antennas are solved once.
   - Method 1 solves a pass's 12 traces in one solve of its one curve.

**How the toy's slider differs from the solver's `slider`** (both give a coefficient step for a requested normal move, with the same normal-move and speed terms and the same speed weight 10):

| | Toy slider (`stlib.slider`) | Solver's `slider` (`SliderUpdate`) |
|---|---|---|
| Normal-move shapes | constant, cosines and sines of the curve parameter | the same in normalised arclength |
| Order of the 13 amplitudes | constant, then cos 1, sin 1, cos 2, sin 2, … | constant, then all cosines, then all sines |
| Start pin | one more term, weight 1e4, on the pure start-shift direction | none |
| Speed restore | a second step that pulls the speed back to even | none: it keeps the unevenness it has |
| Solve | a small ridge (1e-10), then a direct solve | pseudo-inverse: on an even-speed curve it drops the start-shift direction |
| Sample points | 96 | 32 per stored mode: 256 |
| Checks of the moved curve | none in the slider | area, smallest speed, self-crossing |

On an even-speed curve the two sets of normal-move shapes are the same. Check 6 measured the difference ([output](check_port_on_project_output.txt)); "difference" is the norm of the difference over the norm of the solver's:

| Curve (speed, highest over lowest) | Matrices: toy with pin / without pin | Normal moves they make: with pin / without pin |
|---|---|---|
| Start circle (1.00) | 2e-11 / 2e-11 | 2e-11 / 2e-11 |
| A truth refitted at even speed (1.06) | 0.86 / 0.013 | 0.13 / 0.007 |
| The same truth in its polar angle (1.99) | 0.95 / 0.44 | 0.36 / 0.33 |

- **Without the pin, at even speed, the toy's slider is the solver's** to about 1%.
- **The pin** removes the start-shift part. That part is most of the matrix off the circle: 0.86 to 0.94 of its norm, in the solver's slider and in the toy's without the pin, and 6e-6 with the pin.
- **At uneven speed** the two ask for different normal moves (parameter against arclength), so they differ by a third.
- **Asked against made.** Off the circle, the normal move that the toy's slider makes differs from the one asked for by 0.21 without the pin and 0.25 with it: the speed term and the band limit take their share. The methods use the sensitivity of the coefficient step actually made, so the fits stay consistent.

**Where the joint solves sit in the chain.** They stack the frames' B7 sensitivities and residuals into one Gauss-Newton system (B8 and C9, for all frames at once), and accept a step on the joint cost (C11). The project's `fit_stage` is not used.

**One fixed setting per method** (the coordinator's decision, so the comparison does not rest on tuning with the truth). The rule, fixed before any fit here: take what the toy's saved setting-B results selected most often.
- Method 2: lam = 1, nit = 4 (4 of the toy's 6 seeds).
- Method 3: lam = 0.1, nit = 2 (6 of 6).
- Method 4: mu = 1e4, the instructions' own untuned weight and the table's start. (The toy's tuning picked 1e5 in 4 of 6 seeds.)
- Methods 1 and 5 have nothing tuned.
- Both numbers are reported for methods 2 to 4: best against the truth, and fixed.

## Readings and rules, fixed before any fit

**Per method, per noise draw:**
- **Boundary error per frame, the E1 score** (the toy's `bdry_err`): the returned curve of the frame at 256 points against the true curve at 512 points; nearest-point distances both ways; the root of the mean of the two mean squares. In units of a. Then its mean over the 48 frames.
  - **The returned frame curves are scored**, as in `verify_poly.py`. The slider and the restore move each frame a little outside the time functions.
  - The score of the curves rebuilt from their time fit ("compressed") is reported apart.
  - The same error without the sampling floor (`scoring.curve_error`) is reported beside it.
- **Facing and far side, two-sided** (`scoring.two_sided_sides`; review, must-fix 2):
  - A true point is on the facing side when its outward normal points up, towards the antennas.
  - A point of the returned curve is on the side of its nearest true point.
  - On each side the two directional mean squares are combined as in `bdry_err`.
  - **Empty sides:** if a side has no true point or no returned point, its value is not a number for that frame, the frame is listed, and the side's mean is over the other frames, with the count of flagged frames.
- **Facing and far side, one-way** (the toy's `side_err`, kept under that label): distances from the true points to the returned curve only. It can miss an extra lobe of the returned curve.
- **Misfit/noise:** the mean squared data residual on all wavenumbers, without the change penalty.
- The chosen n_t and every n_t tried; the tuned lam, nit and mu.
- **Complex numbers stored:** 68 for normal processing (4 curves of 17), 816 for free frames, 17 per time term for the table (51 for three).
- Solves, refusals by reason, wall and CPU seconds per task. For the table: the fixed-penalty start (counted once), all term counts tried, and the selected fit alone.

**Over the 6 draws:** the mean, and the spread as lowest to highest draw.

**Rules:**
1. **Pass (E1):** the six-draw mean of the Legendre table's error is at most half of the six-draw mean of normal processing's error, **and** at most 0.025. Both limits are inclusive. The table is judged with n_t from the misfit rule and its untuned start.
   - **n_t per draw:** the smallest n_t with misfit/noise ≤ 1.1, among the fits that ran. If none reaches 1.1, the smallest misfit is taken and the draw is flagged.
   - **Withheld:** if any draw has no usable Legendre table or no static result, no pass or fail is stated; the missing comparison is reported.
2. **Fail:** otherwise. Then the facing-side and far-side errors decide between "views" and "method", as in question 3.
3. **No ties from ranges.** The draws are paired: every method sees the same noise. A comparison is the six-draw means, with the number of draws in which the first method is lower. Overlapping ranges neither make a tie nor change rule 1.
4. **Fair comparison:** the table against methods 2 to 4 is stated twice: against their best-against-truth setting and against their fixed setting. The best setting is the lowest 48-frame mean error within each draw.
5. A method "fails" in the instructions' sense when its mean error is above 0.1.

**Figures** (in `figures/`): one in the layout of the toy's `fig_case_B` (outlines at four times on top, error against time below, with bands over the draws), and one animation in the layout of its `settingB` animation. The toy's `figs.py` gives the layout; its figure files did not come with the code.

## Checks before the fits

1. **Scene tests:** `test_scene.py`. Done.
2. **One-frame check:** done, table above.
3. **Truth data:** done, 5.9e-15.
4. **The toy code runs as shipped:** done. Setting B, seed 0, `verify_poly.run_case`, in a scratch copy: the Legendre table gives 0.011360 with n_t 3 and misfit 0.915, equal to the saved result (largest per-frame difference 1e-15). It took 2 s.
5. **Port check on the toy's own forward model:** done, passed ([script](check_port_on_toy.py), [output](check_port_on_toy_output.txt)). The ported methods, run with the toy's `frame_forward` and its four wavenumbers, give the toy's saved setting-B results.
   - All five methods and both tables, seeds 0 to 5: the largest per-frame error difference is **9.7e-15** (limit 1e-8).
   - The same tuned lam, nit and mu, the same n_t, and the same misfits for every n_t tried. 54 s.
   - The project scene's dense truths and pass groups equal the toy's (1e-15).
6. **Slider difference:** done ([script](check_port_on_project.py), [output](check_port_on_project_output.txt)). A report, not a pass rule; the numbers are in "The port".
7. **Sensitivity path:** done, passed at 1e-6 relative (same script). On four curves and two antenna positions, the port's sensitivity to the 34 coefficients differs
   - from centred differences of the project forward by at most **1.7e-9**;
   - from the toy's route on the project's nodal solver (96 nodes, node sensitivities times normal parts) by at most 3.9e-14;
   - and the reduced sensitivity that the methods use differs from centred differences along the slider by at most 8.4e-10.
   - With two wavenumbers switched on, the switched-on part equals the full solve exactly.
8. **Driver rules without the solver:** `test_run_setting.py` runs every kind of record (ok, refused start, missing start, code error), a whole draw of 30 tasks in worker processes, the choices, the verdict and the time projection, all on a stand-in model. 29 tests pass in the folder.
9. **Smoke run, after the go:** noise draw 0 alone, all methods. It measures the real solve count and time, and its records are kept as draw 0's results.

A failed check stops the activity as a code fault, and I report it.

## Budget and run

One **evaluation** is one frame's forward solve at up to 3 wavenumbers: 0.18 s on one CPU thread. All totals below are **estimates** until draw 0 is measured, except the table of hard limits.

**Hard limits from the step limits** (review, must-fix 3). They are not expected to be reached.
- Methods 1, 4 and 5: each step allows up to 8 trial costs and then up to 3 restore costs: 11 costs. A cost is one evaluation of every frame in the solve. The sensitivity of an accepted point is kept from its trial.
- Methods 2 and 3: one evaluation per step, no trials.

| Method | Evaluations per draw, hard limit |
|---|---|
| 1 Normal processing: 4 passes × 2 stages × 8 steps × 11 solves of one curve | 704 |
| 2 Each frame alone: 48 frames × 4 lam × 2 stages × (2 + 4) steps | 2,304 |
| 3 Frame after frame: 48 frames × 3 sweeps × 4 lam × (2 + 4) steps | 3,456 |
| 4 Change penalty: 4 mu × (12 + 30) steps × 11 × 48 frames | 88,704 |
| 5 Table: 9 runs (Legendre 2 to 5, cosines 2 to 6) × 40 steps × 11 × 48 frames | 190,080 |
| **Total** | **about 285,000: 14 CPU hours per draw**, plus the start checks |

**Estimate** from the ported methods on the toy's forward model, setting B, seeds 0 and 3 (distinct evaluations counted; a guide only, since that model has four wavenumbers and other physics):

| Method | Evaluations per draw, counted on the toy's model |
|---|---|
| 1 Normal processing | 180 to 190 solves (2,200 to 2,400 frame evaluations; a pass is one solve here) |
| 2 Each frame alone | 2,304 |
| 3 Frame after frame | 3,456 |
| 4 Change penalty, four mu | 18,300 to 20,500 (mu = 100 alone: 7,800 to 8,700) |
| 5 Table, nine runs | 20,500 to 21,100 (one run: 860 to 7,200) |
| **Total** | **about 45,000 to 48,000 solves: 2.3 CPU hours per draw, 14 for six draws** |

- **Longest tasks, estimated:** the change penalty at mu = 100, about 25 minutes; a table run of about 20 minutes, after its start of about 10.
- **Workers:** each (draw, method, setting) is one task, 30 per draw, on 16 worker processes with one thread each. Estimate: about half an hour for draw 0 and about one hour for the other five.
- **Order:** every draw's change-penalty solve at mu = 1e4 is submitted first. The table tasks of a draw start when that solve is done.
- **Measured, then projected.** After draw 0, `run_setting --project 5` replays draw 0's measured task times through the same queue: 16 workers, the same order, the table tasks waiting for their draw's fixed-penalty start. A task's time holds all it did: rejected trials, restore tries, refused starts.
- **The three-hour decision:** if that projection is above 3 hours for the other five draws, I stop before them and ask the coordinator.
- **Memory:** 16 workers × 0.83 GB = 13 GB. The guard starts no task while less than 8 GB is free. It holds the first task and tasks after an idle period too. It only waits; it never stops a task.
- **GPU: not used.** The matrices are small (258 unknowns), so 16 CPU workers do the work without queueing for the GPU.
- **No stop on time.** No run is cut by a time limit.
- **Reruns.** A record that exists is never rerun. A task that failed with a code error is rerun only with `--retry-errors`; its failed record is kept beside the new one.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
python -m pytest -q experiments/fit_space_time_shapes
python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_one_frame.py
python -m experiments.fit_space_time_shapes.truth_data --setting B --run-date 2026-12-21 --workers 16
# checks 5 to 7 (CPU, before the go); check 5 reads a scratch copy of the toy code
python -I docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_port_on_toy.py \
    <scratch copy of toy-checks> <toy-checks/results with the saved JSON>
python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_port_on_project.py
# after the go: the smoke run (draw 0), its summary and the projection for the other five draws
python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 --draws 0 --workers 16 \
    --summarise 0 --project 5
# then the other five draws, detached, and the six-draw summary
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 \
    --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5 \
    > results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/run_draws_1_to_5.log 2>&1 < /dev/null &
```

**Outputs:**
- **Code:** `experiments/fit_space_time_shapes/`:
  - the scene and data: `scene.py`, `frame_forward.py`, `truth_data.py`, `parallel.py`;
  - the port: `toy_slider.py` (the toy's `stlib.py`), `methods.py` (the toy's `stb.py` with the changes above), `project_model.py` (the project solver in the forward slot);
  - `scoring.py` (the added readings), the driver `run_setting.py`, and tests.
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_B/`:
  - `truth_data.json`;
  - `noise_0.05/draw_<n>/<task>.json`, one per draw and task: status and reason, the curves of every frame, every per-frame reading, misfit, counts, seconds, code hashes;
  - `noise_0.05/summary.json` and logs.
  - A few MB in all, as JSON, since `.npz` under `results/` is not tracked.
- **This folder:** the plan, the check scripts and their outputs, then `results.md` and `figures/`.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **No model error:** the generator and the fit's model agree to rounding (table above). Model error enters only in E7 (gprMax, with a ground surface), which is not planned tonight.
- **Idealised scene:** whole space, lossless, two dimensions, a known contrast, and a body that is frozen during each trace.
- **Six noise draws** on one body and one noise level.
- **Not the toy's data:** three wavenumbers and full-wave fields with a receiver offset, against the toy's four and its far-field formula. A different number from the toy's is not by itself a fault.
- **Tuning:** methods 2 to 4 at their best setting used the truth; the fixed-setting numbers are the fair ones.
- **The score has a floor** of about 0.006 from point sampling (see "The review and what changed"). Differences between methods below that size are not resolved by the E1 score; the floor-free error is given for that.
- **The table's start** comes from method 4, so the table's cost includes one change-penalty solve.
- **The toy's slider, not the solver's:** the result says nothing yet about the pin and the restore inside the project's own fit.

## Who chose what

- **The user:** the idea and the task ("using fourier in shape together with fourier in frequency, to represent deformation thru time"); Fable as investigator and Codex as reviewer; the instructions, the report and the toy code, which fix the scene, bodies, settings, noise, methods, grids, the pass rule and the order E1, E4, E2, E3.
- **The coordinator (brief):**
  - the instructions' scene, as an exception to TG-002;
  - data from nodal Kress on the CPU with a doubling check;
  - the project solver as the physics, with the methods as new code under `experiments/`;
  - one fixed setting per method besides the tuned one;
  - one frame timed before any total is quoted.
- **The coordinator (answers of 21 December, after the toy code arrived):**
  - port now: keep the toy's methods and its slider, replace only `frame_forward`, and state how the two sliders differ;
  - the instructions' three wavenumbers, with the report's numbers as a guide only;
  - `modal_muller` for the fits and nodal Kress for the data;
  - noise and antenna positions as in the toy's `scenes.py` and `Problem`;
  - one toy number reproduced first.
- **The coordinator (review of 21 December):** all three must-fix items and all notes of Codex's review accepted, as listed in "The review and what changed".
- **Mine:**
  - the doubling pair N512/N1024 at 1e-8;
  - the rule for the fixed lam and nit;
  - the floor-free error beside the E1 score;
  - every draw's fixed-penalty solve submitted first;
  - the project's curve check inside the forward model;
  - the sensitivity asked per coefficient, not per node;
  - 16 CPU workers, one task per method and setting, and no GPU.

## Open questions

None blocks the review. For the later plans:
1. **Setting D's pair** (E4): the toy has one direction straight up; I put the transmitter at x = 0 and the receiver at 0.3.
2. **Solver for E4, E2 and E3:** they are about 4 times E1's work together. Their plans will use E1's measured cost, and may ask for nodal Kress N64 (0.03 s a frame, the same fields to rounding).

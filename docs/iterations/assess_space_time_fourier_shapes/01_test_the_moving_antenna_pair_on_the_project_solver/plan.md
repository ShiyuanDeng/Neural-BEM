# Does the space-time table beat normal processing for one moving antenna pair, on the project solver? (E1, setting B)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md). **Plan for review** by `investigator-codex`; the coordinator gives the go. Updated the same day with the coordinator's answers, after the toy code arrived.

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E1 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **The toy code** is the reference implementation of the methods: `../pitch/spacetime-fourier-pitch/toy-checks/` (`stb.py`, `stlib.py`, `scenes.py`, `verify_settings.py`, `verify_poly.py`, `results/`). It is the coordinator's copy of the user's download and is not committed.
- **Also read, as data:** the earlier report with the derivation (the user's private Claude doc `LzvrGqgw5VQBVPwuq7fKLy`). It is not copied into the repo.
- **Ran before the go** (CPU only): the scene code and its tests, the [one-frame check](check_one_frame.py) ([output](check_one_frame_output.txt)), the truth data, and one rerun of the toy code as shipped. No fit on the project solver has run.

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
| Antenna line | height 3.2 above the origin, x from -5.5 to +5.5; each receiver 0.3 beyond its transmitter along the line |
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
  - At each wavenumber, the noise level is 5% of the rms of the clean real and imaginary parts over all 48 frames.
  - Independent Gaussian noise of that size is added to every real and imaginary part.
  - Data and residuals are stored in units of the noise.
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
4. **Curve validity.** The toy only refuses a curve that leaves the scene. The port also refuses a curve that the project's sampled check rejects (`FourierCurve.validate`: not simple, or zero speed), and any evaluation that the solver refuses. Each counts as a failed evaluation, which the toy's methods already handle (a rejected step, or an early stop of the frame).
5. **Saved work, same numbers:**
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

On an even-speed curve the two sets of normal-move shapes are the same. Check 6 below measures how far the two slider matrices differ on the start circle and on a fitted truth.

**Where the joint solves sit in the chain.** They stack the frames' B7 sensitivities and residuals into one Gauss-Newton system (B8 and C9, for all frames at once), and accept a step on the joint cost (C11). The project's `fit_stage` is not used.

**One fixed setting per method** (the coordinator's decision, so the comparison does not rest on tuning with the truth). The rule, fixed before any fit here: take what the toy's saved setting-B results selected most often.
- Method 2: lam = 1, nit = 4 (4 of the toy's 6 seeds).
- Method 3: lam = 0.1, nit = 2 (6 of 6).
- Method 4: mu = 1e4, the instructions' own untuned weight and the table's start. (The toy's tuning picked 1e5 in 4 of 6 seeds.)
- Methods 1 and 5 have nothing tuned.
- Both numbers are reported for methods 2 to 4: best against the truth, and fixed.

## Readings and rules, fixed before any fit

**Per method, per noise draw:**
- **Boundary error per frame** (the toy's `bdry_err`): the stored curve at 256 points against the true curve at 512 points; nearest-point distances both ways; the root of the mean of the two mean squares. In units of a. Then its mean over the 48 frames.
- **Facing and far side** (the toy's `side_err`): distances from the true points to the stored curve, split by whether the true outward normal points up, towards the antennas.
- Final misfit/noise on all wavenumbers; the chosen n_t and every n_t tried; the tuned lam and mu.
- Numbers stored (816 for free frames, 17·2·n_t for the table), evaluations and CPU seconds.

**Over the 6 draws:** the mean, and the spread as lowest to highest draw.

**Rules:**
1. **Pass (E1):** the Legendre table's mean error is at most half of normal processing's mean error, and at most 0.025. The table is judged with n_t from the misfit rule and its untuned start.
2. **Fail:** otherwise. Then the facing-side and far-side errors decide between "views" and "method", as in question 3.
3. **Ties:** two methods whose ranges over the 6 draws overlap are called a tie.
4. **Fair comparison:** the table against methods 2 to 4 is stated twice: against their best-against-truth setting and against their fixed setting.
5. A method "fails" in the instructions' sense when its mean error is above 0.1.

**Figures** (in `figures/`): one in the layout of the toy's `fig_case_B` (outlines at four times on top, error against time below, with bands over the draws), and one animation in the layout of its `settingB` animation. The toy's `figs.py` gives the layout; its figure files did not come with the code.

## Checks before the fits

1. **Scene tests:** `test_scene.py`. Done.
2. **One-frame check:** done, table above.
3. **Truth data:** done, 5.9e-15.
4. **The toy code runs as shipped:** done. Setting B, seed 0, `verify_poly.run_case`, in a scratch copy: the Legendre table gives 0.011360 with n_t 3 and misfit 0.915, equal to the saved result (largest per-frame difference 1e-15). It took 2 s.
5. **Port check on the toy's own forward model.** The ported methods, run with the toy's `frame_forward` and the toy's four wavenumbers, must give the toy's saved setting-B results: all five methods, seeds 0 to 5, per-frame errors equal to 1e-8, and the same tuned lam, nit, mu and n_t.
6. **Slider difference:** the toy's slider matrix (pin on and off) against the solver's `SliderUpdate.prepare(...).derivatives`, on the start circle and on a fitted truth. This is a report, not a pass rule.
7. **Sensitivity path:** the port's sensitivity to the 34 coefficients against centred differences of the project forward, and against the toy-style route (nodal Kress at 96 nodes, node sensitivities times normal parts). Pass at 1e-6 relative.
8. **Smoke run, after the go:** noise draw 0 alone, all methods. It measures the real evaluation count and time, and its records are kept as draw 0's results.

A failed check stops the activity as a code fault, and I report it.

## Budget and run

One **evaluation** is one frame's forward solve at 3 wavenumbers: 0.18 s on one CPU thread. The counts are upper limits from the toy's step limits; stages usually stop earlier.

| Method | Evaluations per draw, at most |
|---|---|
| 1 Normal processing: 4 passes × 2 stages × 8 steps × about 4 solves | 256 |
| 2 Each frame alone: 48 frames × 4 lam × 2 stages × (2 + 4) steps | 2,304 |
| 3 Frame after frame: 48 frames × 3 sweeps × 4 lam × (2 + 4) steps | 3,456 |
| 4 Change penalty: 4 mu × (12 + 30) steps × 48 frames × 2 | 16,128 |
| 5 Table: 9 runs (Legendre 2 to 5, cosines 2 to 6) × 40 steps × 48 frames × 2 | 34,560 |
| **Total** | **about 57,000, or 2.8 CPU hours** |

- **Six draws:** at most about 340,000 evaluations, 17 CPU hours.
- **Workers:** each (draw, method, setting) is one task, 30 per draw, on 16 worker processes with one thread each: **about 1.2 hours** at most. The smoke run (check 8) replaces this with a measured figure before the other five draws start.
- **Order:** the table tasks of a draw start when that draw's change-penalty solve at mu = 1e4 is done.
- **Memory:** 16 workers × 0.83 GB = 13 GB. A guard starts no new task when less than 8 GB is free.
- **GPU: not used.** The matrices are small (258 unknowns), so 16 CPU workers do the work without queueing for the GPU that the other investigation uses.
- **No stop on time.** The run is not cut by a time limit. If the smoke run projects more than 3 hours for the six draws, I stop before the other five and ask the coordinator.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
python -m pytest -q experiments/fit_space_time_shapes
python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_one_frame.py
python -m experiments.fit_space_time_shapes.truth_data --setting B --run-date 2026-12-21 --workers 16
# checks 5 to 7 (CPU, before the go); check 5 reads a scratch copy of the toy code
python -I docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_port_on_toy.py <scratch copy of toy-checks>
python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_port_on_project.py
# after the go: the smoke run (draw 0), then the other five draws
python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 --draws 0 --workers 16
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 \
    --draws 1 2 3 4 5 --workers 16 > results/bem/space_time_shapes/2026-12-21/setting_B/run.log 2>&1 < /dev/null &
```

The port, its two check scripts and `run_setting` are being written; their names and flags may still change, and this plan will be edited if they do.

**Outputs:**
- **Code:** `experiments/fit_space_time_shapes/`: `scene.py`, `frame_forward.py`, `truth_data.py`, `parallel.py`, then the port (the toy's `stlib.py` and `stb.py` with the changes listed above), the driver `run_setting.py` and tests.
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_B/`: `truth_data.json`, one JSON per draw, method and setting (the curves of every frame, errors, misfit, counts, seconds), `summary.json`, logs. A few MB in all, as JSON, since `.npz` under `results/` is not tracked.
- **This folder:** the plan, the check scripts and their outputs, then `results.md` and `figures/`.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **No model error:** the generator and the fit's model agree to rounding (table above). Model error enters only in E7 (gprMax, with a ground surface), which is not planned tonight.
- **Idealised scene:** whole space, lossless, two dimensions, a known contrast, and a body that is frozen during each trace.
- **Six noise draws** on one body and one noise level.
- **Not the toy's data:** three wavenumbers and full-wave fields with a receiver offset, against the toy's four and its far-field formula. A different number from the toy's is not by itself a fault.
- **Tuning:** methods 2 to 4 at their best setting used the truth; the fixed-setting numbers are the fair ones.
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
- **Mine:**
  - the doubling pair N512/N1024 at 1e-8;
  - the rule for the fixed lam and nit;
  - the tie rule;
  - the project's curve check inside the forward model;
  - the sensitivity asked per coefficient, not per node;
  - 16 CPU workers, one task per method and setting, and no GPU.

## Open questions

None blocks the review. For the later plans:
1. **Setting D's pair** (E4): the toy has one direction straight up; I put the transmitter at x = 0 and the receiver at 0.3.
2. **Solver for E4, E2 and E3:** they are about 4 times E1's work together. Their plans will use E1's measured cost, and may ask for nodal Kress N64 (0.03 s a frame, the same fields to rounding).

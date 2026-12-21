# Does the space-time table beat normal processing for one moving antenna pair, on the project solver? (E1, setting B)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md). **Plan for review** by `investigator-codex`; the coordinator gives the go.

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E1 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **Also read, as data:** the earlier report with the derivation (the user's private Claude doc `LzvrGqgw5VQBVPwuq7fKLy`). It is not copied into the repo.
- **Ran before this plan:** the scene code, its tests and the [one-frame check](check_one_frame.py) ([output](check_one_frame_output.txt)), on the CPU. No inversion has run.
- **Two parts.** Part 1 needs no toy code and can start now. Part 2 (the port of the five methods and the fits) waits for the toy code, which is not on this machine.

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

Code: [`scene.py`](../../../../experiments/fit_space_time_shapes/scene.py), with [tests](../../../../experiments/fit_space_time_shapes/test_scene.py) (6 pass). It holds settings A, C and D too, for the later activities.

**The truth is exact.** A star-shaped body, centre + r(φ)·exp(iφ) with r a short cosine series, is itself a finite Fourier curve in the polar angle (band 4 for body 1). So the data are generated on the exact curve, not on a fit of it.

**My readings of the prose,** to confirm against the toy `scenes.py` when it arrives:
- The 12 positions are equally spaced from -5.5 to +5.5, ends included (spacing 1.0). The transmitter sits at the position and the receiver at +0.3.
- Pass 1 runs left to right, pass 2 back, and so on.
- The report says a frame of B holds "8 numbers", which is 4 frequencies. The instructions list 3 wavenumbers (6 numbers). **This plan follows the instructions: 3.**

## Truth data (part 1)

- **Generator:** the nodal Kress solver on the CPU (`bem_inverse.continuation.forward.solve`, reference kernels), on the exact curve of each frame, with that frame's antenna pair.
- **Doubling check, like the benchmark's:** N512 against N1024 at every frame and frequency, tolerance 1e-8 relative. N1024 is kept. A failure stops the activity.
- **Finer than the inversion:** the fits use the modal Müller solver, a different discretisation (Fourier-Galerkin traces, cutoff 64).
- **Noise:** complex Gaussian. At each frequency its rms size is 5% of the rms scattered field over all 48 frames. Residuals are stored in units of the noise, so a perfect fit has misfit/noise 1.
- **Draws:** 6, the same for every method. Seeds are fixed in `scene.py` (`SeedSequence(20261221, spawn_key=(setting, noise level, draw))`), before any run.
- **Convention to confirm with the toy code:** "5%" is the rms size of the complex noise, so each of the real and imaginary parts has standard deviation 5%/√2 of the rms field.

## One frame on the project solver (part 1, checked)

The five methods need one thing from the physics: for one stored curve and one frame's antennas, the predicted traces and their sensitivity to the slider's normal moves. In the terms of the [information chain](../../../reference/inverse_information_chain.md):

- **A1 to A4:** `forward_solve` of `modal_muller`, one solve per frequency. On the default path.
- **B6:** the slider matrix A (17 complex coefficients by 13 normal-move amplitudes; stored band K = 8, update band M = 6).
- **B7:** `ModalMuller.derivative`, from the forward factors: one reciprocal solve per frequency serves all 13 amplitudes. This is the identity in the instructions' section 0.9; it needs no new code.

Code: [`frame_forward.py`](../../../../experiments/fit_space_time_shapes/frame_forward.py). It changes nothing under `solvers/`. The [check](check_one_frame.py) on the CPU, one thread, gave:

| Check | Result |
|---|---|
| Truths | all 48 are valid simple curves; highest point y = 1.06, antennas at 3.2 |
| Kress doubling on 5 frames | N256 vs N512: at most 2.3e-15; N512 vs N1024: at most 1.9e-15 |
| Modal Müller vs Kress N1024 on the truth | at most 2.8e-14 |
| Sensitivity vs centred differences | 9.1e-9 at the truth, 7.0e-10 at the start circle |
| Modal vs nodal (N128) sensitivity | 7.7e-15 |
| One frame, 3 frequencies, forward and sensitivity | **0.18 s** modal Müller; 0.11 s nodal N128; 0.03 s nodal N64 |
| One trial evaluation (no sensitivity) | 0.18 s modal: the forward solve is the whole cost |
| Truth data for one frame | 1.75 s at N512, 7.35 s at N1024 |
| Memory of one process | 0.83 GB |

**What follows from it.** On these smooth shapes at k_e a ≤ 4.5, the generator and the fit's model agree to rounding. So E1 tests the methods under noise and thin data, **not** under model error.

## The five methods (part 2, waits for the toy code)

Per frame: a Fourier boundary with K = 8 (17 complex coefficients), moved through the slider with M = 6 (13 normal-move amplitudes). Start: a circle of radius 0.9 at the origin, for every frame.

| # | Method | What it solves | Tuned against the truth |
|---|---|---|---|
| 1 | Normal processing | one static shape per scan pass (4 shapes; 12 traces each) | nothing |
| 2 | Each frame alone | every frame from the start circle; fixed relative damping lam, nit steps | lam in {0.01, 0.1, 1, 10}, nit in {2, 4} |
| 3 | Frame after frame | warm start from the neighbour; three sweeps (forward, backward, forward); the last sweep is kept | the same grid |
| 4 | Joint, change penalty | all frames free; penalty mu·\|c(f+1) - c(f)\|² on the stored coefficients | mu in {1e2, 1e3, 1e4, 1e5} |
| 5 | Joint table | the normal moves of all frames are a sum of n_t time functions: a(f) = Σ_m Z[f, m]·â(m) | nothing |

**The table (method 5), as the instructions fix it:**
- **Time functions:** Legendre polynomials in t (body 1). Cosines cos(πmt) are also run, for comparison only.
- **Start:** the solution of method 4 at the fixed weight mu = 1e4, projected on the time functions. Not tuned.
- **n_t:** the smallest value with misfit/noise ≤ 1.1. Every n_t tried is reported.
- The stored per-frame coefficients stay the variable. The table is their least-squares transform afterwards.

**Shared rules, from the instructions:**
- **Frequency continuation:** the lowest two frequencies first, then all three. No stage on the lowest frequency alone.
- **The slider's two additions** (the earlier report's start pin and speed restore):
  - The pin adds one term to the slider's matrix, so the curve's starting point does not wander between frames.
  - The restore step is applied after each accepted step, with its normal part removed through the slider. It is kept only if at least half of the cost decrease survives (factors 1, 0.5, 0.25).
- **Units:** lengths in units of a and residuals in units of the noise, as in the toy. So the lam and mu grids carry over unchanged.

**Where the new code sits.** All under `experiments/fit_space_time_shapes/`; nothing under `solvers/` changes.
- The joint solves stack the frames' B7 sensitivities and residuals into one Gauss-Newton system (the chain's B8 and C9, for all frames at once).
- A step is accepted on the joint cost (C11).
- The pinned slider is built in experiment code from the project slider's own rows (`slider.normal_equations`).
- `frame_forward.linearize` takes that matrix as its coefficient directions. B7 is unchanged.

**One fixed setting per method** (the coordinator's decision, so the comparison does not rest on tuning with the truth):
- Methods 2 and 3: the lam and nit that the toy's saved setting-B results selected, read from `toy-checks/results/` before any fit here. If the toy results do not record them: lam = 1, nit = 4.
- Method 4: mu = 1e4, the instructions' own untuned weight.
- Methods 1 and 5 have nothing tuned.
- Both numbers are reported for methods 2 to 4: best against the truth, and fixed.

**Not ported from prose.** By the brief, the methods are ported from the toy code (`stb.py`, `stlib.py`, `verify_settings.py`, `verify_poly.py`), not from the reports' prose. These details come from that code: the damping scale, the step and stop rules of each method, the pin weight (the earlier report used 1e4, with slider weight 10), the static fit of method 1, the largest n_t tried, and the boundary-error routine.

## Readings and rules, fixed before any fit

**Per method, per noise draw:**
- Boundary error per frame: the rms two-sided distance between the recovered and true curves, in units of a. Then its mean over the 48 frames.
- The same error split into the side facing the antennas and the far side.
- Final misfit/noise; the chosen n_t and every n_t tried; the tuned lam and mu.
- Numbers stored (816 for free frames, 17·2·n_t for the table), forward evaluations and CPU seconds.

**Over the 6 draws:** the mean, and the spread as lowest to highest draw.

**Rules:**
1. **Pass (E1):** the Legendre table's mean error is at most half of normal processing's mean error, and at most 0.025. The table is judged with n_t from the misfit rule and its untuned start.
2. **Fail:** otherwise. Then the facing-side and far-side errors decide between "views" and "method", as in question 3.
3. **Ties:** two methods whose ranges over the 6 draws overlap are called a tie.
4. **Fair comparison:** the table against methods 2 to 4 is stated twice: against their best-against-truth setting and against their fixed setting.
5. A method "fails" in the instructions' sense when its mean error is above 0.1.

**Figures** (in `figures/`): one in the layout of the toy's `fig_case_B.png` (outlines at four times on top, error against time below, with bands over the draws), and one animation in the layout of `settingB.gif`.

## Checks before the fits

1. **Scene tests:** `test_scene.py`. Done, 6 pass.
2. **One-frame check:** done, table above.
3. **Truth data:** the doubling check at all 48 frames and 3 frequencies (part 1, runs now).
4. **Port check on the toy's own forward model:** the ported methods, run with the toy's stand-in `frame_forward`, must reproduce the toy's saved setting-B numbers. Same seeds: to rounding. If the seeds cannot be matched: within the toy's spread over draws (0.004).
5. **Slider check:** with the pin weight 0 and no restore, the ported slider matrix equals the project's `SliderUpdate.prepare(...).derivatives` to rounding.
6. **Joint-system check:** the stacked sensitivity of one joint step against centred differences of the stacked residual, on the project solver.
7. **Smoke run:** methods 1, 4 and 5 on noise draw 0 only, to measure the real evaluation counts before the six-draw run.

A failed check stops the activity as a code fault, and I report it.

## Budget and run

One **evaluation** is one frame's forward solve at 3 frequencies: 0.18 s on one CPU thread. The counts below are upper estimates; the toy code fixes the iteration counts.

| Step | Evaluations per draw |
|---|---|
| 1 Normal processing: 4 passes × at most 20 | 80 |
| 2 Each frame alone: 48 frames × 4 lam × 6 | 1,152 |
| 3 Frame after frame: 3 sweeps × 48 frames × 4 lam × (2 + 4) steps, plus scoring | 3,840 |
| 4 Change penalty: 4 mu × 2 stages × 15 steps × 48 frames × 3 | 17,280 |
| 5 Table: 2 time bases × 5 values of n_t × 2 stages × 15 steps × 48 frames × 3 | 43,200 |
| **Total** | **about 65,500, or 3.3 CPU hours** |

- **Six draws:** about 393,000 evaluations, about 20 CPU hours. On 16 worker processes (frames in parallel, one thread each): **about 1.5 hours**. The smoke run (check 7) replaces this estimate with a measured one before the six draws start.
- **Truth data:** 48 frames × 9.1 s = 7.3 CPU minutes; under 1 minute on 16 workers.
- **Memory:** 16 workers × 0.83 GB = 13 GB. The launcher keeps a memory guard and starts no worker when less than 8 GB is free.
- **GPU: not used.** The matrices are small (258 unknowns), so 16 CPU workers do the work without queueing for the GPU that the other investigation uses.
- **No stop on time.** The run is not cut by a time limit. If the smoke run projects more than 3 hours for the six draws, I stop before them and ask the coordinator.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
python -m pytest -q experiments/fit_space_time_shapes
python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_one_frame.py
# part 1: truth data and its doubling check
python -m experiments.fit_space_time_shapes.truth_data --setting B --run-date 2026-12-21 --workers 16
# part 2, after the toy code arrives and after the go: checks 4 to 7, then the six draws
python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 --checks
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 --run-date 2026-12-21 \
    --draws 0 1 2 3 4 5 --workers 16 > results/bem/space_time_shapes/2026-12-21/setting_B/run.log 2>&1 < /dev/null &
```

`truth_data` and `run_setting` are not written yet; their names and flags may still change, and this plan will be edited if they do.

**Outputs:**
- **Code:** `experiments/fit_space_time_shapes/`: `scene.py`, `frame_forward.py`, `truth_data.py`, then the port (`methods.py`, `pinned_slider.py`), the driver `run_setting.py` and tests.
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_B/`: `truth_data.json` (clean fields, doubling numbers, code hashes), one JSON per draw and method (curves of every frame, errors, misfit, settings, counts), `summary.json`, logs. A few MB in all, as JSON, since `.npz` under `results/` is not tracked.
- **This folder:** the plan, the one-frame check and its output, then `results.md` and `figures/`.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **No model error:** the generator and the fit's model agree to rounding (table above). Model error enters only in E7 (gprMax, with a ground surface), which is not planned tonight.
- **Idealised scene:** whole space, lossless, two dimensions, a known contrast, and a body that is frozen during each trace.
- **Six noise draws** on one body and one noise level.
- **Tuning:** methods 2 to 4 at their best setting used the truth; the fixed-setting numbers are the fair ones.
- **The table's start** comes from method 4, so the table's cost includes one change-penalty solve.

## Who chose what

- **The user:** the idea and the task ("using fourier in shape together with fourier in frequency, to represent deformation thru time"); Fable as investigator and Codex as reviewer; the instructions and the report, which fix the scene, bodies, settings, noise, methods, grids, the pass rule and the order E1, E4, E2, E3.
- **The coordinator (brief):**
  - the instructions' scene, as an exception to TG-002;
  - data from nodal Kress on the CPU with a doubling check;
  - the project solver as the physics, with the methods as new code under `experiments/`;
  - one fixed setting per method besides the tuned one;
  - no port from prose alone;
  - one frame timed before any total is quoted.
- **Mine:**
  - `modal_muller` for the fits (the project default), with nodal Kress as the generator;
  - the doubling pair N512/N1024 at 1e-8;
  - the seeds;
  - the rule for the fixed lam and nit;
  - the tie rule;
  - 16 CPU workers and no GPU;
  - the readings of the prose listed under "Scene".

## Open questions

1. **The toy code** (`toy-checks/`: `stb.py`, `stlib.py`, `scenes.py`, `verify_*.py`, results, figures) is not on this machine. Part 2 waits for it. Asked of the user by the coordinator.
2. **Three or four frequencies?** The instructions say 3 wavenumbers; the report's "8 numbers per frame" implies 4. The plan uses 3 unless the coordinator says otherwise.
3. **Solver for the fits.** `modal_muller` costs 0.18 s a frame and nodal Kress N64 0.03 s; they agree to rounding here. I recommend `modal_muller` for E1, as the default. E4, E2 and E3 together are about 4 times E1's work, so their plans may ask for the nodal solver if the night runs short.
4. **The noise convention and the antenna readings** above are to be confirmed against the toy code.

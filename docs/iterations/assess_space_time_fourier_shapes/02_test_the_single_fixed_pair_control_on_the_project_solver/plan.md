# Does the full-wave solver rescue one fixed antenna pair? (E4, setting D, the control)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md) and its go for activity 01. **Revised after the review** by `investigator-codex` ([review](review_plan_codex.md): hold, three must-fix items, all accepted by the coordinator). **Not run.** The coordinator gives the go, once activity 01 has ended.

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E4 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **Reused from [activity 01](../01_test_the_moving_antenna_pair_on_the_project_solver/plan.md), unchanged:** the scene code, the truth-data generator, the one-frame forward model, the port of the five methods, the scoring and the task runner. Its plan explains them; this plan lists only what differs.
- **Ran before the go** (CPU only, no fit on the project solver): setting D's truth data, the [scene and one-frame check](check_setting_d.py) ([output](check_setting_d_output.txt)), and the [port check on the toy's own model](check_port_on_toy.py) ([output](check_port_on_toy_output.txt)).

## The review and what changed

Codex's [review](review_plan_codex.md) (commit `568bc0b86`) asked for three fixes and gave notes. The coordinator accepted all of them. One line each:

**Must fix**
1. **The E4 rule.** Resolved in "Readings and rules": Codex's wording. A finding needs six usable scores of one judged row, all **strictly** below 0.1. The control holds only when all five rows are complete with every mean above 0.1. Everything else is unclear. The verdict is withheld while a record is missing, a code error is left, or the draws are not 0 to 5.
2. **A table left without a start by a code error.** Resolved in "Code changes" and "Recovery": such a record is stale once the fixed-penalty solve is repaired. The summary withholds its verdict while one is left. One command reruns only those tasks and keeps the old records. A start the solver refused stays a recorded failure. Activity 01's records are checked for this when its run ends.
3. **Elapsed time.** Resolved in "Budget and run": at the step limits, replayed through the task queue, draw 0 takes 1.44 hours and draws 1 to 5 take 3.56 hours (I replayed it and get the same). The measured draw-0 projection and the three-hour decision stay.

**Notes**
- **The added reading:** kept, by the coordinator's decision. Its claim is limited: local uncertainty at the truth under a chosen prior. It is compared at the same time functions and term count, with the floor beside it, at the counts the fits chose. The printed line no longer picks a smallest value over counts.
- **Cause:** no result here is put down to multiple scattering alone.
- **Pinning:** the summary change is pinned only after activity 01's six-draw summary is committed and an in-memory replay of it matches, with the hash and driver-diff checks. The tests are listed in "Code changes".
- **The table against its start:** the start's error is read only after the misfit rule has chosen the term count, and worse outcomes are counted over the draws that have both.
- **Reference scores are guides:** the 41 sampled shapes do not bound every static curve, and matching the circle's score does not show what a fit recovered.
- **The toy replay** shows agreement here and differences from the saved results. It does not isolate rounding as the cause.

## Questions

One antenna pair stays straight above the body and nothing moves, while the body grows. At 5% noise, on the project solver:

1. **The control.** Does every method stay above a boundary error of 0.1 of the radius, as in the toy?
2. **Or a finding.** Does any method do clearly better than 0.1? The instructions: then "multiple scattering inside the body carries shape information that single scattering does not", and "a single fixed antenna pair is less hopeless than the toy says".
3. **The table.** Does the joint table end worse than its start, as the instructions expect?

The toy's numbers (its saved results, six seeds, four wavenumbers): normal processing 0.189, each frame alone 0.147, frame after frame 0.146, change penalty 0.147, cosine table 0.53.

## Scene: the same exception to the TG-002 rule

As in activity 01, this uses the instructions' whole-space scene and not the TG-002 ring, **by the user's instructions and the coordinator's decision**. Everything in activity 01's scene table holds, except the setting:

| Item | Value |
|---|---|
| Setting D | 24 frames at t = (f + 0.5)/24; **one fixed pair**: transmitter at (0, 3.2), receiver at (0.3, 3.2); nothing moves |
| Body | body 1, as in setting B: it grows, changes shape and drifts from (-0.3, -0.1) to (-0.15, 0.15) |
| Data per frame | 1 trace × 3 wavenumbers = 3 complex numbers (6 real numbers), against 13 unknowns |
| Data in all | 72 complex numbers for the window. The toy has 4 wavenumbers: 8 real numbers per frame |
| Start | a circle of radius 0.9 at the origin, for every frame |

- **The pair** is the coordinator's choice of activity 01's open question 1: the toy has one direction, straight up; here the transmitter sits above the origin and the receiver 0.3 beside it, as on the line of the other settings.
- **The body's top** is at y = 0.58 to 1.06; the antennas are at 3.2.
- Code: `setting_d` in [`scene.py`](../../../../experiments/fit_space_time_shapes/scene.py), unchanged since activity 01's review.

## Truth data (done)

- **Generator and check** as in activity 01: nodal Kress on the CPU on the exact curve of each frame, N512 against N1024, tolerance 1e-8. **Passed: the largest difference is 4.5e-15.**
- **Record:** `results/bem/space_time_shapes/2026-12-21/setting_D/truth_data.json`.
- **The fits' model agrees with it:** modal Müller on the 24 truths against the saved data, at most 1.6e-14. So E4, like E1, has no model error.
- **Noise:** the toy's `Problem`, as in activity 01: 5% of the rms of the real and imaginary parts at each wavenumber, pooled over the 24 frames. Levels: 6.71e-4, 5.46e-4, 3.43e-4. The ported `Problem` gives exactly these.
- **The data do change.** From one frame to the next the clean trace moves by 1.2, 2.1 and 3.2 noise units at the three wavenumbers. So the growth is visible in the data; the question is whether the shape is.
- **Draws:** 6, seeds 0 to 5, the same for every method.

## The five methods: what differs from activity 01

The methods, the slider, the stages, the grids, the table's start and the rule for the number of time terms are activity 01's. Three things differ:

1. **Normal processing is one static shape for the whole window** (the instructions, section 0.6), not one per pass: 1 curve for 24 traces.
2. **The fixed settings** follow activity 01's rule, applied to this setting: what the toy's saved setting-D results selected most often.
   - Each frame alone: lam = 0.1, nit = 4 (5 of the toy's 6 seeds).
   - Frame after frame: lam = 0.1, nit = 4 (4 of 6).
   - Change penalty: mu = 1e4, the instructions' untuned weight and the table's start. (The toy's tuning picked 100 in 5 of 6.)
3. **Time functions.** Legendre polynomials with n_t = 2 to 5 are the table that is judged (the instructions' choice for body 1). Cosines with n_t = 2 to 6 are run for comparison.
   - The toy's setting D ran cosines with n_t = 2 to 4 only. The summary also gives the cosine choice within 2 to 4, to set beside the toy's 0.53.

All 30 tasks of a draw are the same as in activity 01. The grids already hold the fixed settings, so no fit is added.

## Where the 0.1 line sits

Four scores that need no solver ([check](check_setting_d_output.txt), part 5), with the E1 score on setting D's truths:

| Curve scored against the 24 truths | Score |
|---|---|
| The start circle, unchanged | 0.237 |
| The best circle of each frame: right size and place, no shape | 0.150 (0.074 to 0.205 by frame) |
| One true shape for the whole window (the truth at mid-window) | 0.112 |
| The band-8 fit of each truth: the best 17 coefficients can do | 0.006 |

These are guides, not bounds or proofs:
- **The toy's 0.147 is close to the best circle's 0.150.** That is the size of error a fit makes when it finds the size and the place and no shape. It does not show that this is what the toy's fits found.
- **One shape for the window scores about 0.11 at best among the 41 true shapes tried.** Other static curves were not searched, so this is not a lower bound for normal processing.
- So a score below 0.1 most likely needs some of the shape **and** some of its change in time.

## Readings and rules, fixed before any fit

**Per method and draw:** activity 01's readings, from the same code. The E1 score (the toy's `bdry_err`, mean over the 24 frames), the same error without its sampling floor, the two-sided facing and far sides, the toy's one-way sides, misfit/noise, every n_t tried, the tuned lam, nit and mu, numbers stored, solves, refusals and seconds.

**Judged rows.** Five, each at a setting chosen without the truth:

| Row | Setting |
|---|---|
| Normal processing | one shape for the window; nothing tuned |
| Each frame alone | fixed lam = 0.1, nit = 4 |
| Frame after frame | fixed lam = 0.1, nit = 4 |
| Change penalty | fixed mu = 1e4 |
| Legendre table | n_t by the misfit rule (the smallest with misfit/noise ≤ 1.1, else the smallest misfit, flagged); start from the fixed-penalty solve |

**Rules** (Codex's wording, accepted by the coordinator). A row's score in a draw is its unrounded mean error over the 24 frames.

1. **Withheld** while any expected task record is missing, a code error is left, a stale `no_start` is left (see "Recovery"), or the draws are not 0 to 5, each once. The smoke run alone gives no verdict.
2. **A finding:** at least one of the five judged rows has six usable scores, **all strictly below 0.1**. The same row must succeed in every draw. Another row's solver refusal does not erase it.
3. **The control holds for the five judged rows:** all five have six usable scores and every row's six-draw mean is above 0.1. Single draws below 0.1 are still reported.
4. **Unclear:** anything else. That includes a mean exactly on 0.1, a mean below it with a draw on or above it, and an incomplete judged row when no row makes a finding.
5. **A row without a usable result in a draw** (a refused start, no start, or a misfit that is not finite) has no score there. A refusal supplies no error value. Its mean is partial and is shown with its count.
6. **Reported for every row:** the six-draw mean, the lowest and highest draw, and the distance of the mean from 0.1, so the size of an effect is visible. Six consistent draws alone say little about its size.
7. **Reported beside, never judged:** rows 2 to 4 at their best setting against the truth, the cosine table, and the cosine table within the toy's 2 to 4 terms. **If one of them is below 0.1, the headline is qualified.** The toy used tuned baselines and the 2-to-4 cosine choice, so "every method stayed above 0.1" would then mislead.
8. **The table against its start** (question 3): in each draw, the selected Legendre table's mean error against the mean error of its projected start. The start's error is read only after the misfit rule has chosen the term count. Reported as a count of draws that ended worse, over the draws that have both. No rule hangs on it.
9. **Sides:** facing and far side for every row. A small facing-side error with a large far-side error says the view is the limit.

## The added reading: can the data see the shape at all? (mine)

The fits can fail for two reasons: the data do not hold the shape, or the solve does not find it. One cheap reading bears on the first. **Kept by the coordinator's decision**: "it stays a reading for the results only, never a fit input."

**What it can and cannot say** (review note). It estimates the local uncertainty of the shape at the truth, under a chosen prior. A small value can still go with a poor fit in time, or with another shape that fits the data. So it does not by itself separate the two reasons.

- **What it is:** the toy's own linear predictions (`predicted` and `predicted_alone` in `verify_settings.py`), ported with the forward model in the slot: [`information.py`](../../../../experiments/fit_space_time_shapes/information.py), with [tests](../../../../experiments/fit_space_time_shapes/test_information.py).
- **How:** at the band-8 fit of each frame's truth it takes that frame's sensitivity, in noise units, to the 13 normal moves (B7 of the [information chain](../../../reference/inverse_information_chain.md), then the toy's slider). No fit runs and no noise draw enters.
- **Each frame alone:** how many of the 13 directions the frame's data see above the toy's weak prior (size 0.3), and the predicted error.
- **The table:** for each set of time functions, the part of the error that the noise leaves (the "noise part") and the part the time functions cannot represent (the "floor").
- **Scale:** with no data at all the prior alone gives 0.794.
- **The toy's values**, which the port reproduces to 3e-14 on the toy's model:

| Setting (toy, cosine table at its chosen n_t) | Seen per frame | Each frame alone | Table: noise part | Table: floor |
|---|---|---|---|---|
| D, n_t = 2 | 6.0 of 13 | 0.557 | 0.147 | 0.027 |
| B, n_t = 4 | 6.6 of 13 | 0.539 | 0.010 | 0.010 |

- **Run for settings D and B** on the project solver, 72 linearizations, under a minute. B is the contrast: there the table works in the toy.
- **How it is reported:** for the same time functions and the same term count, D beside B, the noise part with the floor beside it. The rows shown are the term counts the fits chose (and all counts in the record). No smallest value over counts is picked: the record also holds one constant time function, the window read as one shape, which no table fit tries.
- **How it is read:** a noise part for D near the toy's 0.147 is consistent with the full wave adding little shape information for one fixed pair. A noise part well below 0.1 beside failed fits points at the solve or its start, without proving it.
- It reads the truth, so it is a reading for the results, never an input of a fit. It decides no rule above. The driver and the methods never import it or read its output.

## Checks before the fits

1. **Tests:** `python -m pytest -q experiments/fit_space_time_shapes` (activity 01's 29 and 4 for the reading). Done for the reading; all are rerun once the driver change below is in.
2. **Scene, truth data, one frame:** [done](check_setting_d_output.txt). Same pair in all 24 frames; modal Müller against the truth data 1.6e-14; noise levels exact; the port's sensitivity to the 34 coefficients against centred differences 1.6e-9.
3. **Port check on the toy's own model:** [done, passed](check_port_on_toy_output.txt). The ported methods run setting D as `verify_settings.py` does, seeds 0 to 5, on the toy's forward model.
   - Against **the toy code as shipped, run here**: every per-frame error, tuned setting, n_t and misfit is equal (largest difference 0).
   - The information reading against the toy's saved predictions: at most 2.6e-14.
4. **Smoke run, after the go:** draw 0 alone. Its records are kept as draw 0's results, and its task times give the projection for the other five draws.

**Found in check 3: the toy's setting-D numbers for the two joint methods do not repeat on another machine.**
- The toy code as shipped, run here, gives its saved results to rounding for normal processing and the two frame-wise methods (at most 1.3e-14).
- For the change penalty the per-frame errors differ by up to 0.037, and for the cosine table by up to 0.27. The chosen mu differs in two seeds and the chosen n_t in two.
- Six-seed means here: penalty 0.150 (saved 0.147), table 0.57 (saved 0.53). Setting B repeated to 1e-14 in activity 01.
- This shows agreement here and a difference from the saved results. It does not isolate the cause. Poor conditioning of these two solves, with rounding deciding where they end, is my reading and is not tested.
- The toy's conclusion does not change (all above 0.1), but its 0.53 is one sample of a result that does not repeat.
- **For this run:** each task runs on one thread, so a rerun here should repeat. The six draws show the scatter. The 0.1 line is judged on every draw and on means, not on one draw.

## Code changes before the smoke run

**Applied on 21 December, after activity 01's run ended and its six-draw summary was committed (`8590dedc8`).** None of the nine hashed files was edited while that run went. The checks before pinning are done; their results are at the end of this section.

1. **[`run_setting.py`](../../../../experiments/fit_space_time_shapes/run_setting.py): the summary, per setting.**
   - Fixed settings and verdict per setting: setting B keeps activity 01's values and E1's rule; setting D gets the fixed settings above and rules 1 to 8.
   - For settings where the toy ran fewer cosine counts (D: 2 to 4), the cosine choice within those counts.
   - Added for every setting: the mean error of the selected table's start, and the list of stale `no_start` records of each draw.
   - `summarise(..., write=False)` gives the summary without writing the file.
2. **`run_setting.py`: the recovery** (must-fix 2; see "Recovery" below). `--retry-errors` also reruns a table whose record is `no_start` while its draw's fixed-penalty solve is usable. E1's rule is withheld too while such a record is left.
3. **How a method is fitted does not change:** `fit`, `problem`, `launch` and the task list stay as they are. Of `run_task`, only the test for "this record may be rerun" changes.
4. **New, already committed:** `information.py` and its tests. They import the port and change nothing in it. Its printed line is corrected as the review asks.
5. **Unchanged, with activity 01's hashes:** `scene.py`, `frame_forward.py`, `project_model.py`, `methods.py`, `toy_slider.py`, `scoring.py`, `truth_data.py`, `parallel.py`. Nothing under `solvers/` changes.

**Tests added** (stand-in model and hand-written records):
- the exact threshold: six scores of 0.0999 make a finding; six of exactly 0.1 are unclear;
- the control holds with a single draw below the line, and that draw is reported;
- a mean below the line with one draw above it is unclear;
- a missing or refused judged row: no score, a partial mean with its count, unclear; and it does not erase another row's finding;
- rows beside (tuned, cosines) below the line are listed and never judged;
- withheld: a code error in a task that is not a judged row, a missing record, a stale `no_start`, the smoke run alone, a draw given twice;
- the retry sequence of must-fix 2, end to end, and a refused fixed start that is not stale;
- the start's error is read from the selected candidate only; a summary can be replayed without writing.

**Checks before pinning:**
1. Activity 01's six-draw `summary.json` is committed first, and its records are checked for `no_start` and `error` records.
2. **Replay:** with the new code, setting B's summary is rebuilt in memory, writing disabled, and compared recursively with the committed file: every key of that file must have the same value. B's records and its summary file are left as they are.
3. **Hashes:** the eight unchanged modules have the hashes in activity 01's records; the diff of `run_setting.py` against activity 01's run is given with the commit.
4. All tests of the folder pass.

The commit with these changes is the one to pin.

**Results of the checks before pinning** (21 December, about 08:15Z, no run going):
1. Activity 01's summary is committed (`8590dedc8`). Its 180 records are all `ok`: no `error`, no `no_start`.
2. **Replay:** setting B's summary rebuilt in memory with the new code, writing disabled. Every key of the committed file has the same value. The file on disk is untouched (same hash before and after).
   - Keys added by the new code: `stale_no_start` in each draw (empty in all six) and `start_error` in each selected table result. Nothing else.
   - The verdict is the same: passed, table 0.018563, normal processing 0.068030, ratio 0.2729, no flags.
3. **Hashes:** of the nine modules in activity 01's records, only `run_setting.py` differs now. The other eight are byte-equal. `git diff` under `solvers/` is empty.
4. **Tests:** 45 pass in the folder (33 before the change).

## Recovery after a code fault (must-fix 2)

A code error in the fixed change-penalty task leaves the draw's nine tables recorded `no_start`: they never ran. Before this change, a retry replaced only the `error` record, and the nine stayed.

- **Stale:** a table record `no_start` while its draw's fixed-penalty record is usable (status `ok`, finite misfit).
- **Withheld:** every verdict, while a stale record is left. The summary lists them by draw.
- **The procedure**, after the fault is fixed: `run_setting --setting D --noise 0.05 --run-date 2026-12-21 --draws <the draws> --workers 16 --retry-errors`, then the summary again.
  - It reruns the `error` tasks first (the fixed-penalty solve is submitted first, and the tables wait for it), then the stale tables.
  - Old records are kept beside the new ones: `<task>.error_<n>.json`, `<task>.no_start_<n>.json`.
  - Records that are `ok`, `start_refused`, or `no_start` after a refused start are not touched.
- **A real refusal stays a failure:** if the solver refuses the fixed start, its tables stay `no_start`, are not stale, and their rows have no score in that draw (rule 5).

## Budget and run

One **evaluation** is one frame's forward solve and sensitivity at up to 3 wavenumbers. Setting D has 24 frames, half of setting B's 48, and the same 30 tasks per draw.

**Measured on activity 01's draw 0** (setting B, 16 workers, one thread each, 21 December):

| | Setting B, draw 0 |
|---|---|
| Solves | 56,887 |
| Seconds per solve, 16 workers busy | 0.24 (0.18 alone) |
| CPU time of the 30 tasks | 3.7 hours |
| Elapsed | 33 minutes: the fixed-penalty start (10 minutes), then the longest table fit (23 minutes) |
| Longest tasks | change penalty at mu = 100: 30 minutes; at mu = 1000: 24 minutes; cosine table, 4 terms: 23 minutes |
| Projected for five more draws | 1.4 hours |

**Estimate for setting D**, if its solves take as many steps as setting B's: half of the above.
- About 28,000 solves and 1.9 CPU hours per draw; draw 0 in about 17 minutes; the other five draws in about 45 minutes.
- **This may be too low.** Setting D's joint solves are badly conditioned (check 3), and a solve that wanders uses more of its step limit.

**Hard limits from the step limits**, with 24 frames (activity 01's counting: 11 costs per step for methods 1, 4 and 5):

| Method | Evaluations per draw, hard limit |
|---|---|
| 1 Normal processing: 1 shape × 2 stages × 8 steps × 11 solves of one curve | 176 |
| 2 Each frame alone: 24 frames × 4 lam × 2 stages × (2 + 4) steps | 1,152 |
| 3 Frame after frame: 24 frames × 3 sweeps × 4 lam × (2 + 4) steps | 1,728 |
| 4 Change penalty: 4 mu × (12 + 30) steps × 11 × 24 frames | 44,352 |
| 5 Table: 9 runs × 40 steps × 11 × 24 frames | 95,040 |
| **Total** | **142,448: 9.5 CPU hours per draw at 0.24 s**, plus the start checks |

- One task at its limit: a change-penalty solve 11,088 evaluations (44 minutes), a table fit 10,560 (42 minutes).
- **Elapsed time at these limits** (must-fix 3), replayed through the driver's own queue with 16 workers and 0.24 s per solve: **1.44 hours for draw 0, then 3.56 hours for draws 1 to 5**, about 5.0 hours if both ran at the limits. My earlier "3.6 hours for six draws" was wrong.
- These are scenarios, not bounds. The 142,448 step evaluations leave out the start checks, the first cost of each stage and the scoring. Solver time varies, and the memory guard can wait.
- **At the limits, the projection for draws 1 to 5 is above three hours, so the planned pause would come.**
- **Measured, then projected,** as in activity 01: draw 0 first; `--project 5` replays its task times through the same queue.
- **The three-hour decision:** if the projection for the other five draws is above 3 hours, I stop before them and ask the coordinator.
- **No verdict from the smoke run** (rule 1).
- **Workers, memory, GPU:** 16 worker processes, one thread each; the guard starts no task with less than 8 GB free (a process holds about 0.8 GB); **no GPU**.
- **No stop on time.** No run is cut by a time limit. A record that exists is never rerun.
- **The added reading:** 72 linearizations, under a minute, one process.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
python -m pytest -q experiments/fit_space_time_shapes
# done before the go
python -m experiments.fit_space_time_shapes.truth_data --setting D --run-date 2026-12-21 --workers 4
python docs/iterations/assess_space_time_fourier_shapes/02_test_the_single_fixed_pair_control_on_the_project_solver/check_setting_d.py
(cd <scratch copy of toy-checks> && python -I <this folder>/check_port_on_toy.py . <toy-checks/results with the saved JSON>)
# after the go: the smoke run (draw 0), its summary and the projection for the other five draws
OUT=results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05
mkdir -p $OUT
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting D --noise 0.05 --run-date 2026-12-21 \
    --draws 0 --workers 16 --summarise 0 --project 5 > $OUT/run_draw_0.log 2>&1 < /dev/null &
# then the other five draws, detached, and the six-draw summary
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting D --noise 0.05 --run-date 2026-12-21 \
    --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5 > $OUT/run_draws_1_to_5.log 2>&1 < /dev/null &
# the added reading, settings D and B
python -m experiments.fit_space_time_shapes.information --settings D B --noise 0.05 --run-date 2026-12-21
```

**Outputs:**
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_D/`: `truth_data.json`; `noise_0.05/draw_<n>/<task>.json`; `noise_0.05/summary.json`; `noise_0.05/information_at_truth.json` (and the same file under `setting_B/noise_0.05/`); logs.
- **This folder:** the plan, the two check scripts and their outputs, then `results.md` and `figures/`.
- **Figures:** the instructions' section 0.8 layout, from the toy's `figs.py` (`fig_case("D", …)`): outlines at four times on top, error against time below with bands over the draws, and one animation.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **Why, if a method does better than 0.1.** The solver differs from the toy in more than multiple scattering:
  - the antennas are 3.2 radii away, not in the far field, so one pair lights the body over a spread of angles;
  - the receiver sits 0.3 beside the transmitter;
  - the wavenumbers are 1.5 to 4.5, not the toy's 0.75 to 3.0.
  - A finding would say "the full-wave data of this scene hold more"; naming multiple scattering as the cause needs a single-scattering control on the same scene. That is not planned.
- **No model error**, an idealised scene, a known contrast, one body and one noise level: as in activity 01.
- **Six noise draws.** For the two joint methods the result may scatter as the toy's does; the draws show it, but six is few.
- **The table's start** is the fixed-penalty solve. If that solve is poor here, the table inherits it. The start's error is reported beside the table's.
- **The toy's slider**, not the solver's, as in activity 01.
- **The added reading is linear and at the truth.** It says what the data hold near the right answer, not whether a solve from the start circle gets there.

## Who chose what

- **The user:** the idea and the task; the instructions, which fix setting D, body 1, 5% noise, all methods, six draws and the 0.1 line.
- **The coordinator (review of 21 December):** all three must-fix items and all notes of Codex's review accepted, as listed in "The review and what changed"; the E4 rule in Codex's wording; the added reading kept ("it is cheap ... and it stays a reading for the results only, never a fit input"); the go only once activity 01 has ended.
- **Codex (review):** the wording of rules 1 to 7; the stale-record case; the time scenario.
- **The coordinator:** E4 as activity 02, "the control; reuse 01's port and scene code"; no run before Codex's review; the decisions of activity 01 that carry over (the scene, nodal Kress data with a doubling check, `modal_muller` for the fits, the toy's methods and slider, one fixed setting per method besides the tuned one, three wavenumbers).
- **Mine:**
  - the pair at x = 0 with the receiver at 0.3 (activity 01's open question 1; the coordinator let the scene code stand);
  - the fixed settings for D by activity 01's rule;
  - the first reading of "clearly better than 0.1", now replaced by Codex's;
  - one recovery command for errors and stale tables, with the old records kept;
  - Legendre as the judged table, cosines beside it, also within the toy's 2 to 4;
  - the four reference scores;
  - the added reading, for D and B;
  - the port check against the toy as run here, after its saved joint results did not repeat;
  - the summary rules per setting in `run_setting.py`, made only after activity 01's run ends.

## Open questions

The two of the first version are answered: the rule is Codex's (must-fix 1), and the coordinator keeps the added reading.

One new point for the coordinator, from activity 01's [results](../01_test_the_moving_antenna_pair_on_the_project_solver/results.md):
- Activity 01's projection for draws 1 to 5 was 39% low (4,997 s projected, 6,959 s measured). The time per solve rose once all 16 workers were busy.
- Should the three-hour decision use the draw-0 projection as it is, or times 1.4?
- **If there is no answer:** as it is, the plan's rule, with both numbers reported before draws 1 to 5 start.

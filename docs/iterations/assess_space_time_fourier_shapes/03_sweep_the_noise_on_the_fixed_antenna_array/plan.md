# Does the joint table gain anything on a fixed antenna array, and at what noise? (E2, setting A, noise sweep)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md) and its message of 21 December ("write the plan for activity 03 (E2, setting A, noise sweep 5, 10, 30, 60, 100%) for Codex's review, reusing the port"). **Revised after the review** by `investigator-codex` ([review](review_plan_codex.md): hold, three must-fix items, all accepted by the coordinator). **Not run.** The coordinator gives the go, once activity 02 has ended and the driver change is pinned.

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E2 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **Reused from activities [01](../01_test_the_moving_antenna_pair_on_the_project_solver/plan.md) and [02](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md), unchanged:** the scene code, the truth-data generator, the one-frame forward model, the port of the five methods, the scoring, the task runner and its recovery. This plan lists only what differs.
- **Ran before the go** (CPU only, no fit on the project solver): setting A's truth data, the [scene and one-frame check](check_setting_a.py) ([output](check_setting_a_output.txt)), and the [port check on the toy's own model](check_port_on_toy.py) with the toy's noise sweep ([output](check_port_on_toy_output.txt), [numbers](toy_noise_sweep.json)).
- **Order.** Activity 02 (E4) has ended ([results](../02_test_the_single_fixed_pair_control_on_the_project_solver/results.md), commit `8a6661ec9`). The driver change of this plan was made after E4's six-draw summary was committed; the commit that holds it is the one to pin.

## The review and what changed

Codex's [review](review_plan_codex.md) (commit `db65be0af`) asked for three fixes and gave notes. The coordinator accepted all of them. One line each:

**Must fix**
1. **A lower mean apart from a win in every draw.** Resolved in "Readings and rules": two readings at each level. The E2 reading is the mean gain: the table's six-draw mean against the lowest six-draw mean of the fixed rows 2 to 4. The comparison with the tuned rows and the flag "ahead in every draw" are reported apart. The expectation is read level by level, in ascending noise order, and is never called confirmed as a whole when no level has a gain.
2. **Missing and unusable results.** Resolved in rules 1 and 2, in Codex's order: withheld for a missing file, a code error, a stale `no_start`, a smoke-only summary, wrong seeds or fewer than five levels; a refusal is a result; a comparison without a usable score is unclear, with its count, and no ratio is formed from partial means. Tuned winners come only from candidates with a finite misfit and finite frame errors ("Code changes"), with the replays of settings B and D kept equal.
3. **The coordinator's decisions in the run steps.** Resolved in "Budget and run": the three-hour rule for the 30% level's draws 1 to 5 only; the chain starts without asking if four times the measured 30% time is at most 10 hours; no shortening; the status of each level is kept and checked. The open questions are closed.

**Notes**
- **Fixed settings per noise level: kept** (Codex's answer to my question 5; the coordinator agrees). They are chosen using the toy's truth and frozen before any project fit. The fixed penalty and the table's start stay at mu = 1e4.
- **The toy's evidence:** the sweep file holds six-seed means and no per-seed scores of the competing rows outside 30%. The sentence on the toy's sweep now says so.
- **Budget:** the rates are task wall seconds per solve, with CPU seconds apart. The slowdown with more workers is not put down to the type of core.
- **Pinning:** the same per-level lookup in the per-draw rows and in the exported fixed settings; every existing key of B's and D's summaries checked in memory.
- **Outputs:** the reading stays apart from choices and verdicts; the polygon score is shown beside small gains, with every term count and the gap to the best count against the truth. The toy command uses an absolute path.

## Questions

Eight fixed antennas record every frame while the body grows. Each frame holds far more data than unknowns. At noise of 5, 10, 30, 60 and 100%, on the project solver:

1. **Is there a gain for the joint table** over the methods that fit each frame, at each noise level?
2. **Where does "each frame alone" start to fail**, and does a gain appear only there, as the instructions expect?
3. **How large is any gain?** The instructions' use: "Tells whether a fixed multi-antenna array is worth pitching at all, or only settings B and C."

The instructions expect: "No gain for the table up to 30% (toy: 0.021 against 0.018). A gain appears only where each frame alone starts to fail."

## Scene: the same exception to the TG-002 rule

As in activities 01 and 02, this uses the instructions' whole-space scene and not the TG-002 ring, **by the user's instructions and the coordinator's decision**. Everything in activity 01's scene table holds, except the setting:

| Item | Value |
|---|---|
| Setting A | 24 frames at t = (f + 0.5)/24; **8 fixed antennas** on the line at height 3.2, transmitters at x = -5.5 to +5.5 equally spaced, each receiver 0.3 beside its transmitter; every transmitter with every receiver |
| Body | body 1, as in settings B and D |
| Data per frame | 64 traces × 3 wavenumbers = 192 complex numbers (384 real), against 13 unknowns |
| Data in all | 4,608 complex numbers for the window. The toy has 4 wavenumbers: 512 real numbers per frame |
| Noise | 5, 10, 30, 60 and 100% (the instructions). The toy's saved results hold 30% only |
| Start | a circle of radius 0.9 at the origin, for every frame |

Code: `setting_a` in [`scene.py`](../../../../experiments/fit_space_time_shapes/scene.py), unchanged since activity 01's review.

## Truth data (done)

- **Generator and check** as in activities 01 and 02: nodal Kress on the CPU on the exact curve of each frame, N512 against N1024, tolerance 1e-8. **Passed: the largest difference is 2.9e-15** (59 s on 4 processes).
- **Record:** `results/bem/space_time_shapes/2026-12-21/setting_A/truth_data.json`.
- **The fits' model agrees with it:** modal Müller on the 24 truths against the saved data, at most 1.8e-14. So E2 has no model error.
- **Noise:** the toy's `Problem`: the stated fraction of the rms of the real and imaginary parts at each wavenumber, pooled over the 24 frames. The ported `Problem` gives exactly these at all five levels ([check](check_setting_a_output.txt), part 3).
- **What 100% means here:** the noise on each trace is as large as the rms scattered field. The data change from the first frame to the last by 1.1 to 1.9 times the rms field, and from one frame to the next by 0.05 to 0.16.
- **Draws:** 6 at each level, seeds 0 to 5, the same for every method. The toy's `Problem` scales one set of random numbers by the level, so draw n has the same noise pattern at every level.

## The five methods: what differs

The methods, the slider, the stages, the grids, the table's start and the rule for the number of time terms are activity 01's. Normal processing is one shape for the whole window, as in activity 02 (instructions, section 0.6). Two things differ:

1. **Five noise levels**, each a case of its own: 30 tasks per draw, six draws.
2. **The fixed settings are set per noise level.** Activity 01's rule is "what the toy's saved results selected most often". The toy saved setting A at 30% only. So I ran the ported methods on the toy's own model at the five levels (seeds 0 to 5) and took the setting its tuning picked most often at each level:

| Noise | Each frame alone | Frame after frame | Change penalty |
|---|---|---|---|
| 5% | lam 0.1, 4 steps (6 of 6) | lam 0.1, 2 steps (6 of 6) | mu 1e4 |
| 10% | lam 0.1, 4 steps (6 of 6) | lam 1, 4 steps (6 of 6) | mu 1e4 |
| 30% | lam 1, 4 steps (4 of 6) | lam 1, 2 steps (6 of 6) | mu 1e4 |
| 60% | lam 1, 4 steps (6 of 6) | lam 1, 2 steps (6 of 6) | mu 1e4 |
| 100% | lam 1, 4 steps (6 of 6) | lam 1, 2 steps (4 of 6) | mu 1e4 |

- **The change penalty stays at mu = 1e4 at every level:** the instructions' untuned weight and the table's start, as in activities 01 and 02. (The toy's tuning picked 1e5 at 5 and 10%, and 1e4 at 30% and above.)
- They are chosen using the toy's truth and frozen before any fit of setting A on the project solver. They come from the toy's model, which is not the project's: they may still be poor here. The rows tuned against the truth are reported beside them (rule 5).
- One setting for all levels would weaken the two frame-wise methods at low noise (Codex's check on the toy at 5%: 0.0092 and 0.0091 with the level's own choice, 0.0119 and 0.0124 with the 30% choice). The grid of every level holds all eight settings, so that comparison can still be read from the records.
- **Time functions** as in activity 02: Legendre with 2 to 5 terms is the judged table. Cosines with 2 to 6 terms are run for comparison (the toy's setting A ran 2 to 6 as well).

## What the toy's own model says about this sweep

From the [port check](check_port_on_toy_output.txt), part 2: the ported methods on the toy's forward model, six seeds, mean boundary error. The 30% row equals the toy's saved results.

| Noise | Normal processing | Each frame alone | Frame after frame | Change penalty | Cosine table (terms) | Legendre table (terms) | Legendre, best count with the truth |
|---|---|---|---|---|---|---|---|
| 5% | 0.124 | 0.0092 | 0.0091 | 0.0089 | 0.0105 (5 or 6) | 0.0088 (3) | 0.0085 |
| 10% | 0.124 | 0.0114 | 0.0106 | 0.0104 | 0.0121 (4) | 0.0093 (3) | 0.0093 |
| 30% | 0.125 | 0.0219 | 0.0179 | 0.0177 | 0.0263 (2) | 0.0213 (2) | 0.0126 |
| 60% | 0.129 | 0.0383 | 0.0287 | 0.0263 | 0.0293 (2) | 0.0260 (2) | 0.0199 |
| 100% | 0.129 | 0.0615 | 0.0438 | 0.0395 | 0.0577 (2) | 0.0548 (2) | 0.0537 |

Rows 2 to 4 are tuned against the truth, as the toy reports them.

- **In the toy's six-seed means the table is never far ahead.** The Legendre table is level with the best baseline at 5 and 60%, about 10% ahead at 10% noise (0.0093 against 0.0106 best fixed and 0.0104 best tuned), and behind at 30% (0.021 against 0.018) and 100% (0.055 against 0.040).
  - These are means. Outside 30% the sweep file holds no per-seed scores of the competing rows, so it cannot say in how many seeds the table is ahead. At 30% the saved results can: the table loses to the change penalty in six of six seeds.
- **"Each frame alone" never fails there** (0.06 at 100%, below 0.1). So the toy does not test the second half of the instructions' expectation inside this sweep.
- **The misfit rule takes 2 terms from 30% up.** Two Legendre terms follow this body's growth to about 0.023 (the time floor of activity 02's reading, for the same body). With the truth, 3 or 4 terms would score 0.013 at 30%. So part of "no gain" is the rule for the term count, not the table.
- The toy's model is a far-field stand-in with four wavenumbers. These numbers are a guide, not an expectation for the project solver.

## Readings and rules, fixed before any fit

**Per method, draw and level:** activity 01's readings, from the same code. The E1 score (the toy's `bdry_err`, mean over the 24 frames), the same error without its sampling floor, the facing and far sides, misfit/noise, every n_t tried, the tuned lam, nit and mu, numbers stored, solves, refusals and seconds.

**Judged rows at each level**, each at a setting chosen without the truth:

| Row | Setting |
|---|---|
| 1 Normal processing | one shape for the window; nothing tuned |
| 2 Each frame alone | the level's fixed lam and steps |
| 3 Frame after frame | the level's fixed lam and steps |
| 4 Change penalty | fixed mu = 1e4 |
| 5 Legendre table | n_t by the misfit rule (the smallest with misfit/noise ≤ 1.1, else the smallest misfit, flagged); start from the fixed-penalty solve |

**Rules at one level** (Codex's two readings, accepted by the coordinator). The instructions give an expectation for E2 and no pass rule. A row's score in a draw is its unrounded mean error over the 24 frames.

1. **Withheld** while a task file is missing, a code error is left, a stale `no_start` is left (activity 02's "Recovery"), the summary holds the smoke run only, or the draws are not 0 to 5, each once.
2. **A recorded refusal is a result.** A row that has no usable result in a draw (a refused start, no start, or a misfit that is not finite) has no score there.
   - A comparison that needs that row is **unclear**, and is shown with the row's count of usable draws. No difference or ratio is formed from a partial mean.
   - A refused candidate does not remove a method that has another one: the tuned settings and the table's term count are chosen among the usable candidates.
3. **"Each frame alone fails":** its six-draw mean at the fixed setting is above 0.1 (the instructions' sense in E1). The same reading at its truth-tuned setting is given beside it.
4. **Mean gain, the E2 reading.** The selected Legendre table's six-draw mean against the lowest six-draw mean among rows 2, 3 and 4 at their fixed settings.
   - Below it: **a mean gain**. Equal or above: **no mean gain** against the best fixed method.
   - The best fixed method is one row for the level, named in the report. It is never a different method in each draw.
   - Reported with it: the difference of the two means, their ratio, and the number of draws in which the table is lower than each of rows 2, 3 and 4.
5. **Against the tuned rows**, as in the toy: the same comparison with the lowest six-draw mean among the three truth-tuned rows, reported the same way. A loss to a tuned row is shown even when the fixed comparison favours the table.
6. **The flag "ahead in every draw":** the table's score is strictly below every fixed and every tuned row in all six draws. It is kept apart from the mean gain. A tie in one draw only defeats this flag.

**Across the levels**, on the fixed comparison of rule 4:

7. **A complete sweep** needs all five levels (5, 10, 30, 60, 100%), each once and none withheld. Until then no statement about the whole sweep is made.
8. **In ascending noise order,** the report names the first level at which "each frame alone" fails and the first level with a mean gain. Then every level is checked by itself.
9. **Part (a) of the expectation:** no mean gain at 5, 10 and 30%. A mean gain at one of them contradicts it.
10. **Part (b):** at every level with a mean gain, "each frame alone" fails. A mean gain at a level where it still succeeds contradicts it. **With no gain at any level, part (b) is not tested, and the report does not say that the expectation as a whole was confirmed.**
11. **An unclear level** leaves its part open. A contradiction found at another level stays in the report all the same.
12. **The tuned comparison** (rule 5) is read through rules 9 and 10 as well, and the report says whether it changes either conclusion.
13. **Whether the array is worth pitching** is not a rule. The results give the levels with a gain and its size; the judgement is the user's.

**Reported beside, never judged:**
- the cosine table;
- the Legendre table at every term count, and at its best count against the truth, to show what the misfit rule costs;
- the score without the sampling floor (the polygon score) beside every comparison, since small gains sit near that floor;
- the table against its projected start, read after the term count is chosen;
- facing and far side for every row.

## The added reading at the truth (mine; kept by the coordinator)

Activity 02's [reading](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md#the-added-reading-can-the-data-see-the-shape-at-all-mine), kept there by the coordinator "for the results only, never a fit input". Here it would give, at each level, the predicted error of each frame alone and the table's noise part and floor at each term count.

- **Use:** it says at what noise a frame alone is expected to lose the shape, and where the table's noise part falls below its floor. That is the linear picture behind questions 1 and 2.
- **Limits:** as in activity 02. It is local, at the truth, under a chosen prior. It cannot say when a fit from the start circle fails. It decides no rule and no fit reads it.
- **Cost:** 24 linearizations at each level, about 30 s for the five.

## Checks before the fits

1. **Tests:** `python -m pytest -q experiments/fit_space_time_shapes`, rerun once the driver change below is in.
2. **Scene, truth data, one frame:** [done](check_setting_a_output.txt). The same 8 antennas in all 24 frames; modal Müller against the truth data 1.8e-14; the five noise levels exact; the port's sensitivity to the 34 coefficients against centred differences 1.3e-9.
3. **Port check on the toy's own model:** [done, passed](check_port_on_toy_output.txt). The ported methods run setting A at 30% as `verify_settings.py` and `verify_poly.py` do, seeds 0 to 5.
   - Against **the toy code as shipped, run here**: every per-frame error, tuned setting, n_t and misfit is equal (largest difference 0).
   - **The toy's saved results repeat here** (at most 3.7e-13), unlike setting D's two joint solves in activity 02.
4. **Smoke run, after the go:** draw 0 at 30%. Its records are kept as draw 0's results, and its task times give the first projection.

## Code changes before the smoke run

**Made on 21 December, after E4's six-draw summary was committed** (`8a6661ec9`) and with no run going. [`run_setting.py`](../../../../experiments/fit_space_time_shapes/run_setting.py) is one of the nine hashed modules, and activity 02's run read it from disk when each task ended; so the change waited as a patch file until then. Still to write, during the run: setting A's rows in `tabulate.py` and `figures.py` (item 3; no hashed module, no solve).

1. **`run_setting.py`: the summary for setting A.**
   - The fixed settings of the table above, per noise level. Settings B and D keep theirs.
   - The same per-level lookup serves the per-draw rows and the fixed settings written into the summary.
   - The per-level reading of rules 1 to 6 as setting A's verdict. B keeps E1's rule and D keeps E4's.
   - **Tuned winners for setting A** come only from candidates with a finite misfit and finite frame errors (must-fix 2). Today the choice admits any record that ran, and the grid shown asks for a finite misfit; the two differed once in E1. Settings B and D keep today's choice, so their summaries replay unchanged.
2. **How a method is fitted does not change:** `fit`, `problem`, `run_task`, `launch`, the task list and the recovery stay as they are. Nothing under `solvers/` changes.
3. **New, not a hashed module:** `noise_sweep.py`. It reads the five summaries, applies rules 7 to 12, lists each level's missing records, code errors and stale tables, and prints the table across the levels. No solve. `tabulate.py` and `figures.py` get setting A's rows and a figure of error against noise.
4. **Unchanged, with activity 01's hashes:** `scene.py`, `frame_forward.py`, `project_model.py`, `methods.py`, `toy_slider.py`, `scoring.py`, `truth_data.py`, `parallel.py`.

**Tests to add** (stand-in model and hand-written records):
- a mean below the best fixed row's is a mean gain; equal means give no mean gain; the best fixed row is named and is one row for the level;
- the flag needs every draw strictly below every fixed and tuned row; a tie in one draw defeats the flag and leaves the mean gain as it is;
- the table ahead of the fixed rows and behind a tuned row: a mean gain, with the loss to the tuned row shown;
- a refused judged row: no score, its count shown, the comparison unclear, no ratio; a refused grid candidate leaves its method usable;
- withheld: a missing file, a code error, a stale `no_start`, the smoke run alone, a draw given twice;
- a candidate that ran with an infinite misfit and the lowest error is not the tuned winner for setting A; B's and D's choices are unchanged;
- each level reads its own fixed settings, in the rows and in the exported settings; a level without fixed settings is refused by name;
- across levels: fewer than five levels or a withheld level gives no sweep statement; (a) holds and (b) is not tested when no level has a gain; a gain where "each frame alone" succeeds contradicts (b); a gain at 10% contradicts (a); an unclear level leaves its part open while a contradiction elsewhere stays; the first failure and the first gain are named in ascending order.

**Checks before pinning**, as in activity 02:
1. E4's six-draw `summary.json` is committed first.
2. **Replay:** with the new code, the summaries of settings B and D are rebuilt in memory, writing disabled, and compared recursively with the committed files: every key of each file must have the same value. (B's file predates the start-error and stale-start fields; those two are the only keys the code may add.)
3. **Hashes:** the eight unchanged modules have the hashes in activity 01's records; the diff of `run_setting.py` is given with the commit.
4. All tests of the folder pass.

The commit with these changes is the one to pin.

**The checks, run on 21 December before the pin commit:**
1. E4's six-draw summary is in `8a6661ec9`. No `run_setting` process and no lock file were there when the patch was applied.
2. **Replay** ([script](replay_summaries.py), [output](replay_summaries_output.txt)): setting B: 0 keys with another value; the replay adds only `stale_no_start` and `start_error` (18 keys); verdict passed, ratio 0.2729. Setting D: 0 keys with another value, none added; verdict "control holds". Both files untouched.
3. **Hashes:** the eight other modules have the hashes of activity 01's records and no difference from `bb518c546`; `solvers/` has none either. The diff of `run_setting.py` is the pin commit's.
4. **Tests:** 58 passed.

## Budget and run

One **evaluation** is one frame's forward solve and sensitivity at 3 wavenumbers. Setting A has 24 frames and 30 tasks per draw, like setting D, and five levels of six draws: **30 draws, 900 tasks**.

**Measured:**

| | Value |
|---|---|
| One evaluation of a setting-A frame, one thread, few cores busy | 0.20 s ([check](check_setting_a_output.txt), part 5); setting B's was 0.17 s |
| Setting B, activity 01, draw 0 alone (6.8 cores busy on average): task wall seconds per solve | 0.236 (CPU seconds: 0.236) |
| Setting B, activity 01, draws 1 to 5 (14.0 cores busy): task wall seconds per solve | 0.378 (CPU seconds: 0.375), 1.6 times more |
| Setting B: solves per draw | 47,000 to 57,000 for 48 frames, 19% of its step limit |

- Why a solve cost 1.6 times more with more workers busy was not tested.

**Estimate, a guide only.** If a draw of setting A takes half of setting B's solves (half the frames) and a solve costs 0.20/0.17 of B's:

| | Per draw | 30 draws |
|---|---|---|
| Solves | about 28,000 | about 840,000 |
| Summed task hours at 0.44 s a solve (14 cores busy) | 3.4 | about 100 |
| Elapsed on 16 workers, 14 busy on average | | **about 7 hours** |

- **This can be wrong in both directions.** The solves per draw are not known for setting A. A fit with much data may need fewer steps; a fit at 100% noise may wander, as setting D's joint solves do.
- **At the step limits** (activity 02's count for 24 frames): 142,448 evaluations per draw, 17 task hours at 0.44 s, 37 hours elapsed for the 30 draws, before other costs. A scenario, not a bound.
- **E4's measured numbers** (setting D, the same 24 frames and 30 tasks per draw, 16 workers; [results](../02_test_the_single_fixed_pair_control_on_the_project_solver/results.md), "Cost"):

| | Setting D, draw 0 | Setting D, draws 1 to 5 |
|---|---|---|
| Elapsed | 2,628 s | 11,082 s (3.08 h) |
| Cores busy on average | 6.4 | 14.6 |
| Solves per draw | 55,466 | 38,059 to 54,949 |
| Task wall seconds per solve | 0.305 | 0.648 |
| Summed task hours per draw | 4.7 | 9.0 |

  - **The projection from the smoke run was low:** 5,862 s projected for draws 1 to 5, 11,082 s measured, 1.9 times. In activity 01 it was 1.4 times.
  - **Both numbers are scenarios only.** Neither is an upper limit, and neither is tied to a cause (Codex's [results review](../02_test_the_single_fixed_pair_control_on_the_project_solver/review_results_codex.md) of activity 02, `98ec9aeb6`; wording changed here after it).
  - A timing check without a fit showed that load slows a solve, for the start circle only: 0.095 s alone, 0.226 s with 16 processes at once. It does not explain the 1.9. That curves near the antennas slow a solve is not shown: the timed curves stay about 2.0 radii from the antennas.
  - **If a level of setting A costs what setting D's six draws did** (3.81 h elapsed), the five levels take about 19 hours, not 7. A scenario: why setting D's solves were slower is not shown, so it may not carry over. Step 4's rule decides from the measured 30% level.
  - A solve of setting A handles 64 traces a frame, not 1. It took 0.20 s in the check before the go (other jobs were running then), against 0.095 s for setting D on an idle machine.

**The run, in steps** (the coordinator's decisions of 21 December):

1. **Smoke run:** draw 0 at 30%, the toy's level. Wait for its records and for the projection: `--project 5` replays its task times for the other five draws of the level.
2. **The rest of the 30% level:** draws 1 to 5. **The three-hour rule concerns only these five draws:** at most three hours projected, they start without asking; above, I stop and ask. The projection times 1.4 (activity 01's factor) and times 1.9 (activity 02's) are reported beside it, as scenarios. The rule reads the projection as it is.
3. **Wait for the complete 30% summary.** It is the first complete answer, at the toy's own level.
4. **The launch decision for the other four levels:** four times the measured elapsed time of the 30% level (its two batches added). **At most 10 hours: the chain starts without asking. Above: I ask before starting it.** It is a decision about a launch; no running fit is cut by a time limit.
5. **The chain:** 100, 5, 60, 10%, six draws each, one level after another, detached.
   - The chain writes one line to `chain_status.log` when a level starts and one when it ends, with the driver's exit code.
   - The exit code is not enough: the driver records a task's code error and still ends normally. So after the chain, `noise_sweep` lists for each level the missing records, the code errors and the stale tables from the five summaries.
   - Errors are recovered under activity 02's rules (`--retry-errors`, old records kept). A level that stays incomplete is withheld, and so is the statement about the sweep.
6. **No stop on time.** A record that exists is never rerun.

- **All methods, both sets of time functions, all five levels, six draws, 16 workers, and the added reading. No shortening** (the coordinator).
- **Workers, memory, GPU:** 16 worker processes, one thread each; the guard starts no task with less than 8 GB free (a process holds about 0.6 GB in activity 02's run); **no GPU**.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
A=docs/iterations/assess_space_time_fourier_shapes/03_sweep_the_noise_on_the_fixed_antenna_array
# done before the go
python -m experiments.fit_space_time_shapes.truth_data --setting A --run-date 2026-12-21 --workers 4
python $A/check_setting_a.py
ROOT=$(pwd -P)        # absolute, because the toy check runs from inside a scratch copy of the toy code
(cd <scratch copy of toy-checks> && python -I $ROOT/$A/check_port_on_toy.py . $ROOT/docs/iterations/assess_space_time_fourier_shapes/pitch/spacetime-fourier-pitch/toy-checks/results)
# after the go
python -m pytest -q experiments/fit_space_time_shapes
OUT=results/bem/space_time_shapes/2026-12-21/setting_A
mkdir -p $OUT/noise_0.05 $OUT/noise_0.1 $OUT/noise_0.3 $OUT/noise_0.6 $OUT/noise_1
# the added reading, five levels
for n in 0.05 0.1 0.3 0.6 1; do python -m experiments.fit_space_time_shapes.information --settings A --noise $n --run-date 2026-12-21; done
# the smoke run (draw 0 at 30%), its summary and the projection for the level's other five draws
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting A --noise 0.3 --run-date 2026-12-21 \
    --draws 0 --workers 16 --summarise 0 --project 5 > $OUT/noise_0.3/run_draw_0.log 2>&1 < /dev/null &
# the rest of the 30% level
setsid nohup python -m experiments.fit_space_time_shapes.run_setting --setting A --noise 0.3 --run-date 2026-12-21 \
    --draws 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5 > $OUT/noise_0.3/run_draws_1_to_5.log 2>&1 < /dev/null &
# the other four levels, one after another; one status line when a level starts and one when it ends
setsid nohup bash -c 'for n in 1 0.05 0.6 0.1; do
    echo "$(date -u +%FT%TZ) noise $n started" >> '$OUT'/chain_status.log
    python -m experiments.fit_space_time_shapes.run_setting --setting A --noise $n --run-date 2026-12-21 \
        --draws 0 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5 > '$OUT'/noise_$n/run_draws_0_to_5.log 2>&1
    echo "$(date -u +%FT%TZ) noise $n ended, exit code $?" >> '$OUT'/chain_status.log
done' < /dev/null > /dev/null 2>&1 &
# across the levels: each level's missing records, code errors and stale tables, then rules 7 to 12
python -m experiments.fit_space_time_shapes.noise_sweep --setting A --run-date 2026-12-21 --noise 0.05 0.1 0.3 0.6 1
```

- `--run-date 2026-12-21` names the folder of the truth data. It stays the same if the run goes past midnight.

**Outputs:**
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_A/`: `truth_data.json`; `noise_<level>/draw_<n>/<task>.json`; `noise_<level>/summary.json`; `noise_<level>/information_at_truth.json`; `noise_sweep.json`; `chain_status.log`; the run logs.
- **This folder:** the plan, the two check scripts and their outputs, `toy_noise_sweep.json`, then `results.md`, `tables.md` and `figures/`.
- **Figures:** the instructions' section 0.8 layout at 30% and at 100% (outlines at four times, error against time with bands over the draws), one animation at 30%, and one figure of error against noise for the judged rows.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **No model error**, an idealised scene, a known contrast, one body: as in activities 01 and 02.
- **The fixed settings come from the toy's model.** If a baseline's fixed damping is poor here at some level, the table looks better against it than it should. The truth-tuned rows are shown beside for that reason; they in turn favour the baselines.
- **The misfit rule for the term count** takes few terms when the noise is high. A "no gain" may be the rule's doing; the best count against the truth is reported beside it, and is not a result a user could get.
- **The table's start** is the fixed-penalty solve at mu = 1e4, at every level. In noise units that penalty is 400 times stronger at 100% than at 5%. The start's error is reported beside the table's.
- **Six noise draws** at each level, and the same noise pattern at every level: the levels are not independent samples.
- **Why**, if the project solver differs from the toy: the antennas are 3.2 radii away, the receiver is offset, the wavenumbers differ, and the field is the full wave. No control here separates these.
- **The added reading is linear and at the truth.**

## Who chose what

- **The user:** the idea and the task; the instructions, which fix setting A, body 1, the five noise levels, all methods and six draws per case.
- **The coordinator, on this plan (21 December):**
  - "The four-level chain may start without asking if its projection is at most 10 hours (the guide is 7; time is a design target, and the user asked for E1, E4, E2, E3 in that order); above 10, stop and ask. Same three-hour rule for the 30% level's draws 1-5 as before."
  - "No shortening: all methods at all five levels, as the instructions say, 16 workers."
  - "Keep the added reading for A."
  - On Codex's review: "accept all three and all notes; keep the toy's per-level fixed settings".
  - On Codex's results review of activity 02, after the go: "Use 1.9 times only as a scenario, also in plans 03 and 04 where they call it a cause." Wording in "Budget and run" only; no rule, setting or command changed.
- **The user's time limit, 21 December, 12:16 UTC, after the 30% level's draws 1 to 5 were started:** "aim to finish experiments in one hr, one and half hour at max". The coordinator: it covers E2 and E3, all fits ended by 13:45 UTC at the latest, aim 13:15.
  - **The coordinator's cuts for it:** the 30% level's draws 1 to 5 finish as started, with every row. "For 100%, 5%, 60% and 10% and for E3: run only what the plans' rules judge. Drop the truth-tuned grids and any row that is only shown beside. Keep 6 draws if it fits; if not, cut draws at 5% and 10% first (fewest at 10%). Say in each results.md which rows and draws were cut, and why." "No new Codex plan review for these cuts; Codex reviews the results."
  - **What a cut level runs** (8 tasks a draw, in place of 30): normal processing, each frame alone and frame after frame at the level's fixed setting, the fixed change penalty, and the Legendre table at 2 to 5 terms. Not run: the tuning grids of rows 2 to 4 and the cosine table. So rule 5 (against the tuned rows) and the flag of rule 6 cannot be read at a cut level.
  - **The coordinator's schedule (mine, accepted as it is):** 100% and 60% at six draws when the 30% level ends; 5% and 10% only if the rates measured at about 13:05 show that they end by 13:45.
  - **What this does to the rules:** rule 1 withholds a level with a missing task file or fewer than six draws, and rule 7 needs five complete levels. A cut level is therefore reported as a cut reading with its rows and draws named, and no statement about the whole sweep is made under rules 7 to 12 as written.
  - **How the cut runs are launched:** [`run_judged.py`](../../../../experiments/fit_space_time_shapes/run_judged.py), a new file that is not hashed. It calls the pinned driver's `run_task` for the judged tasks only. The nine hashed modules stay at `663b401c2`; the launcher's sha256 is written into each record. The coordinator approved this in place of a change to `run_setting.py`.
- **Codex (review):** the two readings per level and the flag; the order for missing and unusable results; tuned winners from candidates with a finite misfit and finite frame errors; the reading of the expectation in ascending noise order; the status kept per level of the chain.
- **The coordinator, earlier:** E2 as activity 03, "reusing the port"; plan first, Codex's review, then the go; the decisions of activities 01 and 02 that carry over (the scene, nodal Kress data with a doubling check, `modal_muller` for the fits, the toy's methods and slider, one fixed setting per method besides the tuned one, three wavenumbers, 16 CPU workers, no stop on time).
- **Mine:**
  - the fixed settings per noise level, from the ported methods on the toy's model (kept by Codex and the coordinator);
  - mu = 1e4 as the fixed penalty at every level;
  - 0.1 as the line for "each frame alone fails" (Codex: reasonable);
  - the smoke run at 30%, the 30% level first, then the order 100, 5, 60, 10%;
  - the added reading at five levels;
  - the figures at 30% and 100% and the figure of error against noise.

## Open questions

None. The three for the coordinator are answered (see "Who chose what"), and Codex's review answers the two put to it: the rules are its two readings, and the fixed settings stay per level.

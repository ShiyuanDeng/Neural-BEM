# Does the joint table gain anything on a fixed antenna array, and at what noise? (E2, setting A, noise sweep)

Planned 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), from the coordinator's [brief](../brief_investigator_fable.md) and its message of 21 December ("write the plan for activity 03 (E2, setting A, noise sweep 5, 10, 30, 60, 100%) for Codex's review, reusing the port"). **Not run. For review by `investigator-codex`; the coordinator gives the go.**

- **Sources.** The user's [experiment instructions](../source_experiment_instructions.md) (E2 and section 0) and [report](../source_report_space_time_fourier_shapes.md). Both were written by another agent: they are the specification and its claims, not checked facts.
- **Reused from activities [01](../01_test_the_moving_antenna_pair_on_the_project_solver/plan.md) and [02](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md), unchanged:** the scene code, the truth-data generator, the one-frame forward model, the port of the five methods, the scoring, the task runner and its recovery. This plan lists only what differs.
- **Ran before the go** (CPU only, no fit on the project solver): setting A's truth data, the [scene and one-frame check](check_setting_a.py) ([output](check_setting_a_output.txt)), and the [port check on the toy's own model](check_port_on_toy.py) with the toy's noise sweep ([output](check_port_on_toy_output.txt), [numbers](toy_noise_sweep.json)).
- **Order.** Activity 02 (E4) is running. The driver change of this plan is made only after E4's six-draw summary is committed.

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
- These are chosen before any fit of setting A on the project solver. They come from the toy's model, which is not the project's: they may still be poor here. The rows tuned against the truth are reported beside them, and a gain must hold against both (rule 3).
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

- **On the toy's model the table is never clearly ahead.** The Legendre table is level with the best baseline at 5 and 60%, about 10% ahead at 10% noise (0.0093 against 0.0104), and behind at 30% (0.021 against 0.018) and 100% (0.055 against 0.040).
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

**Rules at one level.** The instructions give an expectation for E2 and no pass rule; these are my reading, for Codex to check. A row's score in a draw is its unrounded mean error over the 24 frames.

1. **Withheld** while any expected task record is missing, a code error is left, a stale `no_start` is left (activity 02's "Recovery"), or the draws are not 0 to 5, each once. A smoke run alone gives no verdict.
2. **"Each frame alone fails":** its six-draw mean at the fixed setting is above 0.1 (the instructions' sense in E1). The same reading at its truth-tuned setting is given beside it.
3. **A gain:** the table has six usable scores, and in every draw its score is strictly below rows 2, 3 and 4, at their fixed settings **and** at their truth-tuned settings.
4. **No gain:** all of rows 2 to 5 have six usable scores, and the table's six-draw mean is at or above the lowest six-draw mean among rows 2, 3 and 4 at their fixed settings.
5. **Unclear:** anything else. That includes a table below the fixed rows and not below the tuned ones, a lower mean that does not hold in every draw, and an incomplete row.
6. **A row without a usable result in a draw** has no score there, as in activity 02's rule 5. Its mean is partial and is shown with its count.
7. **The size**, reported at every level whatever the outcome: the table's mean over the lowest mean of rows 2 to 4 (fixed, and tuned), and the number of draws in which the table is lower than each row.

**Across the levels:**

8. **The instructions' expectation holds** when all five levels have an outcome and (a) there is no gain at 5, 10 and 30%, and (b) at every level with a gain, "each frame alone" fails. If no level has a gain, (b) is empty and is reported as not tested.
9. **Otherwise** the report says which part differs and at which level. An unclear level is reported as unclear; it neither confirms nor breaks the expectation.
10. **Whether the array is worth pitching** is not a rule. The results give the levels with a gain and its size; the judgement is the user's.

**Reported beside, never judged:**
- rows 2 to 4 at their best setting against the truth (they enter rule 3 only as a bar the table must also clear);
- the cosine table;
- the Legendre table at its best term count against the truth, to show what the misfit rule costs;
- the table against its projected start, read after the term count is chosen;
- facing and far side for every row.

## The added reading at the truth (mine; say if it is not wanted here)

Activity 02's [reading](../02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md#the-added-reading-can-the-data-see-the-shape-at-all-mine), kept there by the coordinator "for the results only, never a fit input". Here it would give, at each level, the predicted error of each frame alone and the table's noise part and floor at each term count.

- **Use:** it says at what noise a frame alone is expected to lose the shape, and where the table's noise part falls below its floor. That is the linear picture behind questions 1 and 2.
- **Limits:** as in activity 02. It is local, at the truth, under a chosen prior. It decides no rule and no fit reads it.
- **Cost:** 24 linearizations at each level, about 30 s for the five.

## Checks before the fits

1. **Tests:** `python -m pytest -q experiments/fit_space_time_shapes`, rerun once the driver change below is in.
2. **Scene, truth data, one frame:** [done](check_setting_a_output.txt). The same 8 antennas in all 24 frames; modal Müller against the truth data 1.8e-14; the five noise levels exact; the port's sensitivity to the 34 coefficients against centred differences 1.3e-9.
3. **Port check on the toy's own model:** [done, passed](check_port_on_toy_output.txt). The ported methods run setting A at 30% as `verify_settings.py` and `verify_poly.py` do, seeds 0 to 5.
   - Against **the toy code as shipped, run here**: every per-frame error, tuned setting, n_t and misfit is equal (largest difference 0).
   - **The toy's saved results repeat here** (at most 3.7e-13), unlike setting D's two joint solves in activity 02.
4. **Smoke run, after the go:** draw 0 at 30%. Its records are kept as draw 0's results, and its task times give the first projection.

## Code changes before the smoke run

**Not made yet.** [`run_setting.py`](../../../../experiments/fit_space_time_shapes/run_setting.py) is one of the nine hashed modules, and activity 02's run reads it from disk when each task ends. It is edited only after E4's six-draw summary is committed.

1. **`run_setting.py`: the summary for setting A.**
   - The fixed settings of the table above, per noise level. Settings B and D keep theirs.
   - The per-level reading of rules 1 to 7 as setting A's verdict. B keeps E1's rule and D keeps E4's.
2. **How a method is fitted does not change:** `fit`, `problem`, `run_task`, `launch`, the task list and the recovery stay as they are. Nothing under `solvers/` changes.
3. **New, not a hashed module:** `noise_sweep.py`. It reads the five summaries, applies rules 8 and 9, and prints the table across the levels. No solve. `tabulate.py` and `figures.py` get setting A's rows and a figure of error against noise.
4. **Unchanged, with activity 01's hashes:** `scene.py`, `frame_forward.py`, `project_model.py`, `methods.py`, `toy_slider.py`, `scoring.py`, `truth_data.py`, `parallel.py`.

**Tests to add** (stand-in model and hand-written records):
- a gain needs every draw strictly below every fixed and tuned row; one draw equal to a row is unclear;
- no gain when the table's mean equals the best fixed row's mean;
- below the fixed rows and not below the tuned ones is unclear;
- a missing or refused row: partial mean with its count, unclear, never a gain or "no gain";
- withheld: a code error, a missing record, a stale `no_start`, the smoke run alone, a draw given twice;
- each level reads its own fixed settings; a level without fixed settings is refused by name;
- across levels: the expectation holds, fails in part (a), fails in part (b), is not tested in part (b), and stays open with an unclear level.

**Checks before pinning**, as in activity 02:
1. E4's six-draw `summary.json` is committed first.
2. **Replay:** with the new code, the summaries of settings B and D are rebuilt in memory, writing disabled, and compared recursively with the committed files: every key must have the same value.
3. **Hashes:** the eight unchanged modules have the hashes in activity 01's records; the diff of `run_setting.py` is given with the commit.
4. All tests of the folder pass.

The commit with these changes is the one to pin.

## Budget and run

One **evaluation** is one frame's forward solve and sensitivity at 3 wavenumbers. Setting A has 24 frames and 30 tasks per draw, like setting D, and five levels of six draws: **30 draws, 900 tasks**.

**Measured:**

| | Value |
|---|---|
| One evaluation of a setting-A frame, one thread, few cores busy | 0.20 s ([check](check_setting_a_output.txt), part 5); setting B's was 0.17 s |
| Setting B, activity 01: seconds per solve, 7 cores busy | 0.236 |
| Setting B, activity 01: seconds per solve, 14 cores busy | 0.378 (1.6 times more) |
| Setting B: solves per draw | 47,000 to 57,000 for 48 frames, 19% of its step limit |

- The machine has 8 fast and 16 slower cores. My reading of the 1.6: with 16 workers, half of them run on the slower cores. It was not tested.

**Estimate, a guide only.** If a draw of setting A takes half of setting B's solves (half the frames) and a solve costs 0.20/0.17 of B's:

| | Per draw | 30 draws |
|---|---|---|
| Solves | about 28,000 | about 840,000 |
| CPU hours at 0.44 s a solve (14 cores busy) | 3.4 | about 100 |
| Elapsed on 16 workers, 14 busy on average | | **about 7 hours** |

- **This can be wrong in both directions.** The solves per draw are not known for setting A. A fit with much data may need fewer steps; a fit at 100% noise may wander, as setting D's joint solves do.
- **At the step limits** (activity 02's count for 24 frames): 142,448 evaluations per draw, 17 CPU hours at 0.44 s, 37 hours elapsed for the 30 draws. A scenario, not a bound.
- **E4's measured numbers** (same frame count, 16 workers) will be put here once its run ends, before the go.

**The run, in steps:**

1. **Smoke run:** draw 0 at 30%, the toy's level. `--project 5` replays its task times for the other five draws of the level.
2. **The rest of the 30% level:** draws 1 to 5, started without asking if that projection is at most three hours. This gives the first complete answer, at the toy's own level, and a measured time for one level with 16 workers busy.
3. **The other four levels,** six draws each, one after another in one detached chain, in the order 100, 5, 60, 10%: the two ends first, so that the shape of the answer is in early.
   - Projection: four times the measured time of the 30% level. A level's cost may depend on its noise; the projection is a guide.
   - **The limit for starting the chain without asking is the coordinator's to set** (open question 1). Without an answer: three hours, as before; above it I stop and ask.
4. **No stop on time.** No run is cut by a time limit. A record that exists is never rerun.

- **Workers, memory, GPU:** 16 worker processes, one thread each; the guard starts no task with less than 8 GB free (a process holds about 0.6 GB in activity 02's run); **no GPU**.
- **Ways to shorten it, for the coordinator to choose** (open question 2). None is my default:
  - cosine tables at 30% only, where the toy has a number. In activity 01 the cosine fits were 29% of a draw's task time.
  - 20 workers instead of 16. Memory allows it; the gain on the slower cores is not measured.

```bash
# EMNerf environment, repository root
export PYTHONPATH=solvers:.
A=docs/iterations/assess_space_time_fourier_shapes/03_sweep_the_noise_on_the_fixed_antenna_array
# done before the go
python -m experiments.fit_space_time_shapes.truth_data --setting A --run-date 2026-12-21 --workers 4
python $A/check_setting_a.py
(cd <scratch copy of toy-checks> && python -I $A/check_port_on_toy.py . <toy-checks/results with the saved JSON>)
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
# the other four levels, one after another
setsid nohup bash -c 'for n in 1 0.05 0.6 0.1; do python -m experiments.fit_space_time_shapes.run_setting --setting A --noise $n \
    --run-date 2026-12-21 --draws 0 1 2 3 4 5 --workers 16 --summarise 0 1 2 3 4 5 > '$OUT'/noise_$n/run_draws_0_to_5.log 2>&1; done' < /dev/null > /dev/null 2>&1 &
# across the levels
python -m experiments.fit_space_time_shapes.noise_sweep --setting A --run-date 2026-12-21 --noise 0.05 0.1 0.3 0.6 1
```

- `--run-date 2026-12-21` names the folder of the truth data. It stays the same if the run goes past midnight.

**Outputs:**
- **Raw records:** `results/bem/space_time_shapes/2026-12-21/setting_A/`: `truth_data.json`; `noise_<level>/draw_<n>/<task>.json`; `noise_<level>/summary.json`; `noise_<level>/information_at_truth.json`; `noise_sweep.json`; logs.
- **This folder:** the plan, the two check scripts and their outputs, `toy_noise_sweep.json`, then `results.md`, `tables.md` and `figures/`.
- **Figures:** the instructions' section 0.8 layout at 30% and at 100% (outlines at four times, error against time with bands over the draws), one animation at 30%, and one figure of error against noise for the judged rows.
- Code, records and results are committed and pushed by path, failed runs included.

## What this cannot show

- **No model error**, an idealised scene, a known contrast, one body: as in activities 01 and 02.
- **The fixed settings come from the toy's model.** If a baseline's fixed damping is poor here at some level, the table looks better against it than it should. That is why a gain must also hold against the truth-tuned rows, which in turn favours the baselines.
- **The misfit rule for the term count** takes few terms when the noise is high. A "no gain" may be the rule's doing; the best count against the truth is reported beside it, and is not a result a user could get.
- **The table's start** is the fixed-penalty solve at mu = 1e4, at every level. In noise units that penalty is 400 times stronger at 100% than at 5%. The start's error is reported beside the table's.
- **Six noise draws** at each level, and the same noise pattern at every level: the levels are not independent samples.
- **Why**, if the project solver differs from the toy: the antennas are 3.2 radii away, the receiver is offset, the wavenumbers differ, and the field is the full wave. No control here separates these.
- **The added reading is linear and at the truth.**

## Who chose what

- **The user:** the idea and the task; the instructions, which fix setting A, body 1, the five noise levels, all methods and six draws per case.
- **The coordinator:** E2 as activity 03, "reusing the port"; plan first, Codex's review, then the go; the decisions of activities 01 and 02 that carry over (the scene, nodal Kress data with a doubling check, `modal_muller` for the fits, the toy's methods and slider, one fixed setting per method besides the tuned one, three wavenumbers, 16 CPU workers, no stop on time).
- **Mine, for review:**
  - the fixed settings per noise level, from the ported methods on the toy's model;
  - mu = 1e4 as the fixed penalty at every level;
  - rules 1 to 10: what counts as a gain, as no gain and as "fails";
  - the smoke run at 30%, the 30% level first, then the order 100, 5, 60, 10%;
  - the added reading at five levels;
  - the figures at 30% and 100% and the figure of error against noise.

## Open questions

For the coordinator:
1. **The time.** The guide is about 7 hours for the whole sweep. What limit lets the four-level chain start without asking? Without an answer: three hours, then I stop and ask.
2. **Shorten it?** All methods at all five levels, as instructed, is my default. The two options under "Budget and run" are yours to take.
3. **The added reading** for setting A: keep it, as in activity 02?

For Codex:
4. **Rules 3 to 5.** Is "below the fixed and the tuned rows in every draw" the right bar for a gain, and "at or above the best fixed row's mean" the right one for no gain?
5. **The fixed settings per level** from the toy's model: sound, or one setting for all levels?

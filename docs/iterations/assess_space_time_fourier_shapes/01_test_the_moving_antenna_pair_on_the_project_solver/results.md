# Results: the moving antenna pair on the project solver (activity 01, E1)

Run 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), after the coordinator's go at `PINNED_COMMIT=5cd3bd271`. [Plan](plan.md) · [all tables](tables.md) · [figure](figures/case_B.png) · [animation](figures/setting_B.gif)

**Reviewed with fixes.** `investigator-codex` checked these results ([review](review_results_codex.md), commit `24829014d`): the E1 pass stands, all 8,640 scores, both figures and the summaries reproduce, and no fit is repeated. The coordinator accepted its four must-fix items and its notes. The changes are wording and labels only; no measurement changed.

## The review and what changed

**Must fix**
1. **CPU time against task wall time.** Resolved in "Cost": the sum of the tasks' seconds (31.10 h) is no longer called CPU hours (30.84 h). Draws 1 to 5 took 39.27% longer than projected; against the actual time the projection was 28.20% low.
2. **The failure account.** Resolved in "Failures and refusals": 130 of the 524 refusals are in "each frame alone", where a refusal ends the frame's fixed steps; the 394 in the change penalty have no record of an accepted step after each. The fit without a finite misfit is labelled in its grid cell and its row mean.
3. **Empty sides.** Resolved in "Measurements" and in [tables.md](tables.md): the zero count holds for the nine reported rows; the five grid records with an empty side are named.
4. **Causes of the errors.** Resolved in "Against the instructions and the toy" and in conclusions 5 and 6: the "less than half" share put down to the body's movement is removed; the far side dominates, and the facing value is near the sampling baseline.

**Notes**
- **Wording:** "about 0.002" for the gap between fixed and tuned settings; the single-draw ratios (20.14% to 33.60%) beside the 27%; the 0.001 and 0.013 differences are of six-draw row means; the 0.006 reference is one representation, not shown to be the best.
- **The toy's order:** the five methods keep it; the cosine table and the change penalty swap places (now said in the comparison).
- **Run time:** each table family needs the same start once, and the selected fit is inside the total over its term counts.
- **Figures:** redrawn from the same records with two labels moved: the pass labels of the figure are above the curves, clear of the floor's caption, and the animation's error label is below the outlines. The curves are unchanged.

## Answer

1. **E1 passes.** Six-draw mean boundary error: joint table (Legendre in time) **0.0186**, normal processing **0.0680**. The ratio of the two means is 0.27 (limit 0.5) and the table is under 0.025. No draw was flagged. Draw by draw the ratio is 0.20 to 0.34, and every draw passes alone.
2. **The ranking of the five methods is the toy's.** Table 0.019, change penalty 0.030, frame after frame 0.051, normal processing 0.068, each frame alone 0.203. The table is lower than every other row in 6 of 6 draws.
3. **Two rows land above the instructions' expected range:** normal processing (0.068 against 0.04 to 0.06) and the change penalty (0.030 against 0.015 to 0.025). The table is inside its range.
4. **The far side dominates the table's error:** far side 0.026, facing side 0.007. The facing value is near the sampling baseline (in Codex's check the truth against itself scores 0.0059 facing and 0.0063 far), so some facing error may remain.

![Setting B: outlines at four times and error against time](figures/case_B.png)

## What ran

- **Scene:** setting B of the [instructions](../source_experiment_instructions.md): 48 frames, one antenna pair at 12 positions, 4 passes, body 1, 5% noise, wavenumbers k a = 1.5, 3.0, 4.5. An exception to TG-002, as the plan records.
- **Model:** `modal_muller` on the CPU for every fit. Truth data from the nodal Kress solver (N512 against N1024: 5.9e-15).
- **Methods:** the five of the plan, 30 tasks per draw, noise draws 0 to 5. One centred start circle. No grid search over starts.
- **Draw 0 (smoke run):** 05:21:43Z to 05:54:27Z, 1,964 s, 16 workers. Log: [run_draw_0.log](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/run_draw_0.log).
- **Projection for draws 1 to 5:** 4,997 s (1.39 h), under the plan's three hours, so they were started without asking.
- **Draws 1 to 5:** 05:54:50Z to 07:50:49Z, 6,959 s (1.93 h), 16 workers, detached. Log: [run_draws_1_to_5.log](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/run_draws_1_to_5.log).
- **Commands:** the plan's two `run_setting` commands, unchanged.
- **Code state:** every record hashes the nine modules when its task ends. The hashes are equal over all 180 records, and `solvers_changed` is false in all.
  - The records carry heads `4a154f2d1` (draw 0) and `b5039908c` (draws 1 to 5). Other agents committed notes in between.
  - `git diff 5cd3bd271 b5039908c` is empty for `solvers/` and the nine modules.
- **GPU:** not used.

## Measurements

Boundary error in units of the body radius a, mean over the 48 frames. Six-draw mean, with the lowest and highest draw. The E1 score is the toy's `bdry_err`; its floor is about 0.006.

| Method | Setting | E1 score | Facing side | Far side | Misfit/noise | Numbers stored | Seconds |
|---|---|---|---|---|---|---|---|
| Normal processing | one shape per pass | 0.068 (0.065 to 0.073) | 0.058 | 0.076 | 2.37 | 68 | 101 |
| Each frame alone | fixed lam 1, 4 steps | 0.203 (0.202 to 0.204) | 0.177 | 0.227 | 1.88 | 816 | 146 |
| Frame after frame | fixed lam 0.1, 2 steps | 0.051 (0.046 to 0.056) | 0.038 | 0.062 | 0.37 | 816 | 142 |
| Change penalty | fixed mu 1e4 | 0.030 (0.024 to 0.033) | 0.024 | 0.035 | 0.32 | 816 | 975 |
| **Joint table, Legendre** | 3 terms by the misfit rule | **0.019 (0.014 to 0.023)** | 0.007 | 0.026 | 0.87 | 51 | 670 (its start beside: 975) |
| Joint table, cosines | 4 terms by the misfit rule | 0.031 (0.023 to 0.035) | 0.015 | 0.041 | 0.98 | 68 | 1,133 (its start beside: 975) |

Seconds are task wall seconds, six-draw means, with 16 workers on 24 threads (column added on 21 December at the user's request, from the saved summary; no number above changed). A table's fit starts from the fixed change-penalty fit, so that fit's seconds stand beside. The seconds are for the chosen term count; every count tried took 4,055 s (Legendre) and 5,364 s (cosines) a draw. More under "Cost".

Beside these, methods 2 to 4 at their best setting against the truth, chosen within each draw:

| Method | Best against the truth | Fixed | Best settings chosen |
|---|---|---|---|
| Each frame alone | 0.203 | 0.203 | lam 1, 4 steps in 5 draws; lam 0.01, 4 steps in 1 |
| Frame after frame | 0.050 | 0.051 | lam 0.1 with 2 steps in 3 draws, 4 steps in 3 |
| Change penalty | 0.028 | 0.030 | mu 1e4 in 3 draws, 1e5 in 3 |

- The fixed settings, chosen before any fit here, sit within about 0.002 of the tuned ones (the largest gap is 0.00201, for the change penalty).
- The score without the sampling floor differs from the E1 score by at most 0.001 in every row's six-draw mean ([tables](tables.md)).
- The toy's one-way sides agree with the two-sided ones to 0.013 in the six-draw row means.
- **Empty sides:** none in the nine rows reported here. In the tuning grids, five frame records have a side with no point of the fitted curve (frames count from 0):
  - "each frame alone" at lam 0.1 with 2 steps has no far side at frame 45 in draws 1, 2, 3 and 5;
  - the change penalty at mu 100 has no facing side at frame 47 in draw 2.
  - Their side scores are missing there, as recorded. None is a judged row.

### Each draw

| Method | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| Normal processing | 0.0727 | 0.0699 | 0.0668 | 0.0680 | 0.0652 | 0.0656 |
| Each frame alone, fixed | 0.2031 | 0.2027 | 0.2038 | 0.2025 | 0.2031 | 0.2032 |
| Frame after frame, fixed | 0.0551 | 0.0508 | 0.0564 | 0.0519 | 0.0459 | 0.0468 |
| Change penalty, fixed | 0.0319 | 0.0295 | 0.0332 | 0.0302 | 0.0318 | 0.0243 |
| Joint table, Legendre | 0.0196 | 0.0141 | 0.0215 | 0.0228 | 0.0152 | 0.0182 |
| Joint table, cosines | 0.0353 | 0.0335 | 0.0296 | 0.0350 | 0.0229 | 0.0287 |

### The rules of the plan

- **Rule 1 (pass):** met. Table 0.018563, normal processing 0.068030, ratio 0.2729. Both limits hold with room. Every draw has a usable table and a static result.
  - The 27% is the ratio of the six-draw means. The six paired draws also pass one by one; their ratios are 20.14% to 33.60%.
- **Rule 3 (paired draws)** and **rule 4 (fair comparison):** the Legendre table against each row, six-draw means.

| Against | Its mean | Table / it | Table lower in |
|---|---|---|---|
| Normal processing | 0.0680 | 0.27 | 6 of 6 |
| Each frame alone, fixed | 0.2031 | 0.09 | 6 of 6 |
| Each frame alone, best against the truth | 0.2028 | 0.09 | 6 of 6 |
| Frame after frame, fixed | 0.0511 | 0.36 | 6 of 6 |
| Frame after frame, best against the truth | 0.0497 | 0.37 | 6 of 6 |
| Change penalty, fixed | 0.0301 | 0.62 | 6 of 6 |
| Change penalty, best against the truth | 0.0281 | 0.66 | 6 of 6 |
| Joint table, cosines | 0.0308 | 0.60 | 6 of 6 |

- **Rule 5:** only "each frame alone" fails in the instructions' sense (above 0.1).

### The term count

- **Legendre:** 3 terms chosen in all six draws, none by the fallback. Misfit/noise: 2.9 to 5.7 with 2 terms, 0.76 to 0.95 with 3.
- **Cosines:** 4 terms in all six draws (misfit/noise 0.92 to 1.07).
- **In every draw the chosen count is also the one with the lowest error**, for both sets of time functions. The rule sees only the misfit.
- More terms fit the data better and score worse: Legendre with 5 terms has misfit 0.67 to 0.78 and error 0.029 to 0.043.

### The table against its start

The start is the fixed-penalty solve projected on the time functions. Its error is read after the count is chosen.

| | Change penalty (mu 1e4) | Projected start | Table |
|---|---|---|---|
| Legendre, 3 terms | 0.0301 | 0.0256 | 0.0186 |
| Cosines, 4 terms | 0.0301 | 0.0284 | 0.0308 |

- The Legendre table ends lower than its start in 6 of 6 draws. The projection alone takes the error from 0.030 to 0.026; the fit takes it to 0.019.
- **The cosine table ends higher than its start in 4 of 6 draws.** It reaches the noise level (misfit 0.98) with a worse shape. The cosine set is the comparison only.
- The curves rebuilt from the table's time fit score the same as the returned curves (0.0185 against 0.0186).

### By pass

Mean over the six draws and the 12 frames of each pass.

| Method | pass 1 | pass 2 | pass 3 | pass 4 |
|---|---|---|---|---|
| Normal processing | 0.060 | 0.055 | 0.061 | 0.096 |
| Frame after frame, fixed | 0.052 | 0.051 | 0.052 | 0.049 |
| Change penalty, fixed | 0.033 | 0.024 | 0.025 | 0.038 |
| Joint table, Legendre | 0.020 | 0.016 | 0.018 | 0.021 |

- Normal processing is worst in the last pass. In draw 0 its shape there has a lobe on the far side that the body does not have (figure, t = 0.99).
- The change penalty and the table are worst at the two ends of the window, where a frame has neighbours on one side only.

## Against the instructions and the toy

| Method | Instructions expect | Toy (saved, four wavenumbers) | Here |
|---|---|---|---|
| Normal processing | 0.04 to 0.06 | 0.046 | **0.068** |
| Each frame alone | above 0.1 | 0.173 | 0.203 |
| Frame after frame | | 0.029 | 0.051 |
| Change penalty | 0.015 to 0.025 | 0.018 | **0.030** |
| Joint table, Legendre | 0.010 to 0.020 | 0.011 | 0.019 |
| Joint table, cosines | | 0.018 | 0.031 |
| Table / normal processing | at most 0.5 | 0.24 | 0.27 |

- Every row is higher here than in the toy, by a factor of 1.2 to 1.8. The order of the five methods and the table's share of normal processing's error are the same.
  - The toy's rows for methods 2 to 4 are tuned against the truth; the rows here are the fixed settings (the tuned ones differ by about 0.002 at most).
  - The cosine table changes place: in the toy's saved results it is just ahead of the tuned change penalty; here the penalty is ahead (0.028 tuned, 0.030 fixed, against 0.031).
- **Normal processing is above the expected range.** The instructions say its error "is set by how far the body moves within a pass".
  - One true shape for each pass, taken at the middle of the pass, scores **0.030** ([script](reference_scores.py), [output](reference_scores_output.txt)). Normal processing scores 0.068, with misfit/noise 2.4.
  - So a better static curve exists for each pass. The reference cannot split the fitted error between the body's movement, the noise and the inversion.
  - The reference is a guide, not a bound: only true shapes of the body were tried.
- Other guides from the same script: the start circle 0.237, the best circle of each frame 0.150, the band-8 arclength fit of each truth 0.006.
  - That fit is one representation with 17 coefficients. It is not shown to be the best they can do.
  - "Each frame alone" at 0.203 is between the start circle and the best circle: it barely leaves the start.
- The data here are not the toy's (three wavenumbers, full-wave fields with a receiver offset). A different number from the toy's is not by itself a fault.

## Cost

| | Draw 0 | Draws 1 to 5 | All |
|---|---|---|---|
| Elapsed in the two logs, 16 workers | 1,964 s | 6,959 s | 8,923 s (2.48 h) |
| Sum of the tasks' wall hours | 3.73 | 27.37 | 31.10 |
| CPU hours | 3.73 | 27.11 | 30.84 |
| Solves | 56,887 | 260,371 | 317,258 |
| Task wall seconds per solve | 0.236 | 0.378 | 0.353 |
| CPU seconds per solve | 0.236 | 0.375 | 0.350 |
| Busy cores on average (CPU time over elapsed time) | 6.84 | 14.03 | |

- **Draws 1 to 5 took 39.27% longer than projected:** 4,997 s projected, 6,959 s measured. Against the actual time the projection was 28.20% low.
  - The solves per draw were as in draw 0 (47,000 to 57,000). The task wall time per solve rose from 0.236 s to 0.378 s (0.33 to 0.41 s by draw).
  - The CPU time per solve rose with it (0.236 to 0.375 s), so a solve cost more computing with 14 cores busy than with 7; the tasks were not waiting. Sixteen workers were available.
  - The machine was also shared: light check jobs of mine ran alongside. The cause was not tested.
  - **For activity 02:** a projection from a single draw should be read with this factor of 1.4, and with 0.378 s a solve at 14 busy cores, in mind.
- **Against the hard limit:** about 53,000 solves per draw, against the plan's limit of 285,000 evaluations.
- **Run time per method** (task wall seconds, one thread each; six-draw mean; [tables](tables.md)):

| Method | The judged setting alone | With its tuning or its other term counts |
|---|---|---|
| Normal processing | 101 | |
| Each frame alone | 146 | 985 (grid of 8) |
| Frame after frame | 142 | 1,499 (grid of 8) |
| Change penalty | 975 | 6,658 (grid of 4) |
| Joint table, Legendre | 670, after its start of 975 | 4,055 (four term counts), after the start |
| Joint table, cosines | 1,133, after the same start | 5,364 (five term counts), after the start |

- Both table families use the same 975 s start, needed once. The selected fit is one of the term counts in the total beside it.

## Failures and refusals

- **No task failed.** 180 records, all `ok`: no `error`, no `start_refused`, no `no_start`, nothing missing.
  - So no table was left without a start. This is the check of 01's records that Codex's review of plan 02 asked for (must-fix 2).
- **Refused evaluations: 524.** By reason: 437 "curve self-intersects", 85 "must be counterclockwise", 2 "Graf expansion requires every source and receiver outside the coefficient bounding circle".
  - **130 in "each frame alone"**, at lam 0.01 and 0.1 (39, 43, 25 and 23 over the four grid settings). Its steps are fixed: a refusal ends that frame's steps of the stage, and no shorter step is tried.
  - **394 in the change penalty** (277 at mu 100, 107 at mu 1e3, 10 at mu 1e4), in the trial steps of its damping and restore loops. A refused trial counts as a rejected step. The records do not say whether an accepted step followed each one.
  - None in normal processing, frame after frame or the tables.
- **One result without a finite misfit:** draw 2, each frame alone, lam 0.01 with 4 steps. One frame's final curve could not be evaluated, so its misfit is infinite. Its error is finite: 0.2096 (one frame up to 0.83).
  - The choice against the truth reads errors only, so it did consider this fit. It lost to 0.2038 (lam 1, 4 steps) either way.
  - [tables.md](tables.md) shows the cell with a label and leaves it out of the row's mean, which is over five draws. It is not a judged row.
- **One fit that ran away:** draw 4, frame after frame, lam 0.01 with 4 steps: 0.369. In the tuning grid only.

## Conclusions

1. On the project solver the joint table recovers the moving body from one moving antenna pair at 5% noise: 0.019 of the radius, 27% of normal processing's error, in all six noise draws.
2. The table also beats the change penalty at its fixed and at its truth-tuned weight (ratio 0.62 and 0.66, 6 of 6 draws), with 51 stored numbers against 816.
3. The misfit rule chose 3 Legendre terms every time, and that count was also the best one. No truth was needed to pick it.
4. Legendre time functions are better than cosines here (0.019 against 0.031). The cosine fit moved away from a better start in 4 of 6 draws.
5. Normal processing and the change penalty are worse than the instructions expected. A better static curve exists for each pass (0.030 against 0.068); how the error splits between the body's movement, the noise and the inversion was not measured.
6. The far side dominates the table's error (0.026 against 0.007 facing, which is near the sampling baseline). That fits a view from one line of antennas above the body; it was not tested further.

## What this does not show

The plan's [limits](plan.md#what-this-cannot-show) stand. In short:

- No model error: the data and the fit's model agree to rounding. Noise is the only data error.
- One body, one noise level, one start circle, six noise draws. Whole space, lossless, known contrast, two dimensions.
- The table starts from a change-penalty solve, so its cost includes one.
- The toy's slider was used, not the project's own pin and restore.
- The ranges in the tables are lowest to highest draw, not confidence intervals.

## Evidence

- **Records:** [`results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/`](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/): `draw_<n>/<task>.json` (curves of every frame, every per-frame reading, counts, seconds, code hashes), [`summary.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/summary.json), the two logs.
- **Truth data:** [`truth_data.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/truth_data.json).
- **Tables:** [tables.md](tables.md), printed by [`tabulate.py`](../../../../experiments/fit_space_time_shapes/tabulate.py) from the records. It holds every term count tried, the tuning grids, the one-way sides and the time of every task.
- **Figures:** [case_B.png](figures/case_B.png) and [setting_B.gif](figures/setting_B.gif), drawn by [`figures.py`](../../../../experiments/fit_space_time_shapes/figures.py) from the records. Outlines are noise draw 0; lines are six-draw means; bands are lowest to highest draw.
- **Review:** Codex's [results review](review_results_codex.md), with its independent scoring of all 180 records.
- **Reference scores:** [reference_scores.py](reference_scores.py), [output](reference_scores_output.txt). Truth only, no solver.
- **Checks before the run:** in the [plan](plan.md#checks-before-the-fits), with their scripts and outputs in this folder.
- **Driver and port:** [`run_setting.py`](../../../../experiments/fit_space_time_shapes/run_setting.py), [`methods.py`](../../../../experiments/fit_space_time_shapes/methods.py), [`project_model.py`](../../../../experiments/fit_space_time_shapes/project_model.py).

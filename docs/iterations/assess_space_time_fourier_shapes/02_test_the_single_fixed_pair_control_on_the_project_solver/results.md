# Results: the single fixed antenna pair on the project solver (activity 02, E4, the control)

Run 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1), after the coordinator's go at `PINNED_COMMIT=bb518c546`. [Plan](plan.md) · [all tables](tables.md) · [figure](figures/case_D.png) · [animation](figures/setting_D.gif)

**Not yet reviewed.** `investigator-codex` reviews results after they are committed.

## Answer

1. **The control holds.** All five judged rows have six usable scores, and every six-draw mean is above 0.1 of the body radius. No single draw of any judged row is below 0.1. No flag, no fault.
   - Normal processing **0.190**, each frame alone **0.178**, frame after frame **0.167**, change penalty **0.615**, joint table (Legendre in time) **0.595**.
2. **The rows beside do not qualify it.** Tuned against the truth: each frame alone 0.174, frame after frame 0.165, change penalty 0.359. The cosine table: 0.590, the same within the toy's 2 to 4 terms.
   - The lowest score among all 180 records, tuning grids and every term count included, is 0.151.
3. **The table against its start:** it ended worse than its projected start in 3 of 6 draws (draws 1, 2 and 3). Six-draw means: start 0.615, table 0.595. Neither direction holds.
4. **Both joint methods end worse than not fitting at all.** The unchanged start circle scores 0.237. The change penalty and both tables end above it in 6 of 6 draws, at every setting and term count tried.
5. **The frame-wise fits find the size of the body and how it grows, not where it is or its shape.** This is a description of the saved curves, not a cause.

![Setting D: outlines at four times and error against time](figures/case_D.png)

In the figure, "a perfect fit scores 0.006" is the score of the band-8 arclength fit of each truth. It is one representation, not shown to be the best.

## What ran

- **Scene:** setting D of the [instructions](../source_experiment_instructions.md): 24 frames, one antenna pair fixed straight above the body (transmitter at 3.2 radii, receiver 0.3 beside it), body 1 grows, nothing moves, 5% noise, wavenumbers k a = 1.5, 3.0, 4.5. An exception to TG-002, as the plan records.
- **Data per frame:** 1 trace at 3 wavenumbers, 3 complex numbers, against 13 normal-move amplitudes.
- **Model:** `modal_muller` on the CPU for every fit. Truth data from the nodal Kress solver.
- **Methods:** the five of the plan, 30 tasks per draw, noise draws 0 to 5. One centred start circle. No grid search over starts.
- **Fixed settings**, chosen before any fit here: each frame alone lam 0.1 with 4 steps; frame after frame lam 0.1 with 4 steps; change penalty mu 1e4.
- **Draw 0 (smoke run):** 07:59:59Z to 08:43:47Z, 2,628 s, 16 workers. Log: [run_draw_0.log](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/run_draw_0.log).
- **Projection for draws 1 to 5:** 5,862 s (1.63 h), under the plan's three hours, so they were started without asking.
- **Draws 1 to 5:** 08:44:06Z to 11:48:48Z, **11,082 s (3.08 h)**, 16 workers, detached. Log: [run_draws_1_to_5.log](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/run_draws_1_to_5.log).
  - That is 89% longer than projected, and just above the three hours of the plan's pause rule. See "Cost".
- **Commands:** the plan's two `run_setting` commands, unchanged. No run was stopped or restarted. No record was rerun.
- **Code state:** every record hashes the nine modules when its task ends. The hashes are equal over all 180 records, and `solvers_changed` is false in all.
  - The records carry 17 heads, from `24829014d` to `9205da5e1`: other agents and I committed notes, plans and reviews while the fits ran.
  - `git diff bb518c546 <head>` is empty for `solvers/` and the nine modules, for each of the 17 heads.
- **The added reading** (no fit) ran before the smoke run, for settings D and B.
- **GPU:** not used.

## Measurements

Boundary error in units of the body radius a, mean over the 24 frames. Six-draw mean, with the lowest and highest draw. The E1 score is the toy's `bdry_err`.

| Row | Setting | E1 score | Facing side | Far side | Misfit/noise | Numbers stored |
|---|---|---|---|---|---|---|
| Normal processing | one shape for the window | 0.190 (0.188 to 0.191) | 0.187 | 0.191 | 193 | 17 |
| Each frame alone | fixed lam 0.1, 4 steps | 0.178 (0.177 to 0.179) | 0.115 | 0.226 | 0.26 | 408 |
| Frame after frame | fixed lam 0.1, 4 steps | 0.167 (0.159 to 0.172) | 0.114 | 0.208 | 0.28 | 408 |
| Change penalty | fixed mu 1e4 | 0.615 (0.520 to 0.796) | 0.528 | 0.657 | 0.21 | 408 |
| Joint table, Legendre | 2 terms in 5 draws, 3 in 1 | 0.595 (0.423 to 0.813) | 0.503 | 0.622 | 0.78 | 34 or 51 |

Beside these, never judged:

| Row | E1 score | Facing side | Far side | Misfit/noise | Settings chosen |
|---|---|---|---|---|---|
| Each frame alone, best against the truth | 0.174 (0.170 to 0.178) | 0.111 | 0.222 | 0.13 | lam 0.01, 4 steps in 5 draws; lam 0.1, 4 steps in 1 |
| Frame after frame, best against the truth | 0.165 (0.151 to 0.172) | 0.112 | 0.206 | 0.23 | lam 0.1, 4 steps in 4 draws; lam 0.01 in 2 |
| Change penalty, best against the truth | 0.359 (0.263 to 0.473) | 0.249 | 0.414 | 0.04 | mu 100 in 4 draws; 1000 in 2 |
| Joint table, cosines | 0.590 (0.373 to 0.822) | 0.545 | 0.606 | 0.85 | 3 terms in 3 draws; 2 in 2; 4 in 1 |
| Joint table, cosines, within the toy's 2 to 4 terms | 0.590 (0.373 to 0.822) | 0.545 | 0.606 | 0.85 | the same choices |

- **Misfits.** Normal processing cannot fit a growing body with one shape: its misfit is 193 times the noise. Every other row's six-draw mean is below the noise level. The change penalty fits five times below it (0.21) and ends far from the truth.
- **By frame.** Normal processing is best at mid-window (0.147 at frame 12) and worst at the two ends (0.257 and 0.254).
  - Each frame alone goes from 0.203 at the first frame to 0.165; frame after frame from 0.188 to 0.156; the change penalty from 0.654 to 0.584.
- The score without the sampling floor equals the E1 score to 0.001 in every row's six-draw mean ([tables](tables.md)).
- **Empty sides:** none in the ten rows reported here. In the tuning grids, one record has no far side in all 24 frames: frame after frame at lam 0.01 with 2 steps, draw 3. See "Failures and refusals".

### Each draw

| Row | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| Normal processing | 0.1905 | 0.1890 | 0.1908 | 0.1897 | 0.1883 | 0.1894 |
| Each frame alone, fixed | 0.1785 | 0.1765 | 0.1789 | 0.1777 | 0.1767 | 0.1779 |
| Frame after frame, fixed | 0.1593 | 0.1625 | 0.1699 | 0.1719 | 0.1655 | 0.1708 |
| Change penalty, fixed | 0.6132 | 0.7960 | 0.5786 | 0.5308 | 0.6542 | 0.5195 |
| Joint table, Legendre | 0.5403 | 0.8126 | 0.6628 | 0.6531 | 0.4764 | 0.4227 |
| Each frame alone, best against the truth | 0.1737 | 0.1697 | 0.1753 | 0.1777 | 0.1735 | 0.1744 |
| Frame after frame, best against the truth | 0.1515 | 0.1625 | 0.1699 | 0.1719 | 0.1617 | 0.1708 |
| Change penalty, best against the truth | 0.4730 | 0.2631 | 0.3122 | 0.4409 | 0.3597 | 0.3053 |
| Joint table, cosines | 0.5178 | 0.8216 | 0.5912 | 0.5117 | 0.7232 | 0.3727 |

The first three rows repeat across the noise draws to about 0.01. The joint rows vary by a factor of 1.5 to 2.2 between their lowest and highest draw.

### The rules of the plan

- **Rule 1 (withheld):** not the case. 180 of 180 records are there, all `ok`. No code error, no stale `no_start`. The draws are 0 to 5, each once.
- **Rule 2 (a finding):** not met. No judged row has a draw below 0.1.
- **Rule 3 (the control holds):** met. The five judged rows are complete and every mean is above 0.1.

| Judged row | Mean | Lowest draw | Highest draw | Mean minus the line | Draws below 0.1 |
|---|---|---|---|---|---|
| Normal processing | 0.1896 | 0.1883 | 0.1908 | +0.0896 | none |
| Each frame alone, fixed | 0.1777 | 0.1765 | 0.1789 | +0.0777 | none |
| Frame after frame, fixed | 0.1667 | 0.1593 | 0.1719 | +0.0667 | none |
| Change penalty, fixed | 0.6154 | 0.5195 | 0.7960 | +0.5154 | none |
| Joint table, Legendre | 0.5946 | 0.4227 | 0.8126 | +0.4946 | none |

- **Rule 5 (unusable results):** none in a judged row or a row beside.
- **Rule 7 (rows beside):** none has a mean or a single draw below 0.1. The headline needs no qualification.
- **Rule 8 (the table against its start):** below.
- **Rule 9 (sides):** the two frame-wise methods have a facing-side error of 0.11 and a far-side error of 0.21 to 0.23. Normal processing shows no split (0.187 and 0.191). The joint rows are poor on both sides.
  - The plan's reading is "a small facing-side error with a large far-side error says the view is the limit". It holds in part: the far side is twice as poor, but the facing side alone is also above 0.1.

### The term count

- **Legendre:** 2 terms in five draws and 3 terms in draw 1, none by the fallback. Misfit/noise with 2 terms: 0.66 to 1.12; draw 1's 1.12 is above the limit of 1.1, so 3 terms were taken there (0.77).
- **Cosines:** 3 terms in three draws, 2 in two, 4 in one (draw 1).
- **The chosen count is the one with the lowest error in 1 of 6 draws,** for each set of time functions (draw 5 in both). The rule sees only the misfit.
- **No term count works.** Over the six draws the lowest error of any Legendre fit is 0.410 (draw 4, 5 terms), and of any cosine fit 0.373 (draw 5, 2 terms). All 54 table fits end above the start circle's 0.237.
- More terms lower the misfit (Legendre with 5 terms: 0.36 to 0.54) without lowering the error.

### The table against its start

The start is the fixed-penalty solve projected on the time functions. Its error is read after the count is chosen.

| Draw | Fixed change penalty | Projected start | Legendre table | Terms | Ended worse |
|---|---|---|---|---|---|
| 0 | 0.6132 | 0.6130 | 0.5403 | 2 | no |
| 1 | 0.7960 | 0.7960 | 0.8126 | 3 | yes |
| 2 | 0.5786 | 0.5784 | 0.6628 | 2 | yes |
| 3 | 0.5308 | 0.5308 | 0.6531 | 2 | yes |
| 4 | 0.6542 | 0.6540 | 0.4764 | 2 | no |
| 5 | 0.5195 | 0.5193 | 0.4227 | 2 | no |

- **The Legendre table ended worse than its start in 3 of 6 draws.** The six-draw means are 0.615 for the start and 0.595 for the table.
- The cosine table ended worse than its start in 3 of 6 draws as well (draws 1, 2 and 4).
- The projection changes the start's error by about 0.0002 at most.
- **The start is itself poor.** It scores 0.52 to 0.80, against 0.237 for the start circle it began from. The table inherits it, as the plan warned.
- The curves rebuilt from the table's time fit score the same as the returned curves, to about 0.001.

### What the fits found

A description of the saved curves ([script](read_fits_and_cost.py), [output](read_fits_and_cost_output.txt)); lengths in body radii, six-draw means.

- **Size error:** rms over the frames of the fitted size minus the true size. Size is the radius of the circle of equal area.
- **Centre distance:** distance between the fitted and the true centre of area, mean over the frames.
- **Growth followed:** slope of the fitted size against the true size over the 24 frames. 1 means the fit grows as the body does.
- The true size goes from 0.76 to 1.11 over the window.

| Row | Size error | Centre distance | Growth followed | E1 score |
|---|---|---|---|---|
| The start circle, unchanged | 0.112 | 0.235 | 0.00 | 0.237 |
| Normal processing | 0.108 | 0.236 | 0.00 | 0.190 |
| Each frame alone, fixed | 0.020 | 0.226 | 1.01 | 0.178 |
| Frame after frame, fixed | 0.017 | 0.225 | 1.06 | 0.167 |
| Change penalty, fixed | 0.315 | 0.594 | 0.65 | 0.615 |
| Joint table, Legendre | 0.269 | 0.607 | 0.60 | 0.595 |
| Change penalty, best against the truth | 0.129 | 0.319 | 0.88 | 0.359 |
| Joint table, cosines | 0.255 | 0.590 | 0.66 | 0.590 |

- **The two frame-wise methods get the size right in every frame** (error 0.02, against 0.11 for the start circle) and follow the growth. Their centre stays as far from the truth's as the start circle's.
- **Normal processing keeps the start circle's size and place.** One shape cannot follow the growth.
- **The joint methods move the curve away:** their centre ends 0.6 radii from the truth's, and their size is off by 0.3.
- The best circle of each frame, with the right size and place, scores 0.150. The frame-wise methods at 0.167 and 0.178 sit between it and the start circle.

## The added reading: can the data see the shape?

From [`information_at_truth.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/information_at_truth.json) for D and its twin for setting B. It is linear, at the truth, under a chosen prior (size 0.3). It was never a fit input.

- **Each frame alone:** a frame's data see 6.0 of the 13 directions, in D and in B alike. Predicted error 0.567 in D and 0.571 in B; with no data at all the prior gives 0.794.
- **The table**, at the term counts the fits chose, D beside B:

| Time functions | Terms | Chosen in D by | D: noise part | D: floor | B: noise part | B: floor |
|---|---|---|---|---|---|---|
| Legendre | 2 | 5 draws | 0.166 | 0.023 | 0.011 | 0.023 |
| Legendre | 3 | 1 draw | 0.407 | 0.006 | 0.015 | 0.006 |
| Cosines | 2 | 2 draws | 0.173 | 0.027 | 0.011 | 0.028 |
| Cosines | 3 | 3 draws | 0.407 | 0.016 | 0.014 | 0.016 |
| Cosines | 4 | 1 draw | 0.570 | 0.010 | 0.019 | 0.010 |

- **In D the noise part is 0.17 with 2 terms and grows with every term added** (0.41 with 3, 0.60 with 5 Legendre terms). In B it is 0.011 to 0.019 at the same counts.
  - The floors are the same in both settings: the time functions can represent the growth equally well. What differs is what the data pin down.
- The toy's own value for D is 0.147 (cosines, 2 terms). The project solver's 0.173 is close to it and above the 0.1 line.
- **By the plan's reading:** this is consistent with the full wave adding little shape information for one fixed pair. It does not prove it. See "What this does not show".
- **The reading is not the E1 score.** It is an rms uncertainty of the boundary under the prior. The joint fits score 0.59, well above the reading's 0.17, and they end far from the truth, where a reading at the truth does not apply.

## Against the instructions and the toy

| Row | Toy (saved, four wavenumbers) | Here, fixed | Here, best against the truth |
|---|---|---|---|
| Normal processing | 0.189 | 0.190 | |
| Each frame alone | 0.147 | 0.178 | 0.174 |
| Frame after frame | 0.146 | 0.167 | 0.165 |
| Change penalty | 0.147 | 0.615 | 0.359 |
| Joint table, cosines | 0.53 | 0.590 | |

- The toy's rows for methods 2 to 4 are tuned against the truth, so the last column is the like-for-like one.
- **The instructions expect every method above 0.1** and the table worse than its start. The first holds. The second holds in half the draws.
- **Normal processing and the two frame-wise methods are near the toy's values**, 0.00 to 0.03 above.
- **The change penalty is far worse here than in the toy** (0.359 tuned against 0.147; the toy rerun on this machine gives 0.150). The data differ (full-wave fields, near antennas, three wavenumbers), so this is not by itself a fault. The cause was not looked for.
- The cosine table is as poor as in the toy (0.59 against 0.53; 0.57 when the toy is rerun on this machine).
- **Reference scores** from the truth alone ([check](check_setting_d_output.txt), part 5): the start circle 0.237; the best circle of each frame 0.150; one true shape for the whole window 0.112 (the best of 41 tried); the band-8 arclength fit of each truth 0.006.
  - These are guides, not bounds. The band-8 fit is one representation with 17 coefficients, not shown to be the best they can do.
  - Normal processing at 0.190 is well above the 0.112 of one true shape: it does not find the mid-window shape.

## Cost

| | Draw 0 | Draws 1 to 5 | All |
|---|---|---|---|
| Elapsed in the two logs, 16 workers | 2,628 s | 11,082 s | 13,710 s (3.81 h) |
| Sum of the tasks' wall hours | 4.69 | 44.90 | 49.59 |
| CPU hours | 4.69 | 44.82 | 49.51 |
| Solves | 55,466 | 249,474 | 304,940 |
| Task wall seconds per solve | 0.305 | 0.648 | 0.585 |
| CPU seconds per solve | 0.304 | 0.647 | 0.585 |
| Busy cores (CPU time over elapsed time) | 6.4 | 14.6 | 13.0 |

- **The projection was low.** It gave 5,862 s for draws 1 to 5; they took 11,082 s, 89% longer. Against the actual time the projection was 47% low.
  - The projection replays draw 0's task times. Draw 0 ran 6.4 cores busy; the five draws together ran 14.6.
  - **The plan's pause rule looked at the projection** (1.63 h, under three hours). The run then took 3.08 h. No run was stopped on time.
- **Where the time went:** the two joint methods. Task wall seconds per solve, draw 0 against draws 1 to 5:

| Kind of task | Draw 0 | Draws 1 to 5 | Ratio |
|---|---|---|---|
| Normal processing | 0.656 | 0.486 | 0.74 |
| Each frame alone | 0.415 | 0.381 | 0.92 |
| Frame after frame | 0.285 | 0.375 | 1.32 |
| Change penalty | 0.237 | 0.537 | 2.26 |
| Joint tables | 0.334 | 0.737 | 2.21 |

- **A timing check after the run** ([script](time_one_solve.py), [output](time_one_solve_output.txt); no fit, idle machine) shows two things that slow a solve:
  - **Processes at once.** One solve at the start circle takes 0.095 s alone, 0.144 s with 8 processes, 0.191 s with 13 and 0.226 s with 16.
  - **Where the curve is.** Alone, a solve takes 0.095 s at the start circle and 0.098 s at the truth, and up to 0.21 s at the curves the joint fits ended on, which reach 0.88 to 0.90 of the distance to the antennas.
  - Draw 0 had no refusal; draws 1 to 5 had 716, of which 384 from curves that came too near the antennas.
  - The check does not account for the whole factor. The task time also holds work that is not a solve, and the curves visited on the way were not timed.
- **For the next plans:** at 16 workers, read a projection from a smoke run as possibly a factor of 1.9 low (here), 1.4 in activity 01.
- Activity 01's draws 1 to 5 (setting B) cost 0.378 s per solve at 14 busy cores; here 0.648 s at 14.6.
- **Memory:** the guard never held a task (no such line in either log).

## Failures and refusals

- **No task failed.** 180 records, all `ok`; no refused start, no `no_start`, no code error, no fit without a finite misfit.
- **716 evaluations were refused inside fits**, in 27 of the 180 records. Draw 0 had none; draws 1 to 5 had 10, 8, 4, 3 and 2 records with a refusal.

| Reason | Count |
|---|---|
| Solver: the Graf expansion needs more than 1,024 orders (the curve reaches 0.967 to 1.0 of the antenna distance) | 319 |
| Curve check: the curve crosses itself | 250 |
| Curve check: the curve runs clockwise | 82 |
| Solver: an antenna is inside the curve's bounding circle | 65 |

- **By method:** the tables 444 (cosines 294, Legendre 150), frame after frame 141, the change penalty 131. Each frame alone and normal processing: none.
- **In the judged rows:** the chosen Legendre table has 17 refusals in draw 1 (3 terms) and none in the other five draws. The other four judged rows have none.
  - The fixed change penalty (mu 1e4), the table's start, has no refusal in any draw.
- **Two tuning-grid records ended after a few solves:** frame after frame at lam 0.01 with 2 steps, in draws 2 and 3.
  - Draw 2: 8 solves of 146, then 70 refusals; score 0.345, misfit 1,329 times the noise.
  - Draw 3: 7 solves of 146, then 71 refusals; score 0.562, misfit 399 times the noise; no far side in any frame.
  - After those first solves every trial step was refused (the trial curve crossed itself or ran clockwise), so the last accepted curve was kept for all later frames. Both records are `ok` with finite scores, so the tuned row could use them; it did not choose them.
  - They are not a judged row. The fixed setting (lam 0.1, 4 steps) has no refusal.
- **The change penalty at mu 1e5** has 131 refusals (2 in draw 1, 129 in draw 2). A refused trial step is not taken; the records do not say what followed each one.
- A refusal supplies no error value anywhere.

## Conclusions

1. **The control holds on the project solver.** With one fixed pair, no method reaches 0.1 in any draw, at a fixed setting or tuned against the truth. The full-wave data of this scene do not rescue the single fixed pair.
2. **The best rows are the frame-wise ones, at 0.165 to 0.178.** They are near the toy's 0.147, and near the 0.150 of a circle with the right size and place.
3. **The joint methods fail badly here:** 0.59 to 0.62 at their fixed settings, worse than the start circle in every draw, while fitting the data at or below the noise.
4. **The instructions' "table worse than its start" holds in 3 of 6 draws.** The start itself is the larger problem.
5. **The added reading agrees with the fits' direction:** near the truth, the data of one fixed pair leave an error of 0.17 or more in a table, against 0.011 to 0.019 for the moving pair of setting B.
6. **Cost:** 3.81 h elapsed, 49.5 CPU hours, 304,940 solves. The projection from the smoke run was 47% low.

## What this does not show

- **Nothing about the cause.** The scene differs from the toy in more than multiple scattering (near-field antennas, a receiver offset, other wavenumbers). No single-scattering control ran on this scene.
- **Not that one fixed pair can never work.** One scene, one body, one noise level, a known contrast, no model error, six noise draws.
- **Not a bound on any method.** The joint solves end far from the truth with a small misfit. Another start, weight or step rule might do better; none was tried, by the plan.
  - The table's start is the fixed-penalty solve, which is poor here. A table from another start was not run.
- **The added reading is linear and at the truth,** under one prior. It says what the data hold near the right answer, not what a solve from the start circle finds.
- **"What the fits found" describes the saved curves.** It does not say why the centre is not found.
- **The reference scores are guides.** Only true shapes and circles were tried.
- **The toy's slider,** not the solver's, as in activity 01.

## Evidence

- Records, logs and summary: [`results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/`](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/) (`draw_0` to `draw_5`, 30 records each; `summary.json`; the two logs; `information_at_truth.json`).
- [tables.md](tables.md): every row, every draw, every term count, the tuning grids, the sides, the cost per task and the verdict, from `tabulate`.
- [read_fits_and_cost.py](read_fits_and_cost.py) and its [output](read_fits_and_cost_output.txt): cost per batch, refusals, what the fits found. Saved records only.
- [time_one_solve.py](time_one_solve.py) and its [output](time_one_solve_output.txt): the timing check.
- [check_setting_d_output.txt](check_setting_d_output.txt): the scene check and the reference scores, from before the go.
- Figures: [case_D.png](figures/case_D.png), [setting_D.gif](figures/setting_D.gif), from `figures` with all five judged rows.

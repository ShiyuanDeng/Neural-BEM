# Results: the noise sweep on the fixed antenna array (activity 03, E2), cut readings

Run 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1). [Plan](plan.md) · [all tables](tables.md)

**These are cut readings, not the plan's sweep.** At 12:16 UTC the user set a time limit, and the coordinator cut the run to the rows the plan's rules judge. Three of the five noise levels ran. What was cut, and why, is in "What ran and what was cut".

**Reviewed with fixes.** `investigator-codex` checked these results ([review](review_results_codex.md), commit `66be27396`): rules 3 and 4 are read correctly for the fixed rows, all 162 records are usable, all 3,888 frame curves score the same again, and the readings, the tables and the figures reproduce. No fit is repeated. The coordinator accepted its three must-fix items and its notes. The changes are wording and tables only; no measurement changed.

## The review and what changed

**Must fix**
1. **The fixed setting in the answer, and the grid inventory.** Resolved in "Answer" 2, "What ran and what was cut", "Beside, not judged", "Against the instructions and the toy", "Conclusions" 2 and "What this does not show", and in the first paragraph of `tables.md`. "Each frame alone" is above 0.1 at the damping of 1 with four steps, a setting frozen from the toy's truth-tuned results; its six-draw result with project tuning is not known. Draw 1 also has all eight candidates of "each frame alone" and of "frame after frame", and its numbers now stand beside draw 0's. "Does not depend on the noise" is dropped: the fixed mean rises from 0.1394 to 0.1461, in all six draws.
2. **The rule's choice apart from the three-term comparison.** Resolved in "Answer" 4, "Beside, not judged", "Conclusions" 3 and "What this does not show". Three terms lowered the misfit in all six draws; both counts met the limit of 1.1, so the rule took two. Three terms against the change penalty, 0.0238 against 0.0258 and lower in five of six draws, is named a retrospective comparison. At 100% only draws 0 and 1 have higher counts.
3. **The time limit and the throughput.** Resolved in "What ran and what was cut" and "Failures and limits of this run". The stop of 12:32 was for the user's limit; "no fit was stopped for it" and "no fit ran twice" are removed. The overrun is reported as a departure from the user's limit, in the coordinator's name. "45 solves a second" is a spot estimate; the 16-worker run of draw 0 averaged 27.6.

**Notes**
- **Side scores:** the plan lists facing and far side for every row. They are now in "Beside, not judged".
- **CPU seconds** of the chosen table stand beside its wall seconds under "Measurements". In `tables.md`, "Every table count run" includes the chosen count.
- **The nearest draw to a tie:** at 60%, draw 1, the table is behind the change penalty by 0.000056 (now under "The two readings").
- **Provenance,** now in "Evidence": 66 records came from the driver and have no launcher field; 96 name `run_judged.py`; five of 60% also name the resolver. The 5% and 10% folders hold the reading at the truth only.
- **`tables.md`:** the column "Every row ran" prints "no" in place of "no, judged rows only", which was wrong for 30%. One word in `cut_readings.py`; every number is unchanged.
- **Checked again:** the review's numbers used here were repeated from the saved records and agree ([script](check_review_readings.py), [output](check_review_readings_output.txt)). No solver, no fit.
- **Figures:** not changed. All five redraw byte for byte.

## Answer

1. **No mean gain for the joint table at 30%, 60% or 100% noise.** At each level the Legendre table scores above the fixed change penalty, the best fixed row: 0.0428 against 0.0258, 0.0471 against 0.0397, 0.0689 against 0.0575 (six draws each).
2. **"Each frame alone" is above the line of 0.1 at all three levels, at its fixed setting:** 0.139, 0.141 and 0.146 with a damping of 1 and four steps. That setting was frozen from the toy's truth-tuned results. In the two draws that have the tuning grid, a damping of 0.01 scores 0.053 and 0.065. Its six-draw result with project tuning is not known. At that fixed setting, no level that ran is one where it still succeeds.
3. **The expectation is neither confirmed nor contradicted as a whole.** "No gain up to 30%" agrees with the one such level that ran. "A gain appears only where each frame alone starts to fail" is not tested: there is no gain at any level. 5% and 10% did not run, so rules 7 to 12 make no statement about the sweep.
4. **Beside, not judged:** at 30% the table with 3 time terms scores 0.0238, below the change penalty's 0.0258, and lower in five of six draws. This is a retrospective comparison: the count is picked with the truth. The misfit rule takes 2 terms, because 2 terms already meets its limit of 1.1 (misfit over noise 1.00 to 1.03). Part of "no gain" is the rule for the term count.

![Error against noise for the judged rows](figures/error_against_noise_A.png)

![30% noise: outlines at four times and error against time](figures/case_A_noise_0.3.png)

## What ran and what was cut

**Scene and methods** are the plan's: setting A, eight fixed antennas, 24 frames, the body grows, changes shape and drifts; project solver `modal_muller`, CPU, centred start circle. The nine hashed modules are at `663b401c2` in every record; `solvers/` is unchanged.

**The user's limit, 12:16 UTC, verbatim:** "aim to finish experiments in one hr, one and half hour at max". The coordinator read it as: all fits of E2 and E3 ended by 13:45 UTC. **The run departed from that limit.** Twelve E2 records ended after 13:45 UTC, the last at 13:57:43, 13 minutes late. The coordinator states it in its own name: it let the runs continue past 13:45 without the user's yes. The user's silence did not extend the limit.

| Level | Draws | What ran | Records |
|---|---|---|---|
| 30% | 0 | all 30 tasks, through the driver (12:02 to 12:14 UTC, 671 s, 18,541 solves) | 30, all ok |
| 30% | 1 to 5 | the judged tasks (10 of them saved by the full run before it was stopped, 30 through the launcher); the full run also left 26 records of other tasks | 40 judged, all ok; 26 beside |
| 60% | 0 to 5 | the judged tasks; of the table only 2 terms | 30, all ok |
| 100% | 0 to 5 | the judged tasks; of the table 2 terms, and 3 to 5 terms in draws 0 and 1 only | 36, all ok |
| 5%, 10% | none | not run | none |

**The judged tasks of a level** are five rows: normal processing; each frame alone and frame after frame at the level's fixed settings (lam 1, 4 steps; lam 1, 2 steps); the change penalty at mu = 1e4, which is also the table's start; and the Legendre table at 2 to 5 time terms.

**Cut by the coordinator for the user's limit:**
- **The truth-tuned grids, the other penalty weights and the cosine table** at 60% and 100%, and in draws 1 to 5 of 30%. So rule 5 (against the tuned rows) and the flag of rule 6 cannot be read. At 30% draw 0 keeps every row. Draw 1 keeps all eight candidates of "each frame alone" and all eight of "frame after frame", saved by the full run before its stop; draw 2 keeps three and one of them.
- **The full 30% run of draws 1 to 5 was stopped at 12:32:24 UTC for the user's limit** (option B, the coordinator's decision), after 36 of its 150 records. Its records are kept and none was run again. Sixteen fits in flight were lost: the penalty at mu = 1e5 of draws 1 to 5; draw 1's Legendre table at 2, 4 and 5 terms and its cosine table at 2 to 6 terms; draw 2's "each frame alone" at lam 0.01 and 0.1 with 4 steps and lam 1 with 2 steps. The three Legendre fits were judged tasks and started again afterwards, from their beginning. The list: [`stopped_run.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/stopped_run.json).
- **5% and 10% did not run.** One draw needs a 15 to 20 minute penalty fit and then its tables, and the machine was saturated: it could not be shown to end by 13:45.

**Thirty higher-count tables were never run, by the rule itself.** The misfit rule takes the smallest term count whose misfit over noise is at most 1.1. At 60% (all draws) and 100% (draws 2 to 5) the 3-, 4- and 5-term tables were held back and would have run only if 2 terms missed the limit. 2 terms met it in every draw (0.987 to 1.011), so they were never run. The choice of the rule is unchanged. What is lost is the view beside: every count tried, and the best count against the truth.

**How the cut was run.** The driver is a hashed module and was not edited. An unhashed launcher, [`run_judged.py`](../../../../experiments/fit_space_time_shapes/run_judged.py), runs the driver's own task function on the judged tasks and writes its sha256 into each record. Held tables had a marked placeholder at their record path so that the launcher skipped them; all placeholders were removed before any reading ([`claims_by_hand.json`](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand.json), [`claims_by_hand_outcome.json`](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand_outcome.json)). The last five 2-term tables of 60% ran in a second pool ([`run_held_now.py`](../../../../experiments/fit_space_time_shapes/run_held_now.py)) with the launcher's copy of the table code. No completed record was replaced. The only fits that started twice are the three Legendre tasks of draw 1 that the stop interrupted (2, 4 and 5 terms).

## Measurements

Mean boundary error over the 24 frames, as a fraction of the body radius; six-draw means with the lowest and highest draw. Seconds are task wall seconds, six-draw means.

| Noise | Normal processing | Each frame alone | Frame after frame | Change penalty | Legendre table (terms) |
|---|---|---|---|---|---|
| 30% | 0.1771 (0.1744 to 0.1802) | 0.1394 (0.1376 to 0.1410) | 0.0501 (0.0452 to 0.0549) | **0.0258** (0.0216 to 0.0323) | 0.0428 (0.0328 to 0.0546) (2) |
| 60% | 0.1763 (0.1726 to 0.1782) | 0.1412 (0.1375 to 0.1449) | 0.0523 (0.0421 to 0.0618) | **0.0397** (0.0319 to 0.0558) | 0.0471 (0.0406 to 0.0558) (2) |
| 100% | 0.1772 (0.1726 to 0.1850) | 0.1461 (0.1407 to 0.1529) | 0.0584 (0.0433 to 0.0742) | **0.0575** (0.0412 to 0.0913) | 0.0689 (0.0469 to 0.0997) (2) |

| Noise | Normal processing | Each frame alone | Frame after frame | Change penalty | Legendre table, its own fit | The table's start beside |
|---|---|---|---|---|---|---|
| 30%, seconds | 38 | 105 | 58 | 409 | 1,514 | 409 |
| 60%, seconds | 49 | 139 | 97 | 959 | 961 | 959 |
| 100%, seconds | 42 | 129 | 86 | 871 | 1,370 | 871 |
| 30%, solves | 47 | 194 | 146 | 1,218 | 1,748 | 1,218 |
| 60%, solves | 49 | 194 | 146 | 1,394 | 1,436 | 1,394 |
| 100%, solves | 53 | 194 | 146 | 1,426 | 1,372 | 1,426 |

- **The seconds are not comparable between rows or levels.** They were measured with 16 to 43 processes on 24 threads; the tables ran last, under the heaviest load. The solve counts do not depend on load.
- The table needs its start first. Its cost is its own fit plus the change-penalty fit beside it, counted once: about 2,800 to 3,000 solves, against about 1,200 to 1,400 for the change penalty alone.
- **CPU seconds of the chosen table fit:** 1,130, 910 and 904 at 30%, 60% and 100%, against 1,514, 961 and 1,370 of wall time.
- A row's fixed setting is the plan's, chosen before any fit. The best fixed row is in bold.

### The two readings at each level (rules 3 and 4)

| Noise | Reading | Best fixed row | Its mean | Table mean | Difference | Ratio | Without the sampling floor | Table lower than alone, sweep, penalty | Each frame alone fails |
|---|---|---|---|---|---|---|---|---|---|
| 30% | no mean gain | change penalty | 0.0258 | 0.0428 | +0.0170 | 1.66 | +0.0173 | 6, 5, 0 of 6 | yes (0.139) |
| 60% | no mean gain | change penalty | 0.0397 | 0.0471 | +0.0074 | 1.19 | +0.0074 | 6, 6, 0 of 6 | yes (0.141) |
| 100% | no mean gain | change penalty | 0.0575 | 0.0689 | +0.0114 | 1.20 | +0.0114 | 6, 1, 2 of 6 | yes (0.146) |

- "Each frame alone fails" is read at its fixed setting: a damping of 1 and four steps.
- The nearest draw to a tie: at 60%, draw 1, the table is behind the change penalty by 0.000056.

### The rules of the plan

| Rule | Reading |
|---|---|
| 1 Withheld | **By the plan's own rule every level is withheld:** task files are missing, because the tuned grids and the cosine table were cut. The readings below are cut readings on the judged rows, as the coordinator decided. |
| 2 Refusals | No judged row lacks a score in any draw. No judged fit was refused. |
| 3 Each frame alone fails | Yes at 30%, 60% and 100%, at its fixed setting (damping 1, four steps). |
| 4 Mean gain | No mean gain at 30%, 60% and 100%. The best fixed row is the change penalty at each. |
| 5 Against the tuned rows | Not formed: the tuned rows were cut. |
| 6 Ahead in every draw | Not formed. It could not hold: the table is not below the change penalty in six, six and four of the six draws. |
| 7 to 12 The sweep | No statement: three of five levels ran. |

### Beside, not judged

**The table at every term count, 30% (all six draws):**

| Time terms | Mean error | By draw | Misfit over noise |
|---|---|---|---|
| 2 (chosen) | 0.0428 | 0.0328, 0.0451, 0.0511, 0.0386, 0.0347, 0.0546 | 1.00 to 1.03 |
| 3 | 0.0238 | 0.0197, 0.0283, 0.0219, 0.0224, 0.0236, 0.0270 | 0.99 to 1.00 |
| 4 | 0.0302 | 0.0256, 0.0332, 0.0277, 0.0378, 0.0246, 0.0323 | 0.99 to 1.00 |
| 5 | 0.0330 | 0.0285, 0.0414, 0.0326, 0.0334, 0.0243, 0.0377 | 0.99 to 1.00 |

- **A retrospective comparison, not a judged reading.** With 3 terms the table stands at 0.0238 against the change penalty's 0.0258, lower in five of six draws (without the sampling floor: 0.0230 against 0.0251). Three terms also has the lowest error of the four counts in every draw. The count would have to be chosen with the truth.
- **Why the rule takes two.** Three terms lowered the misfit in all six draws (0.99 to 1.00 against 1.00 to 1.03). Both counts met the limit of 1.1, and the rule takes the smallest count that does.
- At 100% only draws 0 and 1 have the higher counts: 3 terms gives 0.0550 and 0.0761 there, against 0.0469 and 0.0668 with 2 terms. Two draws are no six-draw comparison. At 60% no higher count ran.

**Draw 0 of 30%, the one draw with all 30 tasks** (one draw, so no reading):

| Row | Fixed setting | Tuned against the truth | Its grid |
|---|---|---|---|
| Each frame alone | 0.1376 (lam 1, 4 steps) | 0.0530 (lam 0.01, 4 steps) | 0.053 to 0.203 |
| Frame after frame | 0.0452 (lam 1, 2 steps) | 0.0320 (lam 0.1, 2 steps) | 0.032 to 0.135 |
| Change penalty | 0.0237 (mu 1e4) | 0.0237 (mu 1e4) | 0.0237 to 0.0526 |
| Legendre table | 0.0328 (2 terms, by the rule) | 0.0197 (3 terms) | 0.0197 to 0.0328 |
| Cosine table | 0.0321 (3 terms, by the rule) | | |


**The grids of rows 2 and 3, in the two draws of 30% that have all eight candidates** (two draws, so no reading):

| Row | Draw 0, fixed | Draw 0, lowest of its grid | Draw 1, fixed | Draw 1, lowest of its grid |
|---|---|---|---|---|
| Each frame alone | 0.1376 (lam 1, 4 steps) | 0.0530 (lam 0.01, 4 steps) | 0.1397 | 0.0645 (lam 0.01, 4 steps) |
| Frame after frame | 0.0452 (lam 1, 2 steps) | 0.0320 (lam 0.1, 2 steps) | 0.0533 | 0.0413 (lam 0.1, 2 steps) |

- **"Each frame alone" depends strongly on its setting.** At lam 0.01 it scores 0.053 and 0.065 in these two draws, against 0.138 and 0.140 at the fixed lam 1. The fixed settings come from the toy's saved results, which are tuned against the toy's truth. So "each frame alone fails" here is a statement about that fixed setting.
- Draw 2 has three of the eight candidates of "each frame alone": 0.0622 (lam 0.01, 2 steps), 0.0967 (lam 0.1, 2 steps) and 0.1395 at the fixed setting. Draw 1's penalty grid lacks mu = 1e5, and it has no cosine table.
- **Draw 0's times were measured before the heavy load** (16 workers, one run): change penalty 278 s, the chosen table fit 335 s, all four table counts 698 s, the whole draw of 30 tasks 671 s of wall time.

**The table against its projected start.** The table starts from the change-penalty result projected on its time functions. It ended with a higher error than that start in 6, 5 and 4 of the six draws at 30%, 60% and 100%.

**Facing and far side of every judged row** (six-draw means; facing, then far):

| Noise | Normal processing | Each frame alone | Frame after frame | Change penalty | Legendre table (2 terms) |
|---|---|---|---|---|---|
| 30% | 0.1761, 0.1738 | 0.0354, 0.2001 | 0.0157, 0.0712 | 0.0124, 0.0347 | 0.0130, 0.0605 |
| 60% | 0.1767, 0.1714 | 0.0399, 0.2016 | 0.0212, 0.0725 | 0.0175, 0.0541 | 0.0152, 0.0661 |
| 100% | 0.1778, 0.1726 | 0.0494, 0.2061 | 0.0297, 0.0781 | 0.0236, 0.0786 | 0.0206, 0.0966 |

Every row but normal processing is worse on the far side. The table's far side is behind the change penalty's at each level.

## Against the instructions and the toy

The instructions expect: "No gain for the table up to 30% (toy: 0.021 against 0.018). A gain appears only where each frame alone starts to fail."

| Noise | Toy, Legendre table | Toy, best baseline | Project, Legendre table | Project, change penalty (fixed) | Toy, each frame alone | Project, each frame alone (fixed) |
|---|---|---|---|---|---|---|
| 30% | 0.0213 | 0.0177 | 0.0428 | 0.0258 | 0.0219 | 0.139 |
| 60% | 0.0260 | 0.0263 | 0.0471 | 0.0397 | 0.0383 | 0.141 |
| 100% | 0.0548 | 0.0395 | 0.0689 | 0.0575 | 0.0615 | 0.146 |

- The toy's rows 2 to 4 are tuned against the truth; the project's are at fixed settings. The two forward models differ. The toy is a guide only.
- **Same direction as the toy at 30% and 100%:** the table is behind. At 60% the toy has the table level with the best baseline; here it is behind by 0.007.
- **"Each frame alone" differs most.** In the toy it never fails (0.06 at 100%). Here it scores about 0.14 at every level, at its fixed setting. Its mean rises a little with the noise, from 0.1394 to 0.1461, and it rises in all six draws. In the two draws with the tuning grid, lam 0.01 gives 0.053 and 0.065 (see "Beside").

## Failures and limits of this run

- **A departure from the user's limit.** Twelve E2 records ended after 13:45 UTC, the last 13 minutes late (E3: 22 minutes). The coordinator let the runs continue without the user's yes.
- **One run was stopped for the user's limit,** on the coordinator's decision: the full 30% run, at 12:32:24 UTC. Sixteen fits in flight were lost. Three of them, the judged Legendre tasks of draw 1, started again. See above.
- **No judged fit failed.** All 114 judged records are `ok`; no evaluation was refused in them. Beside them, the change penalty at mu = 100 (a tuning-grid task) has one refused evaluation in each of draws 0, 1, 3 and 4 of 30% (curve check: self-intersects); those fits are `ok`.
- **Throughput:** about 45 solves a second in all is a spot estimate from the busy part of the run. The 16-worker run of draw 0 averaged 27.6 a second (18,541 solves in 671 s), its tail included. These runs do not show that throughput is the same at 16 and at 43 processes.

## Conclusions

1. On the project solver, at 30%, 60% and 100% noise, the joint Legendre table with its term count chosen by the misfit rule does not beat the fixed change penalty in the mean. It is ahead of "each frame alone" in every draw. Against "frame after frame" it is ahead in the mean at 30% and 60% and behind at 100%.
2. "Each frame alone" at its fixed setting (damping 1, four steps, frozen from the toy) is above 0.1 at all three levels. Its mean rises slightly with the noise, from 0.139 to 0.146. The two draws with the tuning grid score 0.053 and 0.065 at a damping of 0.01. Its six-draw result with project tuning is not known.
3. The misfit rule takes 2 time terms at every level and draw, because 2 terms meets its limit of 1.1. At 30%, in retrospect, 3 terms scores 0.0238 against 0.0428 with 2 terms and 0.0258 for the change penalty; it is below the penalty in five of six draws. That count is picked with the truth, so it is no gain by the plan's rules.
4. Whether the fixed array is worth pitching is the user's judgement (plan, rule 13). These readings give no level with a gain.

## What this does not show

- Anything at 5% and 10% noise, and so nothing about the sweep as a whole.
- A six-draw comparison with truth-tuned rows. Only draws 0 and 1 of 30% have the full grids of rows 2 and 3; only draw 0 has the full penalty grid and the cosine table.
- What the misfit rule costs at 60% and 100%. At 60% no higher count ran. At 100% only draws 0 and 1 have them, which is no six-draw comparison.
- Run time free of load. The seconds here are for the record, not for comparing methods.
- How "each frame alone" scores at a better setting over six draws. Only draws 0 and 1 of 30% have the full grid.
- Whether throughput is the same at 16 and at 43 processes. No matched test was run.

## Evidence

- **Records:** `results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3`, `noise_0.6`, `noise_1` (one JSON per task and draw): 96, 30 and 36 records. The 66 records of the driver's two runs at 30% have no launcher field; the other 96 name `run_judged.py` (sha256 `d0f021f73900...`), and five of 60% also name the resolver. `noise_0.05` and `noise_0.1` hold the reading at the truth only. Logs: `noise_0.3/run_draw_0.log`, `noise_0.3/run_draws_1_to_5.log` (the stopped run), `run_judged_30_100_60.log`, `../run_held_now_E2_60.log`, `../resolve_held.log`.
- **Readings:** [`cut_readings.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/cut_readings.json), printed in [tables.md](tables.md) by [`cut_readings.py`](../../../../experiments/fit_space_time_shapes/cut_readings.py); its rules are tested in [`test_cut_readers.py`](../../../../experiments/fit_space_time_shapes/test_cut_readers.py).
- **Figures:** [error_against_noise_A.png](figures/error_against_noise_A.png); [case_A_noise_0.3.png](figures/case_A_noise_0.3.png), [case_A_noise_0.6.png](figures/case_A_noise_0.6.png), [case_A_noise_1.png](figures/case_A_noise_1.png); the animation [setting_A_noise_0.3.gif](figures/setting_A_noise_0.3.gif). Drawn by [`figures.py`](../../../../experiments/fit_space_time_shapes/figures.py) from the saved records; outlines are noise draw 0.
- **Commits:** draw 0 `1ba9c5196`; the launcher and its check `e407c0f9d`; the cuts in the plan `4fcd0ccb0`; the records `d21679352`; the readings `9bf8cd48a`.
- **The review's numbers again:** [check_review_readings.py](check_review_readings.py), [output](check_review_readings_output.txt), from the saved records.
- **The launcher check:** [check_launcher_table_branch_output.txt](../04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_launcher_table_branch_output.txt): the launcher's copy of the table code redid a saved record of this setting with no difference.

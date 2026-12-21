# Results: the noise sweep on the fixed antenna array (activity 03, E2), cut readings

Run 21 December 2026 by `investigator-fable` (Claude Fable 5.2, Herdr wD:p1). [Plan](plan.md) · [all tables](tables.md). Not yet reviewed.

**These are cut readings, not the plan's sweep.** At 12:16 UTC the user set a time limit, and the coordinator cut the run to the rows the plan's rules judge. Three of the five noise levels ran. What was cut, and why, is in "What ran and what was cut".

## Answer

1. **No mean gain for the joint table at 30%, 60% or 100% noise.** At each level the Legendre table scores above the fixed change penalty, the best fixed row: 0.0428 against 0.0258, 0.0471 against 0.0397, 0.0689 against 0.0575 (six draws each).
2. **"Each frame alone" fails at all three levels:** 0.139, 0.141 and 0.146, above the line of 0.1. So the levels that ran do not hold a level where it still succeeds.
3. **The expectation is neither confirmed nor contradicted as a whole.** "No gain up to 30%" agrees with the one such level that ran. "A gain appears only where each frame alone starts to fail" is not tested: there is no gain at any level. 5% and 10% did not run, so rules 7 to 12 make no statement about the sweep.
4. **Beside, not judged:** at 30% the table with 3 time terms scores 0.0238, below the change penalty's 0.0258. The misfit rule takes 2 terms, because 2 terms already fit the data to the noise (misfit over noise 1.00 to 1.03). Part of "no gain" is the rule for the term count.

![Error against noise for the judged rows](figures/error_against_noise_A.png)

![30% noise: outlines at four times and error against time](figures/case_A_noise_0.3.png)

## What ran and what was cut

**Scene and methods** are the plan's: setting A, eight fixed antennas, 24 frames, the body grows, changes shape and drifts; project solver `modal_muller`, CPU, centred start circle. The nine hashed modules are at `663b401c2` in every record; `solvers/` is unchanged.

**The user's limit, 12:16 UTC, verbatim:** "aim to finish experiments in one hr, one and half hour at max". The coordinator read it as: all fits of E2 and E3 ended by 13:45 UTC. **E2's last fit ended at 13:57:43 UTC, 13 minutes late.** The coordinator recorded at about 13:35 that the runs go on without a stop from the user.

| Level | Draws | What ran | Records |
|---|---|---|---|
| 30% | 0 | all 30 tasks, through the driver (12:02 to 12:14 UTC, 671 s, 18,541 solves) | 30, all ok |
| 30% | 1 to 5 | the judged tasks (10 of them saved by the full run before it was stopped, 30 through the launcher); the full run also left 26 records of other tasks | 40 judged, all ok; 26 beside |
| 60% | 0 to 5 | the judged tasks; of the table only 2 terms | 30, all ok |
| 100% | 0 to 5 | the judged tasks; of the table 2 terms, and 3 to 5 terms in draws 0 and 1 only | 36, all ok |
| 5%, 10% | none | not run | none |

**The judged tasks of a level** are five rows: normal processing; each frame alone and frame after frame at the level's fixed settings (lam 1, 4 steps; lam 1, 2 steps); the change penalty at mu = 1e4, which is also the table's start; and the Legendre table at 2 to 5 time terms.

**Cut by the coordinator for the user's limit:**
- **The truth-tuned grids, the other penalty weights and the cosine table** at 60% and 100%, and in draws 1 to 5 of 30%. So rule 5 (against the tuned rows) and the flag of rule 6 cannot be read. At 30% draw 0 keeps every row.
- **The full 30% run of draws 1 to 5 was stopped at 12:32:24 UTC** (option B, the coordinator's decision), after 36 of its 150 records. Its records are kept and none was run again. Sixteen fits in flight were lost: the penalty at mu = 1e5 of draws 1 to 5; draw 1's Legendre table at 2, 4 and 5 terms and its cosine table at 2 to 6 terms; draw 2's "each frame alone" at lam 0.01 and 0.1 with 4 steps and lam 1 with 2 steps. The three Legendre fits were judged tasks and ran again afterwards. The list: [`stopped_run.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/stopped_run.json).
- **5% and 10% did not run.** One draw needs a 15 to 20 minute penalty fit and then its tables, and the machine was saturated: it could not be shown to end by 13:45.

**Thirty higher-count tables were never run, by the rule itself.** The misfit rule takes the smallest term count whose misfit over noise is at most 1.1. At 60% (all draws) and 100% (draws 2 to 5) the 3-, 4- and 5-term tables were held back and would have run only if 2 terms missed the limit. 2 terms met it in every draw (0.987 to 1.011), so they were never run. The choice of the rule is unchanged. What is lost is the view beside: every count tried, and the best count against the truth.

**How the cut was run.** The driver is a hashed module and was not edited. An unhashed launcher, [`run_judged.py`](../../../../experiments/fit_space_time_shapes/run_judged.py), runs the driver's own task function on the judged tasks and writes its sha256 into each record. Held tables had a marked placeholder at their record path so that the launcher skipped them; all placeholders were removed before any reading ([`claims_by_hand.json`](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand.json), [`claims_by_hand_outcome.json`](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand_outcome.json)). The last five 2-term tables of 60% ran in a second pool ([`run_held_now.py`](../../../../experiments/fit_space_time_shapes/run_held_now.py)) with the launcher's copy of the table code. No fit ran twice.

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
- The table needs its start first. Its cost is its own fit plus the change-penalty fit beside it, about 2,800 to 3,000 solves, against about 1,200 to 1,400 for the change penalty alone.
- A row's fixed setting is the plan's, chosen before any fit. The best fixed row is in bold.

### The two readings at each level (rules 3 and 4)

| Noise | Reading | Best fixed row | Its mean | Table mean | Difference | Ratio | Without the sampling floor | Table lower than alone, sweep, penalty | Each frame alone fails |
|---|---|---|---|---|---|---|---|---|---|
| 30% | no mean gain | change penalty | 0.0258 | 0.0428 | +0.0170 | 1.66 | +0.0173 | 6, 5, 0 of 6 | yes (0.139) |
| 60% | no mean gain | change penalty | 0.0397 | 0.0471 | +0.0074 | 1.19 | +0.0074 | 6, 6, 0 of 6 | yes (0.141) |
| 100% | no mean gain | change penalty | 0.0575 | 0.0689 | +0.0114 | 1.20 | +0.0114 | 6, 1, 2 of 6 | yes (0.146) |

### The rules of the plan

| Rule | Reading |
|---|---|
| 1 Withheld | **By the plan's own rule every level is withheld:** task files are missing, because the tuned grids and the cosine table were cut. The readings below are cut readings on the judged rows, as the coordinator decided. |
| 2 Refusals | No judged row lacks a score in any draw. No judged fit was refused. |
| 3 Each frame alone fails | Yes at 30%, 60% and 100%. |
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

- With 3 terms the table would stand at 0.0238 against the change penalty's 0.0258. That difference of 0.002 is small and is not a judged reading: the count would have to be chosen with the truth.
- Two terms and three terms fit the data equally well by the misfit (1.00 to 1.03 against 0.99 to 1.00). The misfit cannot tell them apart at this noise, and the rule then takes the smaller.
- At 100% only draws 0 and 1 have the higher counts: 3 terms gives 0.0550 and 0.0761 there, against 0.0469 and 0.0668 with 2 terms. At 60% no higher count ran.

**Draw 0 of 30%, the one draw with every row** (one draw, so no reading):

| Row | Fixed setting | Tuned against the truth | Its grid |
|---|---|---|---|
| Each frame alone | 0.1376 (lam 1, 4 steps) | 0.0530 (lam 0.01, 4 steps) | 0.053 to 0.203 |
| Frame after frame | 0.0452 (lam 1, 2 steps) | 0.0320 (lam 0.1, 2 steps) | 0.032 to 0.135 |
| Change penalty | 0.0237 (mu 1e4) | 0.0237 (mu 1e4) | 0.0237 to 0.0526 |
| Legendre table | 0.0328 (2 terms, by the rule) | 0.0197 (3 terms) | 0.0197 to 0.0328 |
| Cosine table | 0.0321 (3 terms, by the rule) | | |

- **"Each frame alone" depends strongly on its setting.** At lam 0.01 it scores 0.053 in this draw, against 0.138 at the fixed lam 1. The fixed settings come from the toy's saved results. So "each frame alone fails" here is a statement about that fixed setting.
- **Draw 0's times were measured before the heavy load** (16 workers, one run): change penalty 278 s, the chosen table fit 335 s, all four table counts 698 s, the whole draw of 30 tasks 671 s of wall time.

**The table against its projected start.** The table starts from the change-penalty result projected on its time functions. It ended with a higher error than that start in 6, 5 and 4 of the six draws at 30%, 60% and 100%.

## Against the instructions and the toy

The instructions expect: "No gain for the table up to 30% (toy: 0.021 against 0.018). A gain appears only where each frame alone starts to fail."

| Noise | Toy, Legendre table | Toy, best baseline | Project, Legendre table | Project, change penalty (fixed) | Toy, each frame alone | Project, each frame alone (fixed) |
|---|---|---|---|---|---|---|
| 30% | 0.0213 | 0.0177 | 0.0428 | 0.0258 | 0.0219 | 0.139 |
| 60% | 0.0260 | 0.0263 | 0.0471 | 0.0397 | 0.0383 | 0.141 |
| 100% | 0.0548 | 0.0395 | 0.0689 | 0.0575 | 0.0615 | 0.146 |

- The toy's rows 2 to 4 are tuned against the truth; the project's are at fixed settings. The two forward models differ. The toy is a guide only.
- **Same direction as the toy at 30% and 100%:** the table is behind. At 60% the toy has the table level with the best baseline; here it is behind by 0.007.
- **"Each frame alone" differs most.** In the toy it never fails (0.06 at 100%). Here it scores about 0.14 at every level, at its fixed setting. Its error barely moves with the noise (0.139 to 0.146), so noise is not what limits it. In the one draw with the tuning grid, lam 0.01 gives 0.053 (see "Beside").

## Failures and limits of this run

- **The time limit was passed** by 13 minutes for E2 (22 minutes for E3). No fit was stopped for it.
- **One run was stopped** on the coordinator's decision: the full 30% run, at 12:32:24 UTC. See above.
- **No judged fit failed.** All 114 judged records are `ok`; no evaluation was refused in them. Beside them, the change penalty at mu = 100 (a tuning-grid task) has one refused evaluation in each of draws 0, 1, 3 and 4 of 30% (curve check: self-intersects); those fits are `ok`.
- **Throughput was the limit.** The machine did about 45 solves a second in all, whether 16 or 43 processes ran.

## Conclusions

1. On the project solver, at 30%, 60% and 100% noise, the joint Legendre table with its term count chosen by the misfit rule does not beat the fixed change penalty in the mean. It is ahead of "each frame alone" in every draw. Against "frame after frame" it is ahead in the mean at 30% and 60% and behind at 100%.
2. "Each frame alone" at its fixed setting fails at all three levels, with an error that does not depend on the noise. One draw with the tuning grid points at the setting (0.053 at lam 0.01), not at the method.
3. The misfit rule takes 2 time terms at every level and draw. At 30%, 3 terms would score 0.0238 against 0.0428 with 2 terms. A rule that could tell 2 from 3 terms would change the reading at 30% to roughly level with the change penalty.
4. Whether the fixed array is worth pitching is the user's judgement (plan, rule 13). These readings give no level with a gain.

## What this does not show

- Anything at 5% and 10% noise, and so nothing about the sweep as a whole.
- The comparison with truth-tuned rows, and the cosine table, beyond draw 0 of 30%.
- What the misfit rule costs at 60% and 100%: the higher term counts did not run there.
- Run time free of load. The seconds here are for the record, not for comparing methods.
- How "each frame alone" scores at a better setting over six draws. Only draw 0 of 30% has the grid.

## Evidence

- **Records:** `results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3`, `noise_0.6`, `noise_1` (one JSON per task and draw). Logs: `noise_0.3/run_draw_0.log`, `noise_0.3/run_draws_1_to_5.log` (the stopped run), `run_judged_30_100_60.log`, `../run_held_now_E2_60.log`, `../resolve_held.log`.
- **Readings:** [`cut_readings.json`](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/cut_readings.json), printed in [tables.md](tables.md) by [`cut_readings.py`](../../../../experiments/fit_space_time_shapes/cut_readings.py); its rules are tested in [`test_cut_readers.py`](../../../../experiments/fit_space_time_shapes/test_cut_readers.py).
- **Figures:** [error_against_noise_A.png](figures/error_against_noise_A.png); [case_A_noise_0.3.png](figures/case_A_noise_0.3.png), [case_A_noise_0.6.png](figures/case_A_noise_0.6.png), [case_A_noise_1.png](figures/case_A_noise_1.png); the animation [setting_A_noise_0.3.gif](figures/setting_A_noise_0.3.gif). Drawn by [`figures.py`](../../../../experiments/fit_space_time_shapes/figures.py) from the saved records; outlines are noise draw 0.
- **Commits:** draw 0 `1ba9c5196`; the launcher and its check `e407c0f9d`; the cuts in the plan `4fcd0ccb0`; the records `d21679352`; the readings `9bf8cd48a`.
- **The launcher check:** [check_launcher_table_branch_output.txt](../04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_launcher_table_branch_output.txt): the launcher's copy of the table code redid a saved record of this setting with no difference.

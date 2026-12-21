# Tables: the noise sweep on the fixed antenna array (activity 03, E2), cut readings

Printed by [`cut_readings.py`](../../../../experiments/fit_space_time_shapes/cut_readings.py) on 21 December 2026 from the saved records of the three levels that ran, with no solve: `PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.cut_readings --run-date 2026-12-21 --levels 0.3:0-5 0.6:0-5 1:0-5`. The same numbers are in `results/bem/space_time_shapes/2026-12-21/setting_A/cut_readings.json`.

Only the judged rows ran at 60% and 100% (the user's time limit). At 30%, draw 0 has all 30 tasks, and the stopped run left 26 records beside the judged tasks in draws 1 to 5: draw 1 has all eight candidates of "each frame alone" and all eight of "frame after frame", draw 2 has three and one, draws 3 to 5 one and one (the fixed ones). The tables below read the judged rows only; "Every row ran: no" means that a task file is missing in at least one draw. 5% and 10% did not run. Scores are the E1 score, as fractions of the body radius. Wall seconds were measured with up to 43 processes on 24 threads, so they are not comparable between rows or levels; the solve counts are.

### Each level: the judged rows (mean over its draws, lowest to highest draw)

| Noise | Draws | Every row ran | Normal processing | Each frame alone, fixed | Frame after frame, fixed | Change penalty, fixed | Legendre table | Terms chosen |
|---|---|---|---|---|---|---|---|---|
| 30% | [0, 1, 2, 3, 4, 5] | no | 0.1771 (0.1744 to 0.1802) | 0.1394 (0.1376 to 0.1410) | 0.0501 (0.0452 to 0.0549) | 0.0258 (0.0216 to 0.0323) | 0.0428 (0.0328 to 0.0546) | [2, 2, 2, 2, 2, 2] |
| 60% | [0, 1, 2, 3, 4, 5] | no | 0.1763 (0.1726 to 0.1782) | 0.1412 (0.1375 to 0.1449) | 0.0523 (0.0421 to 0.0618) | 0.0397 (0.0319 to 0.0558) | 0.0471 (0.0406 to 0.0558) | [2, 2, 2, 2, 2, 2] |
| 100% | [0, 1, 2, 3, 4, 5] | no | 0.1772 (0.1726 to 0.1850) | 0.1461 (0.1407 to 0.1529) | 0.0584 (0.0433 to 0.0742) | 0.0575 (0.0412 to 0.0913) | 0.0689 (0.0469 to 0.0997) | [2, 2, 2, 2, 2, 2] |

### Each level: task wall seconds and solves of the judged rows (means over the draws)

| Noise | Normal processing | Each frame alone, fixed | Frame after frame, fixed | Change penalty, fixed | Legendre table | The table's start beside | Every table count run |
|---|---|---|---|---|---|---|---|
| 30% | 38 s, 47 solves | 105 s, 194 solves | 58 s, 146 solves | 409 s, 1218 solves | 1514 s, 1748 solves | 409 s | 3186 s ([4, 4, 4, 4, 4, 4] counts by draw) |
| 60% | 49 s, 49 solves | 139 s, 194 solves | 97 s, 146 solves | 959 s, 1394 solves | 961 s, 1436 solves | 959 s | 961 s ([1, 1, 1, 1, 1, 1] counts by draw) |
| 100% | 42 s, 53 solves | 129 s, 194 solves | 86 s, 146 solves | 871 s, 1426 solves | 1370 s, 1372 solves | 871 s | 3281 s ([4, 4, 1, 1, 1, 1] counts by draw) |

### Each level: the table against the best fixed row (rule 4), and "each frame alone fails" (rule 3)

| Noise | Draws | Reading | Best fixed row | Its mean | Table mean | Difference | Ratio | Difference without the floor | Table lower than alone, sweep, penalty in | Each frame alone fails |
|---|---|---|---|---|---|---|---|---|---|---|
| 30% | [0, 1, 2, 3, 4, 5] | no mean gain | Change penalty, fixed | 0.0258 | 0.0428 | +0.0170 | 1.661 | +0.0173 | 6 of 6, 5 of 6, 0 of 6 | yes |
| 60% | [0, 1, 2, 3, 4, 5] | no mean gain | Change penalty, fixed | 0.0397 | 0.0471 | +0.0074 | 1.186 | +0.0074 | 6 of 6, 6 of 6, 0 of 6 | yes |
| 100% | [0, 1, 2, 3, 4, 5] | no mean gain | Change penalty, fixed | 0.0575 | 0.0689 | +0.0114 | 1.197 | +0.0114 | 6 of 6, 1 of 6, 2 of 6 | yes |

30%: tables not run because a lower term count reached the misfit limit: none
30%: tasks not run ['alone_lam0.01_nit2', 'alone_lam0.01_nit4', 'alone_lam0.1_nit2', 'alone_lam0.1_nit4', 'alone_lam10_nit2', 'alone_lam10_nit4', 'alone_lam1_nit2', 'penalty_mu100000', 'sweep_lam0.01_nit2', 'sweep_lam0.01_nit4', 'sweep_lam0.1_nit2', 'sweep_lam0.1_nit4', 'sweep_lam10_nit2', 'sweep_lam10_nit4', 'sweep_lam1_nit4', 'table_cos_nt2', 'table_cos_nt3', 'table_cos_nt4', 'table_cos_nt5', 'table_cos_nt6']; faults none; flags none; table by the lowest misfit in draws none; table worse than its start in draws [0, 1, 2, 3, 4, 5] of 6
60%: tables not run because a lower term count reached the misfit limit: ['draw 0 table_leg_nt3', 'draw 0 table_leg_nt4', 'draw 0 table_leg_nt5', 'draw 1 table_leg_nt3', 'draw 1 table_leg_nt4', 'draw 1 table_leg_nt5', 'draw 2 table_leg_nt3', 'draw 2 table_leg_nt4', 'draw 2 table_leg_nt5', 'draw 3 table_leg_nt3', 'draw 3 table_leg_nt4', 'draw 3 table_leg_nt5', 'draw 4 table_leg_nt3', 'draw 4 table_leg_nt4', 'draw 4 table_leg_nt5', 'draw 5 table_leg_nt3', 'draw 5 table_leg_nt4', 'draw 5 table_leg_nt5']
60%: tasks not run ['alone_lam0.01_nit2', 'alone_lam0.01_nit4', 'alone_lam0.1_nit2', 'alone_lam0.1_nit4', 'alone_lam10_nit2', 'alone_lam10_nit4', 'alone_lam1_nit2', 'penalty_mu100', 'penalty_mu1000', 'penalty_mu100000', 'sweep_lam0.01_nit2', 'sweep_lam0.01_nit4', 'sweep_lam0.1_nit2', 'sweep_lam0.1_nit4', 'sweep_lam10_nit2', 'sweep_lam10_nit4', 'sweep_lam1_nit4', 'table_cos_nt2', 'table_cos_nt3', 'table_cos_nt4', 'table_cos_nt5', 'table_cos_nt6']; faults none; flags none; table by the lowest misfit in draws none; table worse than its start in draws [0, 2, 3, 4, 5] of 6
100%: tables not run because a lower term count reached the misfit limit: ['draw 2 table_leg_nt3', 'draw 2 table_leg_nt4', 'draw 2 table_leg_nt5', 'draw 3 table_leg_nt3', 'draw 3 table_leg_nt4', 'draw 3 table_leg_nt5', 'draw 4 table_leg_nt3', 'draw 4 table_leg_nt4', 'draw 4 table_leg_nt5', 'draw 5 table_leg_nt3', 'draw 5 table_leg_nt4', 'draw 5 table_leg_nt5']
100%: tasks not run ['alone_lam0.01_nit2', 'alone_lam0.01_nit4', 'alone_lam0.1_nit2', 'alone_lam0.1_nit4', 'alone_lam10_nit2', 'alone_lam10_nit4', 'alone_lam1_nit2', 'penalty_mu100', 'penalty_mu1000', 'penalty_mu100000', 'sweep_lam0.01_nit2', 'sweep_lam0.01_nit4', 'sweep_lam0.1_nit2', 'sweep_lam0.1_nit4', 'sweep_lam10_nit2', 'sweep_lam10_nit4', 'sweep_lam1_nit4', 'table_cos_nt2', 'table_cos_nt3', 'table_cos_nt4', 'table_cos_nt5', 'table_cos_nt6']; faults none; flags none; table by the lowest misfit in draws none; table worse than its start in draws [2, 3, 4, 5] of 6

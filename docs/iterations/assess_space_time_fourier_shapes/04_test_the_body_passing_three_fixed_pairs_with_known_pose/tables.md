# Tables: the body passing three fixed pairs, pose known (activity 04, E3)

Printed by [`compare_turns.py`](../../../../experiments/fit_space_time_shapes/compare_turns.py) on 21 December 2026 from the saved records of both cases, with no solve: `PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.compare_turns --run-date 2026-12-21`. The same numbers, with every frame, are in `results/bem/space_time_shapes/2026-12-21/compare_turns.json`.

Only the judged rows ran (the user's time limit): row 1, the fixed change penalty (the table's start) and row 5. Scores are the E1 score, as fractions of the body radius. Wall seconds were measured with up to 43 processes on 24 threads, so they are not comparable between rows; the solve counts are.

### Case C_turns0: the body does not turn

faults: none; rows without a usable result: none
tables not run because a lower term count reached the misfit limit: ['draw 0 table_four_nt8', 'draw 4 table_four_nt8', 'draw 5 table_four_nt8']

| Row | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | Mean | Lowest | Highest | Without the floor | Misfit/noise | Wall seconds | Solves |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Row 1, normal processing | 0.2241 | 0.2247 | 0.2179 | 0.2269 | 0.2259 | 0.2428 | 0.2270 | 0.2179 | 0.2428 | 0.2269 | 113.48 | 88 | 160 |
| Fixed change penalty (the start) | 0.0709 | 0.0757 | 0.0737 | 0.0671 | 0.0619 | 0.0754 | 0.0708 | 0.0619 | 0.0757 | 0.0705 | 0.62 | 2140 | 3080 |
| Row 5, two-cycle table | 0.0421 | 0.0338 | 0.0428 | 0.0363 | 0.0345 | 0.0391 | 0.0381 | 0.0338 | 0.0428 | 0.0376 | 1.03 | 2427 (its start beside: 2140) | 3413 |

wall seconds of every table count run, by draw: [6478, 9653, 7851, 5055, 6362, 6355]; counts run by draw: [2, 3, 3, 3, 2, 2]

two-cycle table, terms chosen by draw: [6, 6, 6, 8, 6, 6]; by the lowest misfit (flagged): [False, False, False, False, False, False]
every count tried (misfit/noise, error): draw 0: 4: 1.51, 0.0456, 6: 1.03, 0.0421, 8: not run, a lower count reached the limit; draw 1: 4: 1.43, 0.0428, 6: 1.08, 0.0338, 8: 0.96, 0.0381; draw 2: 4: 1.41, 0.0536, 6: 1.04, 0.0428, 8: 0.95, 0.0434; draw 3: 4: 1.69, 0.0526, 6: 1.11, 0.0344, 8: 0.99, 0.0363; draw 4: 4: 1.52, 0.0521, 6: 1.02, 0.0345, 8: not run, a lower count reached the limit; draw 5: 4: 1.63, 0.0438, 6: 1.03, 0.0391, 8: not run, a lower count reached the limit
projected start of the chosen table, mean error: 0.0655
rule 2 (row 1 about 0.09, from 0.07 to 0.11): {'mean': 0.2270454530710365, 'about_0_09': False, 'band': (0.07, 0.11)}
rule 3 (row 5 at most 0.016 the toy's level, at most 0.03 expected): {'mean': 0.03809912990030478, 'outcome': 'above the expectation'}
rule 4 (reported, no rule): {"against_row_1": {"its_mean": 0.2270454530710365, "table_mean": 0.03809912990030478, "difference": -0.1889463231707317, "ratio": 0.16780397662658575, "table_lower_in": 6}, "against_the_fixed_change_penalty": {"its_mean": 0.07080284604914731, "table_mean": 0.03809912990030478, "difference": -0.032703716148842536, "ratio": 0.5381016728318877, "table_lower_in": 6}, "note": "rows 2 and 3 and the tuned rows were cut, so the comparison of plan 03 is not formed"}
Row 1, normal processing: solves [162, 164, 156, 162, 162, 154], refused evaluations [0, 0, 0, 0, 0, 0], seconds [123, 60, 121, 99, 72, 55]
Fixed change penalty (the start): solves [3080, 2920, 2920, 3400, 3240, 2920], refused evaluations [0, 0, 0, 0, 0, 0], seconds [2290, 1526, 2027, 2659, 2174, 2165]
Row 5, two-cycle table: solves [5760, 4480, 1440, 1760, 3520, 3520], refused evaluations [0, 0, 0, 0, 0, 0], seconds [3081, 3666, 1745, 272, 2860, 2936]

### Case C_turns1: the body turns once

faults: none; rows without a usable result: none
tables not run because a lower term count reached the misfit limit: ['draw 0 table_four_nt8', 'draw 1 table_four_nt8', 'draw 2 table_four_nt8', 'draw 3 table_four_nt8', 'draw 4 table_four_nt8', 'draw 5 table_four_nt8']

| Row | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | Mean | Lowest | Highest | Without the floor | Misfit/noise | Wall seconds | Solves |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Row 1, normal processing | 0.1154 | 0.1166 | 0.1160 | 0.1156 | 0.1168 | 0.1152 | 0.1159 | 0.1152 | 0.1168 | 0.1158 | 66.98 | 61 | 96 |
| Fixed change penalty (the start) | 0.0618 | 0.0614 | 0.0653 | 0.0642 | 0.0634 | 0.0589 | 0.0625 | 0.0589 | 0.0653 | 0.0622 | 0.67 | 2387 | 3613 |
| Row 5, two-cycle table | 0.0265 | 0.0206 | 0.0310 | 0.0317 | 0.0342 | 0.0333 | 0.0296 | 0.0206 | 0.0342 | 0.0289 | 0.97 | 1009 (its start beside: 2387) | 1360 |

wall seconds of every table count run, by draw: [1655, 2222, 3768, 1683, 2032, 3322]; counts run by draw: [2, 2, 2, 2, 2, 2]

two-cycle table, terms chosen by draw: [6, 6, 6, 6, 6, 6]; by the lowest misfit (flagged): [False, False, False, False, False, False]
every count tried (misfit/noise, error): draw 0: 4: 1.37, 0.0390, 6: 0.99, 0.0265, 8: not run, a lower count reached the limit; draw 1: 4: 1.28, 0.0316, 6: 0.94, 0.0206, 8: not run, a lower count reached the limit; draw 2: 4: 1.31, 0.0403, 6: 0.96, 0.0310, 8: not run, a lower count reached the limit; draw 3: 4: 1.38, 0.0654, 6: 0.98, 0.0317, 8: not run, a lower count reached the limit; draw 4: 4: 1.30, 0.0421, 6: 0.99, 0.0342, 8: not run, a lower count reached the limit; draw 5: 4: 1.46, 0.0374, 6: 0.96, 0.0333, 8: not run, a lower count reached the limit
projected start of the chosen table, mean error: 0.0544
rule 2 (row 1 about 0.09, from 0.07 to 0.11): {'mean': 0.11593850591262926, 'about_0_09': False, 'band': (0.07, 0.11)}
rule 3 (row 5 at most 0.016 the toy's level, at most 0.03 expected): {'mean': 0.02957894608748886, 'outcome': 'within the expectation'}
rule 4 (reported, no rule): {"against_row_1": {"its_mean": 0.11593850591262926, "table_mean": 0.02957894608748886, "difference": -0.0863595598251404, "ratio": 0.25512616239663655, "table_lower_in": 6}, "against_the_fixed_change_penalty": {"its_mean": 0.062487494548369216, "table_mean": 0.02957894608748886, "difference": -0.03290854846088036, "ratio": 0.47335785025902927, "table_lower_in": 6}, "note": "rows 2 and 3 and the tuned rows were cut, so the comparison of plan 03 is not formed"}
Row 1, normal processing: solves [97, 97, 96, 96, 96, 96], refused evaluations [0, 0, 0, 0, 0, 0], seconds [43, 43, 63, 75, 43, 97]
Fixed change penalty (the start): solves [6160, 2760, 3240, 2760, 3080, 3680], refused evaluations [0, 0, 0, 0, 0, 0], seconds [4240, 2110, 1532, 1438, 1925, 3081]
Row 5, two-cycle table: solves [1040, 1200, 1040, 1200, 1680, 2000], refused evaluations [0, 0, 0, 0, 0, 0], seconds [737, 912, 1256, 548, 803, 1800]

### Rule 6: the case that does not turn over the case that turns (six-draw means; paired by draw)

| Row | Split | Side | Does not turn | Turns | Ratio | Turning better in | Outcome |
|---|---|---|---|---|---|---|---|
| Row 1, normal processing | matched | far | 0.3002 | 0.1015 | 2.96 | 6 of 6 | a clear benefit of turning |
| Row 1, normal processing | matched | facing | 0.1041 | 0.1267 | 0.82 | 0 of 6 | a small mean change |
| Row 1, normal processing | now | far | 0.3002 | 0.1277 | 2.35 | 6 of 6 | a clear benefit of turning |
| Row 1, normal processing | now | facing | 0.1041 | 0.1017 | 1.02 | 6 of 6 | a small mean change |
| Row 1, normal processing | halves | far | 0.3014 | 0.1024 | 2.94 | 6 of 6 | a clear benefit of turning |
| Row 1, normal processing | halves | facing | 0.0979 | 0.1276 | 0.77 | 0 of 6 | unclear |
| Fixed change penalty (the start) | matched | far | 0.0959 | 0.0523 | 1.83 | 6 of 6 | a clear benefit of turning |
| Fixed change penalty (the start) | matched | facing | 0.0233 | 0.0613 | 0.38 | 0 of 6 | clear harm |
| Fixed change penalty (the start) | now | far | 0.0959 | 0.0842 | 1.14 | 5 of 6 | a small mean change |
| Fixed change penalty (the start) | now | facing | 0.0233 | 0.0212 | 1.10 | 5 of 6 | a small mean change |
| Fixed change penalty (the start) | halves | far | 0.0920 | 0.0434 | 2.12 | 6 of 6 | a clear benefit of turning |
| Fixed change penalty (the start) | halves | facing | 0.0342 | 0.0720 | 0.48 | 0 of 6 | clear harm |
| Row 5, two-cycle table | matched | far **(judged)** | 0.0506 | 0.0191 | 2.65 | 6 of 6 | a clear benefit of turning |
| Row 5, two-cycle table | matched | facing | 0.0167 | 0.0355 | 0.47 | 0 of 6 | clear harm |
| Row 5, two-cycle table | now | far | 0.0506 | 0.0374 | 1.35 | 6 of 6 | unclear |
| Row 5, two-cycle table | now | facing | 0.0167 | 0.0162 | 1.03 | 4 of 6 | a small mean change |
| Row 5, two-cycle table | halves | far | 0.0508 | 0.0166 | 3.06 | 6 of 6 | a clear benefit of turning |
| Row 5, two-cycle table | halves | facing | 0.0168 | 0.0377 | 0.44 | 0 of 6 | clear harm |

judged (row 5, matched split, far side): {"still": [0.05589184344558766, 0.044275070308094175, 0.05927395070684947, 0.04768902022337298, 0.044359717129820175, 0.05211869758308198], "turning": [0.01626805652165579, 0.015576004619507483, 0.01831873867563167, 0.026866625230118003, 0.019136965970791155, 0.018223348210963542], "still_mean": 0.05060138323280108, "turning_mean": 0.019064956538111275, "frames_not_finite": {"still": [0, 0, 0, 0, 0, 0], "turning": [0, 0, 0, 0, 0, 0]}, "ratio": 2.654156757800511, "paired_differences": [0.03962378692393187, 0.02869906568858669, 0.0409552120312178, 0.020822394993254976, 0.02522275115902902, 0.03389534937211844], "turning_better_in": 6, "of": 6, "outcome": "a clear benefit of turning", "lowest_still_above_highest_turning": true}
rule 7: {'expectation_as_a_whole_holds': False, 'note': 'needs rule 2 in both cases, rule 3 at most 0.03 in both, and a clear benefit under rule 6'}
empty sides, C_turns0, Row 1, normal processing: matched: none; now: none; halves: none
empty sides, C_turns0, Fixed change penalty (the start): matched: none; now: none; halves: none
empty sides, C_turns0, Row 5, two-cycle table: matched: none; now: none; halves: none
empty sides, C_turns1, Row 1, normal processing: matched: none; now: none; halves: none
empty sides, C_turns1, Fixed change penalty (the start): matched: none; now: none; halves: none
empty sides, C_turns1, Row 5, two-cycle table: matched: none; now: none; halves: none

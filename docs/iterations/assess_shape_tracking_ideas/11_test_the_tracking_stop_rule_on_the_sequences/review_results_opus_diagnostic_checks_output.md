# Review checks for activity 11 results (opus-diagnostic; no fit)

## 1. Inventory and code pin

- Slots 93; with a record 93; fitted 89; unavailable 4: ['turning/d0/sequence/hook/5/carry_rule', 'deforming/d0/sequence/asymmetric/4/carry_rule', 'deforming/d0/sequence/asymmetric/5/carry_rule', 'deforming/d0/sequence/asymmetric/5/forecast_rule']
- Tickets 92; fit attempt numbers unique True; every fit has its own ticket file True
- Outcomes {'COMPLETED_SCHEDULE': 78, 'TRIAL_WALL_LIMIT': 3, 'NOISE_DISCREPANCY_REACHED': 3, 'NUMERICAL_FAILURE': 5}
- GPU alone in every fit: True; policy settings all as the rule: True
- Solver diff hashes in fit records: {'b47398d9c2a2': 89}
- `git diff d0551a5fd 3f9fa6d68 -- solvers` hashes to b47398d9c2a2; checks/code b47398d9c2a2; code_at_go b47398d9c2a2; all equal True
- `d11_driver_sha256` in fit records: {'59c6ffce2807': 89}
- `driver_sha256` in fit records: {'5ac81ba2f96e': 89}
- `c4_driver_sha256` in fit records: {'62ca3a5f0dd7': 89}
- Driver at 3f9fa6d68 hashes to 59c6ffce2807; equals every record's d11 hash True
- HEAD 24f084b1b (6 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none
- HEAD 4970ee92f (1 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none
- HEAD 512d59b2c (21 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none
- HEAD a3ea54657 (28 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none
- HEAD d1ec98c3f (24 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none
- HEAD f73109f7a (9 fits): files under solvers, experiments/benchmark, experiments/cleaned_interface, experiments/comparison, experiments/gaugal_comparison, experiments/shape_continuation changed from 3f9fa6d68: none

## 2. Every reading, re-scored from the saved outline and truth

- 89 fits: largest |re-scored end − recorded| 0.00e+00; largest |re-scored start − recorded| 0.00e+00; readings that differ: none
- Ends closest to the 5% line (unrounded): turning/d0/sequence/hook/3/carry_rule 5.0005%; deforming/clean/sequence/asymmetric/3/no_inheritance 5.6411%; turning/clean/sequence/hook/3/no_inheritance 3.7167%; turning/clean/sequence/hook/3/carry_rule 3.6666%; turning/clean/sequence/hook/4/no_inheritance 2.9704%

## 3. Rule 1 (frames 1–4 the full-schedule carry tracked; new carry must end within 5%)

- clean: 23 comparator frames, lost 2: ['turning hook 4: new 8.3373% (miss) vs full 2.0152%', 'deforming asymmetric 3: new 11.7546% (miss) vs full 4.1361%']. Per sequence: turning asymmetric 4/4; turning hook 3/4; turning c_shape 4/4; deforming asymmetric 2/3; deforming hook 4/4; deforming c_shape 4/4
- d0: 16 comparator frames, lost 0: []. Per sequence: turning asymmetric 4/4; turning hook 2/2; turning c_shape 4/4; deforming asymmetric 2/2; deforming hook 4/4
- Comparator frames (rule 1) whose saved fit stopped at the wall or was a rerun:
  - clean turning hook 3: outcome TRIAL_WALL_LIMIT, first try kept True, end 1.4496%
  - clean turning hook 4: outcome TRIAL_WALL_LIMIT, first try kept True, end 2.0152%
  - clean deforming asymmetric 3: outcome TRIAL_WALL_LIMIT, first try kept False, end 4.1361%

## 4. Rule 2 (clean drift against the no-inheritance arm), my own rule code

- turning asymmetric: carry ['0.510', '0.641', '1.544'], no inheritance ['0.304', '0.696', '0.788'], drift ['+0.206', '-0.054', '+0.756'] points; over floor [4]; lost vs held []; drift False; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True
- turning hook: carry ['0.544', '3.667', '8.337'], no inheritance ['0.529', '3.717', '2.970'], drift ['+0.015', '-0.050', '+5.367'] points; over floor [4]; lost vs held [4]; drift True; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True
- turning c_shape: carry ['0.122', '0.471', '1.225'], no inheritance ['0.066', '0.274', '1.254'], drift ['+0.056', '+0.197', '-0.029'] points; over floor []; lost vs held []; drift False; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True
- deforming asymmetric: carry ['0.454', '11.755', '28.989'], no inheritance ['0.251', '5.641', '23.336'], drift ['+0.203', '+6.114', '+5.654'] points; over floor [3, 4]; lost vs held []; drift True; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True
- deforming hook: carry ['0.232', '0.477', '1.091'], no inheritance ['0.237', '0.452', '0.946'], drift ['-0.005', '+0.025', '+0.145'] points; over floor []; lost vs held []; drift False; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True
- deforming c_shape: carry ['0.127', '0.311', '0.962'], no inheritance ['0.062', '0.227', '0.669'], drift ['+0.065', '+0.084', '+0.292'] points; over floor [4]; lost vs held []; drift False; summary's verdict agrees True; no-inheritance starts = saved previous outline, contrast and hash True

## 5. Rule 3 (09 forecast, frames 2–4 the full-schedule forecast tracked)

- clean: 8 frames, lost 1: ['asymmetric 3: 7.7120% (TRIAL_WALL_LIMIT) vs 2.1236% (saved TRIAL_WALL_LIMIT)']
- d0: 5 frames, lost 0: []
- Hook and c_shape, frames 2–4, clean and noisy: largest |forecast end − carry end| 0.0379 points
- Forecast + cap end minus new forecast end, clean hook and c_shape frames 3–4, points: ['hook 3: 2.244', 'hook 4: 3.468', 'c_shape 3: 1.908', 'c_shape 4: 3.846']
- Forecast fits that fell back to carry: ['deforming/clean/sequence/asymmetric/4/forecast_rule', 'deforming/clean/sequence/asymmetric/5/forecast_rule', 'deforming/d0/sequence/asymmetric/4/forecast_rule']

## 6. Fits that share a saved start: identity and the two parts of the policy

- 29 fits; prefix not identical up to the end of the first cut stage, or a different start: none; left out of the split: none
- Units: full 58721, stages 1–3 alone 25631, with the cut 22705. Dropping stages 4 on saves 56.351% of full; the cut a further 4.983% of full (11.416% of stages 1–3)
- Area change from dropping stages 4 on: median +0.1369, range -0.0424 to +2.2672 points; from the cut: median +0.0000, range -0.0003 to +0.1536 points
- Fits where the cut saved units: 15; cost more: none
  - clean (24 fits): stages 4 on 59.6% of full; cut 5.1% of full
  - noisy (5 fits): stages 4 on 9.1% of full; cut 3.0% of full

## 7. Cost of a frame (rule 4), setup apart

- clean 5°: new 684 u · 6.25 s (n 12, 12); full 1864 u · 17.61 s (n 12, 9); capped 247 u · 2.58 s (n 6, 6); forecast_capped 247 u · 2.49 s (n 3, 3); forecast_rule 627 u · 6.33 s (n 3, 3); new setup median 2.84 s; cap setup median 2.83 s (n 9)
- clean 15°: new 798 u · 8.37 s (n 11, 11); full 2719 u · 27.01 s (n 11, 9); capped 247 u · 2.86 s (n 5, 5); forecast_capped 247 u · 3.08 s (n 5, 5); forecast_rule 798 u · 7.97 s (n 5, 5); new setup median 2.9 s; cap setup median 2.85 s (n 10)
- d0 5°: new 684 u · 6.16 s (n 10, 10); full 798 u · 6.73 s (n 10, 6); capped 247 u · 2.57 s (n 4, 4); forecast_capped None u · None s (n 0, 0); forecast_rule 684 u · 7.02 s (n 2, 2); new setup median 2.83 s; cap setup median 2.82 s (n 4)
- d0 15°: new 798 u · 7.87 s (n 6, 6); full 1197 u · 12.94 s (n 6, 4); capped 247 u · 3.53 s (n 2, 2); forecast_capped None u · None s (n 0, 0); forecast_rule 770 u · 8.53 s (n 2, 2); new setup median 2.86 s; cap setup median 2.83 s (n 2)
- Fit-clock ms a unit over all 89 fits: median 10.18; largest 108.9, 109.6, 117.4, 163.1
- Setup over all fits: median 2.87 s, range 2.80–3.14 s

## 8. Stage stops and the shape-change form of the rule

- `full_1_M11` stops: {'small_loss_cut': 68, 'no_decreasing_step': 13, 'maximum_iterations': 4, 'NUMERICAL_FAILURE': 4}
- `full_2_M15` stops: {'small_loss_cut': 38, 'gradient_tolerance': 1, 'no_decreasing_step': 44, 'maximum_iterations': 1, 'TRIAL_WALL_LIMIT': 1}
- `full_3_M19` stops: {'no_decreasing_step': 68, 'small_loss_cut': 9, 'maximum_iterations': 1, 'TRIAL_WALL_LIMIT': 2, 'loss_tolerance': 3, 'NUMERICAL_FAILURE': 1}
- Kept-state hashes match their files: True; every stage keeps its entry state and every accepted step
- `full_1_M11` does not fire, stage ended by cut: 26
- `full_1_M11` does not fire, stage ended by other stop: 9
- `full_1_M11` same step, stage ended by cut: 42
- `full_1_M11` stage ended before step 4, stage ended by other stop: 12
- `full_2_M15` does not fire, stage ended by cut: 11
- `full_2_M15` does not fire, stage ended by other stop: 4
- `full_2_M15` same step, stage ended by cut: 27
- `full_2_M15` stage ended before step 4, stage ended by other stop: 43
- `full_3_M19` does not fire, stage ended by cut: 3
- `full_3_M19` does not fire, stage ended by other stop: 4
- `full_3_M19` earlier, stage ended by cut: 1
- `full_3_M19` same step, stage ended by cut: 5
- `full_3_M19` stage ended before step 4, stage ended by other stop: 70
- earlier: deforming/clean/sequence/asymmetric/3/no_inheritance full_3_M19: step 6 of 13 (small_loss_cut); area there 5.890% vs 5.641% at the stage end

## 9. Carry against no inheritance on the frames above the floor: starts, loss-drop ratios, stops

Start-to-start is the area error between the two starting outlines. A ratio is a step's loss drop over the previous step's (the cut fires below 0.1 from step 4).

- deforming asymmetric 3: start error 23.297 vs 23.291%, start-to-start 0.471%, contrast 4.0006 vs 4.0000; end 11.755 vs 5.641%; units 1026 vs 1995
  - carry: full_1_M11: 10 steps, small_loss_cut, ends 12.81%, ratios from step 2 [0.669, 0.982, 0.825, 0.839, 0.745, 0.515, 0.616, 0.875, 0.0499]; full_2_M15: 5 steps, small_loss_cut, ends 11.75%, ratios from step 2 [0.242, 0.418, 34.1, 0.0265]; full_3_M19: 0 steps, no_decreasing_step, ends 11.75%, ratios from step 2 []
  - no inheritance: full_1_M11: 16 steps, small_loss_cut, ends 11.81%, ratios from step 2 [0.659, 0.988, 0.838, 0.828, 0.709, 0.613, 0.506, 0.971, 0.826, 0.681, 1.14, 1.64, 0.395, 1.13, 0.0683]; full_2_M15: 3 steps, no_decreasing_step, ends 9.13%, ratios from step 2 [0.2, 0.118]; full_3_M19: 13 steps, small_loss_cut, ends 5.64%, ratios from step 2 [0.859, 0.613, 0.242, 2.27, 0.103, 0.509, 0.836, 2.88, 1.38, 0.696, 0.686, 0.0734]
- deforming asymmetric 4: start error 29.903 vs 23.339%, start-to-start 11.239%, contrast 4.1072 vs 4.1176; end 28.989 vs 23.336%; units 741 vs 342
  - carry: full_1_M11: 0 steps, no_decreasing_step, ends 29.90%, ratios from step 2 []; full_2_M15: 6 steps, small_loss_cut, ends 28.99%, ratios from step 2 [0.156, 6.9, 0.152, 6.93, 0.0744]; full_3_M19: 4 steps, no_decreasing_step, ends 28.99%, ratios from step 2 [0.367, 0.0702, 0.534]
  - no inheritance: full_1_M11: 3 steps, no_decreasing_step, ends 23.34%, ratios from step 2 [0.304, 0.0836]; full_2_M15: 0 steps, no_decreasing_step, ends 23.34%, ratios from step 2 []; full_3_M19: 0 steps, no_decreasing_step, ends 23.34%, ratios from step 2 []
- turning hook 4: start error 22.783 vs 22.599%, start-to-start 3.957%, contrast 4.0052 vs 4.0007; end 8.337 vs 2.970%; units 570 vs 741
  - carry: full_1_M11: 7 steps, small_loss_cut, ends 8.34%, ratios from step 2 [0.471, 0.356, 0.189, 0.233, 0.445, 0.0112]; full_2_M15: 0 steps, no_decreasing_step, ends 8.34%, ratios from step 2 []; full_3_M19: 0 steps, no_decreasing_step, ends 8.34%, ratios from step 2 []
  - no inheritance: full_1_M11: 4 steps, small_loss_cut, ends 3.12%, ratios from step 2 [0.836, 0.171, 0.0193]; full_2_M15: 3 steps, no_decreasing_step, ends 2.97%, ratios from step 2 [0.000773, 0.000483]; full_3_M19: 3 steps, no_decreasing_step, ends 2.97%, ratios from step 2 [0.00134, 0.00982]
- turning asymmetric 4: start error 23.325 vs 23.289%, start-to-start 0.649%, contrast 4.0006 vs 4.0000; end 1.544 vs 0.788%; units 874 vs 798
  - carry: full_1_M11: 4 steps, small_loss_cut, ends 2.60%, ratios from step 2 [0.498, 0.117, 0.0484]; full_2_M15: 4 steps, small_loss_cut, ends 2.34%, ratios from step 2 [0.0169, 0.0108, 0.0166]; full_3_M19: 4 steps, small_loss_cut, ends 1.54%, ratios from step 2 [0.0165, 0.000388, 0.000791]
  - no inheritance: full_1_M11: 4 steps, small_loss_cut, ends 2.12%, ratios from step 2 [0.538, 0.116, 0.0313]; full_2_M15: 4 steps, small_loss_cut, ends 1.39%, ratios from step 2 [0.00932, 0.00469, 0.00793]; full_3_M19: 3 steps, no_decreasing_step, ends 0.79%, ratios from step 2 [0.00527, 0.000235]
- deforming c_shape 4: start error 25.289 vs 25.286%, start-to-start 0.312%, contrast 4.0011 vs 4.0000; end 0.962 vs 0.669%; units 912 vs 912
  - carry: full_1_M11: 5 steps, small_loss_cut, ends 2.85%, ratios from step 2 [0.529, 0.625, 0.199, 0.0356]; full_2_M15: 4 steps, small_loss_cut, ends 1.91%, ratios from step 2 [0.0191, 0.0151, 0.0229]; full_3_M19: 4 steps, small_loss_cut, ends 0.96%, ratios from step 2 [0.00612, 0.0008, 0.00112]
  - no inheritance: full_1_M11: 5 steps, small_loss_cut, ends 2.74%, ratios from step 2 [0.527, 0.637, 0.194, 0.0424]; full_2_M15: 4 steps, small_loss_cut, ends 1.65%, ratios from step 2 [0.0151, 0.0134, 0.0171]; full_3_M19: 4 steps, small_loss_cut, ends 0.67%, ratios from step 2 [0.00493, 0.000559, 0.0012]

## 10. Smaller readings

- Numerical failures: ['deforming/clean/sequence/hook/5/carry_rule (475 units)', 'deforming/clean/sequence/hook/5/forecast_rule (1729 units)', 'deforming/clean/sequence/c_shape/5/carry_rule (247 units)', 'deforming/clean/sequence/c_shape/5/forecast_rule (247 units)', 'deforming/d0/sequence/hook/5/carry_rule (361 units)']
- Forecast fits that started from the latest outline because the forecast was refused: ['deforming/clean/sequence/asymmetric/4/forecast_rule (refused: UpdateRefused: self_intersection: Curve self-intersects.; the saved full-schedule forecast fell back too: True)', 'deforming/clean/sequence/asymmetric/5/forecast_rule (refused: UpdateRefused: self_intersection: Curve self-intersects.; the saved full-schedule forecast fell back too: False)', 'deforming/d0/sequence/asymmetric/4/forecast_rule (refused: UpdateRefused: self_intersection: Curve self-intersects.; the saved full-schedule forecast fell back too: True)']
- Replay against the 29 shared-start fits: units differ on [(38, 'turning clean hook 3')]; largest |area difference| 0.0015 points; noisy fits among the 29: 5, all frame 1
- New carry, clean 5°: median units on 09's tracked frames only 684 (n 6); on every fitted frame 684 (n 12)
- New carry, clean 15°: median units on 09's tracked frames only 855 (n 5); on every fitted frame 798 (n 12)
- New carry, d0 5°: median units on 09's tracked frames only 712.5 (n 4); on every fitted frame 684 (n 10)
- New carry, d0 15°: median units on 09's tracked frames only 826.5 (n 2); on every fitted frame 798 (n 9)


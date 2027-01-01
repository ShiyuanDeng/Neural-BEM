# Regression data checks and failure paths

64 paired cases. Maximum 96 to 128 refinement change 2.88737e-09 noise standard deviations. Checked every keyed noise draw, sum, returned checkpoint, work total and exposure cap. 3520 requested sweeps across arms. Simulation 176.56 s and scoring 31.74 s summed across workers. Neither is physical acquisition time.

3456 shared clean entries checked against saved runs, counting cached menu entries and both comparisons.

| Prior reference | Current | Kept success | Recovered | Still failed | Newly failed |
|---|---|---:|---:|---:|---:|
| fresh_validation | five | 44 | 18 | 2 | 0 |
| fresh_validation | directstop_five | 44 | 20 | 0 | 0 |
| fresh_validation | independent_110 | 43 | 14 | 6 | 1 |
| fresh_validation | stop_010 | 44 | 14 | 6 | 0 |
| fresh_validation | stop_110 | 43 | 14 | 6 | 1 |
| fresh_validation | stop_frozen | 44 | 15 | 5 | 0 |
| fresh_validation | stop_111 | 44 | 14 | 6 | 0 |
| repair_validation | five | 62 | 0 | 2 | 0 |
| repair_validation | directstop_five | 62 | 2 | 0 | 0 |
| repair_validation | independent_110 | 55 | 2 | 0 | 7 |
| repair_validation | stop_010 | 56 | 2 | 0 | 6 |
| repair_validation | stop_110 | 55 | 2 | 0 | 7 |
| repair_validation | stop_frozen | 57 | 2 | 0 | 5 |
| repair_validation | stop_111 | 56 | 2 | 0 | 6 |

6 failed draws on 3 independent shapes. 6 failures exceeded the material threshold. 2 reached the clock allowance. 6 failed draws had at least .25 loss by the first checkpoint.

## Every joint failure

Stage loss is measured after each completed or retained fit. Invalid polygons score one in this sequence. A valid earlier checkpoint may still be returned. The first drift flag marks an increase of .03 or more from warm-up or the previous valid stage. These are symptoms, not proofs of a unique cause.

| Case | Loss by stage | Return | Material | Diagnostic | Final accepted / tried | Final ms | Total ms |
|---|---|---:|---:|---|---:|---:|---:|
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | 0.528 → 0.558 → 0.562 → 0.574 → 0.591 | 0.5908 | 0.5659 | material >20%, drift at 2, never cleared .25, residual 346.24 per value | 4 / 10 | 88.5 | 523.9 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | 0.565 → 0.587 → 0.586 → 0.569 → 0.568 | 0.5682 | 0.7606 | material >20%, never cleared .25, residual 169.10 per value | 5 / 12 | 68.6 | 511.6 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | 0.483 → 0.487 → 0.541 → 0.325 | 0.3254 | 0.2415 | clock at stage_4, material >20%, drift at 3, never cleared .25, residual 204.34 per value | 6 / 10 | 108.0 | 878.0 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | 0.959 → 0.964 → 0.966 → 0.967 → 0.967 | 0.9675 | 8.8481 | clock at stage_5, material >20%, drift at 1, never cleared .25, residual 1364.75 per value | 2 / 7 | 68.2 | 880.7 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | 0.850 → 0.906 → 0.907 → 0.907 → 0.907 | 0.9066 | 1.6443 | material >20%, drift at 2, never cleared .25, residual 2223.23 per value | 1 / 8 | 37.2 | 526.0 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | 0.601 → 0.609 → 0.558 → 0.490 → 0.493 | 0.4931 | 0.3941 | material >20%, never cleared .25, residual 233.09 per value | 6 / 12 | 85.5 | 628.8 |

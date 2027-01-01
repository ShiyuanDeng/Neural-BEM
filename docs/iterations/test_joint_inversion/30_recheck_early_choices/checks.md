# Early data checks and failure paths

320 paired cases. Maximum 96 to 128 refinement change 1.71136e-09 noise standard deviations. Checked every keyed noise draw, sum, returned checkpoint, work total and exposure cap. 20160 requested sweeps across arms. Simulation 1327.25 s and scoring 163.34 s summed across workers. Neither is physical acquisition time.

7 failed draws on 7 independent shapes. 3 failures exceeded the material threshold. 0 reached the clock allowance. 5 failed draws had at least .25 loss by the first checkpoint.

## Every joint failure

Stage loss is measured after each completed or retained fit. Invalid polygons score one in this sequence. A valid earlier checkpoint may still be returned. The first drift flag marks an increase of .03 or more from warm-up or the previous valid stage. These are symptoms, not proofs of a unique cause.

| Case | Loss by stage | Return | Material | Diagnostic | Final accepted / tried | Final ms | Total ms |
|---|---|---:|---:|---|---:|---:|---:|
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | 0.283 → 0.290 → 0.334 → 1.000 → 1.000 | 0.3343 | 0.0425 | invalid endpoint, used fallback, drift at 3, never cleared .25, residual 1.13 per value | 1 / 8 | 38.4 | 260.2 |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a818d83b0ea9c8d/block.json) | 0.223 → 0.222 → 0.171 → 0.217 → 0.302 | 0.3020 | 0.0043 | drift at 4, residual 3.37 per value | 6 / 10 | 192.8 | 614.5 |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | 0.579 → 0.585 → 0.706 → 0.747 → 0.733 | 0.7326 | 1.2927 | material >20%, drift at 3, never cleared .25, residual 724.47 per value | 4 / 10 | 97.5 | 549.0 |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | 0.272 → 0.272 → 0.355 → 0.348 → 0.356 | 0.3558 | 0.0366 | drift at 3, never cleared .25, residual 141.56 per value | 5 / 12 | 70.7 | 295.2 |
| [concave_star 97/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b22116810447d1a4/block.json) | 0.236 → 0.242 → 0.345 → 0.372 → 0.361 | 0.3609 | 0.0049 | drift at 3, residual 117.91 per value | 6 / 11 | 138.7 | 566.9 |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | 0.505 → 0.516 → 0.600 → 0.616 → 0.612 | 0.6118 | 0.8695 | material >20%, drift at 3, never cleared .25, residual 410.91 per value | 5 / 12 | 139.3 | 725.0 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | 0.441 → 0.434 → 0.406 → 0.294 → 0.292 | 0.2918 | 0.2543 | material >20%, never cleared .25, residual 199.28 per value | 4 / 12 | 113.2 | 878.0 |

# New data checks and failure paths

320 paired cases. Maximum 96 to 128 refinement change 1.60512e-09 noise standard deviations. Checked every keyed noise draw, sum, returned checkpoint, work total and exposure cap. 17600 requested sweeps across arms. Simulation 963.70 s and scoring 164.29 s summed across workers. Neither is physical acquisition time.

19 failed draws on 13 independent shapes. 15 failures exceeded the material threshold. 3 reached the clock allowance. 18 failed draws had at least .25 loss by the first checkpoint.

## Every joint failure

Stage loss is measured after each completed or retained fit. Invalid polygons score one in this sequence. A valid earlier checkpoint may still be returned. The first drift flag marks an increase of .03 or more from warm-up or the previous valid stage. These are symptoms, not proofs of a unique cause.

| Case | Loss by stage | Return | Material | Diagnostic | Final accepted / tried | Final ms | Total ms |
|---|---|---:|---:|---|---:|---:|---:|
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | 0.614 → 0.624 → 0.553 → 0.543 → 0.519 | 0.5192 | 0.6234 | material >20%, never cleared .25, residual 456.26 per value | 2 / 12 | 122.1 | 777.6 |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | 0.934 → 0.948 → 0.935 → 0.936 → 0.936 | 0.9358 | 4.0349 | material >20%, drift at 1, never cleared .25, residual 1531.48 per value | 4 / 12 | 55.6 | 541.0 |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | 0.897 → 0.908 → 0.892 → 0.893 → 0.893 | 0.8927 | 2.9001 | material >20%, drift at 1, never cleared .25, residual 1646.12 per value | 1 / 8 | 31.0 | 498.1 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | 0.502 → 0.499 → 0.454 → 0.406 | 0.4056 | 0.3989 | clock at stage_4, material >20%, drift at 1, never cleared .25, residual 165.69 per value | 6 / 11 | 109.7 | 899.7 |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | 0.395 → 0.420 → 0.449 → 0.459 → 0.459 | 0.4586 | 0.0639 | never cleared .25, residual 251.69 per value | 3 / 10 | 53.2 | 508.5 |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | 0.451 → 0.476 → 0.435 → 0.486 → 0.457 | 0.4571 | 0.1185 | drift at 4, never cleared .25, residual 200.10 per value | 5 / 12 | 74.8 | 495.7 |
| [concave_star 93/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c95c0cc829b43a7a/block.json) | 0.306 → 0.277 → 0.353 → 0.286 → 0.261 | 0.2606 | 0.0117 | drift at 3, never cleared .25, residual 87.11 per value | 5 / 12 | 79.7 | 526.5 |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | 0.380 → 0.382 → 0.457 → 0.463 → 0.499 | 0.4990 | 0.2045 | material >20%, drift at 3, never cleared .25, residual 73.01 per value | 6 / 11 | 90.9 | 520.4 |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | 0.619 → 0.621 → 0.588 → 0.466 → 0.422 | 0.4219 | 0.3683 | material >20%, never cleared .25, residual 136.10 per value | 6 / 10 | 123.6 | 821.0 |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | 0.502 → 0.506 → 0.510 → 0.458 → 0.386 | 0.3865 | 0.2815 | material >20%, never cleared .25, residual 137.53 per value | 6 / 9 | 76.8 | 639.3 |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc63280fb3bae150/block.json) | 0.501 → 0.504 → 0.510 → 0.425 → 0.357 | 0.3572 | 0.3058 | material >20%, never cleared .25, residual 136.17 per value | 6 / 10 | 76.9 | 601.2 |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | 0.738 → 0.745 → 0.736 → 0.729 → 0.721 | 0.7212 | 1.757 | material >20%, drift at 1, never cleared .25, residual 483.16 per value | 6 / 11 | 94.0 | 699.1 |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | 0.548 → 0.570 → 0.619 → 0.611 → 0.610 | 0.6102 | 0.9139 | material >20%, drift at 1, never cleared .25, residual 548.23 per value | 4 / 11 | 72.5 | 597.0 |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | 0.542 → 0.563 → 0.637 → 0.629 → 0.614 | 0.6142 | 0.9662 | material >20%, drift at 3, never cleared .25, residual 519.66 per value | 4 / 12 | 97.2 | 546.9 |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | 0.518 → 0.536 → 0.562 → 0.571 → 0.558 | 0.5578 | 0.7174 | clock at stage_5, material >20%, drift at 1, never cleared .25, residual 437.87 per value | 6 / 11 | 126.4 | 880.1 |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | 0.546 → 0.563 → 0.545 → 0.523 → 0.479 | 0.4789 | 0.5264 | clock at stage_5, material >20%, drift at 1, never cleared .25, residual 315.64 per value | 6 / 11 | 116.7 | 887.6 |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | 0.237 → 0.242 → 0.318 → 0.330 → 0.316 | 0.3160 | 0.0324 | drift at 3, residual 262.59 per value | 5 / 12 | 62.1 | 585.3 |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | 0.519 → 0.520 → 0.592 → 0.656 → 0.657 | 0.6568 | 1.0043 | material >20%, drift at 3, never cleared .25, residual 461.52 per value | 5 / 12 | 64.7 | 525.3 |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | 0.529 → 0.533 → 0.476 → 0.494 → 0.494 | 0.4936 | 0.4208 | material >20%, never cleared .25, residual 510.71 per value | 5 / 12 | 87.3 | 666.7 |

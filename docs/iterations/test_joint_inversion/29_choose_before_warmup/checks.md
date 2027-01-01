# Before data checks and failure paths

64 paired cases. Maximum 96 to 128 refinement change 2.60699e-12 noise standard deviations. Checked every keyed noise draw, sum, returned checkpoint, work total and exposure cap. 6651 requested sweeps across arms. Simulation 200.98 s and scoring 50.21 s summed across workers. Neither is physical acquisition time.

4 failed draws on 2 independent shapes. 0 failures exceeded the material threshold. 0 reached the clock allowance. 4 failed draws had at least .25 loss by the first checkpoint.

## Every joint failure

Stage loss is measured after each completed or retained fit. Invalid polygons score one in this sequence. A valid earlier checkpoint may still be returned. The first drift flag marks an increase of .03 or more from warm-up or the previous valid stage. These are symptoms, not proofs of a unique cause.

| Case | Loss by stage | Return | Material | Diagnostic | Final accepted / tried | Final ms | Total ms |
|---|---|---:|---:|---|---:|---:|---:|
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | 0.403 → 0.399 → 0.407 → 0.446 → 0.439 | 0.4391 | 0.0753 | drift at 4, never cleared .25, residual 339.21 per value | 4 / 10 | 88.4 | 506.7 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | 0.388 → 0.383 → 0.413 → 0.448 → 0.435 | 0.4353 | 0.1776 | drift at 4, never cleared .25, residual 278.90 per value | 5 / 12 | 68.7 | 405.2 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | 0.474 → 0.467 → 0.423 → 0.429 → 0.349 | 0.3487 | 0.1424 | never cleared .25, residual 152.41 per value | 5 / 12 | 91.5 | 506.5 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | 0.411 → 0.401 → 0.372 → 0.372 → 0.352 | 0.3521 | 0.1168 | never cleared .25, residual 176.40 per value | 6 / 11 | 65.4 | 457.8 |

# Cut duplicate work and check a shorter warm-up

1 January 2027 · Coordinator · User asks to improve runtime and explain
failures and redundant steps each time. Parent [23](../23_rebuild_joint_choices/plan.md).
Use exactly its cases, seeds, methods, checks, limits, timings, paired
analysis and criteria. Source aee1fd067 plus choices.py. Fix the LU
counter by binding the clock check inside the work wrapper. Require
positive modal counts. Repeat all ten arms unmodified as controls.

Cross five and 111 with ordinary six warm steps, reuse with six
(cache_) and reuse with three (short_). Reuse the identical initial
evaluation inside a stage and the order probe at the same state.
Skip the unused terminal warm tangent. Keep final checks and proposals.
Expect identical complete paths for cache versus ordinary. Check this
numerically. Expect 20% time savings from shortening. Reject if upper
added loss exceeds .005 or upper added failures exceed .02 or if
savings are unresolved. Check both joint and similarly costed fixed
before crediting adaptation. Inspect star 5, all new failures, rejected
and small steps per stage. No tuning on regression or validation.

One paired screen, 896 fits, about 90–150 s and 70 MB based on 23.
No further smoke needed for the same checked model prefixes. Stop on
accounting errors. Output results/joint_inversion/2027-01-01_reuse_dev.

`bash experiments/joint-inversion/local/cpu.sh choices.py reuse dev`

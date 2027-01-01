# Choose the fifth pair before warm-up

1 January 2027 · Coordinator · The user wants iterations to fix joint
adaptation with failure, within-stage and runtime checks. This is a
separate acquisition-timing hypothesis after the locked comparison
in [28](../28_check_joint_transfer/plan.md). Leave its policy, outcomes
and conclusions intact. Neither fit nor tune on any prior validation
or regression set. Precommit seed 20270201 for a distinct independent
check if development supports this direction.

**Evidence and prediction.** In [24](../24_reduce_repeated_work/results.md)
short warm-up on four pairs left notch 18 far from its true centre.
Confidence found three gross short-arm failures with large stage-one
cost. Star 5 could fail even when that cost was small. A warning after
warm-up may come too late. Boundaries suggested scoring the fifth pair
using the first readings and the centred circle before any fitting.
Expect fewer gross misses and better mean loss on new poses.

Take the first two frequencies on the first four crossed pairs. At
the same centred circle, project the observed residual through the
whitened Jacobian, discounting its component explained by material.
Score the predicted reduction in variance along this shape direction
while retaining material uncertainty. Take a continuous gradient step
from the nominal pair with at most 12° change per coordinate, one sixth
of the nominal pitch. Keep the nominal pair unless the score improves.
No candidate readings are revealed. No extra fit, restart or grid.
Acquire both frequencies on that pair before any warm-up. Only then
fit as in 27. At stage three acquire the remaining selected frequencies
on all five pairs. This is ten reveal calls instead of nine for delayed
joint and five for fixed. Report this operational cost.

Use 32 supplied development contours and two noise draws as in 23 but
a new pose and noise block, seeds 20270129 and suffix :pose29. One
centred start, same material, clock, cap, CPU, metrics, paired bootstrap
and stopping checks as 27. Run all eight position, order and frequency
switches, earlier order fixed by default at 6,12,22,28,28 when order
adaptation is off, and frozen with stage-one frequency selection.
Compare directstop_five and the unchanged delayed stop_111. The
staged all-off arm should match uninterrupted direct fits. This new
position policy uses measured data before warm-up, so the feedback
from order to position is absent by design. Do not claim that feedback.
Inspect worst, typical and win, each failure and small or rejected
trials within each stage. Check time to first selection and execution.

Keep the new timing for one fresh comparison if full joint improves
mean loss without extra failures versus delayed, or reduces failures
at no more than .005 added loss. Otherwise retire. Include tuned five,
the best new single and two-switch combination and the independent
combination from 27 as rivals before claiming any win. Use original
5% accuracy or 20% mean time criteria and failure limits. This is a
single development screen. No further tuning after the new check.
Budget 704 fits, about 75 s and 60 MB. Stop for accounting errors.
Output results/joint_inversion/2027-01-01_before_dev. Source is the
locked driver plus the new timing and local early_pair.py.

`bash experiments/joint-inversion/local/cpu.sh choices.py before dev`

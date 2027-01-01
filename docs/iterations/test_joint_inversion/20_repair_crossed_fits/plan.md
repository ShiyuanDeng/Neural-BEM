# Rescue crossed fits within the same deadline

1 January 2027 · Coordinator · User “next fix those 20 cases”.
Parent [19](../19_check_fresh_shapes/results.md). Ten failures had
no answer after warm-up. Six had high material error and four had
poor overlap alone. Treat those 64 paired cases as a regression set
from here on. No per-case decisions or truth inputs.

Use the [18](../18_screen_new_shapes/plan.md) development split only
to choose the repair, 32 shapes × 2 draws. Same 16 CPU workers,
one thread each, five pairs, 25 readings, 0.9265184944 seconds.
Keep one centred start, unknown material, real measurements, same
0.4 GHz band-one warm-up. No changes to solver defaults. Exact
manifest, noise and geometry seeds from 18. Source 453fc652d plus
repair.py. Shuffle seed 20270120. Preserve all errors and timeouts.

Expect the warm-up to overfit the first band or consume all the time.
Test capping it at six iterations and limiting each prefix to six
accepted steps, twelve trials. Check the value of extra views by
comparing adaptive selection, the original three crossed pairs alone,
five equally spaced crossed pairs, and the initial three with two
fixed same-site views at 72° and 216° used after warm-up. Also test
a cap on warm-up alone. Run the unmodified adaptive control alongside.
Only measurements actually revealed are available to fitting. Record
preparation separately. Reuse matched signals if available.

Select the lowest failure count then lowest mean loss among repairs
that reduce both compared with control. Keep all results. Failure
and paired shape bootstrap as in 18. Aim to halve failures without
sacrificing successes. Then freeze the winner for all original cases
and a separate unseen block. No tuning on either. Limit 384 fits,
about 1–2 minutes and 120 MB. Stop if timing or data checks fail.
Output results/joint_inversion/2027-01-01_repair_dev.
Run `bash experiments/joint-inversion/local/cpu.sh repair.py dev`.

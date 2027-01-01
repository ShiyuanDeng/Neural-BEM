# Can local diagnostics flag costly link additions?

1 January 2027 · R02 · investigator-placement · parent [04](../04_time_paired_fits/results.md), dd397ab45.
Keep the same [eight cases](../smoke.json), settings, one draw, seeds,
CPU 6 and 5/25 calibration paths. Only reuse saved work. The user
prioritised hard shapes. Use the four easier objects for development
and hold out the four named hard objects for the diagnostic check.
The final losses are known, so this check is exploratory.

**Hypothesis.** Conditioning and curvature identify harms that normalized
loss alone misses. At three and four links on both sequential paths score
the existing next-link action. Its horizon is one more complete fit stage.
A harmful action has an invalid endpoint, protocol failure or a loss rise
above 0.02 against the previous valid checkpoint. No future data in features.
Keep all actions, including those a rule would have rejected.

Use the current raw loss per value, prior-scaled Jacobian condition number,
a central curvature estimate along the weakest scaled direction with
posterior SD multiplier one, and their mean percentile rank. Compare
the predicted shape spread along that direction as a proxy only. There
are no other fitted starts to measure independent disagreement. Retain
13 of 16 per group (nearest to 80%), lowest risk first. Record precision
and recall at every cutoff, labels, feature cost and false rejections.

Require at least two harmful actions on separate hard objects and a
reduction in harmful approvals against residual alone before spending on
a live veto. Otherwise leave the risk decision unresolved and go to R03
with the simple ladder. No new fit, no extra noise, no policy speed claim.
Budget 32 recorded transitions, about 5 s and under 2 MB.
Run once with `bash experiments/joint-inversion/local/cpu.sh risk.py`.
Keep [output](../../../../results/joint_inversion/2027-01-01_check_action_risk/) and errors.

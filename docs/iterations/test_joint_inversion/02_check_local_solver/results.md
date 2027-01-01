# The four-link circle ended with a crossing

1 January 2027 · [Plan](plan.md) · [Trace including the failed assertion](../../../../results/joint_inversion/2027-01-01_check_local_solver/check.json) · Code `34d4b9f66`

**Revise the check.** The trace reached four links and 20 readings in
1.108 online seconds. My assertion required the last valid checkpoint
to use all four links. The fourth fit crossed itself at 1,024, 4,096 and
16,384 outline points despite passing the 512-point test. The policy kept
its three-link checkpoint. Keep this failure and check that fallback.

The crossed prefix reached 120 steps. Link four at 75.704234° and
75.706179° accepted 38 more steps. Fitting took 1.024 s, choice 0.084 s,
simulation 0.555 s. There were 1,388 field factorizations, 17,391 RHS
and 1,190,364 KiB peak RSS. Full check wall time was 31.84 s.

The reference fields, differences and counts were saved before this
assertion. The hidden-value and scoring checks had yet to run. No paired
comparison or accuracy claim. Run the [saved trace check](../03_check_invalid_endpoint/plan.md)
with `bash experiments/joint-inversion/local/cpu.sh verify_saved.py`.

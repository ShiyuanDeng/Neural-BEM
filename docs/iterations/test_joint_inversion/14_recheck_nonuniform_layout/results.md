# The fixed layout repeated its advantage over X

1 January 2027 · [Frozen plan](plan.md) · [Every draw, time, error and interval](tables.md) · [Object means and choices](actions.md) · [State](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/state.json)

**Keep quadrants plus 45° as the simple fixed control.** Compared with
X the mean gain was .03070 [.01281, .04955], or 39.0%, using 56% of
its online time but more readings. Against late the gain was .00824
[−.00171, .01818], or 14.6%. This missed the requirement of a
positive interval against both. Four seen objects limit generalization.

Combining this fixed layout with frequency choice gave the lowest
mean among methods with no failures (.04769 vs .04802). Retain it
as the independent control. Its gain was .00032 [−.00079, .00175],
below the 5% threshold. It needed ten sweeps instead of five, with
the same 25 readings, and had slightly higher material error.

| Four shapes, fresh draws 10–13 | Loss | Area | Ratio error | Fail / 16 | Mean s | Mean reads |
|---|---:|---:|---:|---:|---:|---:|
| Fixed uniform | .07825 | .08403 | .00893 | 0 | .522 | 25 |
| Fixed held | .08232 | .08943 | .01187 | 0 | .622 | 25 |
| Late | .05625 | .05780 | .00979 | 0 | .832 | 22.19 |
| Adaptive X | .07872 | .08291 | .01170 | 0 | .879 | 21.88 |
| Late with frequency choice | .05786 | .05958 | .00906 | 0 | .822 | 22.50 |
| Joint | .16897 | .22581 | .04272 | 5 | .867 | 20.62 |
| Quadrants plus 45° | .04802 | .05005 | .00878 | 0 | .494 | 25 |
| Same with frequency choice | .04769 | .04971 | .00907 | 0 | .500 | 25 |

| Mean loss | Fixed uniform | Late | X | Quadrants plus 45° | Same with frequency choice |
|---|---:|---:|---:|---:|---:|
| C shape | .02742 | .02945 | .04113 | .03463 | .03230 |
| Hook | .05507 | .06422 | .10085 | .04403 | .04403 |
| Cross | .06046 | .06181 | .08779 | .06005 | .06005 |
| Star | .17004 | .06953 | .08511 | .05335 | .05440 |

**Star improved against uniform on all four draws**, including both
common draws. Its losses were .13360, .03665, .01969 and .02347.
Against late it lost badly on draw 10 (.04016 to .13360), then won
the other three. Hook improved against late on every draw. Cross lost
to late on three of four, offset by a larger gain on draw 12.
C shape regressed against late on average, especially draw 13.

Joint failed on C shape once, star once and hook three times.
It deferred 46 of 47 release decisions. Its .16897 mean loss was
more than three times the independent combination's. No evidence
for using it. All 128 answers were valid within the original limits,
5 links, 25 readings, .9265184944088105 s. No execution errors.
CPU 6, one thread, `8cf32d84d`, 170.65 s wall, including 69.06 s
simulation and 11.72 s scoring outside the online clock.

Next [half clock](../15_test_half_time/plan.md) on draws 10–11.
Run `bash experiments/joint-inversion/local/cpu.sh followup.py --batch 15`.

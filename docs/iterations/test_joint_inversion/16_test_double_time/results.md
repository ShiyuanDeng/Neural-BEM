# Late had the lowest mean loss when all five links fit in time

1 January 2027 · [Plan](plan.md) · [All paths, paired intervals and timing](tables.md) · [Object means and choices](actions.md) · [Three matched clocks](clocks.md) · [State](../../../../results/joint_inversion/2027-01-01_test_double_time/state.json)

**Keep late at double time.** Quadrants plus 45° lost 18.4% against
late, an absolute gain of −.00842 [−.03046, .01031]. It still gained
.02707 [.00341, .05072] vs X, or 33.3%. The overall target against
both controls was missed. Four objects limit reliability conclusions.

| Four objects, draws 10–11 | Loss | Area | Material error | Failures / 8 | Mean s |
|---|---:|---:|---:|---:|---:|
| Late | .04574 | .04667 | .00785 | 0 | .924 |
| Fixed uniform | .07616 | .08117 | .00782 | 0 | .491 |
| Fixed held | .07970 | .08611 | .01120 | 0 | .589 |
| X | .08122 | .08750 | .00563 | 1 | 1.215 |
| Late with frequency choice | .04707 | .04808 | .00725 | 0 | .914 |
| Joint | .16466 | .20594 | .04985 | 3 | 1.160 |
| Quadrants plus 45° | .05415 | .05701 | .01104 | 0 | .490 |
| Same with frequency choice | .05190 | .05467 | .01161 | 0 | .493 |

The nonuniform fixed layout still beat uniform on both star draws.
Against late it lost on star draw 10 (.13360 vs .04016) and improved
draw 11 (.03665 vs .04994). Its mean hook loss fell from .05194 to
.03533 vs late, but C shape and cross worsened slightly. X failed on
star draw 11 despite having the best mean material score. Joint failed
on C shape, star and hook on draw 10. No time stops. All methods
paid for five links and 25 readings. Some kept earlier estimates.

**Matched time comparison.** Draws 10 and 11 alone. All shared simulator
records matched across the three clocks. The nonuniform design with
frequency choice led at half and standard time. Late improved from
.2486 to .0566 to .0457 as more links could be used before stopping.
The star loss on draw 11 fell from .12910 at standard time to .04994.
The joint rule still failed three times after time stops disappeared.

These two draws do not replace the [four-draw standard comparison](../14_recheck_nonuniform_layout/results.md).
Use that for the main budget. The simpler fixed nonuniform policy
and its frequency variant are close. Their small difference remains
unresolved. Avoid a claim that adapting all decisions improved accuracy.

One thread, CPU 6, code `a434a0b5b`, 61.59 s wall. All 64 answers
valid within 1.853036988817621 s. No execution errors. Rebuild the
comparison without fitting using
`bash experiments/joint-inversion/local/cpu.sh clocks.py`.

**Stop here.** The planned hard-object comparisons are complete.
A population or transfer claim needs independent objects outside the
authorized split. The two reserve shapes stay sealed. R05 confirmation
and external replays remain out of scope.

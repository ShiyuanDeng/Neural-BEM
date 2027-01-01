# Giving all five links early mattered at half time

1 January 2027 · [Plan](plan.md) · [Every case, time, work and interval](tables.md) · [Decisions and object means](actions.md) · [State](../../../../results/joint_inversion/2027-01-01_test_half_time/state.json)

**Keep the nonuniform layout.** It beat late by .18082 [.04266, .36469]
and X by .08349 [.02380, .17089] with no failures, meeting both
development targets here. At most 5 links, 25 reads and .46325924720440526 s.
Late exposed 3.12 links on average. X never acquired a fourth.
This compares deployable schedules with different amounts of data.

| Four shapes, draws 10–11 | Loss | Area | Material error | Failures / 8 | Mean s |
|---|---:|---:|---:|---:|---:|
| Fixed uniform | .08781 | .09687 | .01405 | 0 | .386 |
| Fixed held | .09767 | .10579 | .01346 | 0 | .403 |
| Late | .24856 | .33937 | .04847 | 4 | .415 |
| X | .15122 | .18561 | .03736 | 2 | .417 |
| Late with frequency choice | .25250 | .34360 | .04794 | 4 | .416 |
| Joint | .29988 | .42380 | .07988 | 5 | .415 |
| Quadrants plus 45° | .06774 | .07211 | .01233 | 0 | .398 |
| Same with frequency choice | .06660 | .07093 | .01235 | 0 | .402 |

The independent combination narrowly led again. Its extra .00114
reduction vs the same fixed layout was below 5% and unresolved.
Against ordinary fixed, quadrants plus 45° gained 22.9% overall,
interval −.00527 to .05516. Star improved on both draws (.18323
to .13360 and .24419 to .14544), hook improved on average, but
C shape and cross worsened on average. Against late and X it lost
on star draw 10. Late's mean hook loss reached .50394.

CPU 6, one thread, `9e469647f`, 33.00 s wall. All 64 estimates
valid and timely. Reused only matching simulator entries. No execution
errors. No population or reliability claim from four objects.

Next [double clock](../16_test_double_time/plan.md) with
`bash experiments/joint-inversion/local/cpu.sh followup.py --batch 16`.

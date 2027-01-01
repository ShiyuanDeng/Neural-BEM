# Joint adaptation lost to a nonuniform fixed layout

1 January 2027 · [Plan](plan.md) · [All 104 paths, resource use and contrasts](tables.md) · [Decisions and object means](actions.md) · [State](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/state.json)

**Retire this order rule as a candidate.** The full method failed on
both star draws and returned poor hook estimates. It lost .12086
[.00147, .24024] in mean IoU loss against the best observed control,
four quadrants plus 45°. This fixed layout emerged on the screening
draws. Check it on fresh noise and retain adaptive X and late.

| Four objects, draws 8–9 | Loss | Area | Material error | Fail / 8 | Mean s |
|---|---:|---:|---:|---:|---:|
| Uniform fixed | .10042 | .11422 | .00933 | 2 | .541 |
| Fixed held | .07332 | .07833 | .00779 | 0 | .614 |
| Late (000) | .09090 | .09705 | .01786 | 0 | .814 |
| Adaptive X | .05810 | .05976 | .00689 | 0 | .879 |
| Quadrants plus 45° | .05080 | .05363 | .00960 | 0 | .576 |
| Frequency only (001) | .06794 | .07199 | .00608 | 0 | .833 |
| Full (111) | .17166 | .20089 | .02783 | 2 | .848 |
| Frozen position input | .17223 | .20151 | .02936 | 2 | .844 |

The nonuniform layout gained 44.1% vs late, .04010 [−.00065, .11127].
It beat late on both C shape, hook and star draws, losing on cross
draw 9 (.06454 vs .04800). Against X it lost on star draw 8 (.13403
vs .05073) and won on draw 9 (.02116 vs .04546). X had lower material
error, p90 loss and boundary distance. Different locations also sample
different noise. More draws are necessary.

**What changed.** The full method chose a different frequency set in
2/8 cases and moved 3/11 position choices. It deferred all 24 proposed
releases, effectively holding at 12 until link four. Both hook paths
stopped at three links. Both star fits reached all five links and
bands, but losses were .36915 and .37150 with large residuals.
Ordinary fixed also failed both star draws. The position-only arm
failed once. Every arm with adaptive order failed both star draws.

The position × order interaction was −.01133 [−.03472, .00085] at
fixed frequencies and .00036 [−.00001, .00069] at chosen frequencies.
Freezing the position input changed link four in five of six matched
acquisitions. The full method gained only .00057 [−.00013, .00136]
against that control. No practical feedback benefit. Frequency alone
improved on late mainly on star but trailed the strongest controls.

One thread, CPU 6, code `c199857e3`, 129.03 s wall. All 104 returned
valid estimates by .9265184944088105 s. Checks covered the 5/25 caps,
ordered exposures, noise keys and work totals. Full and frozen used
the same initial fit and frequency set. No execution error. Different
numbers of completed steps preclude a matched-work claim.

Next test quadrants plus 45° on new paired draws with
`bash experiments/joint-inversion/local/cpu.sh followup.py --batch 14`.

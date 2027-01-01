# Late helped C shape on one draw at four links

1 January 2027 · [Plan](plan.md) · [Every path, timing and paired interval](tables.md) · [State](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/state.json)

**Keep late for four links.** The prediction that fixed might win
did not hold. Late had the lowest mean loss with no failures.
Against fixed it gained .00434 [−.00002, .01304] or 8.1%.
Against X the gain was .01492 [−.00105, .03436] or 23.3%.
Both intervals include zero. Mean material error rose slightly vs fixed.

| Four objects, draws 6 and 7 | Loss | Area | Ratio error | Failures / 8 | Mean s |
|---|---:|---:|---:|---:|---:|
| Fixed | .05344 | .05490 | .00647 | 0 | .670 |
| Fixed held | .25123 | .35627 | .03972 | 3 | .763 |
| X | .06402 | .06581 | .01040 | 0 | .838 |
| Late held | .11902 | .12972 | .01720 | 1 | .745 |
| Late | .04910 | .05044 | .00698 | 0 | .585 |

The gain over fixed came from C shape on draw 6 (.05708 to .02230).
C shape on draw 7, hook and cross barely changed. Star worsened by
.00005 on draw 6 and was unchanged to five decimals on draw 7.
X beat late on cross twice but lost on hook twice. Fixed held failed
on C shape and both hook draws. Late held failed on C shape.

CPU 6, one thread, `4c7b799d4`. All 40 answers valid within
.9502000230248085 s, four links and 20 readings. No overruns or
execution errors. Wall 45.82 s. Four seen shapes, exploratory only.

Next [six-link plan](../11_compare_at_six_links/plan.md) unchanged.
Run `bash experiments/joint-inversion/local/cpu.sh followup.py --batch 11`.

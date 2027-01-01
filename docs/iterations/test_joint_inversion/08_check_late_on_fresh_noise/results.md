# Late repeated the star gain against fixed on all four fresh draws

1 January 2027 · [Frozen plan](plan.md) · [Every object and draw, timing, material, failures and paired intervals](tables.md) · [State](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/state.json)

**Keep late as the five-link control.** It had the lowest mean loss
among methods with no failures. Keep adaptive X as the position control.
Late met the star repeat criterion and the 5% point target against all
four rivals. Every paired 95% interval included zero. The general
advantage and reliability margin remain unresolved.

| Four objects × four fresh draws | Mean loss | Area error | Material error | Failures | Mean s | Mean boundary p95 mm |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | .09705 | .10967 | .01769 | 3 | .516 | 4.88 |
| Fixed held | .07782 | .08399 | .01039 | 0 | .577 | 3.66 |
| Adaptive X | .06369 | .06563 | .01080 | 0 | .879 | 2.53 |
| Late held | .11623 | .16183 | .02589 | 3 | .808 | 17.43 |
| Late | .05084 | .05237 | .00856 | 0 | .774 | 3.38 |

| Object mean loss | Fixed | Fixed held | X | Late held | Late | Late material error | Late s |
|---|---:|---:|---:|---:|---:|---:|---:|
| C shape | .03387 | .03387 | .05037 | .04467 | .03535 | .00617 | .762 |
| Hook | .05054 | .05054 | .08202 | .32850 | .04921 | .00904 | .879 |
| Cross | .05088 | .05088 | .07718 | .05088 | .05088 | .00482 | .712 |
| Star | .25293 | .17600 | .04519 | .04088 | .06791 | .01421 | .741 |

Late cut mean loss by 47.6% against fixed, 34.7% against fixed held,
20.2% against X and 56.3% against late held. Absolute gain vs fixed
was .04622 [−.00078, .13877]. Against X it was .01286 [−.01046, .02956].
Late cost 50% more time than fixed, 12% less than X. X had better
mean boundary distance. Late had lower p90 loss (.0661 vs .0910).

| Star loss | Fixed | Fixed held | X | Late held | Late |
|---|---:|---:|---:|---:|---:|
| Draw 2 | .16889 | .16369 | .04084 | .03464 | .14274 |
| Draw 3 | .26437 | .18832 | .03837 | .05028 | .05028 |
| Draw 4 | .32138 | .18794 | .03580 | .04473 | .04473 |
| Draw 5 | .25710 | .16405 | .06576 | .03386 | .03386 |

Late beat both terminal controls on all four star draws but lost to X
on three and trailed late held on draw 2. Late reached all five bands
on four draws, fixed on two. Even a valid full-band fit can be wrong.
Fixed failed on star on draws 3–5. Late held failed on hook on draws
2, 3 and 5. Those six outcomes stayed in the averages.

**Regressions.** Late used only four links on star draw 2 and its
boundary error was large. On hook, late improved draws 2 and 4 but
worsened draw 5 by .01587 vs fixed. C shape worsened by .00595 on
draw 2. Cross stayed within .00001 of fixed. The star advantage over
fixed explains essentially the whole mean change.

All 80 paths returned valid estimates within five links, 25 readings and
0.9265184944088105 s. The actual number used varied. No execution
error or overrun. CPU 6, one thread, code `54c28a6cf`, 93.96 s wall.
Draws 2–5 alone, paired by tuple, grouped by object. Four seen shapes
limit inference. Keep these results separate from [selection](../07_repeat_on_paired_noise/results.md).

Next [calibrate four and six links](../09_calibrate_four_and_six_links/plan.md)
with `bash experiments/joint-inversion/local/cpu.sh calibrate.py`.

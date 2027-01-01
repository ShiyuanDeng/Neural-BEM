# Late fixed links gave the lowest mean loss over two draws

1 January 2027 · [Plan](plan.md) · [Draw 0](../06_compare_link_and_mode_timing/results.md) · [Draw 1 cases, times and work](tables.md) · [Combined estimates](combined.md) · [State](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/state.json) · [Rows](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/results.csv)

**Retire early held as the lead.** Its hard mean loss of 0.07262 beat
ordinary fixed by 23.1% but lost to adaptive X by 4.3% and to late by
68.6%. It lost to fixed on draw 0 and X on draw 1. The change in early
gain with holding was 0.00252 [−0.00277, 0.00947]. No feedback claim.

| Hard mean loss | Draw 0 | Draw 1 | Combined | Area | Ratio error | Failures / 8 | Median s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed | .0697 | .1192 | .09441 | .10471 | .01027 | 1 | .493 |
| Fixed held | .0428 | .0757 | .05925 | .06265 | .00893 | 0 | .662 |
| Adaptive X | .0758 | .0634 | .06959 | .07188 | .01097 | 0 | .879 |
| Late | .0443 | .0419 | .04308 | .04402 | .00594 | 0 | .876 |
| Late held | .0486 | .0426 | .04560 | .04676 | .00746 | 0 | .878 |
| Early held | .0713 | .0740 | .07262 | .07723 | .00756 | 0 | .810 |

Late reduced loss on star from .14936 to .05041 and .33716 to .02804.
On draw 1 fixed failed the .25 loss limit despite a valid full-band
answer. Fixed held improved on fixed both times but returned a three-band
fallback on draw 1 (.16336). Late used four links then five respectively.
Its path to a valid high-frequency fit may explain the difference.

Late changed C shape and cross by less than .00001 against fixed.
Hook improved by .00264 then worsened by .00003. On draw 1 late hurt
peanut (.04523 to .06591) and circle (.02878 to .03803).
Across eight, late had .04512 vs fixed .07093 and X .07103.
The hard gain over fixed was .05134 [about zero, .15303].
The 95% interval resamples four objects with both draws kept together.
These seen shapes cannot establish reliability.

One thread on CPU 6, source `3e20aabd2`, draw 1 wall 60.12 s.
[Checks](../../../../experiments/joint-inversion/local/paired.py) verified
all 112 paths against five links, 25 reads, 0.9265184944088105 s,
the keyed noise, saved checkpoints and work counters. All returned valid
estimates, one accuracy failure. Selection and exposure differed by arm.

Late emerged after seeing the outcomes. Check it on four fresh draws
under the same cap before choosing an incumbent.
Run `bash experiments/joint-inversion/local/cpu.sh followup.py --batch 8`.

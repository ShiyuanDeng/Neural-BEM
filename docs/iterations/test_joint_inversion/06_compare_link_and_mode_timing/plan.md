# Compare link timing and mode release on the same readings

1 January 2027 · R03 · investigator-placement · parent [05](../05_check_action_risk/results.md) · source 7b342deca

The user wants accuracy gains on harder simulations. Report C shape,
hook, cross and star separately as [registered before timing](../04_time_paired_fits/plan.md).
Keep all eight smoke cases and no reserve. Use [02's settings](../02_check_local_solver/plan.md)
and identical draw 0 acquisitions from 04. No veto, grid, restart or
shape-specific decision. Preserve every outcome.

**Hypothesis.** Giving the fit a fourth uniform link before widening the
outline will reduce ambiguity and save late work. Delaying the release
at 0.6 GHz may help when observations are sparse. [33](../../choose_measurements_actively/33_delay_shape_modes_on_fixed_pairs/results.md)
and [35](../../choose_measurements_actively/35_compare_nodal_reception/results.md)
disagreed on whether star needed this change. [40](../../choose_measurements_actively/40_combine_pair_choice_with_band_release/results.md)
suggested buying the next reading earlier.

## Design

- Re-run the uniform terminal **fixed** and crossed **adaptive** X methods
  of [04](../04_time_paired_fits/plan.md) with actual deadline control.
  Include **fixed_hold** as a second terminal schedule.
- The timing comparison uses 04's five uniform links. All four paths
  warm up on the same first three. **Late** adds link four after
  the five stages, then refits. **Early** adds link four immediately
  after stage one. Both add link five after the full band on four links.
  Both use the same stage limits and common wall cap. The different
  numbers of continuation steps are charged. This tests delivery
  under equal time, without a claim of equal realized matrix work.
- Cross timing with regular release (6, 12, 16, 22, 28) or hold
  (6, 6, 16, 22, 28). This isolates two fixed schedules. A later
  adaptive-order claim requires its own control.

Limit each path to five placements, 25 complex readings and
0.9265184944088105 s online, the p90 fixed reference from 04.
Use CPU 6, one thread and the same setup. Reserve 50 ms for returning
an estimate or finishing an in-flight operation. Check the clock within
trials and choices. Keep the last valid measured checkpoint, including
a valid accepted update at interruption if available. A missing
timely answer scores loss 1. Keep and flag any overrun. Acquisition,
simulation and scoring stay outside online time. Charge actual reads.

## Analysis

Prioritize **early_hold** against fixed and adaptive. Require mean loss
at least 5% lower than each, no added failures, and check both signs
on new paired noise. Report remaining controls, per-case losses, old
area metric, relative permittivity error, boundary p95, failures,
actual timings and resource use. Report the difference between early
gain with and without holding. Use 5,000 paired shape resamples with
04's seed and 95% intervals, exploratory only. Compare the mean with
the best fixed-schedule control. Keep negatives.

[Cases and methods](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/) · 56 paths,
shuffled with seed 2027010104. Budget 80 s and 15 MB. All paths use the
same simulated cache per shape. One complete block per object, no repeat.
Save errors. Resume unfinished blocks with the same command and
`--resume` only after checking the reason.

```bash
bash experiments/joint-inversion/local/cpu.sh release.py --draw 0
```

Repeat on [independent noise](../07_repeat_on_paired_noise/plan.md) with
no tuning. Any broken cap enforcement requires repair before a claim.

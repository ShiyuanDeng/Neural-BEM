# Recheck nonuniform layout

1 January 2027 · investigator-placement · R04 · parent
[13](../13_cross_position_order_and_frequency/results.md) · source 41bf78306.
Freeze the three clock comparisons together before opening any new draw.
The assignment calls for equal budgets, the strongest controls and both
gains and regressions. Expect the fixed nonuniform layout to improve on late and X by breaking the regular spacing. It may still harm cross.

**Design.** Use [13's data, instrument and algorithms](../13_cross_position_order_and_frequency/plan.md),
hard four only, one centred start, no grid. Compare four quadrants plus
45° with late (000), X, uniform terminal fixed, fixed held, the strongest
single change from late (frequency only, 001), the full 111 rule as a
negative control, and independently selected components. For the last
arm combine the nonuniform layout, ordinary release and 001 frequency
rule from the first fit, now on all five initial links. No retuning.
Every method may use the nine-frequency menu. These controls have
different development histories. No claim of exhaustive optimization.

**Limits.** CPU 6, one thread, 5 ordered links, 25 readings,
0.9265184944088105 s online (1 times T5), same 50 ms
reserve, trial and stage limits. Retain all failures and fallbacks.
Noise seed 2027010102, suffixes 10–13 paired by tuple on the four hard
objects. All draws are new to this three-clock study. 15 and 16 reuse
only simulator entries for matching requests from 14, never choices
or estimates. Charge all exposures. Report each clock separately,
comparing the same two draws for clock sensitivity. Shuffle seed
2027010114, independent fits. Same material and boundary scoring as 08.

**Decision.** Require 5% lower mean loss vs late and X, positive
paired 95% intervals and no added failures. Compare all other controls
and mark weaker results. Check if the nonuniform layout also beats
ordinary fixed on star on both common draws. Report per-object scores,
p90, material, harms, timing and work. Use loss one for invalid or
missing. Resample four object means 5,000 times, seed 20261231.
Four objects cannot support a population or 2% safety claim. Select
the lowest mean among methods with fewest failures at each clock as
a development control. Stop at these evidence limits after all three
clocks unless a specific, supported follow-up is warranted.

[Registered outputs](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/).
Budget 128 paths, 190 s estimated from 13 including
simulation and scoring, 30 MB. Stop claims on accounting failure.
Use `--resume` only after checking unfinished blocks.

```bash
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 14
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 14 --report > docs/iterations/test_joint_inversion/14_recheck_nonuniform_layout/tables.md
bash experiments/joint-inversion/local/cpu.sh actions.py results/joint_inversion/2027-01-01_recheck_nonuniform_layout > docs/iterations/test_joint_inversion/14_recheck_nonuniform_layout/actions.md
```

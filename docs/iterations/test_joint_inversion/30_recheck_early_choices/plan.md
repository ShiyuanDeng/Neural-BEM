# Recheck early placement with a fresh locked comparison

1 January 2027 · Coordinator · Source e667b41cb.
The user asks for joint adaptation with diagnoses of failed shapes,
redundant work and runtime. [29](../29_choose_before_warmup/results.md)
improved over delayed purchase on changed development poses but still
lost to tuned fixed. Expect fewer severe misses against delayed, with
no clear gain against fixed. Stop after this independent comparison.

Use seed 20270201 registered in 29 for 160 new validation shapes
and poses, two paired noise draws each. Check no overlap with earlier
manifests. Keep all other settings, accounting, limits, failure
definitions and bootstrap rules from [28](../28_check_joint_transfer/plan.md).
One centred start, five pairs, 25 readings, .9265184944088105 s. No
test or shift. Keep acquisition calls separate from online compute.

Primary rivals are directstop_five and independent_110 as in 28.
Compare before_111 with both at 97.5% intervals. Include stop_111,
best single before_001, best pair before_101 and before_frozen.
Other comparisons are descriptive. Require 5% relative gain, positive
intervals and upper added failure at most .02. Efficiency needs 20%
less mean time with savings interval above zero, upper added loss at
most .005 and the same reliability test. Report exact conservative
bounds too. No claim of feedback from order to position.

With 160 shapes the prior development gain of .02253 over delayed
is about twice its estimated standard error after scaling the dev
interval to this size. A 5% effect against tuned five could require
far more. This is a bounded check for large effects. No tuning or
repeat. Stop for accounting faults. Check individual failures, a win,
typical and worst, late work and all decisions. Allow about 4–5 minutes,
200 MB, 2,240 paths based on 28. Save results/joint_inversion/2027-01-01_early_new.

```sh
python experiments/joint-inversion/make_shapes.py --split validation --count 160 --seed 20270201 --out results/joint_inversion/2027-01-01_early_new/contours
bash experiments/joint-inversion/local/cpu.sh choices.py early new directstop_five independent_110 stop_111 before_001 before_101 before_frozen before_111
python experiments/joint-inversion/local/check_locked.py early
python experiments/joint-inversion/local/report_choices.py results/joint_inversion/2027-01-01_early_new before_111
```

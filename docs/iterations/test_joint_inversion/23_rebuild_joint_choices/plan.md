# Rebuild joint selection on the bounded fit

1 January 2027 · Coordinator · [20](../20_repair_crossed_fits/results.md)
and [22](../22_diagnose_joint_failures/plan.md). User asks to iterate on
joint adaptation, diagnose each failed shape, redundant steps and runtime.

**Hypothesis.** Taking the fifth pair before the third stage should avoid
losing it to the clock. Releasing detail early when the data support it may
break the symmetry between a star and five equally spaced pairs. Compare
all eight switches on the same four initial pairs and same step caps.
Five is the concurrent [21](../21_recheck_crossed_fits/plan.md) control.
The staged 000 isolates deferring pair five. Fixed decisions use the same
angles, frequencies and orders as five. Digits mean position, order and
frequency in that order.

* First four crossed views at 0, 72, 144 and 216 degrees. Use 0.4 and
  0.6 GHz first. After the second fit choose the last three frequencies
  by conditional information in adjacent menu pairs, then optimise the
  fifth transmitter and receiver continuously from the fifth crossed
  pair, retaining its nominal position if better. Charge all probes.
* At stages 2–4 consider the next level of detail one stage early if
  the entry residual exceeds noise and the new block loses at least
  20% prior variance on average after accounting for all other variables.
  Retain the ordinary release otherwise. Finish with 28 parameters.
  Frozen repeats 111 with the first stage fit for both acquisition choices.
* Keep six warm steps, then six accepts or twelve trials per stage.
  Record each proposed trial, cost drop, accepted state and elapsed time.
  Count consecutive duplicate entry evaluations, rejected trials and
  accepted drops below 0.1% separately. None alone proves wasted steps.
  Compare shape loss offline, including before and after the last step.
  Check the nominal schedule, consumed decisions and missed stages.

Use [17](../17_test_supplied_contours/plan.md) smoke then
[18](../18_screen_new_shapes/plan.md) development without changes to
hashes, seeds, scoring, hardware, paired bootstrap, pose or noise.
One centred start, unknown material, contrast 4 simulation, modal band
one then nodal, 5 placements, 25 complex readings, 0.9265184944088105 s.
Time all decisions, fits and checks, exclude simulation and scoring.
Separate reveal calls proxy sweeps. No hardware timing claim. CPU only.
Shuffle seed 20270123. Source 148fe3418 plus local choices.py.
No test or regression tuning. Precommit fresh validation seed 20270131
for the final comparison only.

Expect fewer than 21 failures from the old joint path and full exposure.
Seek 5% lower loss than five and the best independent rival with positive
paired intervals and upper added failure bound at most 2 points. Secondary
efficiency target throughout is 20% lower mean online time with positive
savings interval, upper added loss at most .005 and same reliability.
Screen only. Inspect worst, typical and win, all failures by shape,
position by order interaction at each frequency setting and overhead.
Retain simpler method if unresolved. Revise the diagnosed mechanism.
Stop on accounting errors. No duplicate launches. Eight smoke cases then
64 development cases, ten arms, about 1–3 minutes and 300 MB based on
20. Output results/joint_inversion/2027-01-01_choices_{smoke,dev}.

```sh
bash experiments/joint-inversion/local/cpu.sh choices.py choices smoke
bash experiments/joint-inversion/local/cpu.sh choices.py choices dev
```

## 13:00 · Smoke stopped for a frequency cache error

[First pass](../../../../results/joint_inversion/2027-01-01_choices_smoke/state.json)
had ten exceptions in 80 paths. On two objects the first precision
calculation entered through an order decision inside a temporary prefix.
Looking up the default model there cached the active shorter prefix as
the full ladder. The fifth stage then received the wrong number of rows.
Retain this pass and invalidate comparisons. Bind all five default models
before changing any prefix. Check model identity and paired five results.
Repeat smoke once as choices2, then dev as choices2 if clear. Same costs.

```sh
bash experiments/joint-inversion/local/cpu.sh choices.py choices2 smoke
bash experiments/joint-inversion/local/cpu.sh choices.py choices2 dev
```

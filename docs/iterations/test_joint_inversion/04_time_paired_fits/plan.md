# Time paired fits on five placements

1 January 2027 · R01 · investigator-placement · parent [03](../03_check_invalid_endpoint/results.md)
· source 412ccc850. The user asked to follow the supplied queue.
Keep [02's contract, CPU 6, versions and seeds](../02_check_local_solver/plan.md).
The eight [smoke](../smoke.json) objects each get draw 0. No reserve,
external inputs, grid search or additional starts.

**Hypothesis.** Continuing after links four and five costs more than
choosing the links. Reject that explanation if the mean extra time on
the same chosen readings is no larger than mean selection time.
An extra 20% time without a 0.005 reduction in mean shape loss and
no new failures is a reason to simplify. This is a timing comparison,
not tuned confirmation.

## Paired controls

Use 5 placements, 25 readings and one start. Allow all scheduled work,
with a 300 s emergency limit per path. Fix the 5-link clock at the p90
of the eight first terminal fixed times. If that reference fails to
produce valid geometry on more than two shapes, keep its time as a
provisional scale only. Do not truncate these calibration runs.

- **fixed** has all five uniform same-site links from the beginning.
  Take every second site around the five-site ring.
- **sequential** uses those exact values, three links then one at a
  time, carrying the last state. No reinitialisation.
- **adaptive** uses the three crossed links and X score of 02.
  For each new pair refine both angles from one public seed, 60° then
  180° with Rx 25° ahead. No other angular start.
- **chosen_replay** takes the same adaptive readings in the same order
  without selection. Require identical fits. **terminal_replay** takes
  all five chosen links at once. Both are diagnostic replays borrowing
  the adaptive design, with no claim of free acquisition.

Randomize the case and feasible method order with seed 2027010103,
respecting the dependency on adaptive. Run a small public solver warm-up
before timing and repeat fixed timing on the first shuffled case to
check jitter. One thread, no GPU. Count initialization, trial failures,
online decisions and all field work. Charge all exposures, even if the
last valid checkpoint came earlier. Use 03's fallback, check timing,
exposures and data equality. Exclude simulator calls and after-fit scoring.

## Analysis and launch

Use 03's scoring, loss one for no valid return. Count a failure for such
a return, loss at least 0.25 or ratio error over 20%. Summarize fixed
against sequential and adaptive, then terminal replay against chosen
replay and chosen replay against adaptive. Use 5,000 paired shape
resamples, seed 20261231, 95% intervals. Inspect the worst, middle and
best adaptive changes. Report all forms of harm. No safety claim from
eight seen shapes.

41 timed paths. Expect 75 s from the 1.11 s four-link trace plus synthesis
and scoring, under 20 MB. Save per-case blocks and retain every error.
Resume by the same command with `--resume` for missing complete cases only.
Stop on inconsistent instrumentation. Earlier runs stay frozen.

```bash
bash experiments/joint-inversion/local/cpu.sh timing.py --pairs 5
```

[Cases](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cases.csv) ·
[Methods](../../../../results/joint_inversion/2027-01-01_time_paired_fits/methods.json) ·
[Output](../../../../results/joint_inversion/2027-01-01_time_paired_fits/)

## Priority subset registered before the first launch

The coordinator relayed “when i wake up i expect to see clear improvements
on either harder shapes we simulated or publicly available datasets which
should be mentioned in the report you predecessor got”. Report C shape,
hook, cross and star separately from the full eight. Keep all five paths,
settings, metrics and analyses above unchanged. Show individual paired
results in follow-ups and repeat on new noise. No per-shape tuning.
Keep both reserve shapes sealed. No external data in this assignment.

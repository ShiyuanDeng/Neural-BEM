# Check the locked joint policy on unseen shapes and the old failures

1 January 2027 · Coordinator · Parent [27](../27_compare_separate_choices/plan.md).
User asks whether joint adaptation can be fixed, including failure,
within-stage work and runtime checks. Stop after this check. Keep test
and shift sealed. No changes from either evaluation. Use the complete
policy from 27. Five placements, 25 readings, .9265184944088105 s,
one centred start, same hardware, shuffle, noise, material, mesh,
scoring, fallback, instrumented work and timing as 23–27. Record
separate calls and simulation time. No estimate of scanner time.
All methods use single-threaded CPU float64. Parallel wall clocks
are exploratory. The policies have no access to evaluation losses.

* Regression only. Reuse all 32 original shapes and draws from 19 with
  their original poses and noise. Recheck old success and failure counts
  separately. No retuning. Do not combine these cases with new evidence.
* Independent validation. Seed 20270131 registered in 23 before development.
  Generate 160 contours, 40 per family, pose seed 20270131 with split 3.
  Verify manifest, no prior hashes, polygons and forward convergence.
  Two paired draws each. Preserve all timeouts, exceptions and failures.
  Truth and acquisition generation are outside the measured fit.

Report lower is better shape loss, cases with loss at least .25 or
material error above 20% or no valid timely answer, plus work and
failure paths as in 27. Average draws and bootstrap 5,000 paired whole
shapes with seed 20261231. Require 5% improvement with positive 97.5%
interval against both primary rivals and 95% upper added failure bound
at most two points. Also check the conservative exact upper bound on
shapes with any new failure. Examine 20% time savings only against
matched rivals with positive savings and upper added loss at most .005.
Other contrasts are descriptive. No feedback claim without an interaction
and a win against frozen. No extrapolation beyond this simulation.

## Locked comparison

Primary rivals directstop_five and independent_110. Also include
original five, best single stop_010, best pair stop_110 and stop_frozen.
Candidate stop_111. See 27 for selection and source 8b69bfe0d. Only
the split reader and report labelling change with this lock. Expect
lower loss but uncertain interaction. Stage-five plateau stopping,
reuse and cheaper warm-up apply to all except original five.

The two development SDs .02377 and .02720 imply roughly 652 and 808
shapes to resolve a 5% relative gain. This quick validation targets
the larger observed gains (.00711 and .00855, roughly 108 and 100
shapes) and allows an exact upper bound below .02 with zero new
failing shapes. Round up to 160 for family and CPU balance. This
cannot reliably resolve a marginal gain. Total 448 regression and
2,240 new paths. Allow 4–6 minutes and 250 MB based on 27.
Check the regression records before launching new, no duplicate runs.
Stop for accounting errors only. Preserve all failed paths.

```sh
bash experiments/joint-inversion/local/cpu.sh choices.py locked regression five directstop_five independent_110 stop_010 stop_110 stop_frozen stop_111
python experiments/joint-inversion/make_shapes.py --split validation --count 160 --seed 20270131 --out results/joint_inversion/2027-01-01_locked_new/contours
bash experiments/joint-inversion/local/cpu.sh choices.py locked new five directstop_five independent_110 stop_010 stop_110 stop_frozen stop_111
```

Outputs under results/joint_inversion/2027-01-01_locked_{regression,new}.
For each directory run the following from the repository root.

`python experiments/joint-inversion/local/report_choices.py DIRECTORY stop_111`

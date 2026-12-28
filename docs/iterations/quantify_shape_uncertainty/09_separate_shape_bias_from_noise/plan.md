# Separate repeatable shape error from noise

28 December 2026. The user said “go” on shape-model error and curvature
warnings after the handoff. I chose to start with a descriptive reading of
the [saved pairs](../08_check_a_wider_shape_family/results.md). The hit
counts are already known. This is a new analysis of the same observations.

## Questions

1. Does the typical error persist at the same parts of the outline as
   noise changes? Does the reported local spread describe the scatter?
2. Where C helped, did it move the fitted outline, increase its width,
   or need both? Could any choice between the two existing bands cover
   the −4 control?

## Data and comparisons

Use the three versions of the fresh MANY object, with 100 paired noise
draws each, plus the 100 centred-search attempts on +2. Keep the lost
search and other missing results. Use the saved A and C fits, known
noise, two-resolution candidate rule and warnings as recorded. No new
observations, physics, refits, tuning or changes to the default path.
Check the activity 08 hashes and match every stored score used.

For each of 4,096 fixed true points find the nearest point on the
fitted curve. Sign the error positive when the fit extends beyond
the truth along the fitted outward normal. Reject a projection with
bad stationarity, curvature or winding. Match [08's sampled
decision](../../../../experiments/check_local_coverage/score.py#L17)
with the interpolated deviation and simultaneous multiplier at the
foot of each projection. Compare the 512-point subset.

Use all available checked minima first to avoid filtering on misfit.
Repeat for candidates and for joint A and C candidates. Require both
projections for a paired geometric comparison. Count missing fits and
unresolved projections. Keep every attempt in per-attempt hit counts.

At each true point take the mean signed error and sample variance over
draws. Weight positions by true arc length. Report the root mean square
(RMS) of the mean error, the square root of the averaged variance and
the RMS of the fitted standard deviations in mm. Subtract the estimated
variance of the mean from squared mean error before averaging to estimate
squared bias. Retain a negative estimate as sampling uncertainty.

As a separate check use the first 50 and last 50 draws. The weighted
inner product of their two mean errors estimates repeatable squared
error without counting independent fluctuations. Call the repeatable
component dominant here only if both estimates exceed the average
variance. Report the scatter relative to the predicted spread. These
are descriptions for each fixed object, with no population test.

On shared candidates, put each fitted centre's absolute errors against
each band's local half-widths at corresponding true points. Count all
four combinations and split gains and losses according to which swaps
would suffice. Swapping widths uses truth, so it cannot select a model
on real data. Also count attempts where either complete original band
hits, an upper bound on selecting just one returned band. Check where
the two bands miss at the same true sample. For a stronger witness use
a disk bound over 8,192 nodes of each fitted curve. Include the maximum
arc step to the nearest node and the maximum interpolated width change
within half a step. One true point outside all enlarged disks of both
curves proves a shared miss for the interpolated bands.

## Budget, outputs and commands

Read up to 800 existing family records once, on one CPU thread. No
workers, solver calls, GPU or new data. Write the per-pair scores,
summaries and input hashes in
[`results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/`](../../../../results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/).
Keep the report and figure here. Check the decomposition on circles
and the actual counts against the archived scores.

```bash
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 PYTHONPATH=solvers:.
py=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$py" -B -m unittest experiments.separate_shape_bias_from_noise.test_analysis
"$py" -B -m experiments.separate_shape_bias_from_noise.analysis
"$py" -B -m experiments.separate_shape_bias_from_noise.plot
```

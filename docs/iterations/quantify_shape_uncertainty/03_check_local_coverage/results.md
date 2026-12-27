# Check local coverage on three fixed shapes

**The scalar intervals worked locally on these exact-model cases. The
outline band could fail even when every local check passed.** In one
MANY case with a missing harmonic, area covered 96 times, permittivity
99 times and the outline only 29 times in 100 draws.

A search from the circle changes what the user actually receives.
For exact shapes it returned a checked interval on 445 of 900 attempts.
Area covered in 434 of those 445, or 434 of 900 attempts overall.

[Plan](plan.md) · [Cell counts and Wilson intervals][rates] · [Bias and widths][summary] · [Paired draw scores][scores] · [Raw fits][records]

## What was compared

Each of three fixed objects was measured with 20, 40 and 80 real
components. There are 100 independent noise draws per object and layout.
All comparisons within a draw reuse the same standard noise. These are
repeated measurements of three objects, not 900 independent shapes.

**Local** starts at truth in family A, or at the base A shape before
adding an omitted order +2 term to make the data. **Search** starts with
the E2 circle and estimated material. It projects a valid default end
once and refits A. Only the experimental A fit supplies an interval.

A **checked minimum** passes the stationarity, rank and small-step checks.
This does not rule out a saddle. A **candidate** also passes the data
threshold at both resolutions. **Trusted** means no existing local warning
at that candidate. Missing outputs stay in the all-attempt denominator.

## Primary result for exact shapes

The planned tests were one-sided checks for undercoverage of the nominal
95% log area and log permittivity intervals at local checked minima.
There were 100 such fits in each MIDDLE and MANY cell, before data
or trust filters. Entries are hits out of 100.

| Object | MIDDLE area | MIDDLE permittivity | MANY area | MANY permittivity |
|---|---:|---:|---:|---:|
| 0 | 99 | 96 | 97 | 95 |
| 1 | 98 | 96 | 97 | 98 |
| 2 | 95 | 94 | 97 | 98 |

None of the 12 exact binomial tests rejected at 5% with Holm adjustment.
The smallest unadjusted probability was 0.384. For 94 hits, the 95%
Wilson range is 87.5% to 97.2%. This test cannot establish exact nominal
coverage or rule out smaller errors. It does not test overcoverage.

Counts across the six primary cells below summarize the other requested
levels descriptively. Each quantity has 600 trials per model. The added
harmonic is 10% of radius throughout, with phase fixed per object.

| Nominal | Exact area | Exact permittivity | Omitted area | Omitted permittivity |
|---|---:|---:|---:|---:|
| 50% | 322 | 298 | 270 | 255 |
| 80% | 513 | 499 | 468 | 432 |
| 90% | 561 | 551 | 534 | 507 |
| 95% | 583 | 577 | 570 | 545 |
| 99% | 598 | 596 | 597 | 577 |

At 95%, median log-area half-widths were 0.0883, 0.0252 and 0.0154
from FEW through MANY in the exact model. With the extra harmonic they
were 0.0928, 0.0252 and 0.0153. The comparable widths can hide bias.

![Local coverage by object, layout and estimand](figures/conditional_coverage.png)

## Joint region and whole outline

These diagnostics use exact-model local checked minima. The rise is
the difference from the fitted misfit to the misfit at the true state.
It uses the eight-coordinate chi-square reference, as does the local
ellipsoid. The last column applies a pointwise multiplier to the entire curve.

| Layout | Checked | Ellipsoid | Misfit rise | 95% band | 1.96 over whole curve |
|---|---:|---:|---:|---:|---:|
| FEW | 299 | 249 | 291 | 265 | 187 |
| MIDDLE | 300 | 281 | 287 | 283 | 177 |
| MANY | 300 | 288 | 288 | 292 | 159 |

On FEW the linear ellipsoid missed 50 of 299 while the rise missed 8.
Every exact-model rise was nonnegative within tolerance. The 95% joint
counts agree at the two solver resolutions. No eight-coordinate truth
exists for the omitted model, so it has no corresponding joint score.

The exact-model band multipliers ranged from 2.87 to 3.06. A multiplier
of 1.96 covered only 523 of 899 full curves. Even the simultaneous
construction gave 83 of 99 for FEW object 1. A successful Gaussian draw
check inside the linear model does not establish whole-shape coverage.

## What the warnings missed

With the extra harmonic, the band held 235 of 300 FEW, 172 of 300
MIDDLE and 121 of 300 MANY true outlines from local starts.
The layout changes which observations are taken. These counts alone
cannot assign the difference to the number of measurements.

- **Object 1, MANY.** All 100 fits were candidates and trusted.
  Only 29 bands covered, with a 95% Wilson range of 21.0% to 38.5%.
  For the paired exact case the count was 97 of 100.
- **Object 2, MIDDLE and MANY.** All 200 fits were checked minima.
  The data threshold kept 72 and 42 respectively, all trusted. The
  bands covered 0 of 100 in each cell, including 0 of the 114 kept.
  The upper Wilson endpoint is 3.7% in each full cell.
- **Object 2, MIDDLE permittivity.** Coverage fell from 94 to 71 of 100.
  The mean signed error in predicted standard deviations rose from
  +0.20 to +1.41. Empirical spread divided by predicted RMS deviation
  changed from 0.99 to 1.02. This looks like bias with similar scatter.

Across the omitted-model candidates 252 bands missed among 604 trusted
fits and 32 missed among 199 flagged fits. The mix of cases differs
between groups. A warning checks local fit geometry and feasibility.
It cannot establish that family A contains the true shape.

![The same standardized noise on object 2 in MIDDLE, draw 0](figures/paired_outlines.png)

Both panels use draw 0 as an illustration chosen after scoring. The lower
plots use distances to 8,192 fitted samples for display. The scored
[normal projection][project] refines the fitted parameter continuously
at 4,096 true samples. No projection failed. Checking only the 512
nested true points changed no 95% band decision.

I added an [independent geometric check][disks] after scoring. Each normal
segment lies inside a disk of the same radius at its base point. For each
miss the check tries to find a true point outside every such disk. It
bounds motion and width variation between 8,192 fitted samples.

This confirmed all 200 misses on object 2 in MIDDLE and MANY and 69 of
the 71 on object 1 in MANY. Across omitted local fits it confirmed 348 of
372 misses. The remaining cases are inconclusive by this stronger test.
No fitted state or threshold changed.

## Search and selection

Each row starts from 900 attempts. The three hit columns count covering
candidate intervals. A data pass by the default search is shown separately
because the interval comes from an additional fixed-family fit.

| Data and start | Default pass | Checked | Candidates | Trusted | Area hits | Permittivity hits | Band hits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact, local | — | 899 | 892 | 665 | 862 | 857 | 833 |
| Exact, search | 429 | 451 | 445 | 331 | 434 | 429 | 416 |
| Omitted, local | — | 900 | 803 | 604 | 766 | 742 | 519 |
| Omitted, search | 411 | 440 | 434 | 357 | 423 | 413 | 329 |

Whenever both starts produced a checked minimum, they agreed by the
frozen 0.1 grouping rule. That was 451 exact pairs and 440 omitted pairs.
The greatest distance was 0.000257 local standard deviations, rounded
up, and the largest absolute misfit gap was below 1.2e−8.
No statement about other basins follows.

**Object 2 accounts for 600 missing search outputs.** All 600 initial
permittivities from the [weak-scattering estimate][start] were between
1.81 and 2.93. All final values remained below the allowed 4.2. The true
value was 14. There were 596 numerical stops and four completed schedules.
No series cap was hit here. These records cannot identify a specific
numerical cause or predict how a different initializer would perform.

The other two objects had all 1,200 initial values inside the allowed
range. For exact-model FEW, the circle procedure gave 30, 55 and zero
covering area intervals per 100 draws on objects 0, 1 and 2. The local
results alone would have hidden this dependence on the start.

![Returned intervals, misses and missing answers](figures/area_returns.png)

## Execution and checks

The CPU run used the [frozen inputs and settings][manifest] at
`e011845d5` on 27 December 2026 from 17:38:29 to 18:34:01 UTC.
Twelve low-priority workers recorded [3,600 attempts][log], 1,800 for
each start type. There were 18 clean data sets. The largest relative
change on nodal doubling was 1.33e−14 rounded up. The largest modal
difference from the reference was below 7.5e−13 in total noise units.

- Local FEW object 1, exact draw 4, stopped near a cusp with no decreasing
  step. Seven other exact and 97 omitted local minima failed the data limit.
- Across 1,800 searches, 606 default ends were invalid. There were 155
  invalid projections, 106 edges, 17 other non-minima and 12 checked
  minima above the limit. Another 25 timed out. The other 879 were candidates.
- All 25 CPU timeouts were in the search arm. Sixteen occurred during
  the default fit, three during its fine check and six in the A fit.
  No terminal outcome was retried.

Task CPU was 32,012.8 seconds plus 17.3 for preparation. Counts are lower
bounds because calls in progress at a timeout can be missing. Completed
work included 1,522,129 factorisations, 6,919,804 forward right-hand
sides, 215,825 reciprocal solves and 953,268 reciprocal right-hand sides.
There were 1,159 recorded failed solves and no failed reciprocal solves.

[Independent arithmetic][verify] checked 3,600 distinct records, all
1,080 scalar rows in the CSV and the 12 primary decisions. Ten no-fit
tests passed. [File hashes][hashes] were checked. No fit setting was
changed after launch. The results concern known, independent synthetic
noise. Background and discretization stress tests remain open.

To reproduce the checks from the saved run use the [plan's environment](plan.md#budget-commands-and-outputs)
and its report command, then the following commands.

```bash
"$python_exe" -B -m experiments.check_local_coverage.verify
"$python_exe" -B -m experiments.check_local_coverage.verify_band
"$python_exe" -B -m experiments.check_local_coverage.figures
```

[rates]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/coverage.csv
[summary]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/summary.json
[scores]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/scores.jsonl.gz
[records]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/records/
[manifest]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/run.json
[log]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/launch.log
[hashes]: ../../../../results/shape_uncertainty/2026-12-27_check_local_coverage/sha256.txt
[project]: ../../../../experiments/check_local_coverage/score.py#L17
[disks]: ../../../../experiments/check_local_coverage/verify_band.py#L41
[verify]: ../../../../experiments/check_local_coverage/verify.py#L40
[start]: ../../../../experiments/tell_missed_from_ambiguous/many_starts.py#L41

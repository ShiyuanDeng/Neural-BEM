# Results for one refit after a failed search

The hybrid recovered 10 additional within-A objects and 13 additional outside-A objects compared with the default. It added no wrong returns within A and six outside A. Neither cohort met the frozen rule for a practical gain over the default or cold A. [Planned report][report] · [Independent check][check]

## Run

The frozen code was `d7997ac0c`. The live launch ran on 27 December 2026 from 17:42:33 to 18:18:30 UTC, about 35 minutes 57 seconds, with three one-thread CPU workers at nice 10. The planned report ran at 18:18:38–18:18:40 UTC.

The first detached launcher stopped before writing the manifest or starting any subjects. The live launch completed the full roster once. It produced 100 distinct within-A shapes and 100 distinct shapes with order −4 outside A, C and D, using one MANY layout and one noise draw per object. [Launch log][launch] · [Manifest][manifest]

## Returns

Each row covers 100 subjects. All arms had a 120 CPU second limit. The
hybrid keeps a passing default result and spends only the remaining time
on a single projection and refit. Recovery requires a two-resolution
data pass, symmetric difference below 10% of true area and relative
contrast-image error below 0.35. See the [plan](plan.md#scoring-fixed-before-outcomes).

| Cohort | Arm | Recovered | Wrong return | Abstained |
|---|---|---:|---:|---:|
| Within A | Default | 58 | 3 | 39 |
| Within A | Cold A | 5 | 0 | 95 |
| Within A | Hybrid | 68 | 3 | 29 |
| Outside A | Default | 22 | 16 | 62 |
| Outside A | Cold A | 1 | 1 | 98 |
| Outside A | Hybrid | 35 | 22 | 43 |

Against default, the hybrid's within-A recovery difference was +10 percentage points with a 98.75% paired interval of −2.0 to +20.9. Its one-sided recovery lower bound was −1.0 points. The wrong-return difference was zero, with a one-sided upper bound of +4.95 points.

Outside A, the hybrid gained 13 points of recovery against default with an interval of −0.2 to +24.6. The one-sided recovery lower bound was +0.98 points. Its six extra wrong returns put the one-sided wrong-return upper bound at +14.61 points, beyond the five-point limit.

Against cold A, the hybrid gained 63 recovery points within A and 34 outside A. The one-sided wrong-return upper bounds were +10.28 and +33.98 points. Within A, one cold recovery became a hybrid abstention. Outside A, one cold wrong return became a hybrid recovery. The scores contain every paired transition. [Scores][scores]

By construction the hybrid cannot lose a default return. The frozen
interval calculation allows uncertainty in both directions of change
even here. This makes it conservative. The decision rule was kept.

## Which new answers were wrong

Of the 39 default abstentions within A, the refit returned 10 shapes.
All 10 met both tolerances. Their symmetric differences ranged from
0.74% to 1.86% of true area.

Of the 62 default abstentions outside A, the refit returned 19 shapes.
Thirteen met both tolerances. Subjects 014, 026, 065, 085, 090 and
098 missed the shape tolerance, with symmetric differences from
10.56% to 13.47%. Four of those six also missed the image tolerance.

All 19 had scalar areas within 2.27% and permittivities within 1.51%
of truth. All 19 passed at both resolutions and had the refit's initial
stationarity and rank checks. This arm did not run the full local
perturbation checks. Small scalar errors can hide boundary errors.

As a descriptive sensitivity check, the [earlier shape cutoffs](../02_refit_stuck_cases_in_the_fixed_family/plan.md#L273)
of 0.05, 0.10 and 0.23 accept 0, 13 and 19 of those 19 on shape alone.
The frozen combined rule remains unchanged. These are additional
readings of [saved scores][scores] after the planned report.

## CPU work and failures

| Cohort | Mean CPU seconds per object, default / cold / hybrid | Completed LU factorisations, default / cold / hybrid |
|---|---|---|
| Within A | 10.20 / 20.34 / 10.80 | 17,913 / 57,536 / 20,813 |
| Outside A | 8.27 / 20.56 / 8.69 | 22,895 / 46,224 / 26,700 |

The shared default fit leaves a mean hybrid increment of 0.60 seconds within A and 0.42 seconds outside A. Actual phase CPU totalled 6,241.51 seconds, about 104 minutes across the workers, including 202.69 seconds for data generation. The arm means charge the shared default fit to each arm that uses it.

Seven cold fits timed out, two within A and five outside A. Each journal shows an interrupted modal call. Cold A abstained on out-of-range start permittivity in 32 within-A and 43 outside-A cases. The rescue projection had the same refusal in 15 and 25 cases respectively. All subjects stayed in the paired denominators.

Another 12 projections within A and six outside A failed a geometry
check. Of 101 default abstentions, 43 therefore reached an A fit.

The phase ledger recorded 338 failed solver calls. Most came from the Graf expansion order limit or a source or receiver inside the coefficient bounding circle. There were no data-generation failures, software errors or process interruptions during the live run. The independent check reconstructed all subject outcomes and paired intervals and matched the work totals in all 701 journals. [Independent check][check]

## Limits

The counts apply to the frozen one-start protocol, its return thresholds, the MANY layout and these two synthetic populations. The cold arm's invalid starts are part of this comparison. The experiment leaves open how another material initialization or a different shape distribution would change the comparison. The intervals apply separately within each cohort.

## Would it help to reject an out-of-range start?

This follow-up uses the saved records after the [coverage study](../03_check_local_coverage/results.md#L151)
found one object with 600 failed searches. In these 200 fresh objects,
every out-of-range start was below 4.2. The cold fit refuses it. The
[default fit](../../../../experiments/test_one_refit_after_a_failed_search/arms.py#L10) can still move.

| Starting permittivity | Objects | Default recovered | Default wrong | Hybrid recovered | Hybrid wrong |
|---|---:|---:|---:|---:|---:|
| Within A, below 4.2 | 32 | 8 | 1 | 8 | 1 |
| Within A, allowed | 68 | 50 | 2 | 60 | 2 |
| Outside A, below 4.2 | 43 | 4 | 3 | 7 | 5 |
| Outside A, allowed | 57 | 18 | 13 | 28 | 17 |

I matched every [default start][subjects] to its [outcome][scores].
The split agrees with the cold arm's material refusals on all 200.
Refusing these starts before the default runs would lose 12 recoveries.
The groups differ in object and signal. This comparison cannot establish
that changing the start would rescue a particular case.

[report]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/report.md
[subjects]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/subjects/
[scores]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/scores.json
[check]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/independent_check.json
[launch]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/launch.log
[manifest]: ../../../../results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/manifest.json

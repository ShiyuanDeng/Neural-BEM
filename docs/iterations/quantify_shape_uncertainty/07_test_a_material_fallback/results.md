# Results for one material fallback

Relative to the activity 05 hybrid on the same subjects, the material fallback added **one recovery and zero wrong returns within A**. It added **no returns outside A**. The arms preserved every earlier return. Neither cohort met the frozen practical-gain rule for the material fallback against the hybrid. [Planned report][report] · [Subject scores][scores]

## Run

The run used frozen commit `d447ae314` on 27 December 2026, from 20:41:53 to 20:50:55 UTC, about 9 minutes 2 seconds. It used five one-thread CPU workers at nice 10 with CUDA hidden. The report ran at 20:51:03–20:51:05 UTC. [Plan][plan] · [Manifest][manifest] · [Launch log][launch]

All 200 subject slots completed. Raw records show 200 distinct shapes, 100 per cohort, with no geometry rejections or data-generation failures. Each subject had one MANY observation and one centred default fit. The run saved 97 projections, 42 ordinary rescue phases and 55 material-fallback phases. No started phase was repeated.

## Returns and uncertainty

| Cohort | Arm | Recovered | Wrong return | Abstained |
|---|---|---:|---:|---:|
| Within A | Default | 53 | 0 | 47 |
| Within A | Activity 05 hybrid | 68 | 0 | 32 |
| Within A | Hybrid with material fallback | 69 | 0 | 31 |
| Outside A | Default | 27 | 23 | 50 |
| Outside A | Activity 05 hybrid | 29 | 25 | 46 |
| Outside A | Hybrid with material fallback | 29 | 25 | 46 |

Within A, the fallback recovered one extra object per 100 subjects,
or one of 29 triggers (3.4%). Its [only new return][recovered] met
both tolerances. Symmetric area error was 0.024 and image error was
0.156. Its projected starting permittivity was 0.114 before the reset.

Outside A, the fallback added no recoveries or wrong returns in 100 subjects or 26 triggers. The wrong-return share among new returns is undefined because there were none. The two extra wrong returns relative to default outside A were already returned by the ordinary hybrid.

| Fallback compared with hybrid | Recovery difference, 98.75% interval | Wrong-return difference, 98.75% interval |
|---|---|---|
| Within A | +1 point [−5.6, +7.7] | 0 points [−5.6, +5.6] |
| Outside A | 0 points [−5.6, +5.6] | 0 points [−5.6, +5.6] |

There was one recovery-discordant pair within A and none outside A, below the ten-pair minimum. The one-sided recovery lower bounds were −4.94 and −4.95 points, respectively. Both wrong-return upper bounds were +4.95 points. Conditional counts are descriptive and apply to these triggers and new returns. [Paired scores][scores]

## Work and failures

| Cohort | Mean CPU seconds per subject, default / hybrid / fallback | Incremental CPU seconds per subject, fallback vs hybrid | Incremental completed LU / forward RHS / reciprocal RHS |
|---|---|---:|---|
| Within A | 3.76 / 3.88 / 8.80 | +4.92 | 23,572 / 188,576 / 46,080 |
| Outside A | 7.48 / 7.70 / 13.91 | +6.21 | 17,451 / 139,608 / 33,960 |

Shared phases were charged to each arm that used them. Physical work totalled 2,456.47 CPU seconds, including 185.07 seconds for data generation. Raw phase charges match the arm totals, and all 594 compressed journals match their work receipts.

Every material trigger was below 4.2. Within A, three repaired starts still failed geometry checks and 25 refits failed the endpoint data check. Outside A, two starts failed geometry checks, 23 refits failed the data check and one reached the CPU cap. The timeout remained an abstention with 119.99 cumulative CPU seconds and one interrupted modal call. [Timeout receipt][timeout]

The journals recorded 334 failed modal calls, including 286 added by the fallback. The Graf expansion order limit accounted for 289 failures and the coefficient bounding circle check for 45. There were no phase software errors or process interruptions. The comparison applies to the frozen material value, data check, time cap, MANY layout and these independently drawn synthetic cohorts.

## What happened after resetting the material

I checked all [55 triggered cases][subjects] after the planned report.
Of the 49 completed fits, 34 ended at an edge, nine at another
nonstationary point and five at a minimum above the data limit.
The remaining fit was the single recovery. All 49 improved the initial
score. Only two ended within twice the working-resolution limit of 101.88.

The fallback cost 1,112.84 extra CPU seconds across both cohorts. I
would leave it off. One additional returned shape gives little evidence
about the safety of this rule.

## Does the ordinary refit help on fresh objects?

This descriptive comparison combines the [earlier study][prior] and
this independent repeat, using the same cohorts and scoring rules.
Count only new answers after a failed default, before the material reset.

| Truth | Additional recoveries in 05 and 07 | Additional wrong answers in 05 and 07 | Wrong among new returns, Wilson 95% range |
|---|---:|---:|---:|
| Within A | 10 + 15 | 0 + 0 | 0 of 25, 0% to 13.3% |
| Outside A | 13 + 2 | 6 + 2 | 8 of 23, 18.8% to 55.1% |

The ordinary hybrid passed the planned gain rule against default within
A in the new run. Outside A it failed in both runs. The two cohorts
are simulations. A user would need an independent reason to assume
the shape family before relying on the within-A results.

[plan]: plan.md
[subjects]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/subjects/
[prior]: ../05_test_one_refit_after_a_failed_search/results.md#L19
[manifest]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/manifest.json
[launch]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/launch.log
[report]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/report.md
[scores]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/scores.json
[recovered]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/subjects/within/014/fallback.json
[timeout]: ../../../../results/shape_uncertainty/2026-12-27_test_a_material_fallback/subjects/outside/087/fallback.json

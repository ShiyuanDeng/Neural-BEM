# Where the local widths held up

**Keep both family A widths on MIDDLE 163 as local estimates. Withhold
both on FEW 124.** The FEW area profile finds a better fit at the
predicted lower limit. The permittivity profile shows the same problem at
working resolution. The family D comparison is open.

[Plan](plan.md) · [Interruption at 148](interruption.md) · [Summary at 156][cap] · [All receipts][tasks]

## MIDDLE 163

I held one quantity fixed at a time and refitted the other seven
coordinates. The centre has area 18.581 cm² and permittivity 9.0365.
The first rise of 3.841 from this centre gives the conventional reference
for one fixed quantity under a local, regular Gaussian model.

| Quantity | Lower crossing | Upper crossing | Full log width from the crossings | Quadratic width |
|---|---:|---:|---:|---:|
| Area in cm² | 17.8674–17.8732 | 19.2490–19.2543 | 0.07416–0.07476 | 0.07447 |
| Permittivity | 8.8844–8.8856 | 9.2082–9.2097 | 0.03566–0.03595 | 0.03579 |

The brackets round outwards. Each side converged through six distances
and five bisections at each resolution. Across these points the two
resolutions differed in rise by less than 1e−12. The checks of the fixed
centre passed both absolute data limits.

Similar total width hides asymmetry. At the predicted lower and upper
endpoints the rises were 3.55 and 4.28 for area, 4.31 and 3.46 for
permittivity. The profile follows one solution from its centre.
It cannot establish coverage, uniqueness or the absence of another branch.

## FEW 124

![The two area profiles against the quadratic prediction](figures/area_profiles_A.png)

The centre passes both data limits. At half a local standard deviation
down in area, the rise is only 0.037 against a predicted 0.25.
At 1.96 the score is already **0.101 lower** than at the centre.
At three the score is **0.669 lower**. Both resolutions agree here.

At working resolution, taking permittivity up by 1.96 standard deviations
[improves the score by 0.069][up]. At three it improves by 0.524.
The opposite side hit the step limit at 2.5. The fine permittivity grid
was never launched. Neither quantity gets a two-sided width.

The fixed edge at 9.66 cm² and permittivity 19.39 passes both resolutions
and improves on the centre by 5.27 and 5.26. At the [saved rival area][rival]
of 12.23 cm² both constrained solves improve on the centre by 2.19.
A feasible point and a constrained optimum do not establish a second
unconstrained minimum or its probability.

## Scope and cost on 27 December 2026

The two released examples were chosen for their earlier outcomes.
The [frozen code][code] used two CPU workers from 17:39 UTC. We stopped
at 148 tasks after finding that the plan counted only one resolution
for the grid and bisections. The original [interruption record][stop] remains.

At 18:42:28–18:42:47 UTC one worker [used the eight remaining slots][eight]
on the unfinished MIDDLE 163 A permittivity side. I chose that side
after seeing what was missing. No earlier task was rerun and all fit
settings and decisions stayed fixed. The original 156 slots are exhausted.

| Resolution | Factorisations | Forward right-hand sides | Reciprocal solves | Reciprocal right-hand sides |
|---|---:|---:|---:|---:|
| 24 / 48 | 14,940 | 41,910 | 3,680 | 10,360 |
| 48 / 96 | 8,610 | 27,480 | 2,185 | 7,040 |

All 156 receipts were checked against the work journals and the exact
area or material constraint where applicable. The 145 converged records
include centre checks. Two were edge witnesses, six ended near cusps,
two indicated possible jumps and one reached the step limit.
No physics call failed or was cut short.

The [summary at the limit][cap] gives MIDDLE 163 A main profiles and
work totals for **all** cases. The FEW profile and separate probes
remain in the [task records][tasks]. Both possible jumps were at the
MIDDLE rival area. Its working-resolution rival permittivity hit a cusp.

The omitted tasks include the fine FEW permittivity grid, some secondary
probes and all of MIDDLE 163 D. The [earlier D estimate][d] of 0.38420
for log area failed local warnings. It remains a sensitivity warning.
No two-resolution D profile has confirmed it.

[cap]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/main_profiles_at_cap.json
[tasks]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/
[stop]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/interrupted_after_148.json
[up]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/few124-A-fit-permittivity-up-grid4/attempt-1/receipt.json
[rival]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/few124-A-fine-area-rival/attempt-1/receipt.json
[code]: ../../../../experiments/profile_area_and_permittivity/profile.py#L24
[eight]: plan.md#finish-the-nearest-incomplete-profile-within-the-original-count
[d]: ../01_weigh_answers_and_measure_local_spread/results.md#L195

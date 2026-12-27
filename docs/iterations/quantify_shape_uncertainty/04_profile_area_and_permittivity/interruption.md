# Profile task count on 27 December 2026

The [plan](plan.md#limits-and-outputs) counted the grid and bisections for
one resolution. Its method schedules two. I missed the arithmetic error
when reviewing the plan. The maximum of 156 in the launch manifest is
metadata. The runner does not enforce that number.

| Task | Planned count | Both resolutions |
|---|---:|---:|
| Centre checks | 6 | 6 |
| Grid | 72 | 144 |
| Bisections at most | 60 | 120 |
| Rival targets | 8 | 8 |
| Edge witness and probes | 10 | 10 |
| **Maximum** | **156** | **288** |

The grid has three case and family pairs, two quantities, two directions,
two resolutions and six distances. Bisections use at most five distances.
No data or threshold changes follow from the count correction.

At 17:46 UTC the worker blocked creation of new task folders before slot
156. This intentionally produced directory permission errors in the
[interrupted summary](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/interrupted_after_148.json).
All 148 allocated slots have a result and work record. The summary has
no finished case groups. The outcomes include 137 converged checks or
points, two edge-witness evaluations, six near-cusp edges, two possible
jumps and one step limit. No task had an unfinished physics call.
The original plan, manifest and individual task files are preserved.

## What the first 148 records establish

Both family A area grids are complete. The 12 noncentral points per
case and resolution converged. Corresponding rises at the two resolutions
differ by less than 1e−12. I separately checked each saved constraint
and counted the work from the recorded calls.

![Constrained area fits and quadratic predictions on both released cases](figures/area_profiles_A.png)

**FEW 124.** At the predicted lower endpoint, 14.53 cm², the optimized
misfit [falls by 0.101](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/few124-A-fit-area-down-grid4/attempt-1/receipt.json).
Three local standard deviations down, 13.61 cm², it [falls by 0.669](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/few124-A-fit-area-down-grid6/attempt-1/receipt.json).
The reference rise of 3.841 is never reached on that side of the grid.
The lower feasible values rule out reporting this as a two-sided profile
interval centred at 16.43 cm². The [separate edge](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/few124-A-fine-edge/attempt-1/receipt.json)
remains a feasible witness, with no verified second minimum.

**MIDDLE 163.** The area crossings lie between 17.867 and 17.874 cm²
on the [lower side](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/middle163-A-fit-area-down-bisect5/attempt-1/receipt.json)
and between 19.249 and 19.255 cm² on the
[upper side](../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/tasks/middle163-A-fit-area-up-bisect5/attempt-1/receipt.json).
The resulting full log width is 0.07416 to 0.07475, compared with
0.07447 under the quadratic approximation. Agreement is specific to
this family and solution. The two sides have unequal lengths.

At the stop, the permittivity profiles were incomplete at the finer
resolution and family D had yet to start. The measurements here do not
establish a coverage rate or a comparison of A and D.

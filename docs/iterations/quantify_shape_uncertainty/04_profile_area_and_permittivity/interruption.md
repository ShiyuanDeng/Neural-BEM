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

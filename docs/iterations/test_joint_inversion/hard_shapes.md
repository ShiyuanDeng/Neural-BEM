# Can the same measurement budget recover harder shapes?

1 January 2027 · Coordinator · Scope set before [04](04_time_paired_fits/plan.md)
produced any fit. The user asked for “clear improvements on either harder
shapes we simulated or publicly available datasets”.

## Five placements and 25 readings, before enforcing equal time

**The star accounted for almost the entire gain from fitting in stages.**
On exactly the same fixed readings, the final star outline from the
all-at-once fit crossed itself. Its last valid estimate had 14.94%
loss. Fitting in stages returned 4.19%. Both took longer than the
0.927 s limit derived from this timing run.

| Shape | Fixed, all at once | Same readings in stages | Adaptive positions |
|---|---:|---:|---:|
| C shape | 2.27% | 2.27% | 3.09% |
| Hook | 3.44% | 3.44% | 6.09% |
| Cross | 7.21% | 7.21% | 6.21% |
| Star | 14.94% | 4.19% | 5.62% |
| **Mean shape loss, four** | **6.97%** | **4.28%** | **5.25%** |
| Mean shape loss, all eight | 6.30% | 5.05% | 5.21% |
| Mean area error, four | 7.41% | 4.38% | 5.36% |
| Mean material error, four | 0.77% | 0.47% | 1.01% |
| Mean online seconds, four | 0.639 | 0.959 | 1.280 |
| Full runs inside 0.927 s, four | 3 of 4 | 2 of 4 | 0 of 4 |

No returned estimate failed the scoring criteria. The adaptive method
improved cross but lost ground on C shape and hook. Replaying its
readings with the same fitting schedule reproduced every checkpoint.
The [full tables](04_time_paired_fits/tables.md) include every shape,
the replay controls and paired intervals. Both eight-shape intervals
against the all-at-once fit include zero. This first draw establishes
the [timing budget](../../../results/joint_inversion/2027-01-01_time_paired_fits/state.json).
It leaves the equal-time comparison open.

## What counts as an improvement

Report **C shape, hook, cross and star** together and one by one. These
cover deep concavity, a curl, re-entrant corners and lobes in the existing
[TG-002 set](../../../experiments/benchmark/README.md). Also show the
full eight-shape comparison to check what a change costs elsewhere.
Keep the two reserved shapes out of method development.

- Lower shape loss is better. It measures the fraction of the union of
  the true and recovered regions that belongs to only one of them.
  Report missing plus extra area divided by true area separately.
- Compare the same shape, contrast, noise draw, placement and reading
  limits, and online time cap. Use the best eligible fixed design and
  the independent alternative when available. A replay using links
  chosen by another method is diagnostic. A faster fit alone does not
  answer the user's question.
- Show each failure, boundary distance, material error, time and paired
  change. Check promising changes on new paired noise with the method
  fixed first. Use the [supplied criteria](../../../experiments/joint-inversion/AGENTS.md#success-criteria)
  including a 5% relative reduction in mean loss. Four previously seen
  shapes can show a repeatable case improvement. They cannot establish
  population reliability.

## What the evidence covers

The [supplied data guide](../../../experiments/joint-inversion/DATASETS.md)
also identifies the Institut Fresnel 2001 dielectric rod and the University
of Manitoba EIGOR nylon cylinders and E-shaped phantom. This comparison
uses simulated targets. It makes no claim of new measured-data gains.

[Activity 33](../choose_measurements_actively/33_delay_shape_modes_on_fixed_pairs/results.md)
and [activity 35](../choose_measurements_actively/35_compare_nodal_reception/results.md)
used six links on a different draw. Their percentages are context only.
Use the [ledger](ledger.md) for the matched comparisons.

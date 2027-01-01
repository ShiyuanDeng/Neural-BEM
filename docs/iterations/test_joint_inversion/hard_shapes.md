# Can the same measurement budget recover harder shapes?

1 January 2027 · Coordinator · Scope set before [04](04_time_paired_fits/plan.md)
produced any fit. The user asked for “clear improvements on either harder
shapes we simulated or publicly available datasets”.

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

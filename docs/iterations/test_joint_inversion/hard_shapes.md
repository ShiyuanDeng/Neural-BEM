# Can the same measurement budget recover harder shapes?

1 January 2027 · Coordinator · Scope set before [04](04_time_paired_fits/plan.md)
produced any fit. The user asked for “clear improvements on either harder
shapes we simulated or publicly available datasets”.

[Meeting slides](../present_joint_inversion/02_explain_the_tradeoffs/Recovering_a_star.pptx) ·
[One-minute pitch and fitted outlines](../present_joint_inversion/02_explain_the_tradeoffs/results.md)

[Private replay of the star comparison](https://claude.ai/artifact/X234NGWiD7ZGGUJdrM1kFT) ·
[Offline file](../present_joint_inversion/01_show_star_recovery/page/index.html) ·
[Player checks and limits](../present_joint_inversion/01_show_star_recovery/results.md)

## New geometries changed the result

[32 fresh validation shapes](19_check_fresh_shapes/results.md) ·
[Comparison figure](19_check_fresh_shapes/figures/validation.png) ·
[32 development shapes](18_screen_new_shapes/results.md)

Under the same five-pair limit, the crossed start gave 26.28% loss
against 57.09% with uniform fixed pairs. It failed 20 of 64 times.
Only two fits acquired another pair. The starting geometry matters,
and these runs cannot isolate the benefit of choosing later pairs.
Joint adaptation gave 67.55% loss. The earlier TG-002 results below
use different objects, poses and CPU conditions.

## A simpler five-pair layout improved the hook and the star

**Put one pair at each quarter turn and a fifth at 45°.** This fixed
layout emerged from [screening on draws 8–9](13_cross_position_order_and_frequency/results.md).
We froze it and checked it on [four fresh draws, 10–13](14_recheck_nonuniform_layout/results.md).
It gave lower mean loss than adaptive positions on each of the four
shapes. All methods had the same limits of five pairs, 25 readings
and 0.927 seconds online.

| Mean shape loss | Uniform fixed | Uniform in stages | Adaptive positions | Four quadrants plus 45° |
|---|---:|---:|---:|---:|
| Hook | 5.51% | 6.42% | 10.08% | **4.40%** |
| Star | 17.00% | 6.95% | 8.51% | **5.34%** |
| Cross | 6.05% | 6.18% | 8.78% | **6.00%** |
| C shape | **2.74%** | 2.94% | 4.11% | 3.46% |
| **Four shapes** | 7.82% | 5.63% | 7.87% | **4.80%** |
| Mean seconds | 0.522 | 0.832 | 0.879 | 0.494 |
| Mean readings | 25 | 22.19 | 21.88 | 25 |

The new layout reduced mean loss by **39.0%** against adaptive positions,
using 44% less online time and about three more readings. Its paired
95% interval for the gain was 1.28 to 4.96 percentage points. Each of
the four methods above had zero failures in 16 runs.

The comparison with uniform staging is closer. The new layout won on
hook in every repeat, but made C shape worse on average. On star draw
10 loss rose from 4.02% to 13.36%. Its 14.6% average improvement over
staging missed the planned test because the interval includes zero.
These are still four known shapes.

Adding frequency selection to the uneven layout gave 4.77% mean loss
at twice the number of sweeps. The small gain missed the 5% target.
Adapting position, outline detail and frequency jointly gave 16.90%
loss and five failures. [All eight methods](14_recheck_nonuniform_layout/tables.md)
include the failed fits. The meeting slides use an earlier set of draws
to isolate the effect of staging. Compare methods within each study.

## What changes when the deadline moves?

**Staging caught up when it had time to use all five pairs.** The
[three deadlines](16_test_double_time/clocks.md) share draws 10 and
11 only. Each mean below covers the same eight cases. Compare this
subset separately from the four-draw result above.

![Three fixed layouts and the loss at each deadline](../present_joint_inversion/03_compare_time_limits/figures/time_limits.png)

| Mean shape loss | [0.463 s](15_test_half_time/results.md) | 0.927 s | [1.853 s](16_test_double_time/results.md) |
|---|---:|---:|---:|
| Uniform fixed | 8.78% | 7.62% | 7.62% |
| Four quadrants plus 45° | 6.77% | 5.42% | 5.42% |
| Same layout with frequency choice | **6.66%** | **5.19%** | 5.19% |
| Uniform in stages | 24.86% | 5.66% | **4.57%** |
| Adaptive positions | 15.12% | 8.39% | 8.12% |
| Joint adaptation | 29.99% | 19.08% | 16.47% |

At the shortest deadline, the uneven fixed layout used all five pairs
and passed all eight accuracy checks. Staging averaged 3.125 pairs
and failed four times. Adaptive positions reached only three pairs
and failed twice. Those differences in available data matter.

At double time, staging used all five pairs in every fit. It took
0.924 s on average against 0.490 s for the uneven fixed layout.
Its 0.84 percentage point gain had a paired 95% interval from −1.03
to +3.05 points. Joint adaptation still failed three times even
though no fit ran out of time. The small benefit of adding frequency
choice to the uneven layout at the shorter deadlines remains uncertain.

## Which schedule worked best at each budget?

**The five-link improvement on star did not carry over consistently
to six links.** At six, adding fixed links later cut star loss from
15.85% to 2.57% on one draw but raised it from 14.92% to 19.69% on
the other. Delaying the extra outline detail as well improved star
on both draws, to 7.36% and 3.51%. That same combination failed three
times on hook at five links.

Mean shape loss on C shape, hook, cross and star is shown below.
Lower is better. Each column uses a separate [time limit](09_calibrate_four_and_six_links/results.md)
based on the 90th percentile of fixed runs. Four and six links used
draws 6–7. Five used draws 2–5. Compare methods **within** a column.
The change between columns cannot isolate the effect of one more link.

| How readings entered the fit | [4 links / 20 readings](10_compare_at_four_links/results.md) | [5 links / 25 readings](08_check_late_on_fresh_noise/results.md) | [6 links / 30 readings](11_compare_at_six_links/results.md) |
|---|---:|---:|---:|
| Online time limit | 0.950 s | 0.927 s | 1.007 s |
| Fixed from start | 5.34% | 9.71% | 6.96% |
| Fixed from start, delayed detail | 25.12% | 7.78% | 6.96% |
| Adaptive positions | 6.40% | 6.37% | 5.50% |
| Later links, usual detail | **4.91%** | **5.08%** | 5.89% |
| Later links, delayed detail | 11.90% | 11.62% | **4.64%** |

The later schedules start with three fixed links and add one at a time
after the initial fit. Delaying detail keeps the outline simpler through
0.6 GHz. Adaptive placement chooses new locations from the current fit.

- **Four links.** The 8.1% relative gain came from one C shape draw,
  where loss fell from 5.71% to 2.23%. Star barely changed. Delaying
  detail caused three failures with all readings available at the start
  and one with later links, out of eight attempts per method.
- **Five links.** Later links with the usual detail gave the lowest
  mean loss and no failures. The four-draw check below shows why the
  result depends heavily on star.
- **Six links.** Later links with delayed detail had the lowest mean
  loss and no failures. Mean time rose from 0.531 to 0.942 s versus
  fixed from the start. Hook worsened from 4.24% to 5.76% on one draw.
  Adaptive positions gave the lowest mean star loss, 4.06%, but lost
  to fixed on the other three shapes on both draws.

Use these lowest-loss schedules as controls for further tests. The
paired intervals for the later schedule with usual detail against
fixed from the start include zero at all three budgets. Four objects
cannot establish a general advantage or a reliable failure rate.

## Five links on four new noise draws after selecting the schedule

**Star improved on all four new draws.** With fixed links added later,
its mean shape loss fell from **25.29% to 6.79%**. Choosing locations
adaptively went further on star, to **4.52%**, but gave higher mean
loss on the other three shapes. Lower loss means better overlap.

We chose the later schedule on the first two draws below and then
[froze the comparison](08_check_late_on_fresh_noise/plan.md). Each of
the 80 new runs had the same limits of 0.927 seconds, five placements
and 25 complex readings. All stayed within those limits. We averaged
the four new draws for each object, then weighted the objects equally.

| Shape loss | Fixed from start | Fixed from start, delayed detail | Adaptive positions | Later links, delayed detail | Later links, usual detail |
|---|---:|---:|---:|---:|---:|
| Star | 25.29% | 17.60% | 4.52% | 4.09% | 6.79% |
| Hook | 5.05% | 5.05% | 8.20% | 32.85% | 4.92% |
| Cross | 5.09% | 5.09% | 7.72% | 5.09% | 5.09% |
| C shape | 3.39% | 3.39% | 5.04% | 4.47% | 3.54% |
| **Mean** | **9.71%** | **7.78%** | **6.37%** | **11.62%** | **5.08%** |
| Failures in 16 runs | 3 | 0 | 0 | 3 | 0 |
| Area error | 10.97% | 8.40% | 6.56% | 16.18% | 5.24% |
| Material error | 1.77% | 1.04% | 1.08% | 2.59% | 0.86% |
| Mean boundary p95, mm | 4.88 | 3.66 | 2.53 | 17.43 | 3.38 |
| Mean online seconds | 0.516 | 0.577 | 0.879 | 0.808 | 0.774 |

**Use the later fixed schedule with usual detail as the next control.**
It had the lowest mean loss with no failures. Relative to all five fixed
links from the start, it cut mean loss by 47.6% and took 50% more time
on average. It used 23.44 readings on average. The mean improvement of
4.62 percentage points had a paired 95% interval from −0.08 to +13.88
points. The interval against adaptive positions also spans zero.

**How much was already visible before choosing a location?** On star,
the adaptive runs started with three preset pairs, each receiver 120°
from its transmitter. At the last saved fit before the first choice,
loss was 4.58%, 7.12%, 5.94% and 8.70% on draws 2–5. The mean was
6.58%. All four improved with more readings and fitting, reaching 4.52%
on average. The difference from 25.29% with five uniform pairs includes
the effect of changing the starting layout and the fitting schedule.

**The benefit is specific to star.** Its mean area error fell from
29.99% to 7.06% with the later fixed schedule and to 4.62% with
adaptive positions. Adaptive positions also reduced its mean boundary
p95 from 14.30 to 2.10 mm. Delaying both the links and the extra shape
detail gave the lowest star loss, but failed on hook three times.
Cross stayed level with the original fixed layout. There is no basis
for choosing a different method after seeing which object was measured.

[Per-draw results, timing and intervals](08_check_late_on_fresh_noise/tables.md) ·
[Recorded runs](../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/state.json)

## First two draws used to select the schedule

**Star improved on both draws when we added fixed links later.** We
started with links at 0°, 144° and 288° on the fixed ring and
worked through the frequency stages before adding the remaining links
one at a time. The improvement came largely from star. C shape and
cross barely changed, and hook improved on only one draw.

Each run had at most 0.927 seconds, five placements and 25 complex
readings. All 112 runs met these limits. Each cell below gives
shape loss on the original and second noise draws, in that order.
Lower is better.

| Shape | Fixed from start | Adaptive positions | Fixed links added later |
|---|---:|---:|---:|
| Star | 14.94% / 33.72% | 7.40% / 4.55% | **5.04% / 2.80%** |
| Hook | 3.44% / 5.75% | 6.08% / 7.62% | 3.18% / 5.75% |
| Cross | 7.21% / 4.54% | 10.35% / 9.44% | 7.21% / 4.54% |
| C shape | 2.27% / 3.66% | 6.48% / 3.74% | 2.27% / 3.66% |

For star the 95th-percentile boundary distance fell from 10.22 to
2.39 mm and from 20.97 to 1.17 mm. The later schedule used four
links on the first draw and five on the second. The all-at-once
fit failed the shape threshold on the second draw.

| Method | Mean loss, hard four | Mean loss, all eight | Area error, hard four | Material error, hard four | Mean seconds, hard four |
|---|---:|---:|---:|---:|---:|
| Fixed from start | 9.44% | 7.09% | 10.47% | 1.03% | 0.566 |
| Adaptive positions | 6.96% | 7.10% | 7.19% | 1.10% | 0.879 |
| Early fourth link, delayed detail | 7.26% | 5.96% | 7.72% | 0.76% | 0.746 |
| Fixed from start, delayed detail | 5.93% | 5.34% | 6.27% | 0.89% | 0.608 |
| Later links, delayed detail | 4.56% | 4.80% | 4.68% | 0.75% | 0.856 |
| Later links, usual detail | **4.31%** | **4.51%** | **4.40%** | **0.59%** | 0.832 |

The preselected early fourth link with delayed detail missed the
target against adaptive positions. The best observed schedule used
fixed locations and more time than the original fixed fit. We selected
it after comparing the results. Its 54.4% mean reduction against the
original fixed fit has a paired 95% interval for the absolute gain
that includes zero. Two noise draws still represent only four hard
objects. Neither a general advantage nor a benefit from choosing
positions adaptively follows from these results.

[First draw](06_compare_link_and_mode_timing/results.md) ·
[Second draw](07_repeat_on_paired_noise/results.md) ·
[All seven methods and paired intervals](07_repeat_on_paired_noise/combined.md)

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

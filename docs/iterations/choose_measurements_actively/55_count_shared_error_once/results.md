# 55 · The outline is repeatable to about 5%, but the published position is unresolved

31 December 2026 · [Plan and reporting failure](plan.md) · [Decision before scoring][decision] · [All 18 deletion checks][deletions]

**The 5% primary goal was missed.** For fresh six-link recovery I would
retain [51's matched responses][51]. Its general outline gave **34.93%
at publication**, **4.71% at the all-readings estimate** and **4.71%
for shape including size**. The latter two did not stay within 5% on
both disjoint sets of additions. One reached 5.35%.

## Why retain 51 for the outline

The [acquired-only comparison][decision] retained 51 before opening
55's reserved fields. It had the lowest mean disagreement across the
three availability tests. Its [fresh full path][preferred] took 20
accepted steps, 0.431 s fitting and 0.022 s choosing, 0.454 s total
before rounding. It uses normalised angular differences for choice and
a regularised radial outline with eight possible departures, plus free
position, size, material and a fitted gain. It does not fix the shape.

The full fit recovered centroid (1.86, 26.27) mm, equivalent radius
14.64 mm and relative permittivity 3.638. The radius and material
remain strongly coupled. On one separation the common and angular
imaginary gain terms cannot be distinguished. No independent material
or physical accuracy claim follows.

| Retained method | Published | Estimated | Shape only | Withheld | Steps | Fit s | Choice s |
|---|---:|---:|---:|---:|---:|---:|---:|
| [51 full][preferred] | 34.93% | 4.71% | 4.71% | 17.85% | 20 | 0.431 | 0.022 |
| [51 even tens][even51] | 34.87% | 4.58% | 4.58% | 17.76% | 19 | 0.427 | 0.015 |
| [51 odd tens][odd51] | 34.90% | 5.35% | 5.35% | 17.84% | 21 | 0.434 | 0.016 |
| [50 fixed control][50] | 35.42% | 4.17% | 4.17% | 17.75% | 20 | 0.431 | 0 |

Full bought 310°→70°, 200°→320° and 40°→160° by label after the shared
cross. The masks allowed disjoint additional transmitters. They are
availability checks on one archive with the same starting links.
They do not establish an advantage over fixed. Full missed 19.82% and
added 15.11% against the published disk. Its centre was 4.17 mm away.

## Position and evidence limits

- The [starting phases alone][phase] point to (1.85, 26.70) mm under a
  common angular response approximation. The independent [reference
  review][47] found two nominal positions 2 mm apart. Equal 15 mm disks
  use the whole 5% allowance at 0.589 mm displacement. Neither published
  position has documented precision at that scale.
- The primary reference remains (0, 30) mm. [43's estimate][43] at
  (1.939, 26.191) mm used all readings including the withheld ones.
  Shape only places the reference at the returned area centroid and
  retains size. Neither secondary measure validates physical position.
  The recovered polygons were never shifted or rescaled.
- The data support a consistent displacement. An independent survey
  of the rod in the acquisition frame would distinguish a mounting
  offset from a shared model bias. More tests of ranking on the same
  archive cannot supply that evidence. This is a limit on what can
  credibly be claimed, not a proof of impossibility.

## Actual nonlinear deletion checks

Each continued from the frozen six-link return with one acquired link
removed and widths unchanged. These diagnostic fits neither bought nor
chose links. Only the original six supplied readings. Differences use
the original and refitted outlines directly, divided by their mean area.

| 51 path | Largest centre change mm | Largest outline change | Largest radius change mm | Link error before | Link error after |
|---|---:|---:|---:|---:|---:|
| Full | 0.411 | 3.63% | 0.127 | 5.19% | 6.42% |
| Even tens | 0.381 | 3.37% | 0.112 | 5.07% | 6.16% |
| Odd tens | 0.365 | 3.23% | 0.107 | 5.25% | 6.33% |

The last two columns give RMS relative error on the six removed links,
normalising each frequency and link separately. They differ slightly
from frequency-normalised whole-table errors. All 18 checks settled,
62 accepted trials in 0.343 s of additional diagnostic fitting. The
full path's 0.411 mm maximum agrees with its 0.414 mm linear estimate.
These shifts cannot measure a bias shared by all six links.

## The weighting test

Across 51's three paths, 58–59% of squared residual lay along the measured
complex column at each frequency, aggregated across frequencies. [55's
weighting][weight] gave that part the weight of one link and retained the
orthogonal part. No extra fit parameters. The [worst local shift][decision]
fell from 0.414 to 0.290 mm, but [mean disagreement][repeat] rose from
0.57% to 1.17%. The original weights therefore stayed preferred.
For this check both local deletions recomputed the retained row scales.

| 55 path | Published | Estimated | Shape only | Centroid mm | Radius mm | Permittivity | Acquired | Withheld | Unscaled |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| [Full][full] | 34.82% | 9.11% | 9.11% | 1.91, 26.31 | 14.30 | 3.771 | 5.34% | 18.25% | 25.09% |
| [Even][even] | 34.83% | 7.69% | 7.69% | 1.89, 26.30 | 14.41 | 3.731 | 5.24% | 18.08% | 25.04% |
| [Odd][odd] | 34.86% | 9.26% | 9.26% | 1.90, 26.30 | 14.29 | 3.779 | 5.45% | 18.32% | 25.20% |
| [Fixed][fixed] | 35.29% | 7.48% | 7.48% | 1.91, 26.24 | 14.43 | 3.725 | 5.40% | 18.16% | 25.04% |

| 55 path | Additions by nominal label | Steps | Trials after warm-up | Fit s | Choice s |
|---|---|---:|---:|---:|---:|
| Full | 300°→60°, 210°→330°, 50°→170° | 21 | 18 | 0.424 | 0.021 |
| Even tens | 300°→60°, 200°→320°, 40°→160° | 20 | 17 | 0.421 | 0.014 |
| Odd tens | 310°→70°, 210°→330°, 50°→170° | 22 | 19 | 0.428 | 0.016 |
| Fixed | 60°→180°, 180°→300°, 300°→60° | 20 | 17 | 0.421 | 0 |

## What the other activities established

- [46](../46_recover_coarse_rod/results.md) found less error on withheld
  fields despite higher fitted error when replacing 45's high detail
  on identical links. This supports some overfit, with other changes
  and an unsettled baseline as limits. Its free circle was diagnostic.
- [48](../48_separate_shared_field_error/results.md) reduced a coherent
  discrepancy. [49](../49_stabilize_rod_outline/results.md) let acquired
  data set the amount of smoothing. Its fresh 32.34% was the lowest
  observed primary error here, with 2.24 mm local sensitivity. This
  descriptive minimum did not select the retained method.
- [50][50] improved phase handling. Its 2.18% estimated and 1.98% shape
  results on 49's links were a replay, with 2.26 mm deletion sensitivity.
  The fresh estimates were 5.29% and 5.10%.
- [52](../52_target_observed_link_influence/results.md) reduced local
  sensitivity but worsened agreement. [53](../53_separate_rod_size_and_material/results.md)
  reached 13.38% withheld on full, at a cost of 3.95 mm local sensitivity.
  [54](../54_protect_position_and_size/results.md) reduced the shift to
  0.59 mm with 13.43% withheld, but two paths were identical. It took
  21 steps, 0.437 s fitting and 0.160 s choosing. The best prediction
  criterion and most repeatable outline led to different choices.

## Reproduction and checks

The [plan](plan.md) and [driver][driver] preserve the three-step centred
modal Müller and slider warm-up. The [B5 and B8 change][weight] and
[continued fits][deletecode] are experimental in the [chain][chain].
No defaults or page changed. Clocks charge each path its reused work,
including the warm-up, and exclude independent checks, I/O and scoring.

The [terminal print failure][failure] was saved in `c0ee77d3b` after
all 12 distinct stages, 49 accepted trials. [Completion][resume] verified
every original path, carry, cost, clock, key and reveal. No repeat fit.
The failed report lives under failed_report. Its original manifest uses
the run root for unchanged files. Current code runs freeze then score.
The complete command is only for the archived print failure.

[Final freeze][closed] `5ad28d01f` preceded the [single read][access] at
03:37:25 UTC. All 78 file hashes matched. The new derivative agreed
within 1.2e−8, and the grids within 5e−13 mm². All stages settled,
positive radial and chord bounds and shifted grids passed. Relative
48/96 differences were below 6e−15 and both area grids agreed within
1e−5 in fractions. [All three score definitions and components][scores]
use the same polygon. Each activity used the same 144 reserved links.
This is development on one known archive, not a blind validation set.

[43]: ../43_update_measured_rod_film/results.md
[47]: ../47_check_fresnel_rod_reference/results.md
[50]: ../50_check_rod_phase_and_position/results.md
[51]: ../51_test_matched_phase_choices/results.md
[phase]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/phase_position.json
[preferred]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/return.json
[even51]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/even_tx/online/return.json
[odd51]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/odd_tx/online/return.json
[decision]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/decision.json
[deletions]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/deletions.json
[repeat]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/repeatability.json
[scores]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/results.json
[full]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/full/online/return.json
[even]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/even_tx/online/return.json
[odd]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/odd_tx/online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/control/fixed/return.json
[closed]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/closed.json
[access]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/scoring.json
[failure]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/failed_report/state.json
[driver]: ../../../../experiments/choose_next_pair/rod_common_residual.py
[weight]: ../../../../experiments/choose_next_pair/rod_common_residual.py#L29
[deletecode]: ../../../../experiments/choose_next_pair/rod_common_residual.py#L100
[resume]: ../../../../experiments/choose_next_pair/rod_common_residual.py#L217
[chain]: ../../../reference/inverse_information_chain.md

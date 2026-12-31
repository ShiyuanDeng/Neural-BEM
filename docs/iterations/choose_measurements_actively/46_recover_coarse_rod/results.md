# 46 · Smoothing helped on matched links, but the recovered position is still off

31 December 2026 · [Plan](plan.md) · [All area components and field errors][scores] · [Frozen records][seal]

**45.60% unaligned area error on fresh links, 36.20% on fixed.** The new
general fit recovered a 14.98 mm equivalent radius, but its centroid was
5.64 mm from the published location. Missing area was 22.965% and excess
22.634%. The 5% goal was missed.

## Fresh choices and fixed comparison

Each entry uses six measured links and the same start. The first area
column is primary. The second puts the 15 mm reference disk at
[43's all-readings estimate](../43_update_measured_rod_film/results.md),
including withheld information. The last puts that disk at the returned
centroid, retaining size error. Neither changes the recovered polygon.

| Method | Published | Estimated | Shape only | Acquired | Withheld | Centre mm | Radius mm | Permittivity |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Radial fresh][ro] | 45.60% | 13.58% | 10.04% | 19.57% | 22.87% | 2.59, 24.99 | 14.98 | 3.411 |
| [Radial fixed][rf] | 36.20% | 8.19% | 8.19% | 23.61% | 29.49% | 1.91, 26.12 | 14.37 | 3.875 |
| [Circle fresh][co], diagnostic | 45.31% | 11.68% | 8.93% | 20.19% | 19.94% | 2.75, 25.29 | 14.31 | 3.491 |
| [Circle fixed][cf], diagnostic | 36.02% | 8.18% | 8.18% | 23.66% | 29.46% | 1.90, 26.14 | 14.37 | 3.874 |

The [radial selector][pick] added nominal 120°→300°, 100°→185°,
50°→140° with gains 1.867, 1.088 and 0.957 nats. The circle added
20°→195°, 70°→160°, 80°→280° with 1.012, 0.439 and 0.380 nats.
Fixed added 60°→180°, 180°→300°, 300°→60°. All started at 0°→120°,
120°→240°, 240°→0°. Physical transmitters are offset by −2.5°.

## Replays on 45's fresh links only

| Same six readings | Acquired | Local deletion | Effective parameters | Withheld | Published | Estimated | Shape only |
|---|---:|---:|---:|---:|---:|---:|---:|
| [45 scheduled, archived][old] | 20.12% | 41.56% | 12.88 | 24.96% | 43.30% | 26.27% | 26.06% |
| [46 radial replay][rr] | 21.14% | 37.90% | 9.54 | 24.25% | 41.02% | 19.14% | 18.86% |
| [46 circle replay][cr], diagnostic | 25.09% | 39.77% | 4.00 | 24.63% | 37.52% | 4.07% | 4.07% |

45's extra flexibility reduced acquired error by 1.02 percentage points
against the radial replay but raised withheld error by 0.71 points and
shape error by 7.20 points. This supports some overfitting. The comparison
also changes continuation, coordinates and material penalty, and 45
failed to settle. The 4.07% circle result is a replay diagnostic only.

[Local deletion][delete] drops all ten real components of one acquired
link at a time in the endpoint linear model. Effective count is the trace
of its regularised data projection. For 45 this uses stored coordinates
and omits the active chord constraint. These are sensitivity checks.
They cannot isolate which policy change was responsible.

## Steps and clocks

| Path | Accepted | Trials after warm-up | Fit s | Choice s |
|---|---:|---:|---:|---:|
| Radial fresh | 61 | 58 | 0.535 | 0.115 |
| Radial fixed | 75 | 72 | 0.583 | 0 |
| Radial replay | 56 | 53 | 0.512 | 0 |
| Circle fresh | 43 | 40 | 0.470 | 0.121 |
| Circle fixed | 46 | 43 | 0.478 | 0 |
| Circle replay | 45 | 42 | 0.471 | 0 |

Each return records cumulative clocks and steps at three through six
links. Charge [the reused prefix][start] to each path, including three
warm moves and the transfer in 0.306 s. No new rejected trials. Exclude
file work, checks, scoring and the two duplicate stages below.

## Checks and failure record

- [41's calibrated real data][reader] and [45's start checks][warm]
  carried into all paths. In the [chain][chain], after the modal Müller
  and slider warm-up, the experimental [B6 radial map][map] uses paired
  Fourier coefficients. [B8 through C12][fit] fit all five frequencies
  together with only departure penalties. A circle has none. No default
  or page changed.
- [First freeze][first] in `ab5c5260c` preserved the scalar check failure
  on each circle prefix. Two extra 13-step computations cost 0.096 s.
  All trials matched. [The correction][resume] verified the first prefix
  and used it for all three continuations. [Complete freeze][seal] in
  `47f92ba74` preceded [one read][access] at 03:12:48 UTC. The same
  144 links and calibrated values as 41 matched exactly.
- All 20 distinct stages settled. Predicted drops stayed below 1e−9
  at both resolutions. Positive continuous bounds and two shifted
  65,536-point checks passed. The 48/96 acquired field difference was
  below 3e−14 relative. All area fractions agreed within 1e−5 across
  16,384 and 65,536 samples. Six score grids covered 1,617, 1,616 and
  1,615 eligible readings per path. Determinants agreed within 4e−14.
- [Activity 48](../48_separate_shared_field_error/plan.md) was planned
  in `aa5aa6012` before scoring. It tests the common residual seen on
  acquired links. No reference or withheld data enter the test design.

[scores]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/results.json
[seal]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/circle_completion/closed.json
[first]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/state.json
[access]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/scoring.json
[start]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/start.json
[ro]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_online/return.json
[rf]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_fixed/return.json
[rr]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_replay45/return.json
[co]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/circle_completion/circle_diagnostic_online/return.json
[cf]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/circle_completion/circle_diagnostic_fixed/return.json
[cr]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/circle_completion/circle_diagnostic_replay45/return.json
[old]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/archive45/return.json
[pick]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_online/
[reader]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L73
[warm]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L257
[map]: ../../../../experiments/choose_next_pair/coarse_rod.py#L18
[delete]: ../../../../experiments/choose_next_pair/coarse_rod.py#L50
[fit]: ../../../../experiments/choose_next_pair/coarse_rod.py#L136
[resume]: ../../../../experiments/choose_next_pair/coarse_rod.py#L335
[chain]: ../../../reference/inverse_information_chain.md

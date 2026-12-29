# Both fit-only bands passed, with wider bands on circles

29 December 2026 · [Plan](plan.md) · [Counts][counts] · [Every draw][csv]

**Kite held 100/100 at 5.145 mm mean width. Circle held 98/100 at
7.148 mm.** Both cleared 91 separately. Each result supports at least
90% coverage at the one-sided 5% level for its own shape and setting.
Neither establishes a universal 95% band. A hit required all 4,096
true samples, including boundaries.

**Added after [review](review.md#4-what-to-correct-in-resultsmd).**
The band allows 4.28 local standard deviations on each side. The
kite needed at most 3.75. The two circle misses exceeded 4.28, with
the larger reaching 5.68.

The fit alone made the kite band narrower on average than the fixed
rival and covered two extra outlines. For circles it covered 14 extra
outlines but used 1.488 mm more mean width. The floor on curve speed
matters here. A few points on a fitted circle could be given almost
100 mm of full width. Such a spread is difficult to use as a picture
of likely error.

## Whole hits and widths

Widths in mm are band area divided by fitted perimeter. All 100 widths
were available in each row. Intervals are two-sided 95% Wilson intervals.

| Shape and band | Whole hits | Interval | Mean width | Median | Min–max | Misses beyond 0.25 mm |
|---|---:|---:|---:|---:|---:|---:|
| Kite, fit only | 100/100 | 96.3–100% | 5.145 | 5.129 | 5.010–5.361 | 0 |
| Kite, fixed | 98/100 | 93.0–99.4% | 5.660 | 5.660 | 5.660–5.660 | 1 |
| Circle, fit only | 98/100 | 93.0–99.4% | 7.148 | 6.799 | 4.785–11.340 | 2 |
| Circle, fixed | 84/100 | 75.6–89.9% | 5.660 | 5.660 | 5.660–5.660 | 9 |

The fixed rival used the width set by [one earlier kite search][source].
There was no new search. It never won a draw missed by the fit-only
band. The methods spend different amounts of width, so this comparison
cannot isolate the effect of where each band puts it. No band averaged
4 mm or less on any draw.

## From quietest to noisiest

Each quarter has 25 draws and 25 widths per method. Noise is the sum
of squares of the 30 actual noise components in standard units. Each
hit column gives whole hits and mean full width in mm. The last column
is the mean smallest constant **half-width** needed by the truth.

| Shape | Quarter | Mean noise | Fit only, hits · mm | Fixed, hits · mm | Needed, mm |
|---|---|---:|---:|---:|---:|
| Kite | Smallest | 20.32 | 25/25 · 5.166 | 25/25 · 5.660 | 1.334 |
| Kite | Second | 26.58 | 25/25 · 5.122 | 25/25 · 5.660 | 1.743 |
| Kite | Third | 30.41 | 25/25 · 5.158 | 24/25 · 5.660 | 1.819 |
| Kite | Largest | 38.98 | 25/25 · 5.135 | 24/25 · 5.660 | 1.884 |
| Circle | Smallest | 20.93 | 25/25 · 7.292 | 24/25 · 5.660 | 1.837 |
| Circle | Second | 27.30 | 25/25 · 7.185 | 22/25 · 5.660 | 1.974 |
| Circle | Third | 31.77 | 24/25 · 6.964 | 22/25 · 5.660 | 2.196 |
| Circle | Largest | 42.32 | 24/25 · 7.151 | 16/25 · 5.660 | 2.494 |

Neither shape showed the strong thinning seen with [activity 16's
absolute check][earlier]. The rank correlation of fit-only width with
noise was −0.10 for kite and −0.08 for circle. The needed half-width
rose across quarters for both. A flat mean width therefore gives little
guidance on which individual fits are worst. Its rank correlation
with needed half-width was +0.19 for kite and −0.20 for circle.

**Added after [review](review.md#the-flat-width).** The fit's own
misfit was also a poor guide to the half-width needed. Its rank
correlation was −0.08 for kite and +0.15 for circle. In the local
Gaussian model, the noise absorbed into the fit drives its error.
The residual measures a separate, independent part. The band describes
the precision of this layout at the known noise level. It cannot tell
whether a particular draw was lucky.

The [draw table][csv] gives each truth's largest distance to its fit
in `needed_half_mm`. Only scoring used it.

| Shape | Mean, mm | Median, mm | 95th of 100 sorted, mm | Min–max, mm |
|---|---:|---:|---:|---:|
| Kite | 1.695 | 1.708 | 2.595 | 0.362–3.555 |
| Circle | 2.125 | 2.164 | 3.268 | 0.490–4.206 |

## Weak directions and the speed floor

Every circle fit and no kite fit met the near-blind flag. The smallest
to largest scaled singular value ratios ranged from 0.000586 to 0.00903
on circles and 0.0312 to 0.0410 on kites. None reached the numerical
failure threshold. All ten directions stayed in the spread. Removing
sideways movement still leaves some very uncertain normal movement.

**Added after [review](review.md#what-to-do-about-circle-fits-at-the-speed-floor).**
All 100 circle fits use a model with two spare numbers for a circle.
To first order, the two parts of the +2 outline term can mimic shifts
of the centre. Noise can move the fitted points along the outline
with little change in the readings. In 22 fits that slide reached
the speed floor and left a small kink. Around the kink the full
band exceeded 20 mm over an average of 4.15% of the outline on those
fits. Mark that stretch as a warning about the fit. Its extreme width
is a poor estimate of the distance to the truth.

| Circle group | Fit only, hits · mean mm | Fixed, hits · mean mm | Mean half-width needed, mm | Median of widest local full width, mm |
|---|---:|---:|---:|---:|
| Speed ratio at most 0.101 | 22/22 · 9.016 | 14/22 · 5.660 | 2.685 | 80.646 |
| Above 0.101 | 76/78 · 6.621 | 70/78 · 5.660 | 1.967 | 10.908 |

All fits have widths. No kite fit had a floor flag. On circle 91 the
widest local normal segment was 97.039 mm even though area divided
by perimeter was 10.509 mm. Folded strips can fan out and overlap.
Averaging nominal full width along fitted arc length instead gave
5.114 mm over kites and 6.789 mm over circles. The planned unclipped
rule includes movement through the speed constraint. The linear
Gaussian argument cannot guarantee coverage at such a boundary.

## Misses and stops

Both fit-only misses came on the two narrowest circle bands, away
from the speed floor. The [saved scores][scores] give all distances.

| Circle draw | Mean width, mm | Samples inside | Worst miss, mm | Needed half-width, mm |
|---|---:|---:|---:|---:|
| 12 | 4.884 | 3,700/4,096 | 0.436 | 3.065 |
| 54 | 4.785 | 2,406/4,096 | 0.969 | 4.206 |

The fixed 5.660 mm band missed kites 27 and 63, worst 0.725 mm,
and circles 7, 8, 12, 21, 22, 27, 31, 33, 36, 45, 49, 54, 69, 71,
73 and 75, worst 1.376 mm.

All fits were valid, stationary and below the absolute misfit limit.
The existing continuation ran on 23 circles and no kites. Circles
36, 56 and 60 ended at the step limit. Their predicted drops at both
resolutions were below the stationarity threshold of 0.000001.
No fit, band or scoring failure occurred. No draw was replaced.

## Run and checks

The [plan and code][code] were pushed at `b69e83583` before the separate
[circle draw 0][check]. That check ran on one CPU worker. Its fit-only
band held the whole truth at 5.567 mm mean width and the fixed band
missed by 0.309 mm at 5.660 mm. Draw 0 stayed out of both sets.
Two synthetic tests passed. No rule changed.

The [main run][state] at `b8cd37f43` used 12 one-thread CPU workers
from 21:26:58 to 21:27:17 UTC. It took 18.6 seconds elapsed and
188.6 worker CPU seconds. The [fresh readings][data] used TG-002
contrast 4, three coincident pairs, five real frequencies and Gaussian
noise SD 0.0004445. Each fit used one centred start and recovered
material. Both bands were [frozen][frozen] before scoring. All 200
width pairs agree between the frozen records and scores.

The [local rule][rule] uses 4.28 times the spread perpendicular to the
fit. Under the full-rank unconstrained linear Gaussian assumptions,
the ten-number error lies inside that joint radius with probability
0.950176. That event bounds every normal projection simultaneously.
The [plan](plan.md#what-428-guarantees-in-the-ideal-model) explains
why the whole linearized outline can be held more often.

[counts]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/summary.json
[csv]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/draws.csv
[scores]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/scores.json
[state]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/state.json
[frozen]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/classification.json
[data]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage/signals.json
[check]: ../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/check/scores.json
[code]: ../../../../experiments/test_bands_from_the_fit/run.py
[rule]: ../../../../experiments/test_bands_from_the_fit/band.py
[source]: ../16_test_kite_coverage/timing.md
[earlier]: ../16_test_kite_coverage/results.md#the-range-narrowed-when-the-fit-was-worst

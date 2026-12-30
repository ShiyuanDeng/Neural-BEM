# All four fits chose their own pairs after the same three sites

30 December 2026 · [Plan](plan.md) · [Runner](../../../../experiments/choose_next_pair/adaptive_pairs.py) · [Tests](../../../../experiments/choose_next_pair/test_adaptive_pairs.py) · [Run record](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/state.json)

**Both sides used the same placement rule, the same initial sites and
the same circle.** On draw 2 of each shape, paired reception (A) placed
Tx and Rx together to within 0.000000003° on all six choices. Mixed
reception (C) chose gaps from 7.05° to 132.20°. Both angles were free.

Both C shape fits passed at every pair count. The paired star fit
failed at every count and its outline crossed itself at four through
six pairs. **Star remains unranked.** One draw per shape cannot establish
a general advantage. The two sides acquire different numbers of readings
and can choose different sites.

## Where each fit placed its next pair

Both started with co-located transmitters and receivers at 0°, 120°
and 240°. Angles below are in degrees, rounded for display. The
[choice records](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/picks/) give full precision, the three
states scored, grid scores by Tx row and Rx column, and refinements.

| Shape | Pair added | A Tx | A Rx | C Tx | C Rx | C gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Star | 4 | 282.216 | 282.216 | 327.558 | 278.972 | 48.586 |
| Star | 5 | 39.148 | 39.148 | 280.408 | 206.023 | 74.385 |
| Star | 6 | 335.236 | 335.236 | 202.671 | 334.874 | 132.203 |
| C shape | 4 | 199.111 | 199.111 | 198.240 | 205.292 | 7.052 |
| C shape | 5 | 216.918 | 216.918 | 287.638 | 184.026 | 103.611 |
| C shape | 6 | 177.877 | 177.877 | 185.716 | 281.109 | 95.393 |

A scores one new link. C scores all new links together, counting both
directions and keeping the Tx and Rx roles. Each choice used only
that fit’s current 28 numbers, measured layout, misfit and known noise.
The two nearby states come from the current fit’s local uncertainty.
The score averages information gain across these states and the fit,
using the wide model’s prior widths.

We used [15’s ordered search](../../../../experiments/choose_next_pair/cross_pair.py)
on both sides. Each search scored 1,296 ordered candidates, then refined
the best overall, 10° gap and co-located seeds with both angles free,
skipping duplicate seeds. One refinement, from the co-located seed for
[C shape’s sixth mixed pair](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/picks/c_shape_2_6_C.json),
reported precision loss. Its gain was 4.437 against the selected 4.505.

## What each fit recovered

Each cell gives area missing or added as a percentage of true area and
the data check at that count. Three through five pairs are intermediate
states of the same fit. Each link provides a complex reading at each
of five frequencies.

| Pairs | Links A / C | Star A | Star C | C shape A | C shape C |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 3 / 9 | 19.76% fail | 2.16% pass | 6.56% pass | 2.47% pass |
| 4 | 4 / 16 | 17.57% fail | 1.41% pass | 3.61% pass | 1.66% pass |
| 5 | 5 / 25 | 17.57% fail | 1.76% pass | 2.46% pass | 1.60% pass |
| 6 | 6 / 36 | 17.57% fail | 1.63% pass | 2.56% pass | 2.13% pass |

The data check requires a valid fit and raw misfit below or at the
95% limit at both resolutions. At six pairs only paired C shape also
met the separate settlement check. Total accepted updates including
warm-up were 205 and 140 for star A and C, 292 and 196 for C shape A and C.

### Star and fine outline checks

At three pairs, the [paired star](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/fits/star_2_3_A.json)
first missed the data check at 16 numbers. It accepted 36 updates at
four pairs and none at five or six, refusing all 15 trials at each of
those last two additions. Mixed star missed the intermediate checks at
16 and 22 numbers and passed at 28. Mixed C shape missed the six-number
check and passed from 12 onward.

We checked each starting circle, warm-up and stage at 512, 1,024 and
16,384 outline points. Only paired star at four, five and six pairs
showed a crossing. The same [four-pair outline](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/scores/star_2_4_A.json)
passed the 512-point geometry check but crossed at both finer counts.
At 16,384 points the absolute area difference after polygon repair
was 0.001041 mm². We kept the original fitted outline throughout.

One nearby state used to choose [pair five](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/picks/star_2_5_A.json)
and one for [pair six](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/picks/star_2_6_A.json)
still crossed at the original twelve-halving limit. The continuous
rule includes both neighbours in the score and records the problem.
Treat those two choices with this limitation in mind.

## Run and checks

- TG-002 star and C shape, draw 2, true contrast 4 estimated, noise
  0.0004445 per real component. Each fit started from a centred 65 mm
  circle at contrast 2. One band-1 modal Müller and slider warm-up
  at 0.4 GHz, no localisation. At 0.4, 0.6, 0.8, 1.0 and 1.2 GHz
  the fit released 6, 12, 16, 22 and 28 numbers cumulatively.
- We used [21’s stages](../../../../experiments/choose_next_pair/mixed_circle.py)
  with the same penalty, 10% speed floor, first four noise stops at
  1.21 per real value, 48/96 nodes and 120 updates or 300 trials per
  stage. Every added pair retained all 28 numbers and all frequencies.
  Truth supplied simulated readings and later scoring only.
- The first launch at 02:16 UTC stopped before choosing pair five on
  paired star. I had added a stop for the remaining crossing in a
  neighbour. The [failed launch](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/failed_before_pair_5.json)
  and prefix are in `b79db9e1d`. Commit `ab3963322` restored the
  [original handling](../../../../experiments/choose_next_pair/continuous.py).
  The 02:17 UTC launch checked the saved hashes and resumed at that
  choice. No stage or warm-up was repeated.
- Five tests passed. All 12 choices reproduced exactly from their own
  previous states, including grid and refinement scores. A separate
  reading-space calculation agreed with each winning gain within
  0.000000000003. No historical position entered the search.
- Both arms had identical initial diagonal [readings](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/observations/).
  Recomputing every measurement with its slot noise differed by at most
  1.27 × 10⁻¹⁶. All prefixes and all 12 outline and material carries
  matched exactly. All 32 [stages](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/fits/) passed
  the checks of held numbers, entry and end misfits and data flags.
  [Scores and outline checks](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/scores/) were
  computed after all four fits finished. Raw records are in `a35814939`.

# 53 · Better prediction at two separations came with weak position support

31 December 2026 · [Plan](plan.md) · [Acquired comparison][compare] · [Results][scores]

**35.35% published area error on fresh full-pool choices.** The
alternative position and shape-only errors were both 5.018%, just above
the declared limit. All three paths improved withheld prediction over
[51][51], but none passed the primary test.

## All three fresh returns and the fixed comparison

| Pool | Published | Estimated | Shape only | Centroid mm | Radius mm | Permittivity | Acquired | Withheld | Unscaled |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| [Full][full] | 35.35% | 5.018% | 5.018% | 2.03, 26.37 | 15.37 | 3.202 | 5.43% | 13.38% | 20.00% |
| [Even][even] | 37.47% | 3.96% | 3.96% | 2.12, 26.17 | 15.29 | 3.219 | 6.59% | 13.08% | 19.82% |
| [Odd][odd] | 34.96% | 3.60% | 3.17% | 2.04, 26.40 | 15.24 | 3.259 | 5.35% | 13.60% | 20.12% |
| [Fixed, reused][50] | 35.42% | 4.17% | 4.17% | 1.90, 26.23 | 14.68 | 3.613 | 5.25% | 17.75% | 24.30% |

Full missed 15.17% and added 20.18% at publication. Estimated uses
[43's all-readings centre][43]. Shape moves only the reference to the
recovered centroid. Unscaled uses the same predictions without fitted
gain. Only the two restricted pools met the secondary criteria.

| Pool | Nominal additions | Steps | Trials after warm-up | Fit s | Choice s | Worst local shift mm |
|---|---|---:|---:|---:|---:|---:|
| Full | 30°→205°, 160°→335°, 240°→55° | 24 | 21 | 0.443 | 0.059 | 3.95 |
| Even tens | 200°→25°, 320°→145°, 60°→245° | 27 | 24 | 0.456 | 0.030 | 3.87 |
| Odd tens | 30°→205°, 150°→325°, 230°→45° | 24 | 21 | 0.444 | 0.027 | 3.72 |

## Why the method missed its own test

The average local determinant for log radius and log material increased
from 2.44e−6 to 4.05e−6. Correlation weakened from about −0.98 to −0.93,
but overall uncertainty increased. This uses working widths, not measured
noise. Mean [pairwise area disagreement][repeat] rose from 0.57% to 2.31%.
Local deletion error was 18.78–23.03%, compared with 6.22–6.48% in 51.

[Link four][choice] favoured nearly opposite directions. Their small
direction sum in the [phase model][50] leaves the three initial links
carrying most position information. The fresh full path ranked 1,584
then 29 then 28 eligible links. Fourth-link gain was 0.824 nats, next
reductions were 1.67 and 1.02 mm². The selector checked every eligible
gain within 5e−14. The two masks share no added links.

## Checks

- [Eight new stages][state] accepted 42 trials, no failures. All settled.
  Each time and count includes reused stages and three warm moves.
  Separate checks, scoring and file work are excluded. The experimental
  [fit][50] stayed unchanged. All geometry guards passed. Relative field
  gaps across 48 and 96 nodes were below 4e−15. Both area grids agreed
  within 1e−5 in fractions.
- Freeze [07a69d7e4][closed] preceded the [reserved read][access] at
  03:31:27 UTC. [54][next] was planned in `7a4a3a21f` before scoring,
  based on the loss of position sensitivity at the new separation.

[compare]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/comparison.json
[repeat]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/repeatability.json
[scores]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/results.json
[state]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/state.json
[closed]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/closed.json
[access]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/scoring.json
[full]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/full/online/return.json
[even]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/even_tx/online/return.json
[odd]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/odd_tx/online/return.json
[choice]: ../../../../experiments/choose_next_pair/rod_two_angles.py#L34
[43]: ../43_update_measured_rod_film/results.md
[50]: ../50_check_rod_phase_and_position/results.md
[51]: ../51_test_matched_phase_choices/results.md
[next]: ../54_protect_position_and_size/plan.md

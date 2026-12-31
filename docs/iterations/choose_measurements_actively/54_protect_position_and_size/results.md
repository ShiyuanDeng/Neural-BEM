# 54 · Position became less fragile than in 53, but size remained uncertain

31 December 2026 · [Plan](plan.md) · [Acquired comparison][comparison] · [Errors and area components][scores]

**35.07% unaligned area error at publication on the full grid.** The
joint rule kept two additions at the start separation, then bought one
near-opposite link. Worst local shift fell from 3.95 mm in [53][53]
to 0.59 mm. [51][51] had 0.41 mm. No repeatable 5% pass.

| Pool | Published | Estimated | Shape only | Centroid mm | Radius mm | Permittivity | Acquired | Withheld | Unscaled |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| [Full][full] | 35.07% | 5.22% | 5.22% | 1.86, 26.36 | 15.39 | 3.255 | 6.28% | 13.43% | 20.99% |
| [Even][even] | 35.07% | 5.22% | 5.22% | 1.86, 26.36 | 15.39 | 3.255 | 6.28% | 13.43% | 20.99% |
| [Odd][odd] | 36.66% | 6.88% | 6.88% | 2.05, 26.27 | 15.51 | 3.215 | 6.34% | 13.71% | 20.99% |
| [Fixed, reused][50] | 35.42% | 4.17% | 4.17% | 1.90, 26.23 | 14.68 | 3.613 | 5.25% | 17.75% | 24.30% |

Full missed 14.92% and added 20.15% at publication. Estimated uses
[43's all-readings centre][43]. Shape only retains size and places
the reference disk at the recovered centroid. Unscaled is withheld
error with gain removed. No fit was moved.

| Pool | Added links by nominal label | Steps | Trials after warm-up | Fit s | Choice s | Worst local shift mm |
|---|---|---:|---:|---:|---:|---:|
| Full | 180°→300°, 300°→60°, 160°→345° | 21 | 18 | 0.437 | 0.160 | 0.59 |
| Even tens | 180°→300°, 300°→60°, 160°→345° | 21 | 18 | 0.437 | 0.074 | 0.59 |
| Odd tens | 190°→310°, 50°→170°, 170°→350° | 21 | 18 | 0.437 | 0.065 | 0.35 |

Full and even independently chose the same keys. Only two different
returns exist. The [disjoint additions][repeat] gave 2.20% area
disagreement and a 0.21 mm centroid difference. Averaging all three
comparisons including the duplicate gives 1.47%. The mean radius and
material determinant of 3.49e−6 was between 51 and 53. Local deletion
error was 11.19–11.47%, versus 6.22–6.48% for 51.

## Checks

- [The rule][rule] maximised worst deletion information about position,
  size and log material. Full gains were 1.510, 1.124 and 0.709 nats.
  All nine grids preceded reveals and checked within 5e−14 nats.
  [Six distinct new stages][state] accepted 24 trials. The shared prefix
  and exact reuse count toward each path. Clocks exclude verification,
  I/O and scoring. All fits settled. No geometry failures. The [50
  method][50] and defaults remained unchanged.
- Relative 48/96 differences were below 5e−15, area fractions agreed
  within 1e−5 across grid sizes. [Freeze][closed] `87b77b458` preceded
  the [144-link read][access] at 03:34:10 UTC. [55][next] was planned
  before scoring in `89855c75f`. It checks repeated common field error
  on 51's more stable choice rule and measures actual deletion movement.

[closed]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/closed.json
[access]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/scoring.json
[state]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/state.json
[scores]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/results.json
[comparison]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/comparison.json
[repeat]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/repeatability.json
[full]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/full/online/return.json
[even]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/even_tx/online/return.json
[odd]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/odd_tx/online/return.json
[rule]: ../../../../experiments/choose_next_pair/rod_joint_information.py#L19
[43]: ../43_update_measured_rod_film/results.md
[50]: ../50_check_rod_phase_and_position/results.md
[51]: ../51_test_matched_phase_choices/results.md
[53]: ../53_separate_rod_size_and_material/results.md
[next]: ../55_count_shared_error_once/plan.md

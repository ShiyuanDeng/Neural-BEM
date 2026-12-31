# 52 · Lower sensitivity to one link came with less consistent outlines

31 December 2026 · [Plan](plan.md) · [Acquired-only decision][compare] · [Scores][scores]

**35.16% published area error with fresh choices on the full pool.**
The worst local centre shift fell from 0.413 to 0.265 mm across the
three pools, but mean pairwise disagreement rose from 0.57% to 1.41%.
This missed the planned joint improvement over [51][51] before scoring.

## Geometry and fields

| Pool | Published | Estimated | Shape only | Centroid mm | Radius mm | Permittivity | Acquired | Withheld | Unscaled |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| [Full][full] | 35.16% | 5.43% | 5.43% | 1.97, 26.29 | 14.59 | 3.649 | 4.97% | 17.94% | 24.39% |
| [Even][even] | 35.16% | 5.41% | 5.41% | 1.94, 26.28 | 14.59 | 3.646 | 4.97% | 17.87% | 24.29% |
| [Odd][odd] | 35.02% | 3.52% | 3.52% | 1.89, 26.28 | 14.73 | 3.596 | 5.13% | 17.64% | 24.29% |
| [Fixed, reused][50] | 35.42% | 4.17% | 4.17% | 1.90, 26.23 | 14.68 | 3.613 | 5.25% | 17.75% | 24.30% |

Full missed 20.29% and added 14.87% at publication. Estimated places
the reference at [43's all-readings centre][43]. Shape only puts it at
the recovered centroid. No fit was moved. The odd result alone cannot
support repeatability. Unscaled omits the estimated gain on the 144 links.

| Fresh path | Added links by nominal label | Steps | Trials after warm-up | Fit s | Choice s | Worst shift mm |
|---|---|---:|---:|---:|---:|---:|
| Full | 60°→180°, 280°→40°, 130°→250° | 18 | 15 | 0.420 | 0.022 | 0.099 |
| Even tens | 60°→180°, 280°→40°, 140°→260° | 18 | 15 | 0.423 | 0.018 | 0.098 |
| Odd tens | 50°→170°, 190°→310°, 290°→50° | 20 | 17 | 0.433 | 0.017 | 0.265 |

## Checks and limits

- [The new selector][rule] ranked the same full and disjoint pools as
  51. Full predicted 9.341, 0.394 and 0.046 mm² reductions in squared
  deletion motion. Independent solves agreed within 3e−13 mm². No
  fallback. All grids preceded reveals. The [overlap check][repeat]
  shows full and even shared two additions. Even and odd shared none.
- The experimental [50 fit][50] stayed unchanged. [Six new stages][state]
  used 20 accepted trials, no failures. The shared 2 GHz prefix adds
  three steps to each path. Counts and times include reused stages and
  exclude independent checks, file work and scoring. All settled. Chord,
  radial and shifted grids passed. 48 and 96 node fields agreed within
  5e−15 relative. Area fractions agreed within 1e−5 across polygon grids.
- The [freeze][closed] in `6f2ed552e` preceded [one reserved read][access]
  at 03:29:05 UTC. [53][next] was planned in `ff70c2b07` beforehand.
  The common residual pattern and the shared single separation motivated
  checking size and material information at a second separation.

[closed]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/closed.json
[state]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/state.json
[access]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/scoring.json
[scores]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/results.json
[compare]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/comparison.json
[repeat]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/repeatability.json
[full]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/full/online/return.json
[even]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/even_tx/online/return.json
[odd]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/odd_tx/online/return.json
[rule]: ../../../../experiments/choose_next_pair/rod_link_influence.py#L19
[43]: ../43_update_measured_rod_film/results.md
[50]: ../50_check_rod_phase_and_position/results.md
[51]: ../51_test_matched_phase_choices/results.md
[next]: ../53_separate_rod_size_and_material/plan.md

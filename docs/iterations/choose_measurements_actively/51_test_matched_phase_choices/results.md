# 51 · Fresh matched links reached 4.71% shape error, but one replication missed 5%

31 December 2026 · [Plan](plan.md) · [Frozen records][closed] · [Area components and field errors][scores]

**34.93% at publication, 4.71% at the alternative centre, 4.71% shape
only on the full pool.** The two disjoint sets of additions produced
4.58% and 5.35% shape errors. No primary pass and no repeatable 5% pass
under either secondary measure.

## All returns, no selection by outcome

| Run | Published | Estimated | Shape | Centre mm | Radius mm | Permittivity | Acquired | Withheld | Unscaled |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| [Full][full] | 34.93% | 4.71% | 4.71% | 1.86, 26.27 | 14.64 | 3.638 | 5.20% | 17.85% | 24.64% |
| [Even][even] | 34.87% | 4.58% | 4.58% | 1.87, 26.28 | 14.65 | 3.629 | 5.07% | 17.76% | 24.48% |
| [Odd][odd] | 34.90% | 5.35% | 5.35% | 1.87, 26.28 | 14.59 | 3.649 | 5.26% | 17.84% | 24.46% |
| [Fixed, reused][50] | 35.42% | 4.17% | 4.17% | 1.90, 26.23 | 14.68 | 3.613 | 5.25% | 17.75% | 24.30% |

Full missed 19.82% and added 15.11% at publication. At both secondary
placements each recovered outline fits inside the corresponding disk.
Area error there measures the size shortfall. [43's estimated centre][43]
used all readings. Shape only puts the reference at the fit centroid.
The unscaled field uses the same return with the gain removed.

## Genuine choices and replication

| Pool for additions | Added links in order by nominal label | Steps | Trials after warm-up | Fit s | Choice s | Largest local shift mm |
|---|---|---:|---:|---:|---:|---:|
| Full | 310°→70°, 200°→320°, 40°→160° | 20 | 17 | 0.431 | 0.022 | 0.41 |
| Even tens | 300°→60°, 200°→320°, 40°→160° | 19 | 16 | 0.427 | 0.015 | 0.38 |
| Odd tens | 310°→70°, 210°→330°, 50°→170° | 21 | 18 | 0.434 | 0.016 | 0.37 |
| Fixed, reused | 60°→180°, 180°→300°, 300°→60° | 20 | 17 | 0.431 | 0 | 0.16 |

The [disjoint additions][repeat] gave 0.81% difference of mean area and
0.005 mm centroid separation. Full shared two additions with even and one
with odd. Pairwise disagreement averaged 0.57%, centres within 0.017 mm.
All share the same three measurements, warm start and apparatus, so this
tests availability sensitivity only. Each path fitted just its own six.

## Evidence and limits

- [The choice rule][rule] projects out an arbitrary common response for
  each frequency and separation. Only already represented separations
  can score above zero. The full path ranked 1,617 then 1,616 then 1,615
  keys. Of those, 33, 32 and 31 matched. Even began with 879 and 15
  matches, odd with 738 and 18. The full reductions were 201.77, 4.11
  and 4.29 mm². A direct projection agreed within 5e−13 mm².
- The experimental fit after warm-up is [50's B5–C12 path][50] in the
  [chain][chain]. No defaults or page changed. Stable outlines cannot
  rule out common calibration or radius and material bias. The single
  separation leaves the common and angular phase terms inseparable.
- [Seven new stages][state] used 25 accepted trials, no failures. The
  others reused identical prefixes. Cumulative counts in the returns
  include the three warm moves. Times exclude separate checks and I/O.
  All endpoints settled. Positive continuous bounds and both shifted
  grids passed. Field gaps between 48 and 96 nodes stayed below 4e−15
  and area fractions agreed within 1e−5 on the two polygon grids.
- Freeze `79e2746c7` preceded the [144-link read][access] at 03:26:37
  UTC. [52][next] was planned first in `a56079720` to test the shared
  sensitivity to deleting start link two. No held-out tuning.

[closed]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/closed.json
[state]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/state.json
[scores]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/results.json
[full]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/return.json
[even]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/even_tx/online/return.json
[odd]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/odd_tx/online/return.json
[repeat]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/repeatability.json
[access]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/scoring.json
[rule]: ../../../../experiments/choose_next_pair/matched_rod.py#L63
[chain]: ../../../reference/inverse_information_chain.md
[43]: ../43_update_measured_rod_film/results.md
[50]: ../50_check_rod_phase_and_position/results.md
[next]: ../52_target_observed_link_influence/plan.md

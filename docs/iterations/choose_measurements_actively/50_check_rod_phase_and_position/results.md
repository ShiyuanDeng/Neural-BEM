# 50 · Starting phases independently support a displaced position

31 December 2026 · [Plan](plan.md) · [Frozen outputs][closed] · [Scores and area components][scores]

**Fresh choices missed the primary target at 33.90%.** Shape including
size came to 5.10% at matching centroids. Fixed and the replay crossed
5% on secondary measures only. Neither counts as fresh selection.

## What three links say without an outline fit

The [phase calculation][phase] used just the starting links. Conditional
on the same complex angular response under the three rotations, the
five-frequency phase differences place the target at (1.85, 26.70) mm,
3.78 mm from the published position. Adjacent-frequency differences
alone give (1.49, 27.18) mm. No fit or selector used these positions.

| GHz | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|
| x mm | 2.88 | 1.67 | 1.81 | 1.63 | 1.95 |
| y mm | 26.53 | 27.59 | 26.20 | 26.36 | 26.96 |

The cyclic phase differences closed to numerical precision. That
checks the branch convention but does not exclude all ambiguity.
Individual interval estimates of y varied from 22.04 to 29.98 mm.
Finite distances and departures from rotational symmetry can bias
the calculation. It is separate evidence from the same measurements.

[47](../47_check_fresnel_rod_reference/results.md) found nominal
placements 2 mm apart and no survey that resolves the 0.589 mm
translation allowance for two equal disks. The persistent offset is
consistent with a reference or physical modelling limit. It is not a
proof that the publication position is wrong or an absolute error floor.

## Fresh against fixed

| Six links | Published | Estimated | Shape only | Centroid mm | Radius mm | Permittivity |
|---|---:|---:|---:|---|---:|---:|
| [Fresh][fresh] | 33.90% | 5.29% | 5.10% | 1.88, 26.42 | 14.61 | 3.555 |
| [Fixed][fixed] | 35.42% | 4.17% | 4.17% | 1.90, 26.23 | 14.68 | 3.613 |

Fresh missed 19.50% and added 14.40% at publication, without alignment.
Estimated uses [43's reference](../43_update_measured_rod_film/results.md)
from all readings, including the 144 reserved ones. Shape places the
same radius disk at the polygon centroid. No fit was moved.

The [fresh path][picks] added 300°→60°, 100°→255°, 40°→195° by label.
Predicted reductions in worst radial variance were 9.22, 1.90 and
0.89 mm². The largest local deletion shift fell to 0.75 mm from
2.24 mm in [49][49]. Fixed was 0.16 mm. The choice and fit both changed.

## Separate replay

With [49's fresh additions supplied][replay], the new model gave
35.01% published, 2.18% estimated and 1.98% shape. Centre (1.87,
26.33) mm, radius 15.15 mm and permittivity 3.323. Versus 49 on the
same links, shape improved from 5.04% but primary error rose from
32.34%. The largest deletion shift stayed high at 2.26 mm.

| Path | Acquired | Withheld | Without gain | Steps | Trials after warm-up | Fit s | Choice s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fresh | 5.72% | 16.19% | 22.04% | 23 | 20 | 0.449 | 0.167 |
| Fixed | 5.25% | 17.75% | 24.30% | 20 | 17 | 0.431 | 0 |
| Replay | 6.20% | 13.64% | 20.72% | 25 | 22 | 0.452 | 0 |

The extra phase term can absorb physical error. Only the separations
of acquired links had a nonzero correction. Others used the common
gain only. With one separation, the common and angular imaginary parts
are indistinguishable. Their penalties share the change. This changes
how much correction carries over to other angles, including for fixed.

## Checks

- After [the shared modal Müller and slider prefix][start], the
  experimental [B5–B8 columns][model] extend [49][49] in the
  [information chain][chain]. The derivative check agreed within 9e−9.
  [All ten stages][state] settled with 47 accepted new trials and no
  failures. Cumulative clocks include the three-step prefix, exclude
  independent checks, disk work and scoring. No default or page change.
- Positive radial, continuous chord and shifted 65,536-point checks
  passed. Both predicted field gaps were below 5e−15 at 48 and 96 nodes.
  Area fractions agreed to 1e−5 across polygon grids. All 1,617, 1,616
  and 1,615 gains agreed within 4e−13 mm² with the full-column check.
  The [reveals][access] followed saved choices.
- Freeze `aca02d84b` preceded the [144-link score][scoring] at 03:23:42
  UTC. [51](../51_test_matched_phase_choices/plan.md) was locked in
  `cc0fe468c` first, based on acquired shifts and phase cancellation.
  It tests two disjoint sets of additions as well as the full pool.

[closed]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/closed.json
[scores]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/results.json
[phase]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/phase_position.json
[picks]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/online/
[fresh]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/fixed/return.json
[replay]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/replay49/return.json
[start]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/start.json
[state]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/state.json
[access]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/reveals.json
[scoring]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/scoring.json
[model]: ../../../../experiments/choose_next_pair/rod_phase_position.py#L55
[chain]: ../../../reference/inverse_information_chain.md
[49]: ../49_stabilize_rod_outline/results.md

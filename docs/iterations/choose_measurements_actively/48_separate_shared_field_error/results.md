# 48 · A shared field term improved prediction, but the location gap remains

31 December 2026 · [Plan](plan.md) · [Frozen paths][closed] · [Measurements][results]

**Fresh choices gave 40.50% area error at the published position.**
The fixed outline came within 5% both at the estimated position and after
centroid alignment. Its primary error was 35.45%. Neither met the target.

## Geometry without moving the fits

| Six links | Published | Estimated | Shape only | Centroid mm | Equivalent radius mm | Permittivity |
|---|---:|---:|---:|---|---:|---:|
| [Fresh][fresh] | 40.50% | 16.73% | 15.78% | 2.40, 26.35 | 16.04 | 2.985 |
| [Fixed][fixed] | 35.45% | 4.96% | 4.96% | 1.90, 26.23 | 14.62 | 3.645 |
| [Replay on 46 fresh links][replay] | 46.78% | 20.26% | 18.23% | 2.28, 25.65 | 16.23 | 2.951 |

Areas are missing plus excess relative to each reference disk. Fresh missed
13.09% and added 27.41%. Its centre was 4.37 mm off publication. The
estimated reference is [43's](../43_update_measured_rod_film/results.md)
all-readings estimate, which includes the withheld links. Shape keeps
the published size and uses only the returned centroid for placement.

## Acquired and withheld prediction

| Path | Acquired | Withheld, unscaled | Withheld, shared term | Gain real | Gain imaginary | Largest local shift mm |
|---|---:|---:|---:|---:|---:|---:|
| Fresh | 8.39% | 21.41% | 16.25% | 0.892 | 0.143 | 2.28 |
| Fixed | 5.23% | 24.65% | 22.17% | 0.829 | 0.099 | 0.23 |
| Replay | 7.98% | 22.02% | 17.51% | 0.889 | 0.159 | 1.92 |

The multiplier is estimated only on acquired fields. Unscaled uses
the same fitted shapes and material with the multiplier removed. At
2 through 6 GHz the fresh scaled errors were 10.0%, 12.0%, 15.8%,
17.3% and 23.0%. The larger high-frequency discrepancy remains.

**Matched replay.** On [46's fresh links](../46_recover_coarse_rod/results.md)
the shared term brought withheld error down from 22.87% to 17.51%,
but area error rose from 45.60% to 46.78%. Estimated size changed from
14.98 to 16.23 mm. On fixed links the two measures fell from 29.49%
to 22.17% and from 36.20% to 35.45%. The extra term improves prediction
without identifying whether calibration, physics or material caused the bias.

## Choices, clocks and checks

The fresh additions were 120°→300°, 100°→185° and 140°→50° by label.
The gains were 1.699, 0.996 and 0.893 nats over 1,617, 1,616 and 1,615
candidates. Only the last differed from 46. Each decision was written
before its [calibrated reveal][reveals]. Gains checked within 6e−14 nats.

| Path | Accepted | Trials after warm-up | Fit s | Choice s |
|---|---:|---:|---:|---:|
| Fresh | 30 | 27 | 0.430 | 0.102 |
| Fixed | 22 | 19 | 0.399 | 0 |
| Replay | 29 | 26 | 0.426 | 0 |

- [Eight distinct stages][state] settled in 44 accepted trials, no
  rejections or failures. Each path includes [41's prefix][start] of
  three accepted moves and 0.306 s including transfer. Clocks exclude
  I/O, independent checks and scoring. Cumulative counts and times are
  in the linked returns.
- After the default modal Müller and slider warm-up this is an experimental
  [B5–B8 residual and derivative][rows] followed by [46's C9–C12 loop][fit]
  in the [chain][chain]. The derivative check was within 9e−9 relative.
  [Choice][pick] discounts gain information. No default or page changed.
- Both 65,536-point offset grids, positive chord and radial bounds passed.
  Acquired and withheld prediction gaps at 48 and 96 nodes were below
  5e−15 relative. Area fractions agreed within 1e−5 on two polygon grids.
- Frozen in `e9084bee3` before [the 144-link read][access] at 03:16:44 UTC.
  Fixed and replay used saved calibration and links. [49's plan][49]
  was committed in `3911c3701` before scoring on the evidence from
  [deleting each acquired link in a linear model][deletion]. These
  shifts are local centre sensitivities, not position error bounds.

[closed]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/closed.json
[results]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/results.json
[fresh]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/fixed/return.json
[replay]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/replay46/return.json
[start]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/start.json
[state]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/state.json
[reveals]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/reveals.json
[access]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/scoring.json
[rows]: ../../../../experiments/choose_next_pair/shared_rod_error.py#L70
[deletion]: ../../../../experiments/choose_next_pair/shared_rod_error.py#L36
[pick]: ../../../../experiments/choose_next_pair/shared_rod_error.py#L106
[fit]: ../../../../experiments/choose_next_pair/coarse_rod.py#L136
[chain]: ../../../reference/inverse_information_chain.md
[49]: ../49_stabilize_rod_outline/plan.md

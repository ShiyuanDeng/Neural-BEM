# 49 · Fresh links brought shape error to 5.04%, but area error at publication was 32.34%

31 December 2026 · [Plan](plan.md) · [Predictions frozen before scoring][seal] · [All results][scores]

The estimated width reduced unsupported detail. The 5% primary goal
remains unmet. The fresh general fit with inferred width missed 14.47%
of the published disk and added 17.87%. Its centroid was 3.83 mm away.

## Genuine choices and fixed links

| Path | Published | Estimated | Shape only | Withheld | Unscaled field | Centre mm | Radius mm | Permittivity |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Original width, fresh][orig] | 41.93% | 14.67% | 13.51% | 14.74% | 20.97% | 1.85, 25.56 | 15.86 | 3.017 |
| [Inferred width, fresh][fresh] | 32.34% | 6.94% | 5.04% | 16.14% | 20.57% | 1.53, 26.49 | 15.25 | 3.259 |
| [Inferred width, fixed][fixed] | 35.39% | 5.03% | 5.03% | 22.16% | 24.65% | 1.90, 26.23 | 14.62 | 3.647 |
| [48 original width, fixed][old] | 35.45% | 4.96% | 4.96% | 22.17% | 24.65% | 1.90, 26.23 | 14.62 | 3.645 |

The last row is reused. All three area columns keep the same recovered
polygon and size. The second uses [43's all-data estimate][43], the third
the recovered centroid. The unscaled column uses the fitted physical
field without the estimated common multiplier, on the same 144 links.

[Original-width choices][origp] were 270°→210°, 330°→155°, 50°→340°.
[Inferred-width choices][freshp] were 150°→335°, 160°→90°, 310°→90°.
The predicted reductions in worst radial variance were 13.38, 1.38,
0.78 mm² and 10.25, 1.59, 0.57 mm² respectively. Each decision preceded
its [reveal][reveals]. Fixed kept the 46 sequence. Times include the
saved start, all three warm moves, and width estimation where used.

## Replay and sensitivity

On [48's recorded additions][old], the [inferred replay][replay] gave
38.42% published, 11.26% estimated, 11.22% shape, 16.05% withheld and
20.70% unscaled field error. Centre (2.41, 26.43) mm, equivalent radius
15.81 mm, permittivity 3.054. On identical readings the 48 result was
40.50%, 16.73%, 15.78% and 16.25% respectively for the first four measures.

| Path | Acquired | Width at six | Largest shift mm | Accepted | Trials after warm-up | Fit s | Choice s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original fresh | 11.76% | 1 | 3.16 | 38 | 35 | 0.463 | 0.147 |
| Inferred fresh | 9.70% | 0.415 | 2.24 | 30 | 27 | 0.451 | 0.120 |
| Inferred fixed | 5.26% | 0.191 | 0.17 | 20 | 17 | 0.411 | 0 |
| Inferred replay | 9.60% | 0.501 | 2.27 | 30 | 27 | 0.448 | 0 |

The unchanged-width selector increased the largest local shift from
2.28 mm in 48 to 3.16 mm. Its predicted variance did not protect against
actual link sensitivity. Inferred width reduced shape error in the matched
replay but barely changed sensitivity. On fresh links, deleting the
second start link had the largest effect. The new choices, width and
calibration all affect the result. This does not establish generality.

## Checks and limits

- [49's selector][selector] excludes the same 144 keys as 46 and checks
  all 1,617 then 1,616 then 1,615 scores on each path. The inverse update
  agreed within 4e−13 mm². [The width integral][width] passed an independent
  change of variable check. The 20% working scale is not measured noise.
- After the default warm-up this is the experimental [B8 width][width]
  and [C9–C12 loop][fit] in the [chain][chain]. No shared changes.
  The [batch][state] reused the original three-link fit from 48 and ran
  13 distinct new stages. All 87 new trials were accepted. All endpoints
  settled. No failures or crossings. The 48/96 field gaps were below
  5e−15 and area fractions agreed within 1e−5 on both grids.
- Cumulative clocks in each return include the shared prefix. Fit times
  include both integrations, choice excludes the independent check.
  Exclude scoring, file work and other independent checks.
- Freeze `ac1bd5b28` preceded [scoring][access] at 03:19:52 UTC.
  [50][next] was committed in `29c200885` before that read, based on
  the different phase residuals of the acquired links.

[seal]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/closed.json
[state]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/state.json
[access]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/scoring.json
[scores]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/results.json
[reveals]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/reveals.json
[orig]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/original_online/return.json
[fresh]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_fixed/return.json
[origp]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/original_online/
[freshp]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_online/
[replay]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_replay48/return.json
[43]: ../43_update_measured_rod_film/results.md
[old]: ../48_separate_shared_field_error/results.md
[next]: ../50_check_rod_phase_and_position/plan.md
[selector]: ../../../../experiments/choose_next_pair/stable_rod.py#L58
[width]: ../../../../experiments/choose_next_pair/stable_rod.py#L24
[fit]: ../../../../experiments/choose_next_pair/coarse_rod.py#L136
[chain]: ../../../reference/inverse_information_chain.md

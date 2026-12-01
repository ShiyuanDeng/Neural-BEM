# Material bounds improved noisy reconstructions

On the 16 development cases, bounded raw BEM reached mean contrast errors of 0.383 clean and 0.361 at 5% noise. Against classical Born iteration, its paired mean advantages were 0.287 (95% interval 0.128 to 0.435) and 0.318 (0.168 to 0.451). Each interval against either released network included zero, including the comparisons with their clipped maps. [Independent per-case image, native and unused-view scores](results_scoring_development.md)

## Runs and comparison

The 96 runs on 1 December 2026, 04:21–04:29 UTC, followed the [plan](plan.md) on one to four single-threaded CPU jobs. Each returned an image. The bounded solver and finite proposal were committed at `20c1257fb`, and the runnable method at `033aedb52`. Both [clean](../../../../results/multiple_interfaces/2026-12-01_bound_material_and_inclusion_updates/development_v3/frozen.json) and [5%](../../../../results/multiple_interfaces/2026-12-01_bound_material_and_inclusion_updates/development_noise05_v3/frozen.json) manifests were pushed before scoring. The independent scorer reproduced all 96 image errors exactly. [Scores and per-case receiver decisions](../../../../results/multiple_interfaces/2026-12-01_bound_material_and_inclusion_updates/scores/development_v3_ablations.json)

| Input | Method | Mean error | Median error | Median seconds | Multi-support undercounts / 8 | Support overcounts / 16 |
|---|---|---:|---:|---:|---:|---:|
| Clean | Bounded raw | 0.3832 | 0.3034 | 10.42 | 3 | 0 |
| Clean | Feasible point | 0.3832 | 0.3034 | 10.46 | 3 | 0 |
| Clean | Feasible disk | 0.3745 | 0.3034 | 11.21 | 3 | 1 |
| 5% | Bounded raw | 0.3608 | 0.2780 | 11.43 | 2 | 0 |
| 5% | Feasible point | 0.3608 | 0.2780 | 10.84 | 2 | 0 |
| 5% | Feasible disk | 0.4339 | 0.2780 | 10.89 | 3 | 1 |

Against unbounded v2 raw, applying the public interval during fitting reduced mean error by 0.0795 clean (−0.0153 to 0.1910) and 0.0880 at 5% (0.0149 to 0.1890). On clean case 887, v2 raw scored 1.306. Bounded raw scored 0.668. The point-gain ranking gave essentially the same mean as bounded raw. The disk proposal worsened noisy error by 0.0731 versus the feasible point (0.00069 to 0.18583). Its small 0.0087 clean gain has an interval crossing zero.

At 5%, bounds also reduced error on the 15 unused transmitters by 0.056 versus v2 raw (0.007 to 0.119). The native-row difference included zero. The disk proposal increased unused-view error by 0.0577 versus feasible point (0.00031 to 0.14872). April clipped had the best clean mean unused-view error, 0.1714. [Paired development evidence](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/paired/)

Higher observed field magnitude was associated with larger bounded-raw image error (Spearman 0.41 clean and 0.40 noisy). A larger fraction of energy on the receiver arc near the transmitter was associated with lower error (−0.52 and −0.59). These exploratory associations are on 16 deliberately selected scenes. No arm used them when reconstructing.

The coordinator selected bounded raw as the standalone finalist in both conditions. Activity 09 will test whether a learned image and a boundary fit supply complementary information on the same one-transmitter data. The primary independent evaluation and reserve remain sealed.

# Holding six numbers through 0.6 GHz recovered fixed star

30 December 2026 · [Plan](plan.md) · [Driver](../../../../experiments/choose_next_pair/delay_shape_modes.py) · [Original fixed runs](../29_compare_adaptive_and_fixed_reception/results.md)

**Star passed and settled on the first schedule tried.** Area missing
or added fell from 32.38% to 2.37% of true area. The only schedule
change was to keep six numbers free at 0.6 GHz instead of twelve.
The later stages still released 16, 22 and 28. C shape also passed
and settled with the same 3.14% area error to two decimals.

## Final checks

The 95% limit is 79.082 at both modal trace cutoffs. Both final
outlines were simple at 512, 1,024 and 16,384 points. Steps include
the original warm-up and first stage.

| Shape | Misfit 24 | Misfit 48 | Recovered contrast | Steps | Area error |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Star](../../../../results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/star/hold/scores.json) | 43.2244 | 43.2245 | 4.0102 | 232 | 2.37% |
| [C shape](../../../../results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/c_shape/hold/scores.json) | 35.8615 | 35.8615 | 4.0086 | 98 | 3.14% |

## Where the paths differed

The original [star trajectory](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/star_2_6_F.json)
first crossed at 0.8 GHz, accepted step 37, trial 59. No accepted
move crossed at 16,384 points on either delayed path.

| Highest GHz | Free | Star misfit 24 | Star updates | C shape misfit 24 | C shape updates |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.4 | 6 | 8.98 | 0 | 147.88 | 8 |
| 0.6 | 6 | 88.83 | 5 | 3562.51 | 20 |
| 0.8 | 16 | 144.12 | 52 | 42.93 | 20 |
| 1.0 | 22 | 281.89 | 120 | 36.13 | 3 |
| 1.2 | 28 | 43.22 | 51 | 35.86 | 37 |

The [delayed star](../../../../results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/star/hold/fit.json)
reached the 120-update limit at 1.0 GHz. The last stage accepted
51 updates and passed. On [C shape](../../../../results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/c_shape/hold/fit.json)
the large residual at 0.6 GHz fell once the next band opened.
Delaying one release was enough here. This does not establish which
coefficient caused the original crossing or generalise beyond draw 2.

## Run record

The coordinator launched star at 03:57 UTC. I kept that run and
checked its saved result before running C shape at 03:58 UTC.
The planned stopping rule ruled out further star tests. No default
or film changed. The original failed run remains in activity 29.

Both continuations reused the six fixed TG-002 links, noise and
centred 65 mm start at contrast 2, the saved band-1 warm-up and
0.4 GHz stage. Modal Müller and slider continued on one CPU thread,
with the original penalties, stops and limits. The driver checked
holds, slider moves and cost, then recomputed both final misfits on
the same readings. Truth was used for benchmark scoring only.

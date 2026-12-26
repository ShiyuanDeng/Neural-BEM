# Fixed layouts for bodies further out

Written 26 December 2026, 05:43 UTC, by `layout-helper`. A short note: `investigator-pairs` closed this setting (the best pick of each shape gains no more here than in the main one), so there is no check on seeds 164 to 199.
Setting: centres up to 0.17 m from the ring's centre in place of 0.10 m; all else as in [`layouts.md`](layouts.md).
File: [`fixed_layouts_further_out.json`](../../../../experiments/choose_next_pair/fixed_layouts_further_out.json).

## The layouts

Chosen by the lowest mean area error over seeds 100 to 163, 20 layouts fitted. A search where no end passes is run again from 284 grid starts ("second search").

| Pairs | Layout | Mean (s.e.) | Median | Second search | No passing end after it |
|---|---|---|---|---|---|
| 3, free and kept | 0-2, 12-14, 24-26 | 0.153 (0.018) | 0.102 | 6% | 0% |
| 4, free | 0-2, 8-10, 18-20, 28-30 | 0.102 (0.011) | 0.074 | 3% | 0% |
| 4, kept | adds 32-34 | 0.105 (0.010) | 0.071 | 6% | 0% |
| 5, free | 0-2, 8-10, 16-18, 24-26, 32-34 | 0.089 (0.008) | 0.072 | 6% | 0% |
| 5, kept | adds 8-10 | 0.099 (0.013) | 0.071 | 6% | 0% |
| 6, free | 0-2, 6-8, 12-14, 18-20, 24-28, 32-34 (the main setting's) | 0.074 (0.007) | 0.062 | 5% | 2% |
| 6, kept | adds 18-20 | 0.081 (0.008) | 0.061 | 5% | 2% |

The main setting's kept order gives 0.165, 0.134, 0.099, 0.082 here at 3 to 6 pairs: worse at 4 (difference 0.029 [0.007, 0.053]), within noise at 3 and 6; 5 was not compared shape by shape.

## Stuck searches can decide the mean

- With 32 starts only, a few shapes in 64 ended at a misfit of 600 to 16,000 where a start from the truth ended at 20 to 50. Each counts as an error near 2.
- That turned the order round. At 4 pairs the half ring read 0.162 and all round 0.134; with the second search they read 0.102 and 0.134.
- So the linear screen was right about the half ring at 4 pairs. My first message, that the screen misleads here, was wrong: the stuck searches misled.
- The second search was needed in 61 of 1280 cases (5%).
- It does not mend all of them. Seeds 125, 137, 138 and 150 still end at misfits of 135 to 1124 in some layouts. A round in this setting would need a denser grid first.

All 20 layouts: [`table_100_163.md`](../../../../results/active_sensing/2026-12-26_next_pair_on_a_circle/layouts_further_out/table_100_163.md). In it, "area mean if found" puts the fit from the truth in place of a stuck answer; it is a diagnosis and chose nothing.
The rows of layouts first fitted without the second search were fitted again where no end had passed.

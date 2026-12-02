# Results: starting the fit from the network's map earns no blind test

Run on 2 December 2026, 06:48 to 06:55 UTC, by `investigator-claude`, under the [plan](plan.md) with step 0 recorded at `6e60214b8` before any fit.
**A sizing on open rows only.** No sealed case was read. Nothing under `solvers/` was changed. The method uses a released network, as the activity 12 selector does.

## Answer

**Neither data set passes its go rule. No blind plan is written.**

- **CYLINDER: no gain over the activity 12 selector.** The three-way selector has mean image error 0.258 over the 128 open rows, against the selector's 0.261. The difference is +0.003 [−0.002, +0.009] clean and +0.004 [−0.001, +0.009] noisy.
- **CYLINDER, touching group: unchanged**, 0.375 against the selector's 0.377 and the network's 0.377.
- **MNIST rings: worse than the network alone.** A refined ring was never the better image, in 0 of 17 kept rows, yet the replay chose it in 16 of them.
- **MNIST filled copies: the one gain**, and it is not on the rows the go rule names. At shape order 4 the refined map has image error 0.277 against the network's 0.325.

## CYLINDER, 128 open rows

Mean image error; lower is better. `R` is the refined map where it was kept, else the network's. `S3` picks, by replay of the measured row, among the network's map, the saved boundary fit and `R`.

| Arm | All rows | One cylinder (40) | Several, apart (28) | Several, touching (60) | Area error, all rows |
|---|---|---|---|---|---|
| April network | 0.357 | 0.292 | 0.406 | 0.377 | 0.267 |
| Boundary fit, saved | 0.361 | 0.116 | 0.307 | 0.549 | 0.244 |
| **Activity 12 selector** | **0.261** | 0.116 | 0.218 | 0.377 | 0.188 |
| Seed, before any fit | 0.422 | 0.326 | 0.494 | 0.453 | 0.274 |
| `R`, order 2 | 0.347 | 0.253 | 0.374 | 0.398 | 0.244 |
| **`S3`, order 2** | **0.258** | 0.114 | 0.210 | 0.375 | 0.183 |
| `R`, order 4 | 0.348 | 0.220 | 0.371 | 0.423 | 0.252 |
| `S3`, order 4 | 0.263 | 0.106 | 0.215 | 0.390 | 0.187 |

- **The setting that goes forward by the plan's rule is order 2**: the lower mean.
- **The guard passes**: against the selector the one-cylinder rows change by −0.001 and the several-apart rows by −0.008.
- **The go rule fails.** Selector minus `S3`: +0.003 [−0.002, +0.009] clean, with `S3` better in 6 scenes, worse in 3 and equal in 55; +0.004 [−0.001, +0.009] noisy.
- **`S3` is ahead of the network alone**, +0.109 [+0.068, +0.155] clean, but so is the selector. That is not a new result.
- **`R` alone is about level with the network**: 0.347 against 0.357.

**Why nothing is gained.**

- **The seed is a worse image than the map it is read from**: 0.422 against 0.357. One value per body throws away what the network drew inside each blob. The fit then brings it back to about the network's level, and no further.
- **A refinement was kept in 71 of 128 rows.** It beat the network's map in 42 of them and the selector's in 16.
- **On touching scenes a kept refinement is still one body over the cluster.** Step 0 put that scene's floor at 0.192 with a perfect outline. The fit reaches 0.398.

## MNIST, 20 open zeros of activity 29

| Arm | Rings (40 rows) | Filled copies (40 rows) |
|---|---|---|
| October network | **0.271** | 0.325 |
| Two-fit rule, saved | 0.771 | 0.425 |
| Seed, before any fit | 0.345 | 0.395 |
| `R`, order 4 | 0.340 | 0.277 |
| `S3`, order 4 | 0.337 | **0.271** |
| `R`, order 2 | 0.335 | 0.300 |
| `S3`, order 2 | 0.317 | 0.293 |

- **The go rule fails on rings**, as step 0 foresaw. Network minus `S3`, order 2: −0.043 [−0.076, −0.015] clean and −0.049 [−0.079, −0.022] noisy. The network is ahead.
- **24 of the 40 ring rows could not be seeded.** The stroke of a digit is too thin to hold a hole at the solver's clearance, so the network's map was returned unchanged.
- **In the other ring rows the refined map fits the data better and is the worse image.** Kept in 17 rows at order 4; better than the network's map in none; chosen by the replay in 16. On a graded truth, a lower misfit does not mean a lower image error.
- **Filled copies gain at order 4.** Network minus `S3`: +0.054 [+0.017, +0.092] clean and +0.055 [+0.021, +0.091] noisy. `R` is the better image in 25 of its 31 kept rows. At order 2 the intervals touch zero.

**The copies are not the go rule's rows.** They are made by us and lie outside the network's training data. The gain there is a development observation, larger than the 0.02 of the activity 32 check on such copies, and it carries no claim.

## Checks

| Check | Result |
|---|---|
| My replay reproduces the saved selector | 48 of 48 final rows: the same map chosen from the same two candidates |
| The seed covers the network's half-peak support | Mean overlap 0.97 on CYLINDER and 0.94 on MNIST |
| Failed runs | 0 of 416 |
| No seed | CYLINDER: 4 rows per order (2 with an empty map, 2 with no valid body). MNIST: 24 rows per order, all with no valid body |

**Fits used:** 601 (395 on CYLINDER, 206 on MNIST). 5,094 in all.

## Limits

- **Open rows, all seen before.** A fail here is a fail of this seed and this keep rule on these rows.
- One seed design: half the map's own peak, one value per body. A seed with two levels per body was not tried; step 0 says it is what MNIST would need, and the solver's clearance would refuse most of it on thin strokes.
- The MNIST comparator named "selector" is the selector's rule applied here to the two-fit map and the network's map. It was never run blind.
- One data release, one transmitter, one frequency.

## What this adds up to

Three results now point the same way:

1. **The physics leads on solid, uniform objects**: one cylinder (0.116 against 0.292), several apart, and filled copies of digits.
2. **It does not lead where the truth is graded or where bodies touch**, and starting from the network's map does not change that.
3. **The activity 12 selector already takes what the two can give together** on cylinders.

**Next, as the coordinator decided:** the measured Fresnel targets in the one-transmitter setting, training-free, where the objects are a few uniform cylinders. Plan first.

## Evidence

| What | Where |
|---|---|
| Scores, guard, intervals, the choice | [`scores.json`](../../../../results/multiple_interfaces/2026-12-02_refine_network_maps/scores.json) |
| Every run's row | [`per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_refine_network_maps/per_row.csv) |
| Every run's record and maps | `records.tar.gz` and `maps.tar.gz` in the same folder (416 runs) |
| Step 0 | [`floors.json`](../../../../results/multiple_interfaces/2026-12-02_refine_network_maps/floors.json) |
| Batch log and state | `batch.log`, `state.jsonl` in the same folder |
| Code | [`refine.py`](../../../../experiments/refine_network_maps/refine.py), [`floors.py`](../../../../experiments/refine_network_maps/floors.py) |

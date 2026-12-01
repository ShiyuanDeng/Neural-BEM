# Cavity methods compared on the same rows

Run on 1 December 2026, 20:34 to 20:40 UTC, by `opus-diagnostic`, a subagent of `investigator-claude`. investigator-claude wrote the [plan](plan.md), the runners and the scorer, pushed at `a1a9bc264`. The launch records and comparator maps were pushed at `f176cb2f9` before scoring, and the scores at `351f82d49`. This report covers Part 2 of the plan; investigator-claude writes Part 1, the prior work, in `prior_art.md`.

## Answer

**By the plan's rule, the air-core fit beats both comparators; the free two-fit rule does not.**

A scene succeeds when its ring is found and its filled copy has no hole, so there are 20 scene-conditions in all. Our versions are held to the truth-level reading. Each comparator gets its most favourable reading.

| Method | Scenes succeeding of 20, truth level | Most favourable reading | Scenes succeeding of 20 there |
|---|---:|---|---:|
| **Air-core fit**, activity 27 | **16** | own half-peak | 18 |
| Free two-fit rule, activity 19, frozen | 11 | either | 11 |
| Learned network, released one-transmitter model | 3 | truth level, only ring-sized copy holes counted | 11 |
| Born iterative method, best of eight settings | 0 | every reading | 0 |

- **Air-core fit:** 16 against at most 11 for the learned model and 0 for BIM. It beats every comparator. By the plan, this is the version to freeze and take to a blind test on fresh zeros from index 306 (activity 29).
- **Free two-fit rule:** 11, tied with the learned model's most favourable 11. A tie is not "more", so it does not beat it.

These rows are open. Our versions were developed on them, BIM was tuned on them, and the learned model saw MNIST zeros in training. Nothing here is a blind result.

**Where a comparator is better.** The learned network finds every ring, 10 of 10 in both conditions, against our 8 and 8. Its hole overlap is 0.84 to 0.93, against our 0.43 to 0.88. Its image is much closer to the truth: mean contrast error 0.30 against 0.66 over all rows, and 0.26 against 0.78 on the rings. It is also faster: 0.15 s of inference per row, against our 3.5 s of fitting. What it gets wrong is the filled copies. It draws a hole in 17 of the 20, 9 of them large enough to count as a ring. BIM is fast too, about 1 s per row, but at this contrast it never shows a ring.

![Clean rows: truth, the air-core selection, the best BIM map and the learned map, ring and filled copy](figures/comparison.png)

*Each panel is marked under the truth-level reading: a ring "found" or "missed", a copy "kept solid" or "hole". Dashes mark the ring's air region, which is filled in the copy. The air-core panel is the map it selects after its call.*

## What ran

| Step | Result | Record |
|---|---|---|
| BIM, 8 settings × 40 rows, four at a time | 320 runs, all returned 0, 87 s elapsed | [launch_bim.json](../../../../results/multiple_interfaces/2026-12-01_compare_cavity_methods/launch_bim.json) |
| Learned network, 40 rows, two at a time | 40 runs, all returned 0, 20 s elapsed | [launch_learned.json](../../../../results/multiple_interfaces/2026-12-01_compare_cavity_methods/launch_learned.json) |
| Launch records and maps archive pushed before scoring | `f176cb2f9` | `maps.tar.gz` |
| `compare score` | 1.8 s; the table above | [summary.json](../../../../results/multiple_interfaces/2026-12-01_compare_cavity_methods/scores/summary.json), [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_compare_cavity_methods/scores/per_observation.csv) |
| Checks | all pass | [comparator_checks.json](../../../../results/multiple_interfaces/2026-12-01_compare_cavity_methods/comparator_checks.json) |

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.compare_cavity_methods.compare run --method bim --workers 4
python -B -m experiments.compare_cavity_methods.compare run --method learned --workers 2
python -B -m experiments.compare_cavity_methods.compare score
python -B -m experiments.compare_cavity_methods.check_comparators maps
python -B -m experiments.compare_cavity_methods.check_comparators repeat --scratch "$SCRATCH"
python -B -m experiments.compare_cavity_methods.plot_comparison --figure docs/iterations/recover_multiple_interfaces/28_compare_cavity_methods/figures/comparison.png
```

## The methods, one row each

"Rings found" and "copy holes" are under the truth-level reading, counting any enclosed hole in a copy. Contrast error is the mean over all 40 rows of the map each method returns or selects, with the ring rows alone in brackets. Seconds per row: ours from the fit records, the saved solid fit included; the pixel methods from their receipts, process start included, with inference alone in brackets. All on one CPU thread.

| Method | Rings found, clean | Rings found, 5% noise | Copy holes of 20 | Scenes of 20, truth level | Scenes of 20, most favourable | Mean contrast error | Seconds per row |
|---|---:|---:|---:|---:|---:|---|---|
| Air-core fit | 8 | 8 | 0 | 16 | 18, own half-peak | 0.66 (rings 0.78) | 3.5: solid 1.1 + fit 2.4 |
| Free two-fit rule | 6 | 5 | 0 | 11 | 11 | 0.69 (rings 0.84) | 5.1: solid 1.1 + nested 4.0 |
| Learned network | 10 | 10 | 17 | 3 | 11, ring-sized copy holes only | 0.30 (rings 0.26) | 0.81 (0.15) |
| BIM, 30 updates, cutoff 0.1 | 0 | 0 | 2 | 0 | 0 | 0.98 (rings 1.00) | 1.05 (0.47) |

**Every reading of the comparators.** Scenes of 20, then rings clean and noisy, then copy holes of 20.

| Method | Truth level, any hole | Truth level, ring-sized holes | Own half-peak, any hole | Own half-peak, ring-sized holes |
|---|---|---|---|---|
| Learned network | 3; 10, 10; 17 | **11**; 10, 10; 9 | 4; 10, 10; 16 | 10; 10, 10; 10 |
| BIM, all eight settings | 0; 0, 0; 0 to 2 | 0; 0, 0; 0 | 0; 0, 0; 0 to 1 | 0; 0, 0; 0 |

**BIM by setting.** Every setting finds no ring under any reading, so all eight tie at 0 scenes. The plan breaks the tie on the lower mean data misfit over all 32 receivers, which picks 30 updates with cutoff 0.1.

| Updates, cutoff | Mean data misfit | Range over 40 rows | Misfit after the first update | Copy holes, truth level | Seconds per row |
|---|---:|---|---:|---:|---:|
| 10, 0.2 | 0.640 | 0.23 to 0.97 | 0.783 | 0 | 0.75 |
| 30, 0.2 | 0.631 | 0.20 to 0.97 | 0.783 | 0 | 1.02 |
| 10, 0.1 | 0.651 | 0.25 to 1.04 | 0.799 | 0 | 0.76 |
| **30, 0.1** | **0.628** | 0.22 to 1.05 | 0.799 | 2 | 1.05 |
| 10, 0.05 | 0.667 | 0.26 to 1.05 | 0.987 | 0 | 0.77 |
| 30, 0.05 | 0.645 | 0.23 to 1.05 | 0.987 | 2 | 1.07 |
| 10, 0.02 | 0.695 | 0.41 to 1.33 | 1.302 | 0 | 0.79 |
| 30, 0.02 | 0.692 | 0.41 to 1.37 | 1.302 | 0 | 1.08 |

## Per scene

Truth-level reading, any enclosed copy hole.

| Scene | Row | Ring: two-fit, air-core, BIM, learned | Copy: two-fit, air-core, BIM, learned |
|---|---|---|---|
| 183 | clean | missed, found, missed, found | solid, solid, solid, **hole** |
| 188 | clean | found, found, missed, found | solid, solid, solid, **hole** |
| 192 | clean | found, missed, missed, found | solid, solid, solid, **hole** |
| 194 | clean | found, found, missed, found | solid, solid, solid, solid |
| 215 | clean | found, found, missed, found | solid, solid, **hole**, **hole** |
| 246 | clean | found, found, missed, found | solid, solid, solid, **hole** |
| 271 | clean | missed, found, missed, found | solid, solid, solid, solid |
| 294 | clean | found, found, missed, found | solid, solid, solid, **hole** |
| 296 | clean | missed, found, missed, found | solid, solid, solid, **hole** |
| 305 | clean | missed, missed, missed, found | solid, solid, solid, **hole** |
| 183 | 5% noise | missed, found, missed, found | solid, solid, solid, **hole** |
| 188 | 5% noise | missed, found, missed, found | solid, solid, solid, **hole** |
| 192 | 5% noise | found, missed, missed, found | solid, solid, solid, **hole** |
| 194 | 5% noise | found, found, missed, found | solid, solid, solid, solid |
| 215 | 5% noise | found, found, missed, found | solid, solid, **hole**, **hole** |
| 246 | 5% noise | found, found, missed, found | solid, solid, solid, **hole** |
| 271 | 5% noise | missed, found, missed, found | solid, solid, solid, **hole** |
| 294 | 5% noise | found, found, missed, found | solid, solid, solid, **hole** |
| 296 | 5% noise | missed, found, missed, found | solid, solid, solid, **hole** |
| 305 | 5% noise | missed, missed, missed, found | solid, solid, solid, **hole** |

## Checks

- **Maps.** All 360 comparator maps and the 80 selected curve maps are 64 × 64, finite and within 1 to 2.5.
- **Runs.** No run failed: 360 of 360 returned 0, and no map is missing from the score.
- **BIM data misfit.** It falls with each update, but the best mean over 40 rows is 0.628, and on some rows the returned map fits all 32 receivers worse than an empty map would, up to 1.37. The maps reach the 2.5 limit (median map maximum 2.50) in streaks: a median of 330 pixels sit at or above the truth's wall level, but they never close around a hole.
- **Learned model's raw output.** Before clipping it spans 0.996 to 2.496. One row dips below 1 (raw minimum 0.996); none goes above 2.5. The medians of the raw minimum and maximum are 1.002 and 2.383.
- **Repeat runs.** The first five rows in order (v1930, v1907, v1914, v1931, v1924) were run again into a scratch folder, with BIM at its chosen setting and with the learned model. All 10 maps are byte-identical to the first run.
- **The scorer's two-fit counts** read 6, 5 and 0, as frozen.

## Odd points

1. **The learned model's best reading still counts 9 holes in solid copies.** Its 11 of 20 comes from counting only copy holes of ring size (at least 50 pixels with an inscribed radius of 3). Its largest copy holes reach 210 pixels at the truth level. The copies are our own filled zeros and lie outside its training data; it draws the hole of a zero where there is none.
2. **BIM never shows a ring at this contrast.** Its maps are streaky, its data misfit stays near 0.63, and all eight settings tie at 0 scenes. Its 2 copy "holes" at the chosen setting (scene 215, both rows) are gaps between streaks; at 30 updates with cutoff 0.05 they fall on scene 215 clean and scene 246 noisy. Most of its copies count as "solid" only because no closed wall forms.
3. **Scene 305 under the air-core fit** is called a cavity, but at the truth level its hole is not seen: its fitted host, 1.72, is below that scene's wall level of 1.74 (activity 27). Here that row counts as a missed ring. At the map's own half-peak it is found, which gives the air-core fit's 18 of 20.
4. **The methods do not see the same data.** The pixel methods use all 32 receivers. Our fits use 24 and keep 8 back for the call.

## Costs

| | Runs | Elapsed | Summed wall time | Workers |
|---|---:|---:|---:|---:|
| BIM, eight settings | 320 | 87 s | 291 s | 4 |
| Learned network | 40 | 20 s | 33 s | 2 |
| Scoring all methods | 1 | 1.8 s | | 1 |
| Repeat runs for the check | 10 | not timed | | 1 |

Our two versions were not rerun; their fit times come from activities 19 and 27.

## Failures and departures

- No run failed. No departure from the plan.
- The checks, the repeat runs and the figure use code I added: [check_comparators.py](../../../../experiments/compare_cavity_methods/check_comparators.py) and [plot_comparison.py](../../../../experiments/compare_cavity_methods/plot_comparison.py). I did not change the runners or the scorer.

## Limits

- Open rows, seen before by our versions; BIM tuned on them; the learned model trained on MNIST, zeros included. Not a blind result and not a rate.
- A pixel map and a two-level curve map answer different questions. The hole and copy rules compare them on one only: is there a cavity. On image error the learned model is far ahead.
- One noise draw per row; one transmitter; one frequency.

## Evidence

- Runners and scorer (investigator-claude): [compare.py](../../../../experiments/compare_cavity_methods/compare.py), [pixel_methods.py](../../../../experiments/compare_cavity_methods/pixel_methods.py).
- Run folder `results/multiple_interfaces/2026-12-01_compare_cavity_methods/`: `launch_bim.json`, `launch_learned.json`, `maps.tar.gz` (360 maps with their receipts), `scores/`, `comparator_checks.json`.
- Our versions' maps and calls: activity 19's `cases/original/` and `calls_original.json`; activity 27's `cases/` and `calls.json`.

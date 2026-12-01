# The air-core fit against the free two-fit rule

Run on 1 December 2026, fits 20:26 to 20:27 UTC, by `opus-diagnostic`, a subagent of `investigator-claude`. investigator-claude wrote the [plan](plan.md) and the method code, pushed at `f549b6359`. The receipts, launch record and calls were pushed at `a0be85e06` before scoring; the scores at `b06ec5fd9`.

## Answer

**By the plan's reading rule, the air-core fit is better on these rows.** It found more rings than the free two-fit rule in both conditions and drew no hole in any filled copy.

| | Air-core fit | Free two-fit rule, frozen |
|---|---:|---:|
| Rings found, clean | **8 of 10** | 6 of 10 |
| Rings found, 5% noise | **8 of 10** | 5 of 10 |
| Holes drawn in the 20 filled-copy rows | **0** | 0 |

- **Gains**, found by the air-core fit only: scenes 183, 271 and 296 on clean rows; 183, 188, 271 and 296 under noise.
- **Losses**, found by the two-fit rule only: scene 192 in both conditions.
- **Neither:** scene 305, in both conditions. The air-core fit calls it a cavity, but its map is scored "hole misplaced"; see below.

These 40 rows are open and were seen before, and activity 24 had already fitted the rings with an air core and the true host. This is not a blind result. The plan says what it earns: a place in the comparison of activity 28.

![Clean rows: truth, the two-fit selection and the air-core selection, ring and filled copy](figures/air_core.png)

*Each panel after the truth is the map that method selects, with its call and the activity 19 scorer's outcome. Dashes mark the ring's air region, which is filled in the copy.*

## What ran

| Step | Result | Record |
|---|---|---|
| Two air-core tests and six seeded-hole tests | 8 of 8 passed | `experiments/test_air_core_fit/`, `experiments/test_seeded_hole/` |
| `fit --workers 4`: 40 fits, one start each | 40 returned 0; none failed, none at the work cap; 34 s elapsed | [launch.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/launch.json) |
| `call`: the pinned activity 16 rule, no truth | 18 cavity calls, all on ring rows | [calls.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/calls.json) |
| Receipts, launch record and calls pushed before scoring | `a0be85e06` | |
| `score` | the table above | [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/scores/summary.json), [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/scores/per_observation.csv) |
| Step-history checks | no problem in 40 fits | [history_check.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/history_check.json) |
| `call` and `score` rerun on a fresh copy | the same decisions and scores | [fresh_copy_check.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit/fresh_copy_check.json) |

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
M=experiments.test_air_core_fit
python -B -m pytest experiments/test_air_core_fit/test_air_core_fit.py experiments/test_seeded_hole/test_seeded_hole.py -q
python -B -m $M.air_core_fit fit --workers 4; python -B -m $M.air_core_fit call; python -B -m $M.air_core_fit score
python -B -m $M.check_histories histories;    python -B -m $M.check_histories compare --copy "$COPY"
python -B -m $M.plot_air_core --figure docs/iterations/recover_multiple_interfaces/27_test_the_air_core_fit/figures/air_core.png
```

## Checks

**Step histories.** For every fit, every accepted and trial scene of every step was read: 4,082 scenes.

- The core is exactly 1 in all of them.
- The host never changes during a curve stage, and the curves never change during a host refit.
- Each step starts where the previous one ended. Each curve stage is the band-1 or band-2 stage alone.
- The largest total work is 136 of 160 units. The largest curve-move count is 22 of 22.
- The host refits take at most 3 moves and 7 of 12 units.

The check is not vacuous: the host moved in all 80 host refits and the curves in 74 of 80 curve stages. The six where they did not move are the second curve stages of six copy rows whose host had fallen to 1.00, where no coordinate is active.

**Fresh copy.** `git archive` of `b06ec5fd9` (solver, experiments and the two run folders), with the activity 19 inputs and maps and this activity's maps extracted from their archives. `calls.json` and `scores/` were deleted in the copy and `call` and `score` rerun there. All 40 calls are the same in every decision and number, and `summary.json` and `per_observation.csv` are the same byte for byte. Only two things differ: the source commit, and the absolute map paths in the calls, which name the copy's folder. The check maps those 80 paths back before comparing.

## Per row

"Failed tests" are the cavity-rule tests that failed: "both gains" is the absolute and relative held-back gain, "gain/10" the relative one alone, "ceiling" the 1.15 core ceiling, "half-host" the core-below-half-host test, "host>1" the host-above-background test, "radius" the 0.10 m inner radius. Hole overlap is that of each method's nested map, selected or not, at the truth level; it is scored on rings only. Held back: misfit on the 8 held-back receivers for the saved solid, the two-fit nested fit and the air-core fit. Work is in units against the cap of 160.

| Scene | Object | Row | Two-fit: call, outcome | Two-fit failed tests | Air-core: call, outcome | Air-core failed tests | Host: two-fit (core), air-core | Hole overlap of the nested map: two-fit, air-core | Held back: solid, two-fit nested, air-core | Moves: two-fit, air-core | Refusals: two-fit, air-core | Work: two-fit, air-core |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 183 | ring | clean | no, missed | ceiling | cavity, found | none | 1.85 (1.42), 2.17 | 0.53, 0.43 | 0.664, 0.580, 0.502 | 18, 22 | 113, 0 | 152, 62 |
| 183 | ring | 5% | no, missed | ceiling, half-host | cavity, found | none | 1.80 (1.42), 2.18 | 0.46, 0.43 | 0.686, 0.606, 0.492 | 18, 22 | 167, 0 | 152, 63 |
| 183 | copy | clean | no, solid | both gains | no, solid | host>1, half-host, both gains | 2.46 (1.00), 1.00 | -, - | 0.571, 1.282, 1.000 | 18, 7 | 179, 61 | 77, 31 |
| 183 | copy | 5% | no, solid | both gains | no, solid | host>1, half-host, both gains | 2.50 (1.00), 1.00 | -, - | 0.569, 1.279, 1.000 | 16, 6 | 230, 55 | 69, 29 |
| 188 | ring | clean | cavity, found | none | cavity, found | none | 2.21 (1.10), 2.14 | 0.67, 0.61 | 0.685, 0.371, 0.398 | 22, 22 | 32, 0 | 152, 136 |
| 188 | ring | 5% | no, missed | ceiling | cavity, found | none | 2.17 (1.15), 2.15 | 0.64, 0.64 | 0.682, 0.385, 0.371 | 15, 22 | 55, 0 | 65, 88 |
| 188 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | both gains | 2.50 (2.09), 2.47 | -, - | 0.307, 0.649, 0.354 | 21, 22 | 1, 0 | 160, 127 |
| 188 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | both gains | 2.38 (1.92), 2.47 | -, - | 0.285, 0.433, 0.378 | 22, 22 | 0, 0 | 142, 132 |
| 192 | ring | clean | cavity, found | none | no, missed | both gains | 1.88 (1.02), 1.89 | 0.53, 0.00 | 0.686, 0.503, 0.700 | 22, 22 | 0, 193 | 91, 60 |
| 192 | ring | 5% | cavity, found | none | no, missed | both gains | 1.88 (1.00), 1.90 | 0.52, 0.00 | 0.676, 0.523, 0.714 | 22, 22 | 0, 205 | 91, 60 |
| 192 | copy | clean | no, solid | ceiling, both gains | no, solid | gain/10 | 2.50 (1.53), 2.49 | -, - | 0.476, 0.503, 0.440 | 22, 22 | 0, 0 | 112, 60 |
| 192 | copy | 5% | no, solid | ceiling, half-host | no, solid | gain/10 | 2.24 (1.91), 2.49 | -, - | 0.492, 0.442, 0.462 | 22, 22 | 0, 0 | 104, 60 |
| 194 | ring | clean | cavity, found | none | cavity, found | none | 1.98 (1.01), 1.92 | 0.65, 0.76 | 0.771, 0.531, 0.267 | 18, 22 | 52, 0 | 79, 96 |
| 194 | ring | 5% | cavity, found | none | cavity, found | none | 1.94 (1.01), 1.91 | 0.65, 0.76 | 0.755, 0.513, 0.253 | 18, 22 | 60, 0 | 77, 86 |
| 194 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | both gains | 1.96 (1.78), 2.39 | -, - | 0.260, 0.243, 0.372 | 21, 22 | 0, 0 | 158, 130 |
| 194 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | both gains | 1.96 (1.74), 2.38 | -, - | 0.238, 0.269, 0.371 | 19, 22 | 0, 0 | 160, 127 |
| 215 | ring | clean | cavity, found | none | cavity, found | none | 2.01 (1.00), 1.92 | 0.77, 0.74 | 0.529, 0.346, 0.341 | 22, 22 | 0, 0 | 92, 109 |
| 215 | ring | 5% | cavity, found | none | cavity, found | none | 1.95 (1.06), 1.90 | 0.65, 0.77 | 0.531, 0.411, 0.308 | 22, 22 | 76, 0 | 111, 86 |
| 215 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | both gains | 2.02 (1.67), 2.24 | -, - | 0.194, 0.195, 0.279 | 20, 22 | 0, 0 | 160, 71 |
| 215 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | both gains | 1.89 (1.58), 2.25 | -, - | 0.192, 0.230, 0.425 | 17, 22 | 0, 0 | 160, 121 |
| 246 | ring | clean | cavity, found | none | cavity, found | none | 2.09 (1.03), 1.97 | 0.75, 0.56 | 0.930, 0.453, 0.584 | 20, 22 | 57, 0 | 143, 104 |
| 246 | ring | 5% | cavity, found | none | cavity, found | none | 2.13 (1.13), 1.95 | 0.65, 0.58 | 0.912, 0.461, 0.596 | 18, 22 | 53, 0 | 159, 64 |
| 246 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | both gains | 2.50 (1.97), 2.27 | -, - | 0.514, 0.586, 0.730 | 22, 21 | 0, 0 | 113, 100 |
| 246 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | radius, both gains | 2.50 (2.33), 2.27 | -, - | 0.497, 0.520, 0.661 | 22, 20 | 0, 0 | 103, 99 |
| 271 | ring | clean | no, missed | ceiling | cavity, found | none | 2.07 (1.16), 2.13 | 0.67, 0.88 | 0.766, 0.554, 0.175 | 17, 22 | 170, 0 | 129, 60 |
| 271 | ring | 5% | no, missed | ceiling | cavity, found | none | 2.12 (1.15), 2.13 | 0.68, 0.87 | 0.784, 0.560, 0.203 | 18, 22 | 122, 0 | 142, 60 |
| 271 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | radius, both gains | 2.31 (1.96), 2.47 | -, - | 0.186, 0.273, 0.233 | 22, 22 | 131, 0 | 99, 99 |
| 271 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | radius, both gains | 2.31 (1.94), 2.48 | -, - | 0.167, 0.265, 0.210 | 22, 22 | 151, 0 | 91, 97 |
| 294 | ring | clean | cavity, found | none | cavity, found | none | 1.71 (1.00), 1.65 | 0.67, 0.67 | 0.790, 0.590, 0.582 | 22, 22 | 129, 163 | 117, 60 |
| 294 | ring | 5% | cavity, found | none | cavity, found | none | 1.70 (1.00), 1.64 | 0.67, 0.67 | 0.778, 0.604, 0.589 | 22, 12 | 120, 44 | 120, 41 |
| 294 | copy | clean | no, solid | ceiling, half-host, both gains | no, solid | both gains | 1.81 (1.53), 2.12 | -, - | 0.284, 0.305, 0.409 | 18, 22 | 0, 0 | 160, 61 |
| 294 | copy | 5% | no, solid | ceiling, half-host, both gains | no, solid | both gains | 1.84 (1.50), 2.11 | -, - | 0.302, 0.307, 0.437 | 21, 22 | 3, 0 | 158, 60 |
| 296 | ring | clean | no, missed | ceiling | cavity, found | none | 2.50 (1.26), 2.32 | 0.54, 0.56 | 0.840, 0.524, 0.474 | 22, 22 | 0, 0 | 98, 72 |
| 296 | ring | 5% | no, missed | ceiling | cavity, found | none | 2.50 (1.17), 2.32 | 0.55, 0.58 | 0.851, 0.526, 0.506 | 22, 22 | 0, 0 | 103, 76 |
| 296 | copy | clean | no, solid | radius, both gains | no, solid | host>1, half-host, both gains | 2.35 (1.00), 1.00 | -, - | 0.900, 1.434, 1.000 | 22, 8 | 3, 62 | 90, 32 |
| 296 | copy | 5% | no, solid | both gains | no, solid | host>1, half-host, both gains | 2.17 (1.00), 1.00 | -, - | 0.877, 1.572, 1.000 | 21, 8 | 54, 57 | 91, 32 |
| 305 | ring | clean | no, missed | gain/10 | cavity, misplaced | none | 1.71 (1.00), 1.72 | 0.00, 0.00 | 0.844, 0.792, 0.760 | 9, 8 | 93, 88 | 44, 34 |
| 305 | ring | 5% | no, missed | gain/10 | cavity, misplaced | none | 1.70 (1.00), 1.71 | 0.00, 0.00 | 0.870, 0.794, 0.762 | 9, 9 | 96, 98 | 44, 36 |
| 305 | copy | clean | no, solid | both gains | no, solid | host>1, half-host, both gains | 2.50 (1.00), 1.00 | -, - | 0.694, 1.506, 1.000 | 11, 5 | 63, 57 | 49, 24 |
| 305 | copy | 5% | no, solid | both gains | no, solid | host>1, half-host, both gains | 2.50 (1.00), 1.00 | -, - | 0.696, 1.506, 1.000 | 8, 4 | 95, 49 | 40, 22 |

## The ring row called "no cavity": scene 192

Scene 192 is a thin diagonal ring. The air-core fit kept both curves nearly round: the outer curve is a near-circle over the middle of the digit, and the inner curve is a circle of 0.35 m radius centred at (-0.11, 0.10) m, 0.22 m from the centre of the true air.

- That round hole is 394 pixels. It contains 119 of the 232 true air pixels; 188 of its pixels lie in the truth's hole at the wall level (461 pixels) and the rest in the wall. The scorer counts it as a false hole and gives hole overlap 0.
- The second curve stage had 185 refused moves clean and 197 noisy: the steps that would bend the curves towards the thin shape kept failing the geometry check.
- On the held-back receivers the air-core fit is worse than the solid, 0.700 against 0.686 clean and 0.714 against 0.676 noisy. Both gain tests fail and the call is "no cavity", so the solid map is selected.

The free two-fit rule found this ring, with hole overlap 0.53 and 0.52.

## Odd points

1. **Scene 305 is called a cavity but scored "misplaced".** The air-core map does have a hole, and it is in the true air: a circle of 0.32 m radius centred 0.15 m from the true air's centre, 317 pixels of which 311 lie in the true air (685 pixels). The fitted host is 1.725 clean and 1.715 noisy, below this scene's wall level of 1.741, which is half the truth's peak contrast. So the scorer finds no wall at the truth level, and no hole can be scored there. At the map's own half-peak level the scorer sees the hole, with overlap 0.32. The clean call is also close to its limits: the relative gain passed by 0.0004, and on both rows the curves clear each other by only 0.00008 m.
2. **On six copy rows the host fell to 1.00.** These are scenes 183, 296 and 305, both conditions, the same three whose free nested fits ended with a core of 1.00 in activity 19. The host refits drove the host to the lower bound, so the fitted object became air, and its held-back misfit is exactly 1.000, that of an empty map. These fits stopped early: 4 to 8 curve moves and 22 to 32 work units, against the cap of 160. The calls are "no cavity", so nothing unsafe is selected.
3. **The copies are kept solid by the gain test alone.** On 14 of the 20 copy rows, all except the six above, the air-core map itself contains a hole. Every one of those calls is refused by the held-back gain, three also by the 0.10 m radius. The closest is scene 192's copy: its absolute gain, 0.035 clean and 0.031 noisy, passes, and only the relative test refuses it, by 0.012 and 0.019.
4. **The air-core fits ran mostly without geometry refusals.** They had none in 28 of the 40 rows. All their refusals came from 192, 294 and 305 among the rings, both conditions, and from the six copies above.

## Costs

| | Air-core fit, clean | Air-core fit, 5% noise | Two-fit nested fit, clean | Two-fit nested fit, 5% noise |
|---|---:|---:|---:|---:|
| Fit time, 20 rows | 49.7 s | 45.6 s | 80.2 s | 78.4 s |
| Work units | 1,528 | 1,439 | 2,275 | 2,182 |
| Geometry refusals | 624 | 508 | 1,023 | 1,282 |
| Fits at the 160-unit cap | 0 | 0 | | |

Both methods also use the same saved outer-only solid fit, which is not counted here. The 40 air-core fits took 95 s summed and 34 s elapsed, four at a time, one CPU thread each. The calls and scoring took seconds.

Mean contrast error of the selected ring maps: 0.784 for the air-core fit against 0.815 for the two-fit rule clean, and 0.774 against 0.857 noisy.

## Failures and departures

- No fit failed and none was rerun. No fit ended at the work cap.
- The fresh-copy comparison maps the copy's absolute paths in `calls.json` back to the checkout before comparing; that mapping is in the check code and recorded in its output.

## Limits

- Ten open centred zeros of one release, seen before; activity 24 had already shown the air-core fit on these rings with the true host. One start, one noise draw. This compares two methods on these rows and is not a rate.
- The comparison changes two things at once: how the materials are handled, and that the call no longer rests on a fitted core.
- Scene 305's outcome depends on the scorer's wall level, and its clean call passed the relative gain test by 0.0004.

## Evidence

- Method code (investigator-claude): [air_core_fit.py](../../../../experiments/test_air_core_fit/air_core_fit.py), reusing [seeded_hole.py](../../../../experiments/test_seeded_hole/seeded_hole.py). Checks and figure (mine): [check_histories.py](../../../../experiments/test_air_core_fit/check_histories.py), [plot_air_core.py](../../../../experiments/test_air_core_fit/plot_air_core.py).
- Run folder `results/multiple_interfaces/2026-12-01_test_the_air_core_fit/`: `cases/<case>/result.json` with each step's `accepted.json` and `configuration.json`, `launch.json`, `calls.json`, `scores/`, `history_check.json`, `fresh_copy_check.json`. The maps are in `maps.tar.gz` and the full step histories, with every trial scene, in `trial_histories.tar.gz`.
- The frozen comparison is activity 19's `calls_original.json` and `scores/per_observation.csv`.

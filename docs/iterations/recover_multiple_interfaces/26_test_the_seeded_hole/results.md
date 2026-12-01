# The seeded-hole test stopped at the map check

Run on 1 December 2026, 19:44 to 19:50 UTC, by `opus-diagnostic`, a subagent of `investigator-claude`. investigator-claude wrote the [plan](plan.md) and the code, pushed at `f79b46a68`; the loader fix is `b04213a0a`. The maps ran at `b04213a0a`.

## Answer

**The stop rule fired, so no fit was run.** On the clean rings, the map's minimum lies in the true air region on 6 of 10. The four misses, scenes 215, 246, 271 and 294, reach the plan's limit of 3 or more, so `proceed` is false. The noisy rings give the same 6 of 10, with the same four misses.

The seeded counts were not measured. This is not a pass or a fail of the method. The frozen two-fit counts it would have been compared against (6 of 10 clean, 5 of 10 noisy, 0 of 20 copy holes) stand unchanged.

**Check A: the map is the right first-order slope on real endpoints.** On the two ring endpoints it matches direct solves with small air discs: field error about 3% at 2 cm and 1% at 1 cm. The misfit slope agrees to within 1% of the map's range, at the map's minimum too. On the filled copy, whose saved host is at the 2.5 limit, the 2 cm error is 5.7 to 6.4%, just over the test's 5% limit. The 1 cm error falls to 1.8 to 1.9%. So the misses are where the slope of the misfit actually points from these solids, not a coding fault.

**Check B: the maps reproduce exactly.** All 40 maps, minima, patches and seeds came out the same on a second computation; the largest map difference is 0.

![The ten clean rings: truth, and the map of the solid fit with its minimum and seed](figures/map_check.png)

*Left of each pair: the truth with its air region in orange dashes. Right: the map inside the saved solid. Orange means a small air disc there would lower the training misfit; blue means it would raise it. Dashes: the true air region. Grey line: the solid's fitted outer curve. Cross: the map's minimum. Black circle: the 0.10 m seed. The transmitter sits at x = 3 m, to the right.*

## What this means for the proposal

Added by `investigator-claude` on review.

- **The spawn rule of [activity 25](../25_design_a_topology_change/proposal.md) needs the map to point into the hole. From one view it does not do so reliably.** The stop limit was reached, the minima lean to the transmitter side, and depth does not tell a ring from a filled copy. The proposal named this as its main risk.
- **The solid fit is a poor base for growing a hole.** It sits 0.18 to 0.36 m from the true object, so part of the true air is not even inside it.
- **Not tested:** whether a seed 1 to 3 pixels off the air would still grow into the hole with the core fixed at air. The staged fit with an air core never ran on a study row. Either would be a different test and needs a new decision.

## What ran

| Step | Result | Record |
|---|---|---|
| The six light tests | 6 of 6 passed, before and after the loader fix | `experiments/test_seeded_hole/test_seeded_hole.py` |
| `map`: 40 maps and seeds, no truth | 4.2 s; 40 maps, 40 seeds, none "no seed" | [seeds.json](../../../../results/multiple_interfaces/2026-12-01_test_the_seeded_hole/seeds.json), `maps.tar.gz` |
| `check`: the stop rule | 4 clean misses; `proceed` false | [map_check.json](../../../../results/multiple_interfaces/2026-12-01_test_the_seeded_hole/map_check.json) |
| Seeds, check and maps archive pushed before any fit | `7fc166f07` | |
| Check A: the map against direct small-disc solves, no truth | 22 forward solves, 6.5 s | [check_a.json](../../../../results/multiple_interfaces/2026-12-01_test_the_seeded_hole/check_a.json) |
| Check B: maps and seeds a second time, in memory, no truth | all the same, 4.0 s | [check_b.json](../../../../results/multiple_interfaces/2026-12-01_test_the_seeded_hole/check_b.json) |
| Report numbers that read truth: distances, air covered, solid offsets | after the check | [map_context.json](../../../../results/multiple_interfaces/2026-12-01_test_the_seeded_hole/map_context.json) |

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m pytest experiments/test_seeded_hole/test_seeded_hole.py -q
python -B -m experiments.test_seeded_hole.seeded_hole map;  python -B -m experiments.test_seeded_hole.seeded_hole check
python -B -m experiments.test_seeded_hole.check_maps a;     python -B -m experiments.test_seeded_hole.check_maps b
python -B -m experiments.test_seeded_hole.check_maps context
python -B -m experiments.test_seeded_hole.plot_map_check --figure docs/iterations/recover_multiple_interfaces/26_test_the_seeded_hole/figures/map_check.png
```

## The map check, per row

Pixels are [row, column] on the native 64 × 64 grid, 0.032 m apart. Depth is the map's minimum: the change of the squared relative training misfit per square metre of air. Every seed has the 0.10 m minimum radius, because no patch reached that area.

**Rings.** "True air inside the map" is the share of the true air region that lies in the map's pixels, inside the solid and clear of its boundary. "Solid offset" is the centre of the saved outer-only curve minus the centre of the true object.

| Scene | Row | Minimum pixel [row, column] | Position, m | Depth | Distance to the true air, m | Inside | Seed rule | True air inside the map | Solid offset from the true object, m |
|---|---|---|---|---:|---:|---|---|---:|---|
| 183 | clean | [28, 44] | (0.40, 0.11) | -1.37 | 0.000 | yes | patch circle | 0.82 | (+0.12, +0.14) |
| 183 | 5% noise | [28, 44] | (0.40, 0.11) | -1.84 | 0.000 | yes | patch circle | 0.73 | (+0.16, +0.16) |
| 188 | clean | [32, 40] | (0.27, -0.02) | -1.17 | 0.000 | yes | patch circle | 0.70 | (+0.12, +0.26) |
| 188 | 5% noise | [32, 41] | (0.30, -0.02) | -1.25 | 0.000 | yes | patch circle | 0.67 | (+0.15, +0.26) |
| 192 | clean | [24, 43] | (0.37, 0.24) | -1.21 | 0.000 | yes | patch circle | 0.94 | (-0.01, +0.22) |
| 192 | 5% noise | [24, 43] | (0.37, 0.24) | -1.17 | 0.000 | yes | patch circle | 0.94 | (-0.01, +0.21) |
| 194 | clean | [31, 41] | (0.30, 0.02) | -0.88 | 0.000 | yes | patch circle | 0.76 | (+0.22, +0.21) |
| 194 | 5% noise | [31, 41] | (0.30, 0.02) | -0.98 | 0.000 | yes | patch circle | 0.75 | (+0.19, +0.23) |
| 215 | clean | [28, 40] | (0.27, 0.11) | -1.63 | 0.095 | **no** | patch circle | 0.87 | (+0.19, +0.14) |
| 215 | 5% noise | [28, 40] | (0.27, 0.11) | -1.55 | 0.095 | **no** | patch circle | 0.86 | (+0.19, +0.14) |
| 246 | clean | [34, 48] | (0.52, -0.08) | -1.32 | 0.063 | **no** | patch circle | 0.60 | (+0.30, +0.19) |
| 246 | 5% noise | [34, 48] | (0.52, -0.08) | -1.47 | 0.063 | **no** | patch circle | 0.55 | (+0.33, +0.15) |
| 271 | clean | [29, 40] | (0.27, 0.08) | -1.51 | 0.095 | **no** | patch circle | 0.85 | (+0.16, +0.14) |
| 271 | 5% noise | [29, 40] | (0.27, 0.08) | -1.57 | 0.095 | **no** | patch circle | 0.82 | (+0.14, +0.15) |
| 294 | clean | [33, 42] | (0.33, -0.05) | -1.46 | 0.032 | **no** | patch circle | 0.71 | (+0.22, +0.20) |
| 294 | 5% noise | [33, 42] | (0.33, -0.05) | -1.46 | 0.032 | **no** | patch circle | 0.71 | (+0.22, +0.19) |
| 296 | clean | [28, 33] | (0.05, 0.11) | -1.60 | 0.000 | yes | patch circle | 0.66 | (+0.18, +0.23) |
| 296 | 5% noise | [28, 33] | (0.05, 0.11) | -1.52 | 0.000 | yes | patch circle | 0.64 | (+0.18, +0.23) |
| 305 | clean | [31, 48] | (0.52, 0.02) | -1.75 | 0.000 | yes | patch circle | 0.77 | (+0.01, +0.28) |
| 305 | 5% noise | [31, 48] | (0.52, 0.02) | -1.71 | 0.000 | yes | patch circle | 0.77 | (+0.02, +0.28) |

**Filled copies.** The "filled region" is the ring's air region, filled in the copy. The stop rule does not use these rows.

| Scene | Row | Minimum pixel [row, column] | Position, m | Depth | Distance to the filled region, m | Inside | Seed rule | Patch pixels |
|---|---|---|---|---:|---:|---|---|---:|
| 183 | clean | [29, 21] | (-0.33, 0.08) | -4.02 | 0.071 | **no** | moved centre | 2 |
| 183 | 5% noise | [24, 41] | (0.30, 0.24) | -3.70 | 0.000 | yes | patch circle | 9 |
| 188 | clean | [29, 28] | (-0.11, 0.08) | -2.20 | 0.095 | **no** | patch circle | 9 |
| 188 | 5% noise | [28, 28] | (-0.11, 0.11) | -1.87 | 0.100 | **no** | moved centre | 14 |
| 192 | clean | [32, 28] | (-0.11, -0.02) | -1.03 | 0.045 | **no** | patch circle | 8 |
| 192 | 5% noise | [32, 28] | (-0.11, -0.02) | -0.99 | 0.045 | **no** | patch circle | 8 |
| 194 | clean | [27, 18] | (-0.43, 0.14) | -0.95 | 0.284 | **no** | moved centre | 1 |
| 194 | 5% noise | [27, 20] | (-0.37, 0.14) | -0.89 | 0.229 | **no** | moved centre | 2 |
| 215 | clean | [36, 23] | (-0.27, -0.14) | -1.17 | 0.095 | **no** | patch circle | 11 |
| 215 | 5% noise | [38, 33] | (0.05, -0.21) | -1.21 | 0.032 | **no** | patch circle | 8 |
| 246 | clean | [28, 47] | (0.49, 0.11) | -2.33 | 0.100 | **no** | patch circle | 8 |
| 246 | 5% noise | [28, 47] | (0.49, 0.11) | -2.03 | 0.100 | **no** | patch circle | 7 |
| 271 | clean | [27, 27] | (-0.14, 0.14) | -1.19 | 0.032 | **no** | patch circle | 10 |
| 271 | 5% noise | [27, 27] | (-0.14, 0.14) | -1.25 | 0.032 | **no** | patch circle | 8 |
| 294 | clean | [24, 19] | (-0.40, 0.24) | -0.69 | 0.370 | **no** | moved centre | 2 |
| 294 | 5% noise | [26, 18] | (-0.43, 0.17) | -0.82 | 0.372 | **no** | moved centre | 5 |
| 296 | clean | [32, 51] | (0.62, -0.02) | -3.22 | 0.222 | **no** | moved centre | 3 |
| 296 | 5% noise | [32, 51] | (0.62, -0.02) | -3.51 | 0.222 | **no** | moved centre | 3 |
| 305 | clean | [28, 46] | (0.46, 0.11) | -2.95 | 0.000 | yes | patch circle | 6 |
| 305 | 5% noise | [27, 46] | (0.46, 0.14) | -2.95 | 0.000 | yes | patch circle | 6 |

## Three odd points

1. **The ring minima lean towards the transmitter.** On 9 of 10 clean rings the minimum sits at x = +0.27 to +0.52 m. The true air centres are at x = -0.02 to +0.13 m, and the transmitter is at (3, 0) m. Five of the six hits fall on the right-hand edge of the air, nearest the transmitter; scene 296's is at the top of its air region. Part of this is the solid itself: each saved ring solid sits 0.18 to 0.36 m from the true object, up by 0.14 to 0.28 m in all ten and right by 0.12 to 0.30 m in eight. But within its own solid, the minimum still lies right of the solid's centre on 9 of 10 clean rings, by 0.06 to 0.39 m. Because the solid is shifted, 6 to 40% of each true air region lies outside the map: the map covers 0.60 to 0.94 of it on the clean rings.
2. **The misses are near misses.** The four clean misses land 0.032 to 0.095 m from the true air region, 1 to 3 pixels. Every patch is small (10 to 21 pixels on rings, 1 to 14 on copies), so every seed uses the 0.10 m minimum radius. A 0.10 m seed centred 0.03 to 0.10 m outside the air would partly overlap it; that was not tested, because no fit ran.
3. **Depth does not separate rings from filled copies.** The copy minima are as deep as the ring minima: -0.69 to -4.02, median -1.56, against -0.88 to -1.84, median -1.46. The six deepest of all 40 rows are copies: 183, 296 and 305, both conditions. On 3 of 20 copy rows the minimum lies in the filled region (183 noisy, 305 both). On 8 of 20 copy rows the seed needed the moved-centre rule; no ring seed did.

## Check A in full

The made-up test's limits: field error below 5% at 2 cm, below half that at 1 cm, and the 1 cm misfit slope within 2% of the map's largest magnitude. The three points are the first, middle and last pixels where the solver accepts a 2 cm disc. The map's minimum was added as a fourth point, beyond the brief; on the copy the minimum does not take a 2 cm disc, so it has three.

| Endpoint | Point | Map value | Field error, 2 cm | Field error, 1 cm | Misfit slope, 1 cm disc | Gap, share of the map range | Test limits |
|---|---|---:|---:|---:|---:|---:|---|
| clean ring, scene 183 (v1914) | first | +0.283 | 0.030 | 0.009 | +0.284 | 0.0008 | pass |
| clean ring, scene 183 (v1914) | middle | -0.975 | 0.031 | 0.009 | -0.967 | 0.0053 | pass |
| clean ring, scene 183 (v1914) | last | -0.078 | 0.032 | 0.009 | -0.075 | 0.0014 | pass |
| clean ring, scene 183 (v1914) | map minimum | -1.371 | 0.032 | 0.009 | -1.356 | 0.0096 | pass |
| clean copy, scene 183 (v1930) | first | +1.055 | 0.057 | 0.018 | +1.059 | 0.0008 | over the 5% limit at 2 cm |
| clean copy, scene 183 (v1930) | middle | -0.229 | 0.064 | 0.019 | -0.173 | 0.0116 | over the 5% limit at 2 cm |
| clean copy, scene 183 (v1930) | last | +1.809 | 0.058 | 0.018 | +1.792 | 0.0036 | over the 5% limit at 2 cm |
| noisy ring, scene 183 (v1931) | first | +0.326 | 0.035 | 0.010 | +0.326 | 0.0004 | pass |
| noisy ring, scene 183 (v1931) | middle | -0.657 | 0.035 | 0.010 | -0.644 | 0.0071 | pass |
| noisy ring, scene 183 (v1931) | last | +0.205 | 0.034 | 0.010 | +0.207 | 0.0014 | pass |
| noisy ring, scene 183 (v1931) | map minimum | -1.840 | 0.034 | 0.010 | -1.822 | 0.0099 | pass |

The saved hosts are 1.61 for the clean ring, 1.69 for the noisy ring and 2.50 for the copy. The copy's larger contrast makes the leftover beyond first order larger. Halving the disc radius cuts the copy's error by a factor of 3.2 to 3.3, and the rings' by 3.4. That is close to the factor of 4 expected when the leftover is second order. The one large relative gap, at the copy's middle point, is at a small map value: -0.229 against -0.173, 1.2% of the map's range.

## Departures

- **Loader fault, first `map` run.** The first `map` run stopped at its third row, v1914, on a loader fault. `load()` refused saved outer-only fits that had stopped at the work cap on a last accepted scene; activity 19 counted those as usable. Two maps had been written, for the scene 183 copy rows, and were discarded. No seed or fit existed. investigator-claude fixed `load()` at `b04213a0a` to use activity 19's rule. The fix changed no method setting. The two partial maps were deleted and `map` was rerun from the start.
- Check A added the map's minimum as a fourth point on two endpoints. The `context` step, which reads truth for the report's distances, coverages and offsets, was added after the map check. Neither changes a seed or the stop.

## Costs

| Step | Forward solves | Time |
|---|---:|---:|
| 40 maps, each one forward and one reciprocal solve | 40 forward, 40 reciprocal | 4.2 s |
| Check A | 22 forward plus 3 maps | 6.5 s |
| Check B, 40 maps again | 40 forward, 40 reciprocal | 4.0 s |

One CPU thread throughout.

## Not run

The continued fits, the calls, `score`, and checks C and D. `fit` refuses to start while `map_check.json` says `proceed` is false, and it was not invoked.

## Limits

- Ten open zeros seen before, one release, one transmitter, one start each.
- The stop rule judges the map's single minimum pixel. It does not say how a seed near the air would have fitted.
- The map is defined only inside the saved solid, clear of its boundary; how much of the true air it covers depends on where that solid sits.

## Evidence

- Code: [seeded_hole.py](../../../../experiments/test_seeded_hole/seeded_hole.py) (investigator-claude, unchanged by me), [check_maps.py](../../../../experiments/test_seeded_hole/check_maps.py) and [plot_map_check.py](../../../../experiments/test_seeded_hole/plot_map_check.py) (mine).
- Run folder `results/multiple_interfaces/2026-12-01_test_the_seeded_hole/`: `seeds.json`, `map_check.json`, `maps.tar.gz` (the 40 maps, gitignored as `.npz`), `check_a.json`, `check_b.json`, `map_context.json`.
- The solids are activity 19's `cases/original/<case>/outer_only/result.json`; inputs are its committed `inputs.tar.gz`, each checked against its released SHA-256.

# Test the seeded hole against the two-fit rule

Written 1 December 2026 by `investigator-claude`, before any map or fit on a study row.
It runs the one test of the [activity 25 proposal](../25_design_a_topology_change/proposal.md), with its settings, pass rule, stop rule and budget unchanged.

## Question

Start from the fitted solid, seed an air hole where the topological-derivative map is most negative, and continue the fit with the core fixed at air. On the 40 open rows of [activity 19](../19_test_the_fine_mesh/results.md), does this find more rings than fitting two topologies and choosing last, without drawing holes in the filled copies?

## Who chose what

| Choice | Who |
|---|---|
| Run the proposal's test: seed from the map of the solid fit, continue with the core at air and the host refitted alone, on the 40 open activity 19 rows. I write the plan and code with light tests; `opus-diagnostic` runs the map check, the fits and the wider checks; I review | The user ("go"), through the coordinator, 1 December 2026 |
| Keep the proposal's settings, pass rule, stop rule and budget. No edit under `solvers/` | The coordinator |
| Every detail below that the proposal left open: the map's unit and pixels, how the patch becomes a circle, what happens when a seed does not fit, the limits of the host refit, how the work cap is shared | Me, fixed here |

## Rows and frozen comparison

The 40 rows of activity 19: scenes 183, 188, 192, 194, 215, 246, 271, 294, 296 and 305, ring and filled copy, clean and with the stored 5% noise. Each input is checked against its released SHA-256.

The comparison is frozen and not rerun: the original two-fit rule found **6 of 10** clean rings and **5 of 10** noisy ones, and drew a hole in **0 of 20** copy rows.

Each row starts from its saved activity 19 outer-only endpoint, `cases/original/<case>/outer_only/result.json`. That fit is not repeated.

## Method, four steps

All steps use the 24 fit receivers only. Receivers 3, 7, …, 31 are held back for the call.

**1. Map.** For each pixel inside the fitted curve, the first-order change of the squared relative training misfit per unit area of a small air disc put there. It is the product of two fields in the solid: the transmitter's field, and the field sent back from the receivers weighted by the residual. In the solver's chain this is B7 read at an interior point instead of on the boundary; it is not on the default path. The pixels are those of the native 64 × 64 grid that lie inside the curve and farther from it than the solver's own limit for field points, two quadrature weights at 64 nodes.

**2. Seed.** Take the map's minimum over those pixels. The patch is the 4-connected set of pixels around it where the map stays at or below 0.85 of that minimum. The seed is a circle at the patch centroid with the patch's area, and a radius of at least 0.10 m. The solver's own check at 64 nodes decides whether the circle fits inside the outer curve. If it does not, in this order: use the 0.10 m radius; then move the centre to the nearest pixel where a 0.10 m circle fits. If the map has no negative value or no pixel takes a circle, the row gets no seed and no fit, and is called "no cavity".

**3. Continued fit.** One work budget of 160 units, as the activity 19 nested fit had. The core is fixed at 1 throughout. No material moves while a curve moves.

| Step | Free | Limit |
|---|---|---|
| Host refit | host only, in 1 to 2.5 | 3 accepted moves, 12 work units |
| Curves, band 1 | outer and inner curve | 11 accepted moves |
| Host refit | host only | 3 accepted moves, 12 work units |
| Curves, band 2 | outer and inner curve | 11 accepted moves |

Same solver calls as activity 19: `fit_regions`, nodal Kress, 64 nodes per curve, the slider. The two curve stages are the two stages `fit_regions` already schedules; the wrapper runs them one at a time so the host refit can sit between them. A host refit that ends at its own small cap does not stop the row. A curve stage that spends the budget ends the row at its last accepted scene.

The host limit is mine. On a made-up ring the host alone converged in two moves, and a longer limit only paid for about 40 trial solves of a failed last search.

**4. Call.** The pinned activity 16 rule, [`cavity_call.py`](../../../../experiments/replicate_ring_recovery/cavity_call.py), unchanged, on the saved outer-only endpoint and the continued-fit endpoint. With the core at 1 its two core tests pass by construction. The tests that decide are the held-back gain (above 0.02 and above a tenth of the solid's held-back misfit), the 0.10 m inner radius, the clearance at 64 nodes and a valid enclosed curve. The selected map is the continued fit's on "cavity", else the saved outer-only map.

The map, the seed, the fit and the call read no truth.

## Rules fixed now

- **Stop rule, before any fit.** If the map's minimum lies outside the true air region on 3 or more of the 10 clean rings, stop and report. No fit is run. The fit command refuses to start in that case.
- **Pass rule.** At least 8 of 10 clean rings and 7 of 10 noisy rings found, and no hole in any of the 20 copy rows. "Found" and "kept solid" are the activity 19 scorer's outcomes; any other copy outcome counts as a hole.
- **Fail.** Anything else. The two-fit rule then stays.

Also reported, with no rule attached: where the minimum falls on the noisy rings and the copies, how deep it is on rings against copies, which seed rule each row used, moves, refused moves, work units and time against the frozen nested fits, and the hole overlap of every continued fit.

## What may be claimed

- These 40 rows are open and were seen before. A pass is not a blind result; it earns a blind test on fresh zeros from index 306.
- The test changes three things at once: the start, the seed's place, and how materials are handled. It compares two methods and does not say which change did the work.

## Budget

40 maps, each one forward solve and one reciprocal solve. At most 40 continued fits, one start each, at most 160 work units each. No retry for a scientific failure; a fit is rerun only after a recorded infrastructure failure before it wrote its output. About three CPU-minutes in all.

## Before this plan

The six light tests ran on made-up scenes only: a made-up solid, and a made-up ring taken through the four steps and the pinned call. They check the map against direct solves with 2 cm and 1 cm air discs (4% and 1% apart), the patch and placement rules, and that each step moves only its own block. One study row was loaded to check the reader: its saved outer-only endpoint reproduced the frozen held-back misfit and contrast error. No map and no fit of a study row has been computed.

## Who runs what

1. I push this plan and the code.
2. `opus-diagnostic` runs the tests, the maps and the map check, and pushes the seeds and the check before any fit.
3. If the check says proceed, it runs the fits and the calls, pushes them, then scores.
4. Wider checks by `opus-diagnostic`: the map against direct small-disc solves on three study endpoints; a second run of the maps giving the same seeds; in every fit, core at 1, host unchanged during curve stages, work within 160 and moves within 22; calls and scores reproduced from a clean copy of the committed evidence.
5. I review its output and the report.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_seeded_hole.seeded_hole
(cd results/multiple_interfaces/2026-12-01_test_the_fine_mesh && tar xzf inputs.tar.gz && tar xzf maps.tar.gz)   # if inputs/ or the saved maps are absent
$PY -B -m pytest experiments/test_seeded_hole/test_seeded_hole.py -q
$PY -B -m $M map                # 40 maps and seeds; no truth
$PY -B -m $M check              # the stop rule; reads truth
$PY -B -m $M fit --workers 4    # refuses to run if the stop rule fired
$PY -B -m $M call               # the pinned rule; no truth
$PY -B -m $M score              # outcomes and the pass rule
```

## Outputs

Code: [`experiments/test_seeded_hole/`](../../../../experiments/test_seeded_hole/). Evidence: `results/multiple_interfaces/2026-12-01_test_the_seeded_hole/` with `seeds.json`, `map_check.json`, `maps/<case>.npz`, `cases/<case>/result.json` and its four step folders, `launch.json`, `calls.json` and `scores/`. Maps and large trial histories go into committed archives, as in activity 24. The report is `results.md` here, with one figure.

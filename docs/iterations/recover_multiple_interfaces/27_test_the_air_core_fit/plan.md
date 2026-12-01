# Test the air-core fit against the free two-fit rule

Written 1 December 2026 by `investigator-claude`, before any fit of this activity.
It follows [activity 26](../26_test_the_seeded_hole/results.md), whose seeded start was stopped at the map check, and [activity 24](../24_fit_curves_with_known_materials/results.md), where fixed materials freed the fit.

## Question

Keep the old centred start. Hold the core at air, fit the curves, and refit the host alone between stages. On the 40 open rows of [activity 19](../19_test_the_fine_mesh/results.md), does this find more rings than the free two-fit rule, without drawing holes in the filled copies?

Unlike activity 24, nothing here uses the truth: the host starts at 1.75 and is fitted.

## Who chose what

| Choice | Who |
|---|---|
| The staged fit with the core held at air, from the activity 19 centred circles, host refitted alone between stages, the activity 26 code with the old start; cavity decided by the held-back gain with the frozen margins and the 0.10 m radius; the 40 open rows, at most 40 fits, one start; reported against 6, 5 and 0 | The user ("go"), through the coordinator, 1 December 2026 |
| I write the plan, code and report; `opus-diagnostic` runs the fits and checks | The coordinator |
| The reading rule below | Me, fixed here |

## Rows and frozen comparison

The 40 rows of activity 19: ten scenes, ring and filled copy, clean and with the stored 5% noise. The free two-fit rule found **6 of 10** clean rings and **5 of 10** noisy ones, and drew a hole in **0 of 20** copy rows. It is frozen and not rerun.

## Method

**Start.** The activity 19 nested start: centred circles of 0.50 m and 0.25 m, host 1.75. The core is 1 and stays 1.

**Fit.** The four steps of activity 26, unchanged, on the 24 fit receivers, within one budget of 160 work units:

| Step | Free | Limit |
|---|---|---|
| Host refit | host only, in 1 to 2.5 | 3 accepted moves, 12 work units |
| Curves, band 1 | outer and inner curve | 11 accepted moves |
| Host refit | host only | 3 accepted moves, 12 work units |
| Curves, band 2 | outer and inner curve | 11 accepted moves |

`fit_regions`, nodal Kress, 64 nodes per curve, the slider. No material moves while a curve moves.

**Call.** The pinned activity 16 rule, [`cavity_call.py`](../../../../experiments/replicate_ring_recovery/cavity_call.py), unchanged, on the saved activity 19 outer-only endpoint and the air-core endpoint. With the core at 1 its two core tests pass by construction. What decides is the held-back gain (above 0.02 and above a tenth of the solid's held-back misfit) and the 0.10 m inner radius. Its validity checks stay: a valid enclosed curve and clearance at 64 nodes. The selected map is the air-core map on "cavity", else the saved outer-only map.

The solid fit is not repeated. The fit and the call read no truth.

## Reading, fixed now

- **Better on these rows:** more rings found than the free two-fit rule in both conditions, so at least 7 clean and 6 noisy, and no hole in any of the 20 copy rows. "Found" and "kept solid" are the activity 19 scorer's outcomes; any other copy outcome is a hole.
- **Not better:** anything else.

Also reported: per row, the call and its reasons beside the frozen ones; host, hole overlap, held-back misfits; moves, refused moves, work and time against the frozen nested fits; and what the air-core map shows on rows called "no cavity".

## What may be claimed

- These rows are open, and activity 24 already fitted the rings with an air core and the true host. A gain here is not a blind result. It earns a place in the comparison of activity 28 and, if it holds there, a blind test on fresh zeros from index 306.
- Two things differ from the free rule at once: how materials are handled, and that the call no longer rests on a fitted core. The test compares the two methods as wholes.

## Budget

At most 40 fits, one start each, 160 work units each. No retry for a scientific failure; a fit is rerun only after a recorded infrastructure failure before it wrote its output. About two CPU-minutes.

## Before this plan

Two light tests ran on a made-up ring: the start scene, and one row through the four steps and the pinned call. No study row has been fitted.

## Checks by `opus-diagnostic`

In every fit: core at 1; host unchanged during curve stages and curves unchanged during host refits; work within 160; curve moves within 22; each host refit within 3 moves and 12 units. Then calls and scores reproduced from a clean copy of the committed evidence.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_air_core_fit.air_core_fit
$PY -B -m pytest experiments/test_air_core_fit/test_air_core_fit.py -q
$PY -B -m $M fit --workers 4    # 40 fits
$PY -B -m $M call               # the pinned rule; no truth
$PY -B -m $M score              # outcomes and the reading rule
```

## Outputs

Code: [`experiments/test_air_core_fit/`](../../../../experiments/test_air_core_fit/), reusing the step code of [`seeded_hole.py`](../../../../experiments/test_seeded_hole/seeded_hole.py). Evidence: `results/multiple_interfaces/2026-12-01_test_the_air_core_fit/` with `cases/<case>/result.json` and its four step folders, `launch.json`, `calls.json` and `scores/`. Maps and large trial histories go into committed archives. The report is `results.md` here, with one figure.

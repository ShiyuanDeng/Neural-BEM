# Fit two prescribed boundary models on the same 24 receivers

The coordinator authorized four fits. W6 and W7 agreed the calls and settings before release. W6 published the two neutral clean TX0 inputs at `cd587a1e3`. This note records the settings before the first fit. The question is whether the extra interface helps predict the eight withheld receivers on the released MNIST zero and on its matched filled control. [W6’s selection and scoring plan](plan.md) · [Neutral release manifest](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/release_manifest.json)

## Common settings

Both fits use the maintained `fit_regions` solver with nodal Kress, slider updates and 64 nodes per curve. The outer circle starts at the centre of the sampling box, with radius one quarter of its shorter side (0.50 m). The exterior is fixed at 1. The host starts at 1.75, the midpoint of the native [1, 2.5] interval, and is free in both models. All present interfaces move. Both inputs use the same start for each hypothesis. [Caller](../../../../experiments/diagnose_ring_recovery/fit_hypothesis.py) · [Region fit](../../../../solvers/bem_inverse/region_fit.py)

| Output family | Additional initial geometry and material | Expected settings SHA-256 on either input |
|---|---|---|
| `outer_only` | One host and one outer boundary | `78c2d66e7f21a8a65e801ca783c2d71c18e0fd7eb8e16e47f2674c5bdf6843a9` |
| `outer_plus_nested` | Concentric inner circle, radius 0.25 m. Its independent core starts at 1.375 and can move through the full [1, 2.5] interval | `fb1033aeca96dffb3f8989f017f5c31fbe11a372913414ecaa89b153a7b84e2e` |

The nested family preserves a simple, separated inner curve inside the host. It can lose its material contrast when the core equals the host, or become denser than the host. At equal materials the inner shape has no first-order field effect. A surviving inner curve alone cannot establish a cavity. [Material updates](../../../../solvers/bem_inverse/region_update.py) · [Geometric constraints](../../../../solvers/bem_inverse/region_scene.py)

Each fit gets one CPU thread, 160 total work units, and at most 11 accepted moves in each of bands 1 and 2. There is no wall-time cap. Fit only the 24 native receiver indices with index modulo four different from three. Rows 3, 7, 11, 15, 19, 23, 27 and 31 are withheld from optimization and stopping. The released NPZ supplies the clean observation, grid, acquisition, sampling box and public material bounds. Each hypothesis receives only its generic start.

## Dispatch and receipts

The caller is pinned at `e9138ee1263642de7f76342045d8da839a65beb0`, file SHA-256 `c6a32b70468ed2b6c0fde394127f471481d69904d1d7fef927d143c291fcf1c3`. The [release manifest](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/release_manifest.json) has SHA-256 `e96ce433553b28b5718cb1e54dd09a49cd6737f8f3c4cb17eb80d2abf34c4e5e`. For each released case, set OBS and SHA to its listed input file and digest. Set OUT to the manifest’s output root followed by its case ID. Issue each call once in a fresh output directory.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$PY" -B -m experiments.diagnose_ring_recovery.fit_hypothesis --input "$OBS" --input-sha256 "$SHA" --hypothesis outer_only --output "$OUT/outer_only"
"$PY" -B -m experiments.diagnose_ring_recovery.fit_hypothesis --input "$OBS" --input-sha256 "$SHA" --hypothesis nested --output "$OUT/outer_plus_nested"
```

Keep each returned map, exact coefficients and materials, training replay, work, timing, endpoint status and failed trials. After all four attempts, W7 records the hashes of the returned maps, then replays each fixed scene on the eight withheld receivers. Report each residual relative to that receiver group’s own measured norm. Keep replay costs separate from fit work. Report endpoint and attempted material-bound hits, curvature/geometry refusals, and actual versus required inter-curve clearance when applicable. Keep failed or capped outcomes and mark any incomplete trial history.

Publish one `method_receipts.json` under the run root, binding each available map and interface record to its input hash and family settings hash. W6 independently replays the frozen pixel maps. Her prespecified preference requires nested to reduce held-back misfit by both more than 0.02 absolute and more than 10% of the outer-only misfit. Truth, the hole rule, false holes on the filled control and the 15 other transmitters enter W6’s scoring after the freeze.

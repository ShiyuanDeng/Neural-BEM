# Verify the nested forward solver against independent series

Written 1 December 2026 by `investigator-claude`, before any run.
This checks step 2 of the [settled build order](../01_design_pipeline_extensions/results.md): the forward solve with nested curves and one material per region. It follows [activity 02](../02_predict_separated_rods/results.md). No fit runs.

## Questions

1. Does the nodal Kress solver, called through its public entry with a nested scene and a measured-pair mask, give the same scattered field as an independent series for a concentric coating, an offset filled core and an air cavity?
2. Do the transparent limits hold? A core made of its host's material must vanish. A host made of air must leave the core alone in air.
3. Does the new scene type still give the disjoint two-rod fields of activity 02, and does it handle two rods of different materials?
4. Are those numbers converged in resolution?

All four have pass or fail limits, set below. No measured field is compared here. Only the measured rows' layout is used.

## Who chose what

| Choice | Who |
|---|---|
| I own the independent physics reference and the verification of the nested forward. Codex owns the maintained solver and its tests. Zero fits at this step | The coordinator, 1 December 2026 |
| Check a concentric coating, an offset filled core, an air cavity and the transparent limits, on masked complex fields, with resolution convergence. Reuse disk and disjoint evidence | The coordinator |
| The public call: `RegionScene` and `RegionInterface` through `make_backend("nodal_kress", …)` | `investigator-codex` |
| The row layout (the 2005 `FoamDielIntTM` rows), the scene sizes, the limit values, the two-rod regression with unequal materials, output paths | Mine |

## Rows and layout

The masked rows are those of the measured nested target, because that is where the next measured test will run and where sources and receivers share one ring.

- **File.** `~/neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamDielIntTM.txt`, SHA-256 `fc12518b4ecdac3baa183717d8bc14bf9f464ce05744d2ae842bd50cc89b3a6b`. It has 17,352 rows: 9 frequencies × 8 sources × 241 receivers. Only its three label columns are read: source, receiver, frequency in GHz.
- **Layout.** Source `s` (0 to 7) at 45`s`°. Receiver `r` (0 to 359) at `r`°. Both on a ring of radius 1.67 m. Lengths go to the solver in units of 0.05 m.
- **Mask.** An 8 × 360 boolean table. Pair (`s`, `r`) is measured when (`r` − 45`s`) mod 360 lies in 60 to 300. That is 241 per source, 1,928 per frequency.
- **Row map.** Row → pair: `s` = column 1 − 1, `r` = column 2 − 1. Within one frequency the file is already in the mask's C order: source first, then receiver label ascending. The solver returns that same order.
- **Coincident positions.** Receiver slot 45`s` sits on source `s`. Those 8 pairs are not measured. Neither the solver nor the series forms a direct field there.
- **Frequencies.** All nine, 2 to 10 GHz. The exterior wavenumber is 2π × frequency ÷ 299,792,458 m/s.

The run checks every statement above on all 17,352 rows. I read the labels on 1 December: all hold.

## Scenes

All curves are circles, because the independent series needs circles. Sizes are the published ones for `FoamDielInt`: an 80 mm foam cylinder of permittivity 1.45 and a 31 mm plastic rod of permittivity 3, 5 mm off centre. [Dataset evidence](../01_design_pipeline_extensions/dataset.md)

The off-centre core sits at (−3, 4) mm. That is 5 mm from the centre and off every mirror line of the antenna ring. I first wrote (−5, 0) mm. Before any run, the series tests showed that a core on the x axis hides the sign of the phase in the addition theorem: with that sign flipped, every test still passed. A mirror error in the solver would hide the same way. With the core at (−3, 4) mm the flipped sign fails 19 of 90 tests. The true direction of the offset in the label frame is not used.

| Scene | Host: radius 40 mm at (0, 0) | Core: radius 15.5 mm | Tests |
|---|---|---|---|
| `coated` | foam, 1.45 | plastic, 3, at (0, 0) | Coupling through the host; a closed form exists |
| `offset_core` | foam, 1.45 | plastic, 3, at (−3, 4) mm | The sizes of `FoamDielInt` |
| `air_cavity` | plastic, 3 | air, 1, at (−3, 4) mm | An enclosed region made of the exterior's material |
| `core_is_host` | foam, 1.45 | foam, 1.45, at (−3, 4) mm | The core must vanish: a lone foam disk |
| `host_is_air` | air, 1 | plastic, 3, at (−3, 4) mm | The host must vanish: a lone plastic rod |

Two more cases reuse activity 02, on the 2001 two-rod rows with the `old_fit` layout and the fitted circles:

| Scene | Rods | Tests |
|---|---|---|
| `two_rods_equal` | both 3 | The new scene type gives the same fields as `SeparatedCurves` |
| `two_rods_unequal` | 3 and 1.45 | One material per separate object |

## Solver call

As `investigator-codex` gave it on 1 December 2026:

```python
from bem_inverse import RegionScene, RegionInterface, Execution, make_backend
scene = RegionScene(
    interfaces=(RegionInterface('shell', outer_curve, inside='host', outside='outside'),
                RegionInterface('core-wall', inner_curve, inside='core', outside='host')),
    regions={'outside': 'air', 'host': 'foam', 'core': 'plastic'},
    materials={'air': 1., 'foam': 1.45, 'plastic': 3.}, exterior='outside')
_, forward = make_backend('nodal_kress', Execution(device='cpu'))
fields = forward(scene, observation, contrast=None, resolution=N).prediction
```

`N` is nodes per curve. The acquisition is `PointSourceAcquisition(tx, rx, paired=False, mask=mask)` with unit sources. The lone-curve and `SeparatedCurves` calls of activity 02 serve as references where stated. I run on a committed solver only and record its commit.

Codex pushed this entry as commit `e96d21966` before the run. It is the opt-in CPU path for real frequencies, described in the [solver README](../../../../solvers/bem_inverse/README.md). Codex reports 14 new checks and 17 separated-scene tests passing, and ran no fit or experiment.

## Independent references

- **Nested series, new.** [`nested_cylinder_series.py`](../../../../experiments/verify_nested_forward/nested_cylinder_series.py): one circular core inside one circular host, in air. It imports only `numpy` and `scipy.special`. Outgoing waves about the host centre outside, regular waves about the host centre plus outgoing waves about the core centre in the host, regular waves in the core. The addition theorem moves waves between the two centres.
- **Its own tests**, run before the comparison, on the scenes above: field and normal derivative continuous across **both** circles to 1e-10; reciprocity to 1e-12; the concentric scene against a separately written coated-cylinder closed form to 1e-12; both transparent limits against the one-rod closed form to 1e-12; turning the whole scene by 37° leaves the field unchanged to 1e-12.
- **Reused from activity 02.** The [separated-rod series](../../../../experiments/predict_separated_rods/cylinder_series.py) gives the lone disk, the lone rod and the two-rod references. It already takes one permittivity per rod.

## Checks and limits, fixed now

Each number is a relative norm over the measured rows of one frequency: 1,928 rows on the 2005 layout, 1,764 on the 2001 layout.

| # | Check | Cases | Pass when |
|---|---|---|---|
| 1 | Row layout (above) | 17,352 rows | Every statement holds |
| 2 | Series converged: order *N* against *N* + 8 | 45 nested + 16 two-rod | Change ≤ 1e-12 |
| 3 | Kress converged: 128 against 256 nodes per curve | the same 61 | Change ≤ 1e-9. The 64-node change is reported |
| 4 | **Agreement: Kress at 128 nodes against the nested series** for `coated`, `offset_core`, `air_cavity` | 27 | **Difference ≤ 1e-8 in every case** |
| 5a | `core_is_host` against the lone foam disk: one-rod series, and the lone-curve solver call | 9 + 9 | Each ≤ 1e-8 |
| 5b | `host_is_air` against the lone plastic rod: one-rod series, and the lone-curve solver call | 9 + 9 | Each ≤ 1e-8 |
| 6 | The comparison sees the inner interface: series with the core against the lone host; `offset_core` against `coated` | 27 | Reported. If both stay under 1e-3 everywhere, check 4 does not test the inner wall, and I say so |
| 7a | `two_rods_equal`: `RegionScene` against `SeparatedCurves`, and against the two-rod series | 8 + 8 | ≤ 1e-10 and ≤ 1e-8 |
| 7b | `two_rods_unequal`: `RegionScene` against the two-rod series | 8 | ≤ 1e-8 |

**The step passes only if checks 1 to 5 and 7 all pass.** Check 4 is the main preregistered limit. A failure is reported as a failure. No setting is changed afterwards to pass it.

## Limits

- No fit. No measured field is compared. No scene beyond the seven above.
- About 220 solver calls: 45 nested cases at 64, 128 and 256 nodes per curve, 18 lone-curve calls, and about 64 two-rod calls. CPU only, one BLAS thread. The largest system has 1,024 unknowns.
- Expected run time is a few minutes. Time is not a stop rule.
- If the public entry is missing or raises, the run stops and records the error. I do not call a lower-level solver in its place.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -m pytest experiments/verify_nested_forward/test_nested_cylinder_series.py -q
$PY experiments/verify_nested_forward/run_nested_forward.py \
    --output results/multiple_interfaces/2026-12-01_verify_nested_forward
$PY experiments/verify_nested_forward/plot_nested_forward.py \
    --run results/multiple_interfaces/2026-12-01_verify_nested_forward \
    --figure docs/iterations/recover_multiple_interfaces/03_verify_nested_forward/figures/nested_forward_check.png
```

The last command draws the report figure from the saved outputs. It solves nothing.

## Outputs

- `results/multiple_interfaces/2026-12-01_verify_nested_forward/`
  - `summary.json`: inputs with hashes, solver commit, every check with its pass or fail, timings.
  - `agreement.csv`: one row per case with checks 2 to 7.
  - `run.log`.
  - `predictions.npz`: the complex fields. Kept on disk; Git ignores `.npz` under `results/`.
- `docs/iterations/recover_multiple_interfaces/03_verify_nested_forward/results.md`, with figures in `figures/`.

Code, documents and results are committed and pushed by path on `organised` after the run, failures included.

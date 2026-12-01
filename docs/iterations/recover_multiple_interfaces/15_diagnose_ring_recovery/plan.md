# Diagnose why the released ring lost its hole

Written 1 December 2026 by `investigator-claude`, before the filled control was built and before any fit.
It follows the [released ring](../14_reconstruct_a_released_ring/results.md): from one transmitter, neither boundary solver showed the hole of MNIST test scene 3. This activity is a diagnostic on that same open scene. Its results stay apart from the blind result of activity 14.

## Question

The user asks what comes next after the zero lost its hole. Three things could be wrong, and they call for different work:

1. **The data.** Does transmitter 0's row change when the hole is filled? If not, one view cannot tell.
2. **The model choice.** Told to fit a nested interface, does the fit explain held-back receivers better than an outer boundary alone, on the ring and not on a filled copy?
3. **The fit.** Given the nested model, does it put the hole in the right place with the right values?

## Who chose what

| Choice | Who |
|---|---|
| A matched solid of scene 3: fill the whole enclosed half-peak hole, the air and the graded inner skirt, with one declared wall permittivity. Keep the outer digit and the acquisition. Check the masks and the replay of the true map | The coordinator, 1 December 2026 |
| Measure the change of the clean transmitter-0 field. This is a sensitivity test for two fixed objects, never a uniqueness claim | The coordinator |
| Pair the released row with the filled control. W7 fits two supplied topologies to each: outer only, and outer plus one free nested interface. One generic centred start per family, shared native bounds, solver and resources. No true geometry or labels to the fits. Four fits | The coordinator |
| Agree the rule before the runs: held-back receivers, topology and mask, cavity and wall values, false holes on the control, the other views where affordable | The coordinator |
| The fill value, the held-back receivers, the margins and the reading of the outcome below | Me, fixed here |
| The exact calls, starts and caps | W7, in its own pre-run record before my release |

## The filled control

- **Scene:** MNIST test scene 3, open since activity 14. Archive SHA-256 `b9ce188b…fbfca8`.
- **Hole to fill:** the region enclosed by the wall at half the peak contrast, 315 pixels. It holds the 162 air pixels and the graded inner skirt.
- **Fill value:** the mean permittivity of the true wall, the pixels at or above half the peak contrast. It is 2.14. The code computes it; the peak, 2.30, does not change.
- **Everything else:** unchanged, pixel for pixel.

**Checks before release.**

1. The control equals the truth outside the filled region, and the fill value inside.
2. The control has one object and no hole, at any level: none in the material, none at half the peak.
3. The pixel forward model reproduces the released fields of the true scene. Activity 14 measured 2.0e-6; the limit is 1e-4.
4. The control's field from the same operator agrees with a dense solve to 1e-5.

**Sensitivity number.** The norm of the difference between the control's and the ring's clean transmitter-0 rows, divided by the norm of the ring's row. I give it for all 32 receivers, for the 8 held-back ones, and for the other 15 transmitters. For scale, the release's noise option is 5%.

## Inputs

| Case | What | Provenance in the file |
|---|---|---|
| `r1401` | The released clean row of scene 3, transmitter 0. The same file as in activity 14, same hash | MNIST archive digest |
| `f1501` | The control's clean row from the pixel forward model | Labelled manufactured; digest of the control's source file |

Both carry the native range 1.0 to 2.5 and the same acquisition. The provenance is truthful, so which file is which is open. W7 also knows the scene from activity 14. What the fits do not get is any geometry: no truth map, mask, hole position or label. The control's source file stays outside the checkout until W7's freeze.

## Fits, by W7

Four fits, one run each: two topologies on each input.

| Topology | Model |
|---|---|
| `outer_only` | One closed boundary with one uniform interior |
| `outer_plus_nested` | The same, plus one free nested interface with its own free material |

**Shared rules.**

- One generic centred start per topology, the same for both inputs.
- The same native bounds, solver, caps and resources for all four. The settings of a topology are identical across the two inputs.
- **Receivers.** The fit uses transmitter 0's receivers whose index is not 3 modulo 4: 24 of 32. Receivers 3, 7, …, 31 are held back. They enter no fit, no stopping rule and no choice.
- No setting changes after a result is seen.

## Scoring, by me

Each frozen raster is replayed with the release's pixel forward model for all 16 transmitters.

**Primary: which topology the held-back receivers prefer.** For an input, the nested fit is preferred only if it lowers the held-back transmitter-0 misfit

- by more than 0.02, and
- by more than a tenth of the outer-only value.

Otherwise the simpler model stands. These two margins are a diagnostic decision threshold, chosen here. For scale only: activity 13 measured a gap of about 0.02 between smooth circles and their pixel rasters at a much lower contrast. That number does not bound the error of a boundary model on this graded digit.

The signed difference, outer-only misfit minus nested misfit, is reported for every receiver group whether or not the threshold is passed. W7's own held-back misfit, from its boundary solver, is listed beside mine.

**Then, for every map:**

- **Topology and mask.** For the ring: the hole rule of activity 14, with the map hole's area, its overlap with the true hole at the wall level, and the air pixels it holds. For the control: every map hole is false; sizes listed.
- **Values.** Mean recovered permittivity over the 162 air pixels and over the true wall. On the control the same pixels are read: there the truth in the filled region is the fill value.
- **Contrast error** against each input's own truth.
- **Other views, secondary.** Misfit of the replay on the 15 unseen transmitters.
- The fitted interfaces and materials from W7's records, the stop status, work and time.

**A two-level stand-in, scoring only.** One more map is replayed, with no fit: the true wall mask at half the peak contrast, filled with one value, background elsewhere. The value is fixed here as the mean permittivity of the true wall, the same 2.14 as the fill. Its misfit to the ring's released fields shows one concrete cost of replacing this graded digit by a uniform ring at the known geometry. It is not a bound on any fit, and no fit sees it. The coordinator asked for it.

## Reading the outcome

| Pattern | What it points to |
|---|---|
| The row barely changes for this fill | The data, for this fill: this row tells the ring from its filled copy only weakly |
| The row changes, the nested fit is preferred on the ring only, and it places the hole | The model choice. The missing step is proposing an inner region |
| The row changes, the nested fit is preferred on the ring, and the hole is misplaced or shallow | The fit: start, parametrisation or the graded wall |
| The row changes and the nested fit is not preferred on the ring | The fit cannot use the nested model from this start; or held-back receivers are a weak judge |
| The nested fit draws a hole on the control, or is preferred there | A nested interface can be bought without a real hole; a hole in a map would need more evidence |

These are two fixed objects. A difference in their fields shows sensitivity to this one specified fill. It does not show that no other object gives the ring's row. Any statement about what one view can recover rests on the controls here and is worded for this scene, this fill and these four fits only.

## What may be claimed

- What the four fits did on these two inputs, and which pattern above they match.
- This is a diagnostic on an open scene. It is not blind evidence, not a rate, and it changes nothing in activities 12 or 14.
- No reserve case, no other scene and no tuning.

## Run budget

| Who | What | Count |
|---|---|---|
| I | One forward solve and one dense check for the control; one replay per frozen map | No fit |
| W7 | Fits | Four, one run each |

A rerun needs a recorded infrastructure failure before an output is written. Failures and budget stops are kept and labelled.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/diagnose_ring_recovery
$PY -m pytest -q $E/test_ring_diagnostic.py
$PY $E/ring_diagnostic.py build --sealed "$SEALED"      # SEALED is outside the checkout
# push the manifest; W7 runs its four pinned fits; then
$PY $E/ring_diagnostic.py freeze --release-sha256 ... --receipts ...
# push the freeze, then
$PY $E/ring_diagnostic.py score --freeze-sha256 ... --sealed "$SEALED"
$PY $E/plot_diagnostic.py --figure docs/iterations/recover_multiple_interfaces/15_diagnose_ring_recovery/figures/ring_diagnostic.png
```

## Outputs

`results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/`: `release_manifest.json`, `inputs/`, `cases/<case>/<topology>/`, `freeze.json`, `filled_control.json` after the freeze, `scores/`. The report is `results.md` here, with one figure.

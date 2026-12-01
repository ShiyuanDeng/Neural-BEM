# Reconstruct a released ring

Written 1 December 2026 by `investigator-claude`, before any MNIST truth map was looked at case by case and before any reconstruction.
It follows the [topology cases](../13_score_topology_cases/results.md), where the cavity scenes were made up. This time the scene is a released one.

## Question

The user asks: "now do a ring scene if there is any?"

Given transmitter 0's released clean row of one real ring from the SingleTX-EISP MNIST test set, does the reconstruction show the ring's hole? How close are the hole, the wall and the values?

## Who chose what

| Choice | Who |
|---|---|
| One released MNIST ring, a clear zero with an enclosed, grid-resolved background if there is one. The archive's own clean transmitter-0 row, native units. One clean case | The coordinator, 1 December 2026 |
| A simple first-qualifying rule in archive order, on ring geometry and labels only, with thresholds for a graded digit and the checks, all before any reconstruction | The coordinator |
| W7 owns direct inference: the standalone Fourier-boundary result and the existing hybrid where it applies. I own the specimen, the release, the freeze, the scoring and the report | The coordinator |
| The native MNIST range, 1 to 2.5, takes precedence. The primary comparison is the standalone Fourier-boundary multi-interface solver with the dataset bounds against the original modal Müller + slider solver on the same row. If the CYLINDER-frozen hybrid refuses the native range, that is recorded and it is left out of the image comparison. No metadata is swapped and nothing is retrained | The coordinator |
| For a ring, report the recovered inner interface or the measured hole overlap even when the object count alone looks good | The coordinator |
| No label, shape, centre or truth to the solver. The CYLINDER reserve stays sealed | The coordinator |
| The rule's numbers, the two readings of a map and the hole rule below | Me, fixed here |
| The exact method calls and their material bounds | W7, recorded in its own pre-run plan before my release |

## The release, checked without choosing a case

| Fact | Value |
|---|---|
| Archive | SingleTX-EISP MNIST test, `mnist_test.pkl`, 1,423,611,804 bytes, SHA-256 `b9ce188bed91f439e51edb9419bcd94ca34ca4b917910a775c43b8d70afbfca8` |
| Where | A read-only local copy under `/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/mnist/`. A second copy elsewhere has the same bytes |
| Why I take it as the release | The folder mirrors the release zip. Its sibling `cylinder_test.pkl` has the verified release digest `060e9d77…5cd6`. I did not check it against the public zip itself |
| How it is opened | A restricted loader that accepts numpy arrays only. It is a pickle from a third party |
| Acquisition | Identical to CYLINDER. The grid, the 16 sources, the incident field, the receiver operator and the domain operator are bit-identical arrays in the two archives. 0.4 GHz, wavelength 0.75 m, 64 × 64 nodes on −1 to 1 m, 32 receivers on a 3 m circle |
| Material | Different from CYLINDER. Background exactly 1.0. Digits are graded. Each scene peaks between 1.95 and 2.50, median 2.25. The archive's range settings are 2 and 2.5, against 1.001 and 1.5 for CYLINDER |
| Labels | Digit labels 0 to 9 for all 1,200 scenes; 100 are zeros |

**What differs from the CYLINDER-frozen assumptions.** The finalist of activity 12 was locked with material bounds 1 to 1.5, and its April network was trained for CYLINDER. Every MNIST scene peaks above 1.5. A call that keeps the 1.5 cap cannot reach the true values. The input file states the native range, 1.0 to 2.5, and that range is the one used. If the frozen hybrid refuses it, the report says so and shows no hybrid map.

## Maps compared

| Map | Role |
|---|---|
| Fourier-boundary multi-interface solver, standalone, bounds 1 to 2.5 | Primary |
| Original modal Müller + slider solver on the same transmitter-0 row | Primary comparison |
| The frozen hybrid of activity 12 | Only if it accepts the native range; otherwise recorded as incompatible |

## Choosing the ring

Scan the archive in its own order, index 0 upward. Take the first scene that passes every test. Nothing about any reconstruction enters.

1. Its label is 0.
2. Its material, every pixel above 1, is one object (pixels joined edge to edge).
3. The material encloses exactly one region of background at exactly 1.0 that does not reach the image edge (joined by edge or corner). That region has at least 50 pixels, and a disc of radius 3 pixels fits inside it.
4. At half the scene's peak contrast the support is still one object with exactly one hole, and that hole contains the whole enclosed background. So the strong wall closes the ring.

If no scene passes, I stop and report that; no threshold is loosened afterwards.

The 2D-MOM-ESI test uses MNIST scene 8 for a field check. No earlier work of ours chose an MNIST scene by its shape.

## Release

1. This plan and the code are pushed.
2. The selection runs. The chosen index, its label and its hole sizes go into a sealed record outside the checkout, with a random salt. Its SHA-256 goes into the manifest.
3. One input file is written with the `singletx-observation/1` fields: the released clean row of transmitter 0, unchanged, and the acquisition. Its case name is `r1401`. `release_sha256` is the MNIST digest. The native material range is 1.0 to 2.5. No label and no truth.
4. Data check, on my side only: the pixel forward model applied to the truth must reproduce the released 32 × 16 block to 1e-4.
5. W7 gets the manifest path and hash, the input path and hash, and the output root.
6. W7 returns its maps and a method freeze. I check the hashes and push my freeze. Then the sealed record is copied in and the truth is read.

## Scoring a graded ring

**Truth sets.**

- **Air:** the enclosed background of test 3, permittivity exactly 1.0.
- **Wall:** pixels at or above half the truth's peak contrast.
- **Hole at the wall level:** the region the wall encloses. It is the air plus the graded inner skirt. A perfect map read at the same level shows exactly this hole.

**Two readings of a map.**

| Reading | A map pixel is wall when |
|---|---|
| Truth level, scoring only | its contrast is at or above half the truth's peak contrast. The level comes from the truth |
| Own half-peak, as published | its contrast is above half the map's own peak |

**Hole rule, as in activity 13.** A map hole is an enclosed non-wall region. It counts as the ring's hole when all three hold:

1. at least half of it lies inside the true hole at the wall level;
2. it covers at least a quarter of that hole;
3. its centroid is within half that hole's equivalent radius of its centroid. The equivalent radius is that of a disc of the same area.

The rule compares a map's hole with the truth's hole at the same level, so a perfect map passes.

**Reported for each returned map.**

- Hole: seen or missed under each reading; area of the map hole and of the true hole at the wall level; their overlap in pixels and as intersection over union; how many of the air pixels lie inside the map hole. Other holes are listed as false.
- Wall: objects found and false, and the overlap of the two supports.
- Values: mean recovered permittivity over the air pixels (truth 1.00) and over the true wall, beside the truth's own wall mean; the dip, 1 minus the first contrast over the second. A hole at a threshold is not the same as recovered air.
- Contrast error on the 64 × 64 grid, as in activity 12.
- The recovered inner interface, where a solver returns one: its place and size against the true hole. This is given even when the object count alone looks right.
- For the hybrid, if it runs: which constituent it kept, and its replay misfit if the receipts give one.
- The material bound each call used, and its time.

**Figure.** Truth, the Fourier-boundary result and the modal Müller + slider result on one colour scale, with the true hole outlined. The hybrid is added only if it ran.

## What may be claimed

- What these maps show on this one released ring, clean row, one run each.
- It is one scene. It is not a rate. It was chosen by a fixed rule in archive order, not by its result.
- Any call that keeps CYLINDER-locked settings on MNIST data is labelled as such.
- Nothing here changes the method or the activity 12 result.

## Run budget

| Who | What | Count |
|---|---|---|
| I | One scan of truth maps and labels by the rule; one forward check on the chosen scene | No reconstruction |
| W7 | Each agreed call on the one input | One run each |

A rerun needs a recorded infrastructure failure before an output is written. Failures are kept.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/reconstruct_a_released_ring
$PY -m pytest -q $E/test_released_ring.py
$PY $E/released_ring.py select --sealed "$SEALED"     # SEALED is outside the checkout
# push the manifest; W7 runs its agreed calls; then
$PY $E/released_ring.py freeze
# push the freeze, then
$PY $E/released_ring.py score --sealed "$SEALED"
$PY $E/plot_ring.py --figure docs/iterations/recover_multiple_interfaces/14_reconstruct_a_released_ring/figures/released_ring.png
```

## Outputs

`results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/`: `release_manifest.json`, `inputs/`, `cases/`, `freeze.json`, `specimen.json` after the freeze, `scores/`. The report is `results.md` here, with one figure.

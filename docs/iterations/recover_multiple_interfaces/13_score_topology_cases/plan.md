# Score the topology cases: separate objects and cavities

Written 1 December 2026 by `investigator-claude`, before any topology of a predicted map was computed and before any diagnostic input was built.
It follows the [final comparison](../12_run_final_single_view_comparison/results.md). The method is the locked finalist, unchanged: lock SHA-256 `e543af4a…931907c`, [runbook](../11_prepare_final_replay_controls/run_final_comparison.md).

## Question

The user asks: "what about the topology cases like cavities, multiple cylinders?"

1. **On the 24 scored cases.** How do the finalist and its two constituents do on scenes with one, two, or three and more objects?
2. **On cavities.** The scored cases hold no air cavity. Given a made-up cylinder with a closed air cavity, does the unchanged finalist show the cavity? Does it invent holes in solid scenes?

## Who chose what

| Choice | Who |
|---|---|
| Break the 24 frozen cases down by actual material support and, apart, by the published half-peak rule. Groups: one, two, three or more. Report n, correct counts, overlap and mean contrast error for the finalist, the boundary fit and April, in both conditions | The coordinator, 1 December 2026 |
| Tell filled material cores and true enclosed background apart from holes made by a threshold. Keep the 23 reserve cases sealed. Reuse the frozen outputs | The coordinator |
| A small diagnostic with made-up scenes on the native acquisition: a solid cylinder, two separate cylinders, and one air cavity in a matched host, centred and offset. Clean and stored 5% noise, one run each, no truth to inference, no tuning | The coordinator |
| W7 runs the method packages only. I own the inputs, the checks, the freeze, the scoring and the report | The coordinator |
| Anonymous case names, a "manufactured" label, and the digest of the made-up source in `release_sha256` | Codex, as method owner |
| The scene sizes, the reading of a map as material, the matching rule and the cavity rule below | Me, fixed here before any prediction |

## Words

- **Material** in a truth map: every pixel with relative permittivity above 1.
- **Object**: a group of material pixels joined edge to edge (four neighbours).
- **Hole**: a group of non-material pixels, joined by edge or corner (eight neighbours), that does not reach the image edge.
- **Filled core**: a patch of one material value with no background next to it. It is material inside material, not a hole.
- **Threshold hole**: a hole that appears only because a threshold cut away weaker material.

## Part A: the 24 scored cases

No solve. It reads the frozen maps of [activity 12](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/freeze.json), the saved scores, and the truth of these 24 cases only. The reserve is not opened.

**Truth, per case.** Objects and holes of the material; the number of distinct material values; filled cores; then the same counts for the half-peak support, with each of its holes labelled as true background or as a threshold hole.

**Two readings of a map.** Each is fixed here.

| Reading | Truth support | Map support |
|---|---|---|
| Actual support, a scoring-only diagnostic | Permittivity above 1 | Contrast at or above half the weakest true material contrast of that scene. A perfect map then reads exactly right. The level comes from the truth, so no method could apply it |
| Half-peak, as published | Contrast above half the truth's peak | Contrast above half the map's own peak |

The half-peak rule is the one in the saved scores. I recompute it and require the same counts and overlaps as the saved file.

**Matching.** A true object and a map object are matched when each is the other's largest overlap. Unmatched true objects are missed. Unmatched map objects are false.

**Reported per group and condition, for the finalist, the boundary fit alone and clipped April:**

- n, and the cases where the map has the right number of objects;
- cases where every true object is matched and none is false;
- objects found out of all, and false objects;
- holes in the map (the truth has none, so each is false);
- mean overlap of the two supports (intersection over union);
- mean contrast error, from the saved scores.

Clipped April is the finalist's own constituent. April as released has the same support above any positive level. I add its mean contrast error where it differs by more than 0.005.

Groups with few cases are listed as they are. No interval is claimed for a group.

## Part B: made-up scenes on the native acquisition

**Why made up.** None of the 24 truth maps has enclosed background. The coordinator's check of the archive found no cavity of note. So the cavity question needs scenes the release does not hold.

### Scenes

All on the release's 64 × 64 grid over −1 to 1 m (pixel 0.032 m), wavelength 0.75 m, transmitter 0 at (3, 0) m, 32 receivers. A pixel is material when its node lies inside the disc. Every material pixel is 1.30; the cavity is 1.00.

| Scene | Geometry |
|---|---|
| Solid control | One disc, centre (−0.20, 0.15) m, radius 0.45 m (14 pixels) |
| Two cylinders | Two discs of radius 0.25 m (8 pixels), centres (−0.40, 0.25) and (0.40, −0.25) m. Edge gap 0.44 m, 14 pixels, 0.6 wavelength |
| Centred cavity | The solid control with an air disc of radius 0.20 m (6 pixels, 0.5 wavelength across) at its centre. Wall 0.25 m, 8 pixels |
| Offset cavity | The solid control with the same air disc at (−0.193, 0.300) m: moved 0.15 m sideways as seen from the transmitter. Thinnest wall 0.10 m, 3 pixels |

**Why these sizes.** The 24 scored truth maps hold objects of 5 to 14 pixels in radius and permittivity 1.01 to 1.44. The host sits at the top of that size range so that a cavity of half a wavelength fits with a wall the grid resolves. The permittivity is mid-range. The host is off the grid centre so no symmetry helps. The cavity scenes differ from the control only inside the cavity.

The builder checks each raster: one object and no hole in the control, two objects in the pair, exactly one hole equal to the cavity in each cavity scene.

### Data

- The scattered field comes from the pixel forward model of the release, the same operator that reproduced the released fields of all 24 cases to 2.8e-6 in activity 12. It is solved for all 16 transmitters. Only transmitter 0's row goes into an input file.
- Check 1: a dense solve with the release-style code must agree to 1e-5.
- Check 2, descriptive: the exact series for smooth circles from activities 02 and 03. The gap is the staircase error of the pixel scene. No limit is set on it. A dry check of the four rasters, made while writing this plan and before any input existed, gave about 2%.
- Stored 5% noise follows the release's rule with seed pair (20261201, case number).
- Input files use the `singletx-observation/1` fields. `dataset` says "manufactured". `release_sha256` is the SHA-256 of the made-up source file.

### Blinding

1. The four scenes get case names `m1301` to `m1304` in a random order drawn from the operating system.
2. The source file holds the order, a random 128-bit salt, the truth maps and the clean fields. It stays outside the checkout until the method freeze is pushed. Its SHA-256 is public from the start, inside every input file and in the manifest.
3. W7 gets the manifest path and hash, eight input paths and hashes, and the output root. Nothing else.
4. W7 returns four maps per input and its method freeze. I check every hash and push my own freeze.
5. Only then is the source file copied into the results and scored.

### Reading the maps

The primary reading is the actual-support one of Part A, a scoring-only diagnostic. Here it means contrast at or above 0.15, half the host's true contrast. The half-peak reading is reported beside it.

**Objects.** Found, missed and false, by the matching rule above. Two true cylinders covered by one map object count as one found and one missed.

**Cavity.** A map hole counts as the cavity when all three hold:

1. at least half of the hole lies inside the true cavity;
2. it covers at least a quarter of the true cavity;
3. its centroid is within 0.10 m, half the cavity radius, of the true cavity centre.

The offset cavity sits 0.15 m from the host centre, so a hole at the host centre fails rule 3 there. That is the off-centre test.

| Outcome | Meaning |
|---|---|
| True | A hole passes all three rules |
| Missed | The scene has a cavity and no hole passes |
| False | Any hole that fails a rule, in any scene. Every hole in the two controls is false. Sizes are listed |

**Recovered values, beside the rule.** A hole at the 0.15 level says only that the map falls below half the host's contrast there. It does not say the map reached air. So for each cavity scene I also give:

- the mean recovered permittivity over the true cavity pixels (truth 1.00) and over the true wall pixels (truth 1.30);
- the dip: 1 minus the mean map contrast in the cavity divided by the mean in the wall. A filled map gives about 0, a perfect one 1;
- the same three numbers over the same pixels in the solid control's map, as the reference.

The contrast error of each map is listed as a secondary number.

### What may be claimed

- Per scene, condition and map: true, missed and false, as counted.
- These are four made-up scenes with one material value. They show what the locked method does on them. They are not a rate and not a held-out result.
- Which scenes trained the April network was not available to me. Its published generator draws cylinders in the background, and the corpus I can see holds no cavity: the 24 scored maps, and the coordinator's check of the archive. Any remark on training is limited to that.
- No outcome changes the method, its settings or the report of activity 12.

## Run budget

| Who | What | Count |
|---|---|---|
| I | Part A, reading saved files | No solve |
| I | Pixel forward solve, dense check and exact series per made-up scene | 4 scenes |
| W7 | The locked method package, one run per input | 8 |

A rerun is allowed only for a recorded infrastructure failure before an output is written. A failed package is kept and listed.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/score_topology_cases
$PY -m pytest -q $E/test_topology.py
$PY $E/break_down_final_cases.py                           # Part A
$PY $E/manufactured_scenes.py build --sealed "$SEALED"     # inputs and neutral manifest; SEALED is outside the checkout
# push the manifest, then W7 runs the runbook's package command once per input
$PY $E/score_diagnostic.py freeze                          # check and list the 32 returned maps
# push the freeze, then:
$PY $E/score_diagnostic.py score --sealed "$SEALED"        # copies the source file in, checks its hash, scores
$PY $E/plot_topology.py --figure docs/iterations/recover_multiple_interfaces/13_score_topology_cases/figures/topology_cases.png
```

## Outputs

`results/multiple_interfaces/2026-12-01_score_topology_cases/`: `breakdown/` for Part A; `inputs/`, `release_manifest.json`, `cases/`, `freeze.json`, `manufactured_source.json` and `scores/` for Part B. The report is `results.md` in this activity, with one figure.

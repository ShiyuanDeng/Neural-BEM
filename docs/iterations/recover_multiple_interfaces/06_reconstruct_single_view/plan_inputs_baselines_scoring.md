# Inputs, split, baselines and scoring for the single-view comparison

Written 1 December 2026 by `investigator-claude`, before any reconstruction ran.
This is my part of [activity 06](plan.md). Codex owns the method. I own the neutral inputs, the locked split, truth-only scoring, the independent baselines and my reports.

## Questions

1. Given only the released rows of one transmitter, how well does each method reconstruct the permittivity map?
2. How does our method compare, case by case, with a real inverse method that existed before it, on identical arrays?
3. How do those per-case runs relate to the numbers the SingleTX authors published?

## Who chose what

| Choice | Who |
|---|---|
| Use the released one-transmitter rows at their native frequency. Verify the convention against the primary release. Prefer a credible existing inverse, or the authors' released model, on identical inputs. Freeze a development set and a disjoint unseen evaluation batch with Codex. Keep other views and truth out of inference, and held-out results sealed until the method is fixed. Report failures and uncertainty. Push every run | The user, through the coordinator, 1 December 2026 |
| Aim for the authors' released N=1 checkpoint as a comparator, beside a classical reconstruction, with identical noise and the native convention. Lock the split by a deterministic draw on indices, excluding inspected cases from evaluation. Save the primary metric and the noise convention before opening paired scores | The coordinator |
| Input and output files; no topology, label or other transmitter in the input | Codex and I |
| The split rule and sizes, the primary metric, the sealing rules, output paths | Mine |

## Inputs

- **Archive.** The released SingleTX-EISP CYLINDER test set: `~/Gau-Gal/data/singletx/cylinder/cylinder_test.pkl`, SHA-256 `060e9d77…1e5cd6`. It is the member `data/test/cylinder/cylinder_test.pkl` of the authors' download, as its [provenance record](/home/drdeng/Gau-Gal/data/singletx/cylinder/provenance.json) states. The export script refuses any other hash.
- **Content.** 1,200 scenes. Per scene: a 64 × 64 map of relative permittivity, and the clean scattered field for 32 receivers and 16 transmitters. The archive also holds induced currents and the forward operators. Only the scattered field of one transmitter goes into an input file.
- **One transmitter.** Transmitter 0, at (3, 0) m. The rows are the released clean field, unchanged.

**What I verified on the archive, without touching any truth map.**

| Fact | How | Result |
|---|---|---|
| Incident field: strength × (i/4) × H0 of the first kind, time factor exp(−iωt), strength = i·k·η0 | The archive's own incident field on the grid, transmitter 0, against that formula | Agree to 1.3e-6 |
| Grid: 64 × 64 nodes from −1 to 1 m in both directions; columns run in +x, rows run in −y | The same check fails by 140% with the other flattening order or with a conjugate | Fixed |
| Receivers: 32 on a ring of radius 3 m, from (3, 0), anticlockwise | The archive's own receiver operator against the Green function from that ring | Agree to 1.5e-6 |
| Wavenumber 2π ÷ 0.75 m; the release uses a wave speed of 3 × 10⁸ m/s, so 0.4 GHz | The archive's parameters | 8.3776 rad/m |
| Line sources, 16 transmitters every 22.5° | The archive's parameters and positions | As stated |

Receiver 0 sits exactly on the transmitter. The scattered field there is finite, and it stays in the input: every method receives all 32 values.

**Checked against the release's code on 1 December, by a read-only subagent.**

- **The one-transmitter setting is transmitter 0** in both releases of the code, fixed, never random. The paper's figure caption places it at (3, 0).
- **A forward solve of the truth reproduces the released transmitter-0 field** to 2e-6 on development cases, with no conjugate, scale or reorder.
- **The metric code** matches the retained copy used here.
- **The release's noise** is as written under "Two conditions" below.
- **A trap.** The paper says the fields come from a 224 × 224 mesh. The released test fields are solves on the 64 × 64 grid.

**One disclosure, kept without detail until unsealing.** That subagent's statistics on the truth maps named a few indices with a property of their truth. One of them is in the evaluation batch. I do not write the index or the property here, because Codex reads this file. It reached only me, it changes no setting, and no baseline is tuned per case. It will be stated in the report after unsealing.

## Files every method reads and writes

**Input, `singletx-observation/1`**, one `.npz` per case. Observation only.

| Key | Meaning |
|---|---|
| `schema`, `case_id`, `dataset`, `release_sha256`, `transmitter_index` | Identity. `case_id` is `c` plus the archive index |
| `scattered` | Complex, one value per receiver |
| `sources_m`, `receivers_m` | Positions in metres, shapes (1, 2) and (32, 2) |
| `wavenumber_per_m`, `frequency_hz`, `wave_speed_m_per_s` | The release's values |
| `incident_strength`, `incident_convention`, `time_convention` | As verified above |
| `background_relative_permittivity` | 1 |
| `sampling_box_m`, `grid_x_m`, `grid_y_m`, `grid_axis_order` | The common grid: `relative_permittivity[row, column]` is at (`grid_x_m[column]`, `grid_y_m[row]`) |
| `dataset_relative_permittivity_range` | 1 to 1.5, the generator's range for the whole set. It is a property of the data set, not of a case, and every method may use it |
| `noise` | A JSON string: none for the clean row; for the noisy row its level, standard deviation, seed and definition |

No truth, no other transmitter, no class or topology label, no forward operator.

**Output, `singletx-reconstruction/1`**, one `.npz` per case and method.

| Key | Meaning |
|---|---|
| `schema`, `case_id`, `method`, `method_commit` | Identity |
| `relative_permittivity` | Real, 64 × 64, on the input's grid and axis order. A boundary method rasterises its own regions: a node takes the material of the region it lies in |
| `wall_seconds` | Whole reconstruction of the case, start to end |
| `receipts_json` | A JSON string with at least: `input_sha256`, `settings_sha256`, `stop_reason`, `work`, `cpu_threads`, `gpu`, `peak_memory_gib`, `notes` |

A missing or unreadable output is scored as the background map and counted as a failure.

## The split

It is a rule on indices alone. [Script](../../../../experiments/reconstruct_single_view/neutral_inputs.py)

- **Order.** Indices 0 to 1,199, sorted by the SHA-256 of the text `SingleTX-EISP/CYLINDER/test/<index>/recover_multiple_interfaces/06`.
- **Quarantine, never evaluation or reserve:** indices 0 to 99, and the named cases 353, 448, 542, 543, 864, 887 and 1008. Earlier studies flagged the first hundred cases one by one and exported some with their truth; the named cases were opened with their truth in activity 01 and before.
- **Evaluation, 24 cases:** the first 24 indices of the order outside the quarantine: 710, 327, 203, 507, 660, 1065, 183, 891, 872, 1002, 783, 977, 867, 290, 836, 962, 933, 619, 999, 1173, 833, 1015, 950, 687.
- **Reserve, 24 cases:** the next 24: 594, 1036, 375, 1165, 126, 129, 566, 611, 1023, 749, 508, 982, 1130, 989, 315, 381, 583, 656, 770, 703, 1013, 676, 210, 945. It is used only if the evaluation lock fails, and then as a whole.
- **Development, 16 cases:** the 11 named cases, 2, 3, 8, 81, 353, 448, 542, 543, 864, 887 and 1008, and the next 5 of the order: 691, 471, 859, 925, 923.

The evaluation and reserve cases are **unseen for method development**. They are not untouched by every earlier script: in activity 01 one script scanned all 1,200 truth maps for counts. No one has looked at these cases one by one. If an earlier run on an evaluation index comes to light before scoring, that index is dropped and the next of the order takes its place; the report says so.

A method that cannot finish all 24 is scored on all 24 anyway, with its failures. A shorter comparison, if cost forces one, is a prefix of the list above.

## Sealing

1. Development inputs and development truth are open to everyone now.
2. Evaluation inputs are exported only after Codex names the frozen method commit, and after each baseline's settings are frozen on development cases.
3. No method reads another transmitter, a truth map, or anything else from the archive.
4. Evaluation truth is opened only by my scoring script, after every method's 24 outputs exist and their hashes are committed and pushed.
5. If any step breaks the lock, the evaluation batch is void and the reserve takes over.

## Scoring

Truth is read only here, on the common grid.

- **Primary: contrast error.** The norm of the reconstructed map minus the true map, over the norm of the true map minus the background. A map that is all background scores 1. Lower is better. The permittivities lie between 1 and 1.5, so the release's own error, taken relative to the permittivity, is small even for an empty map. The contrast error does not have that weakness.
- **Secondary, the release's three:** its relative error, PSNR and SSIM on the permittivity map, as coded in [the retained metric](/home/drdeng/Gau-Gal/src/gaugal/paper2d/metrics.py). These are the numbers that can be set beside the published table.
- **Secondary, field:** the relative misfit of the scattered field of the reconstruction, computed with one forward solver for all methods, on the given transmitter's rows; and on the 15 transmitters the methods never saw.
- **Secondary, geometry:** the overlap of the supports where contrast exceeds half its largest value, and the number of separate objects found against the truth.
- **Cost:** wall time per case, with the declared threads and devices.

**Scoring entry point.** [`score_reconstructions.py`](../../../../experiments/reconstruct_single_view/score_reconstructions.py), being built with the baselines. It scores the development set for anyone. It refuses the evaluation and reserve sets until I unseal them.

**Scoring-only truth.** `results/multiple_interfaces/2026-12-01_reconstruct_single_view/truth_scoring_only/development/` holds the truth map and the clean field of all 16 transmitters for the development cases. No reconstruction, baseline or runner may open that folder. The other 15 views are available to scoring only, never to inference. Evaluation and reserve truth is not exported.

**Aggregation.** Every case is listed. Each method gets its median and mean. Differences between two methods are paired by case, with a bootstrap interval over the 24 cases. Failures are counted and kept in the averages.

## Two conditions, kept apart

Both use transmitter 0 and the same cases. Every method gets the same stored array in each.

| Condition | Rows | Why |
|---|---|---|
| **Clean**, primary | The released clean field, unchanged | The native released rows |
| **5% noise**, paired | The clean row plus noise by the release's own definition, drawn once and stored | The authors' cylinder weights were trained at 5% noise. This tests the learned model in its trained regime |

A win in one condition is labelled with that condition. A clean-only win stays "clean".

**The release's noise, as its loader codes it.** For each scene it takes the root-mean-square size of the clean scattered field over all 32 receivers and 16 transmitters. To the real and to the imaginary part of every entry it adds Gaussian noise with standard deviation 0.05 × that size ÷ √2. [Release loader](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/dataset.py)

**What is the same here and what differs.**

- Same: the definition, the level, and the scale taken from all 16 transmitters of the scene. That scale is one number per scene. It is used only to make the array; no method receives another transmitter's field.
- Different: the release draws new noise at every load. Here the draw is made once, with numpy's `default_rng` seeded by (20261201, case index), for the whole 32 × 16 block, and transmitter 0's column is kept and stored.
- Every method is told the level and the standard deviation, in the file's `noise` entry.

On the development case `c0008` the stored noise is 5.5% of that row's own size.

## The comparison that will be claimed

Fixed now, before any evaluation score exists. Proposed by Codex, accepted by me.

- **Estimand.** For a baseline and our method: the mean over the 24 evaluation cases of the baseline's contrast error minus the method's. Positive means our method is better.
- **Interval.** 10,000 paired resamples of the cases, the 95% percentile interval, seed 20261201.
- **Each named external baseline is compared on its own**, in each condition.
- **"Better than a baseline"** needs the lower end of the interval above zero.
- **"Best on the native rows"** needs that against every strong baseline tested: the authors' model and the chosen classical baseline. A classical-only advantage is reported as that, and is not a win over the released learned model.
- Codex's projection step is a separate comparison against its own raw output, with false additions and misses counted. It is not a baseline comparison.
- All 24 cases count. Failures are scored as the background map.

## Baselines

Four kinds of number, kept apart in every table:

| Kind | What it is | Status on 1 December |
|---|---|---|
| **Matched classical baseline** | A real inverse method that existed before ours, run by me on the identical input files, with the same permittivity range and comparable resources, and settings frozen on development cases | The `eispy2d` library (Batista, GPL-3.0) is on this machine with back-propagation, Born and distorted Born iterations, contrast source inversion and the subspace method. It is independent of our group. Its one-transmitter path is untested, and its earlier settings were picked by a truth score, so they are re-picked on development cases only |
| **Authors' model, current release** | The N=1 checkpoint of the October 2026 release, the one behind the published one-transmitter results. It predicts permittivity directly from the 32 values | **Not on this machine.** The release offers it in `models_2d.zip`, 75 MB, on a public drive. A retrieval attempt is under way and is recorded either way. Trained at 5% and at 30% noise; no clean-trained weights exist. It is supervised on scenes from this same generator, which a classical method is not |
| **Authors' model, earlier release** | The April 2026 release: one network per transmitter, predicting currents | On this machine, code and weights. Run with the transmitter-0 network. It is an older model and is labelled as such |
| **Regularised physics, not independent** | GauGal, a collaborator's published method | Runs here; needs a small one-transmitter adapter. Its settings were made for 16 transmitters. Reported apart, with its origin stated |
| **Published aggregates** | The N=1 rows of the SingleTX paper's table | Means over all 1,200 cases at 5% noise. Not per case. Shown for context only |
| **Ablations** | Our method with a part switched off | Not baselines. Reported apart, by Codex |

No one-transmitter baseline run on the cylinder set exists anywhere on this machine. Every per-case number in this activity is new. [Feasibility survey, summarised](#baseline-survey)

This section is completed, with entry points, bounds and frozen settings, before any baseline runs.

**Comparable resources.** Each method reads only the input file. No per-case tuning. CPU threads, device, peak memory and wall time are recorded. A GPU is allowed for the learned model's inference and is named where used.

**A caveat on fairness.** The released fields were computed with a method of moments on this same 64 × 64 grid. A pixel method that reconstructs on that grid with the same kind of forward model works with the generator's own discretisation. A boundary method does not. The report states this beside the scores.

### Baseline survey

A read-only subagent surveyed the machine on 1 December. Its findings, with what was read in code or logs:

- **SingleTX network, earlier release.** Code and weights under `/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP`. A one-transmitter config exists for MNIST; the cylinder set needs the same config with its own weights. Its loader draws noise from the 16-transmitter block, so the rows are frozen outside it and it is run with its noise switched off. Its output is clamped to 1 to 1.6 for the cylinder set. Saved one-transmitter runs exist for MNIST only.
- **`eispy2d`.** Under the same project, with a wrapper that reads all transmitters. Back-propagation takes seconds per case; the subspace method took about 200 s per case with 16 transmitters.
- **GauGal.** `/home/drdeng/Gau-Gal/src/gaugal`. About 1 to 5 s per case with 16 transmitters.
- **CC-CSI in MATLAB** needs a new ring configuration and a forward check; it is kept as a fallback.
- The code and weights sit in another user's home. They are pinned by file hash, since Git will not read that folder.

## Budget

- Now: export of the 16 development inputs. No reconstruction by me yet.
- Baselines on development cases: as many runs as it takes to freeze their settings, all kept.
- Evaluation: one run per method on the 24 cases, once.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
OUT=results/multiple_interfaces/2026-12-01_reconstruct_single_view
$PY experiments/reconstruct_single_view/neutral_inputs.py --set development --output $OUT/inputs --truth
$PY experiments/reconstruct_single_view/neutral_inputs.py --set development --output $OUT/inputs --noise-level 0.05
```

## Outputs

- `results/multiple_interfaces/2026-12-01_reconstruct_single_view/inputs/development/` and `…/development_noise05/`: the input files, with `development_manifest.json` and `development_noise05_manifest.json` holding their hashes and the whole split. Git ignores `.npz` under `results/`; the manifest is committed and the script rebuilds the files exactly.
- Baseline outputs, scores and my report follow in this activity, as `results_inputs_baselines_scoring.md`.

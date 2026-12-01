# Lock and export the 24 fresh development cases

On 1 December 2026 investigator-codex assigned the independent custodian the activity 09 draw and export. The user chose the next 24 cases in the activity 06 hash order, with every earlier split, quarantine and individually documented case excluded. Independent scoring starts after the prediction freeze. [Study plan](plan.md) · [Original split and input contract](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md)

## Draw and historical exclusions

Start with zero-based indices 0 through 1199. Remove the union of the original 16 development, 24 evaluation and 24 reserve indices and the original quarantine. The quarantine includes the first hundred cases and the named cases from activity 06. These exclusions cover 160 distinct indices. Use the committed original split function. [Original generator](../../../../experiments/reconstruct_single_view/neutral_inputs.py)

I checked the organised Git history and activity 01–08 case references, the legacy GGB-002 run paths, Gau-Gal's cylinder pilot and test settings, and the existing Gaussian-scattering cylinder run paths and per-sample identifiers. The first-hundred inventory and the original development exports are already covered by the activity 06 exclusions. [Dataset history](../01_design_pipeline_extensions/dataset.md) · [Gau-Gal selection code](/home/drdeng/Gau-Gal/comparisons/prepare_cylinder.py)

I also checked the archived November 30 and December 1 inspection scripts and their recorded example lists. I extracted indices from the historical output, merged them, then removed the entire original exclusion set before reporting any IDs. Eight additional exclusions remain: 328, 715, 921, 1062, 1072, 1120, 1164, 1178. Historical whole-population summaries count as prior aggregate exposure. This check covers retained records and cannot establish what people inspected without recording it.

The two retained inspection logs have SHA-256 `71668b38cd068c6ad6a0cd26fec4b54737ab0c285c2bdcebbe13400824776aba` and `9e4539080ed6f4e33d22d6d0faff04aa2eee22b1e7b7a01405785ce9e00bc01b`. The public exclusion list carries case IDs only. The original sealed splits are covered wholesale.

Rank the 1,032 remaining indices by the SHA-256 of the ASCII string `SingleTX-EISP/CYLINDER/test/{index}/recover_multiple_interfaces/06` with the decimal index substituted. Take the first 24. Publish the ordered IDs, their individual rank hashes and the exclusion rule before any fresh archive access. [Draw artifact](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/draw.json)

## Export and checks

Budget one export of 48 neutral observations and 24 separate scorer files. Use the activity 06 geometry, TX0 receiver order, noise routine and observation writer. The noise draw uses seed pair (20261201, original index). The scorer receives the original five NPZ fields with the 64 × 64 permittivity map and clean 32 × 16 field. Keep the public manifests to identifiers, schema, settings and digests. Read the required scene rows for the 24 locked indices only.

Success requires two conditions covering the exact ordered draw, one observation per ID per condition, one scoring-only file per ID, and verified file digests. Publish each set with its manifest and send the paths to investigator-codex and the independent scorer. The custodian performs zero reconstructions.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -B -m experiments.reconstruct_single_view.fresh_development_inputs draw
# Commit and push the plan, script and draw before export.
$PY -B -m experiments.reconstruct_single_view.fresh_development_inputs export
```

All artifacts live under `results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/`. Use `fresh_development/` and `fresh_development_noise05/` for observations, with `<condition>_manifest.json` beside the two directories. Keep the scorer files under `truth_scoring_only/fresh_development/` and their `fresh_development_manifest.json` under `truth_scoring_only/`. Each case filename is `<case_id>.npz`.

# Run October or classical BIM on one neutral observation

On 1 December 2026 the coordinator assigned one CLI for the two frozen activity 07 comparators. The bounded check uses original clean development case `c0002` once per method. Compare each 64 × 64 relative-permittivity array to its saved prediction, including dtype, map bytes and maximum absolute difference. Record both file hashes, source and asset hashes, work, CPU time basis and peak RSS. [October freeze](../07_compare_budgeted_endpoints/results_october_development.md) · [Classical freeze](../07_compare_budgeted_endpoints/results_classical_development.md)

## Command for Claude

Run from the repository root. Set `OBS` to a single `singletx-observation/1` NPZ and `INPUT_SHA` to its expected SHA-256. Each command takes a new output filename. The CLI uses the same command for clean and stored 5% noise.

```bash
CLI=experiments/single_view_development_baselines/neutral_comparators.py
python3 "$CLI" --method october --input "$OBS" --input-sha256 "$INPUT_SHA" --output "$OUT/october.npz"
python3 "$CLI" --method bim     --input "$OBS" --input-sha256 "$INPUT_SHA" --output "$OUT/bim.npz"
```

Each call selects the method's original CPU interpreter and one numerical thread. It validates the observation's schema, acquisition and field layout directly. The case ID and noise level come from the input. Each output uses `singletx-reconstruction/1` and embeds a JSON receipt in `receipts_json`. Omitting the optional expected digest still records the actual input digest.

For the parity run, set `OBS=results/multiple_interfaces/2026-12-01_reconstruct_single_view/inputs/development/c0002.npz`, `INPUT_SHA=a78c33478d3551f0afcd693623783020047ebf8d0a6f1b4e258015b66ba87417` and `OUT=results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/neutral_comparator_parity`. The numerical comparison uses the original October and BIM prediction files only.

## Parity and compute

Both methods reproduced every byte of their saved permittivity arrays. Their embedded input digest, frozen settings digest, method commit, stop reason and work also matched. A separate schema check passed synthetic clean and 5% observations with an anonymous case ID and preserved the supplied complex field. Reordered receivers, a second field column and an unexpected key were rejected before inference. [Parity receipt and exact invocations](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/neutral_comparator_parity/parity.json)

| Method | Map dtype | Differing pixels / 4,096 | Max absolute difference | Case wall time | Inference time | Peak RSS |
|---|---|---:|---:|---:|---:|---:|
| October | float32 | 0 | 0 | 0.760 s | 0.150 s | 0.452 GiB |
| BIM | float64 | 0 | 0 | 0.670 s | 0.109 s | 0.223 GiB |

Times are elapsed seconds for one case on one CPU thread. Case wall time includes numerical imports, source and asset checks, setup and inference. October inference includes feature preparation and one network pass over 4,096 pixels. BIM inference includes construction and checking of the native operators, ten Born updates and 62 GMRES inner iterations. Each original result file and each new result file has its own digest because their receipts record different timings.

## Frozen sources and assets

- **October.** The CLI calls the unchanged activity 07 October model loader and prediction routine. It verifies the source receipt, checkpoint and original combined settings hash. The released direct-permittivity model uses TX0, all 32 complex samples, 40 coordinate features and its original linear output. The pinned `up2you` runtime uses Python 3.10.8, NumPy 1.26.4 and PyTorch 2.4.1+cu118 on CPU. [Release receipt](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/retrieval.json)
- **BIM.** The CLI checks the original settings file, local adapter and MoM code plus the external eispy2d source hashes. It calls the frozen `BornAdapter`, `Forward`, `BornIterativeMethod` and cutoff-0.05 least-squares solver. Every call compares the constructed offset kernel and TX0 incident field to the verified scene-independent operator asset. The receipt also hashes the receiver matrix. The pinned runtime uses Python 3.11.15, NumPy 2.4.6 and SciPy 1.17.1. [Classical settings](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/settings.json) · [Operator evidence](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/operator_check.json)
- **Input binding.** Both entry points verify the same 17 shared acquisition fields, including release identity, grid, source, receiver order, units and time convention, against SHA-256 `1ac7fb29022193f14fa3be40aeb4367034610938e6cfd0bacaf1441893d3d292`. The complete input file and output map receive separate SHA-256 digests. [Neutral CLI](../../../../experiments/single_view_development_baselines/neutral_comparators.py)

# April TX0 dependency for the prior-assisted reconstruction

All 48 fresh April predictions completed on the first attempt. The activity 09 correction runner read all 48 through its verified-cache interface and recovered each frozen image hash and original cost. Together with the 32 reused predictions, this supplies 80 constituent maps. The April worker read only neutral observations, scene-independent operators, model artifacts and reconstruction receipts.

## Fresh cohort

On 1 December 2026 inference began after the coordinator's method-ready signal and publication of both original suite freezes, clean `a71527aae` and noisy `031a8f9eb`. Both fresh conditions use method reference `319babd71d90cdcf218fec8d8a87ba9bfb8e110d`. I verified the independent draw and both published input manifests against the working bytes before inference. All 48 cases used the original April settings and activity 09 wrapper. Each NPZ and receipt was committed and pushed by case. [Draw](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/draw.json) · [Clean inputs](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/fresh_development_manifest.json) · [5% inputs](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/fresh_development_noise05_manifest.json)

| Condition | Complete | Mean case wall (s) | Median case wall (s) | Mean setup (s) | Mean cold start to image (s) | Max process RSS (GiB) |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 24/24 | 0.1084 | 0.1081 | 0.0620 | 0.6689 | 0.6342 |
| Stored 5% | 24/24 | 0.1076 | 0.1079 | 0.0621 | 0.6692 | 0.6340 |

Use these files with the correction CLI's `--april-freeze` and `--april-freeze-sha256` arguments. The observed times and memory for every case are in the manifests alongside its observation, native image and prediction file digests.

| Condition | Manifest | SHA-256 | Commit on organised |
|---|---|---|---|
| Clean | [24-case manifest](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/april/fresh/clean/manifest.json) | `100a2931eb6b811ab48aa106e74046ac904927f7f9206a3b18f25c8e285512f6` | `293920e03` |
| Stored 5% | [24-case manifest](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/april/fresh/noise05/manifest.json) | `f2de3af2a0ceb2c50684d2da7823a22cb84b6a42a472c3af8dc5fadeb7c53926` | `9feba3614` |

## Original cohort and direct interface

On 1 December 2026 the wrapper verified all 32 activity 07 predictions against the frozen case IDs, input and output bytes, method and settings pins, and map hashes. Each original case keeps its released [1, 1.6] clamp and recorded cost. The correction arms share the same native map. Both original per-condition manifests remain directly consumable by the p6 runner. [Original cache index](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/april/original_manifest.json) · [Original costs and runs](../07_compare_budgeted_endpoints/results_april_development.md)

The new wrapper in commit `9155ee2aed4100a1aa08b30f48705472857879e2` has SHA-256 `9fe82187332e844b568f7c605478fd0981b342e1f0e45417b973bd7f45f20c81`. It reuses the unchanged April model, coordinate features, current prediction, dense operator and current-to-permittivity conversion. The geometry-only function reads the unscaled displacement kernel and TX0 incident vector without loading PyTorch. Receiver propagation for replay belongs to the common correction solver. [Adapter](../../../../experiments/single_view_development_baselines/april_prior.py) · [Dependency manifest](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/april/dependencies.json)

The verified cache requires independent SHA-256 digests for the observation and prediction. It reads the original image cost from the native NPZ, checks its source and settings, and distinguishes old maps through the byte-pinned activity 07 manifests. Fresh maps carry the wrapper commit and source digest as well. On a manufactured signal, direct prediction and cache recovery agreed byte for byte. Deliberately wrong observation and prediction hashes were rejected. The manufactured check took 0.1070 s including 0.0608 s of model/operator setup, or 0.6865 s from wrapper startup through image creation.

## Training and cost interpretation

The release config names a cylinder training file with 10,000 in its filename. It specifies 300 epochs, current/permittivity supervision, a physics loss and 5% training noise. The April README lists training data and training code as pending release. The local artifacts establish the inference checkpoint and configured recipe. Realized training cost, the training case list and exact train/test overlap remain unknown. The correction study used the existing checkpoint without further training. [Release config](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/config/cylinder_noise05_N16.yaml) · [Release README](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/README.md)

Case wall time includes weight verification/loading, static operator expansion, input reading and model prediction. The process-start clock additionally covers Python module startup, wrapper verification and PyTorch import before inference. Both clocks stop when the image is ready. File serialization and publishing have their own overhead. Cache lookups retain the actual original cost. Training compute is excluded. Every direct case uses one CPU thread and one network pass at 4,096 nodes followed by one dense complex matrix-vector product. [Run plan and command](plan_april.md)

## Portable assets for the finalist

The authors' 9 April 2026 commit `52b3ba739324edf39a1dbbd0a6ce06a51ef5dfa4` links `model.zip`. Its ZIP index identifies `model/cylinder_noise05/cylinder_noise05_0.pth` at 1,963,655 bytes with CRC32 `b9c7b554`, both matching the local checkpoint. Its local SHA-256 is `5f6d7adf1dd72a6fbf3349ffeacd69d063a8e2cb4c11ce747e13adfe11ab8d46`. The April release provides no per-checkpoint SHA-256 in its Git tree or that ZIP index. All five pinned Python/config files match the April Git blobs byte for byte. A release root needs those five files and that checkpoint at the relative paths in the settings. The compact operator remains a separate repository asset. The October release uses `runs/2d_noise05_N1/last.pt` for direct permittivity prediction. [Authors' April README](https://github.com/gomenei/SingleTX-EISP/blob/52b3ba739324edf39a1dbbd0a6ce06a51ef5dfa4/README.md#pre-trained-model-setup) · [April model.zip](https://drive.google.com/file/d/1m_76tn2uw8Sd8NZvGURp4lBDpLoMtdk0/view) · [Exact required paths and hashes](../../../../experiments/single_view_development_baselines/april_settings.json) · [October release record](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/retrieval.json)

On a manufactured neutral observation, the frozen wrapper, default portable loader and a temporary copy of the six assets produced byte-identical float32 images. The portable loader rejected a one-byte change in the copied checkpoint. The activity 09 method tree retained SHA-256 `8b657843a908ac25ba9eec17792e024cc809b4b42c7e12522b12867c1573ff59`. The portable function records the actual release path, source and asset hashes, setup and prediction times, work and process peak memory in the returned receipt. [Portable April API](../../../../experiments/single_view_development_baselines/portable_april.py)

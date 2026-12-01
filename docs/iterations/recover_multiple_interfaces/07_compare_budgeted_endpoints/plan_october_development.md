# Run the October SingleTX model on the development observations

Frozen 1 December 2026 before inference. The user assigned the October checkpoint and its development predictions to this worker, confirmed reuse of the local cache, and kept scoring with the independent development scorer. [Activity 06 input contract](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md) · [Activity 07 comparison](plan.md)

## Question and comparison

Can the authors' released single-transmitter CYLINDER model predict a permittivity map for every stored development observation? The maps allow paired scoring against the activity 07 methods, separately on clean and stored 5% inputs. April's per-transmitter current-prediction network is a separate comparator.

## Model and inputs

Use the 3 October 2026 checkout at `772d6eb81269353d7396c85fefa8c0a6d5091477`. The authors' cylinder recipe selects `runs/2d_noise05_N1/last.pt`, trained jointly on CYLINDER and MNIST at 5% noise. The model package SHA-256 is `6da112893aca4b71bbefc24eafd626efe3a726fe28494b3c904d1cf15b8c1cef`. The packaged checkpoint and extracted file must both match the authors' manifest entry `ddee4482f057e9cf41ea6c17fd171915b7e02413a2aacc5d7c69645d181e96c5`. [Official recipe](https://github.com/gomenei/SingleTX-EISP/blob/772d6eb81269353d7396c85fefa8c0a6d5091477/config/cylinder_noise05_N1.yaml) · [Official model package](https://drive.google.com/file/d/1b6QHOsn7EUg-X01pTMkEX0brAg5ztIcG/view)

Use the 16 case IDs and file hashes from each activity 06 development manifest. The two sets cover cases 2, 3, 8, 81, 353, 448, 542, 543, 864, 887, 1008, 691, 471, 859, 925 and 923. Read only the observation files in those sets. The frozen files contain transmitter 0 at (3, 0) m, all 32 receivers in acquisition order, and the release's 0.4 GHz rows.

Pass 32 real parts followed by 32 imaginary parts, cast to float32 with measurement scale 1. Query the input's x/y grid in metres and column-major order. Use the official ten-level coordinate encoding, evaluation-mode model with strict weight loading, and official prediction routine. Restore the output in column-major order, with rows running toward decreasing y. The checkpoint emits relative permittivity with a linear output and no clipping. Inference uses only measurements and coordinates.

## Settings, budget and checks

Use the identical 5%-trained checkpoint for both conditions. Consume the noise already stored in each file and disable additional noise. Run one CPU thread, one observation per call, 4,096 pixels per observation and one forward pass per map. Seed 42. Retain the checkpoint's point-chunk limit of 131,072. Record elapsed time from reading the case through producing its map, plus shared setup time separately and process peak RSS.

Budget two cohort runs of 16 maps each. Success requires 32 finite, real 64 × 64 maps with matching input hashes, one settings hash, and output hashes. Preserve any failure by case and condition. All 16 cases in each condition go to the independent scorer. Accuracy comparisons require its truth-only scoring pass.

## Commands and evidence

Run from the repository root after committing the adapter. The October release requires Python 3.10 or later. Use the local `up2you` interpreter and the existing external release cache.

```bash
PY=/home/drdeng/miniconda3/envs/up2you/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
$PY -B experiments/single_view_development_baselines/october.py development
$PY -B experiments/single_view_development_baselines/october.py development_noise05
```

Inputs are under `results/multiple_interfaces/2026-12-01_reconstruct_single_view/inputs/`. Keep the retrieval receipt, per-condition run manifests and `<condition>/<case>.npz` maps in [the October results directory](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/). Publish each cohort under `/tmp/singletx06_publish_codex.lock` and report in `results_october_development.md` here.

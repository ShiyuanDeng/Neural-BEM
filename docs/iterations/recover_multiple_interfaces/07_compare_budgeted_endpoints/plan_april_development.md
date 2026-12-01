# Test the April SingleTX current model on the development pairs

Written 1 December 2026 before running the April network. The coordinator requested the earlier released cylinder model for transmitter 0, using the 16 clean and 16 paired 5% observations from [activity 06](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md). The independent scorer in w7:p2 owns all image and field scoring. The [activity 07 plan](plan.md) defines the competing method.

## Question and comparison

How accurately does the authors' April current network recover the permittivity from the same 32 complex receiver values? Compare each condition separately on the same 16 cases. Report the mean and median contrast error, available paired differences and failures from the independent scorer. These cases support a development comparison only.

## Frozen choices

- The user chose local April code and weights only. The checkout on this machine spells the project `Gussian-scattering`. Its cylinder 5% config selects a separate checkpoint for each transmitter. Use only `model/cylinder_noise05/cylinder_noise05_0.pth`, SHA-256 `5f6d7adf1dd72a6fbf3349ffeacd69d063a8e2cb4c11ce747e13adfe11ab8d46`, for both conditions. Apply the original evaluation mode, output scale 0.01 and permittivity clamp [1, 1.6].
- Input case IDs and file hashes come from the two existing development manifests. Concatenate real then imaginary receiver values as float32, keep receiver 0, apply the release's ten-level position encoding to the native grid in column-major order, predict one complex current at each of 4,096 nodes and use the released current-to-permittivity conversion. Reshape its column-major output to the scored row–column grid.
- The inference process can read one development observation and scene-independent geometry only. Use a separate static operator asset if available, otherwise recreate it from acquisition geometry and check the physical constants, diagonal, ordering and scale against independent scene-free evidence. Record how closely the operators match. The release test loader opens a mixed archive, so use the inference functions directly.
- CPU, one Torch and BLAS thread, batch size one. Record case wall time from observation read through image creation, one-time setup, total elapsed time and process peak resident memory. Pin the inference sources, model config, byte hashes of operators, settings and observations. Apply the same settings to every case with the frozen noise already present.

## Runs and files

Budget is one run of each of the 32 case–condition pairs. Keep and publish any failed attempt before a corrected run. Success requires 16 finite maps per condition with verifiable input and settings hashes, followed by scoring of all cases under activity 06's failure rule. Use no evaluation or reserve files.

Run a fresh process for each case and condition with the EMNerf interpreter from the repository root. The example shows the first pair. The runner and any operator preparation live under `experiments/single_view_development_baselines/april*`.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY experiments/single_view_development_baselines/april_run.py development c0002
$PY experiments/single_view_development_baselines/april_run.py development_noise05 c0002
```

Store reconstruction NPZs by case under `results/multiple_interfaces/2026-12-01_single_view_development_baselines/april/{development,development_noise05}/`. Include each file's SHA-256 in the handed-off evidence. Stage and publish only owned paths under `/tmp/singletx06_publish_codex.lock`. Record the outcome in [the April development report](results_april_development.md).

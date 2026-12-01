# April SingleTX current model on the development pairs

The April model had the lowest mean contrast error among the methods scored on these 16 development cases, 0.3931 clean and 0.3920 at 5% noise. Its paired differences against activity 07's raw and projected methods varied by case. All four 95% intervals crossed zero. All 32 inferences completed. [Independent paired scores](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/summary.json)

## Independent development comparison

The scorer in w7:p2 verified the frozen maps and their input hashes before opening the development scoring export. Each cell below uses the same 16 transmitter-0 observations within its condition. Lower contrast error is better. [Every case](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/per_case.csv)

| Condition | April mean | April median | October mean | Classical Born iterative mean | Activity 07 raw mean | Activity 07 projected mean |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 0.3931 | 0.3904 | 0.4882 | 0.6703 | 0.4627 | 0.4650 |
| Stored 5% | 0.3920 | 0.3835 | 0.4945 | 0.6791 | 0.4488 | 0.4809 |

Differences below are April error minus the corresponding activity 07 error. A negative difference favors April. The independent scorer used 10,000 paired bootstrap draws at seed 20261201. On the 5% observations, the raw method had lower error in nine cases and April had lower mean error over the cohort. The development set includes deliberately selected scenes. [Paired case differences](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/paired_per_case.csv)

| Condition | April minus raw, mean [95% interval] | April lower than raw | April minus projected, mean [95% interval] | April lower than projected |
|---|---:|---:|---:|---:|
| Clean | −0.070 [−0.282, 0.133] | 9/16 | −0.072 [−0.286, 0.133] | 9/16 |
| Stored 5% | −0.057 [−0.248, 0.116] | 7/16 | −0.089 [−0.287, 0.095] | 8/16 |

April's mean error on the 15 unused transmitters was 0.1742 clean and 0.1739 noisy. The raw method scored 0.2261 and 0.2223 there. On the measured row, the raw method had slightly lower mean error in both conditions. The release-style RRMSE, PSNR and SSIM means for April were 0.03092, 33.10 dB and 0.9237 clean, and 0.03053, 33.10 dB and 0.9248 noisy. [April score receipts](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/april.json)

## Model and input

The [plan](plan_april_development.md) fixes the earlier cylinder model and the 16 paired development cases. The October release predicts permittivity directly. This run uses the April transmitter-0 current network trained at 5% noise for both conditions.

The checkpoint in the local release is `model/cylinder_noise05/cylinder_noise05_0.pth`, 1,963,655 bytes, SHA-256 `5f6d7adf1dd72a6fbf3349ffeacd69d063a8e2cb4c11ce747e13adfe11ab8d46`. It strictly loads the release's 488,450-parameter NeRF. The release README describes one checkpoint per transmitter. The cylinder config specifies eight layers, width 256, no skip connections, batch normalization and a two-output tanh scaled by 0.01. The local directory has no April Git metadata or publisher-signed weight digest. The hashes identify the installed files. [Source and weight pins](../../../../experiments/single_view_development_baselines/april_settings.json) · [Installed release README](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/README.md)

Each map uses one frozen transmitter-0 observation from activity 06. All 32 real parts precede all 32 imaginary parts. The field is unscaled and cast to float32. For each of the 4,096 nodes, the release appends 40 sine/cosine coordinate features in metres. The network predicts the real and imaginary parts of the induced current. The original current-to-permittivity routine uses the incident and current-generated fields, then clamps to [1, 1.6]. Reshaping in column-major order restores the input's x-increasing columns and y-decreasing rows. [Runner](../../../../experiments/single_view_development_baselines/april_run.py)

The adapter invokes the original model and four named inference routines from hash-checked source files. Zero-filled placeholders supply the unused label shape to the release's feature-building helper. The only case-dependent values passed to the network are the given transmitter's 32 complex observations. Both conditions keep the noise already stored in the NPZ. The release normally draws fresh noise during loading. [Input and noise convention](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md)

## Scene-independent operators

The independent geometry worker reconstructed the incident vector for TX0 and the unscaled 127 × 127 displacement kernel from the neutral acquisition geometry. The off-diagonal entries use the outgoing two-dimensional Green function. The diagonal integrates an equal-area disk. The separate NPZ contains exactly those two arrays. Its SHA-256 is `03a9a6d29bd52f1434eac3d4e7af7ac8ba5a60024fcf51bee4decd6e52e2cfb9`. [Geometry asset](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/scene_free_geometry.npz) · [Construction](../../../../experiments/single_view_development_baselines/classical_geometry.py)

For inference the adapter casts both arrays to complex64 and expands Phi to 4,096 × 4,096 in column-major pixel order. The resulting dense matrix and incident vector have SHA-256 digests in the settings file. I checked the diagonal, the one-cell offset, two incident entries and 987 spread-out matrix entries against the source asset and its receipt. On an off-centre fabricated object, the independent worker's reconstructed operator reproduced the retained dense solver's incident vector exactly and its scattered field to 9.82e-8 relative error. This checks operator application and orientation. It does not establish bitwise equality to the operator in the original mixed archive. [Numerical check](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/operator_check.json) · [Prior validation against released fields](../../../../2D-MOM-ESI/README.md)

## Runs and cost

On 1 December 2026 all 32 reconstructions completed on the first attempt. Every case used the same settings, SHA-256 `f033f6f4b1f58b282d3e780f63bbfe41430934b8bf226d786389d605d2f8ae32`, and source commit `10f91d7f1efd15688b1bd0bba6ce7fb780125a4e`. Each map and receipt was committed and pushed separately. Commit `017813565` freezes both manifests. The freeze check verified each NPZ against its published bytes and each map against its receipt. [Clean outputs and hashes](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/april/development/manifest.json) · [Paired 5% outputs and hashes](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/april/development_noise05/manifest.json)

Each case ran in a fresh process on an Intel Core Ultra 9 285K, with one CPU thread, Python 3.9.25, PyTorch 2.8.0 and NumPy 2.0.2. Each image required one network pass at 4,096 pixels and one dense complex matrix-vector product. The case wall clock includes model loading, operator assembly, input reading and reconstruction. The process clock also covers numerical library imports. Git publication and file serialization fall outside both clocks. The release requirements list PyTorch 2.5.1 and NumPy 1.26.4.

| Condition | Complete | Mean case wall (s) | Median case wall (s) | Mean observation to image (s) | Mean process start to image (s) | Max process RSS (GiB) |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 16/16 | 0.1086 | 0.1066 | 0.0466 | 0.6721 | 0.6341 |
| Stored 5% | 16/16 | 0.1078 | 0.1072 | 0.0449 | 0.6693 | 0.6343 |

The original archive, evaluation and reserve data stayed closed throughout this assignment. Inference used the released model, its pinned inference routines, the geometry-only asset and the hashed development observation for that case. The learned model has a supervised cylinder prior. Its 64 × 64 current conversion uses the generator's grid, and its training noise matches the noisy condition. These details bound the interpretation of comparisons with an iterative inverse and of the clean condition.

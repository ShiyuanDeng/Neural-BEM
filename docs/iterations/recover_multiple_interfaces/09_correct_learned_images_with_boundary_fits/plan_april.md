# Supply the April transmitter-0 image to the correction study

Written 1 December 2026 before any fresh April prediction. The coordinator chose the activity 07 April checkpoint, the original 16 paired cases, and the independent fresh draw of 24 paired development cases. The [study plan](plan.md) defines the correction arms. This work supplies a single frozen learned estimate per case and condition.

## Data and settings

Reuse all 32 published original maps from commit `01781356526412648c10b699c4994107ad74efb9`. Check the neutral input hash, prediction bytes, embedded method and cost, settings, inference source, weights, static operator and map hash for each. Charge the original measured inference cost even when an arm reads a cached image. Keep the original images at their frozen paths.

Run 48 new predictions only after the independent custodian publishes the fresh draw and neutral exports and the coordinator sends the method-ready signal. Read a single observation at a time with all 32 TX0 receiver values, the stored noise and the verified acquisition geometry. Use the same CPU, one Torch and BLAS thread, 5%-trained cylinder checkpoint, float32 features and release clamp [1, 1.6] from [activity 07](../07_compare_budgeted_endpoints/results_april_development.md). The correction runner owns its [1, 1.5] clipped image. The original evaluation and reserve stay sealed. This worker reads no truth.

The release config specifies joint current/permittivity supervision with a physics loss, training noise 0.05, and a cylinder train-data filename naming 10,000 examples. The release README says its training data and training code were pending. The exact training membership, realized training compute and absence of train/test overlap cannot be independently verified from the local release. Every April-assisted comparison inherits this learned prior. [Release config](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/config/cylinder_noise05_N16.yaml) · [Release README](/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/README.md)

## Executable contract and checks

Use `/home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.single_view_development_baselines.april_prior --input CASE.npz --input-sha256 DIGEST --output PREDICTION.npz`. Each direct call writes one native reconstruction archive. Cache reads require the published observation and output digests. The same interface serves activity 07 maps and the fresh wrapper's maps. The separate compact geometry loader returns the unscaled kernel and TX0 incident vector in release pixel order.

Pin the wrapper, core runner, settings, local release sources, weight, compact geometry, expanded operators, numerical environment and original manifests. Record model/operator setup, observation-to-image time, cold process cost, one CPU thread, peak resident memory and actual work. Check the direct interface on a manufactured observation and compare its round trip through cache validation. Check rejection of mismatched input and output hashes. These checks require no benchmark inference.

## Evidence and budget

The dependency manifest and original cache index live under `results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/april/`. Fresh predictions live under `fresh/{clean,noise05}/cNNNN.npz`. Each condition's `manifest.json` binds the input manifest, wrapper, settings and all case output hashes. Verify every published NPZ before handing the manifests to p6 and the coordinator.

Budget one prediction per fresh case and condition, reused across all arms. Preserve each run or failure by path and publish under the shared lock. Success means 32 verified original caches and 48 fresh constituent receipts with all failures accounted for. The independent scorer owns accuracy comparisons. Record results in [the April report](results_april.md).

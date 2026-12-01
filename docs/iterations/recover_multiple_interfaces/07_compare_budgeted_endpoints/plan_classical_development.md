# Compare a classical iterative reconstruction on the 16 development cases

Written 1 December 2026 before running a baseline or scoring a map for this assignment.

The investigator assigned the 16 stored clean and 16 stored 5% observations, the pre-existing eispy2d inverse, independent scoring, and the activity 06 split. The investigator controls the v2 freeze. Only the development scorer opens the development truth export. The original archive stays closed.

## Fixed comparison

Use Costa Batista et al.'s installed eispy2d BornIterativeMethod with its LeastSquares spectral cutoff. I chose ten outer updates and a relative singular-value cutoff of 0.05 in both conditions. The single initial total field is the native incident field in homogeneous background. Every update uses all 32 receivers at transmitter 0. Stack real and imaginary parts to recover real contrast. Clip each linear estimate to the generator's shared interval [0, 0.5] before its forward solve. Save the tenth estimate, even when the data residual increases. These choices precede development truth scoring. No per-case choices or settings search.

Reconstruct the native 64 × 64 volume-integral operator from the stored grid, frequency, transmitter and receiver coordinates. Use the retained EISP pulse kernel, including its finite diagonal, and an FFT product with linear convolution. Use GMRES with relative tolerance 1e-9, zero absolute tolerance, restart 40 and up to 10 restart cycles. Fail a case if its forward solve fails. Check the operator order and scale on a fabricated off-centre object against the independent retained dense direct forward solver, then check true-map forward agreement inside scoring only. Publish native-order samples of the unscaled Phi and TX0 incident field.

## Decisions and budget

Budget one fabricated operator check and 32 iterative inversions, one numerical thread per case, CPU only. Record per-case source, settings and input digests, work, wall time and peak process memory. Keep any failed run with its details. Freeze source and settings before reconstruction. Publish each case under the shared lock.

Independently score the three frozen arms in each version and the iterative baseline. Include April outputs only once their owner publishes their freeze. The positive paired difference is comparator contrast error minus candidate error. Report all cases, arithmetic mean, median, 10,000 paired bootstrap draws at seed 20261201 and 95% percentile intervals, separately by condition. Compare v1 and v2 within arms, raw versus projected within versions, and each external baseline against each arm. Check all 12 preliminary clean entries on the first four cases. Compare primary and release metrics, support overlap and four-connected component counts, plus common-solver field errors on the given row and 15 unobserved transmitters. A failed map scores as homogeneous background and stays in the denominator. A discrepant freeze prevents scoring until resolved.

Success means matching input and image hashes, clear first-four parity, 16 paired entries per comparison, and reporting actual costs, signs and failures. These selected development cases describe this comparison only. Evaluation and reserve stay sealed.

## Commands and evidence

From the repository root use the commands below. The classical runner sets numerical thread limits before NumPy loads. Run each case in a fresh process. The scoring commands accept only the development freezes. For v2 supply the published freeze commit only after investigator-codex releases it.

```bash
D=experiments/single_view_development_baselines
PY=/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python
$PY "$D/classical.py" freeze
$PY "$D/classical.py" operators
$PY "$D/classical.py" run development c0002
# Repeat run for both conditions and all manifest cases, publishing each result.
/home/drdeng/miniconda3/envs/EMNerf/bin/python "$D/scoring.py" v1
/home/drdeng/miniconda3/envs/EMNerf/bin/python "$D/scoring.py" v2 --freeze-commit COMMIT
```

Inputs come from activity 06's inputs/development and inputs/development_noise05. Raw evidence goes under results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/ and scores/. The activity report is results_classical_development.md.

The investigator subsequently requested comparison against the official October checkpoint as well. Use its two published manifests under october/{development,development_noise05}/. The investigator released v2 clean at 9a99cdab0 and noisy at 3134a7ab3. The former contains both manifests.

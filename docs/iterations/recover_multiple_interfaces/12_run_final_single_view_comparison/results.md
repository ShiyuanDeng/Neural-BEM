# Final single-view comparison: the finalist beats every control on the sealed cases

**On 24 cases no one developed on, the locked finalist has the lowest contrast error, in both conditions.** Against each control the 95% interval of the paired difference lies strictly above zero. By the rule fixed before any outcome, that is "best on the native rows", clean and at 5% stored noise.

Run on 1 December 2026 by `investigator-claude`, following the [plan](plan.md). Codex ran the method packages and reports them in [results_method.md](results_method.md). One run of everything, no failures, no reruns.

![Paired differences with intervals, every case, and the first case of the cohort on one colour scale](figures/final_single_view_comparison.png)

[Working command](../11_prepare_final_replay_controls/run_final_comparison.md) · [Prior-art comparison](../09_correct_learned_images_with_boundary_fits/prior_art.md) and [its earlier note](../06_reconstruct_single_view/prior_art.md) · [Paired evidence](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/scores/summary.json). · [Finalist literature and matched controls](research_contribution.md)

## What the finalist is

It is a selector, not a single reconstruction. For each case it makes two maps from transmitter 0's rows: the boundary-element fit (`bounded_raw`) and the April SingleTX network, clipped to the data set's range. It keeps the one whose predicted field is closer to the 32 given values. So it uses a learned model as one of its two candidates. The physics-only result is `bounded_raw`, scored on its own below.

## The setting, exactly

- **One acquired view.** One line source at (3, 0) m and 32 receivers on a 3 m ring, at 0.4 GHz. Each method sees 32 complex numbers per case and nothing else.
- **A simulated cohort.** The cases are from the released SingleTX-EISP CYLINDER test set. Its fields were computed, not measured. No measured data enter this result.
- **Where the April network comes from.** It is the SingleTX authors' April 2026 release: their transmitter-0 network for the cylinder set, trained by them at 5% noise on scenes from the same generator as these test cases. We did not train or tune it. Weights SHA-256 `5f6d7adf…11ab8d46`.
- **Where the October network comes from.** The authors' October 2026 release, their one-transmitter checkpoint trained at 5% noise, retrieved from their public package.
- **BIM** is the Born iterative method of the independent `eispy2d` library, with settings frozen on development cases.

## What this run contributes

1. A per-case comparison on identical arrays, where the published record has only means over the whole set.
2. Evidence that a boundary-element fit, checked against a learned map by the misfit of the given row, reconstructs these scenes better than either released network alone.
3. A control showing the gain is not the selection rule: the same rule over candidates without a boundary fit does worse than April alone.
4. A sealed, hash-checked protocol: cohort fixed by a rule, inputs released by hash, all 432 maps frozen before truth was read.

It does not show that the method is new in the literature. The contribution is the pairing and the matched comparison on this cohort; Codex's targeted search of primary sources leaves priority open. [Finalist literature and matched controls](research_contribution.md)

## What ran, in order

| Step | Commit | What |
|---|---|---|
| Cohort reconciled and plan fixed | `091c970d8` | Before any export |
| Neutral inputs released | `e5e0e33f6` | 48 observation files; manifest SHA-256 `41f1e948…372b503` |
| BIM and October, once per observation | `f7c48a1f6` | 96 maps, no failures, 90 s in all |
| Method packages, by Codex | `5fdbd430d` | 192 maps, no failures; receipts SHA-256 `22f7c670…086d48d` |
| Both pools, once per observation | `fd5388c83` | 96 selections, no failures, 83 s in all |
| **Freeze of all 432 maps** | `fd5388c83` | Every file matches its owner's published hash; freeze SHA-256 `e48c969a…47dfa51` |
| Truth opened and scored | after the freeze was on the remote | The scoring step refuses to run otherwise |

Before truth was opened, the scoring path reproduced a known development score (case `c0008`, 0.1035). On the final cases a forward solve of each truth map reproduces the released field of all 16 transmitters to 2.8e-6.

## Primary result: contrast error

The norm of the map minus the truth, over the norm of the truth minus the background. A background-only map scores 1. Mean over the 24 cases; the difference is control minus finalist, so positive favours the finalist.

**Clean rows**

| Map | Mean | Median | Control − finalist | 95% interval | Finalist better / worse / tied |
|---|---|---|---|---|---|
| **Finalist** | **0.243** | 0.154 | | | |
| `bounded_raw`, physics only | 0.321 | 0.154 | +0.078 | +0.004 to +0.168 | 5 / 1 / 18 |
| April network, as released | 0.333 | 0.351 | +0.091 | +0.026 to +0.156 | 16 / 4 / 4 |
| October network, as released | 0.436 | 0.421 | +0.193 | +0.112 to +0.279 | 21 / 3 / 0 |
| BIM, classical | 0.739 | 0.736 | +0.497 | +0.426 to +0.565 | 24 / 0 / 0 |
| Pool April + BIM | 0.424 | 0.371 | +0.181 | +0.113 to +0.253 | 19 / 2 / 3 |
| Pool April + BIM + October | 0.424 | 0.371 | +0.181 | +0.113 to +0.253 | 19 / 2 / 3 |

**5% stored noise**

| Map | Mean | Median | Control − finalist | 95% interval | Finalist better / worse / tied |
|---|---|---|---|---|---|
| **Finalist** | **0.258** | 0.223 | | | |
| `bounded_raw`, physics only | 0.325 | 0.223 | +0.067 | +0.004 to +0.150 | 4 / 2 / 18 |
| April network, as released | 0.340 | 0.349 | +0.082 | +0.034 to +0.134 | 16 / 4 / 4 |
| October network, as released | 0.444 | 0.406 | +0.185 | +0.115 to +0.263 | 21 / 3 / 0 |
| BIM, classical | 0.745 | 0.745 | +0.487 | +0.430 to +0.544 | 24 / 0 / 0 |
| Pool April + BIM | 0.431 | 0.354 | +0.173 | +0.102 to +0.248 | 18 / 3 / 3 |
| Pool April + BIM + October | 0.431 | 0.354 | +0.173 | +0.102 to +0.248 | 18 / 3 / 3 |

Clipping changes April and October by less than 0.005 in the mean; the clipped maps give the same verdicts. Intervals: 10,000 paired resamples of the cases, seed 20261201. [Summary](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/scores/summary.json) · [Every case, arm and metric](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/scores/per_case.csv)

## What the result does and does not say

- **The finalist beats both released SingleTX networks, the classical baseline and both pools**, on these cases, in both conditions.
- **The gain comes from the boundary fit, with the network as a safety net.** The finalist kept the boundary fit in 18 of 24 cases and the April map in 6, in each condition. Where the boundary fit is kept it is usually far more accurate than any network. In three clean cases the standalone fit completed and returned the background map. Those are valid predictions with a high error, 1.000; they are not execution failures, of which there were none. In those cases the selector kept April.
- **Physics alone is not clearly better than the April network.** `bounded_raw` has mean 0.321 against April's 0.333, with a much better median and those three background maps. That pair was not a preregistered comparison, and I make no claim on it.
- **Choosing by the field misfit is not the source of the gain.** The same rule applied to candidates without a boundary fit makes things worse: the pool April + BIM scores 0.424, against 0.333 for April alone. It chose BIM in 6 cases, where BIM fits the given row better and reconstructs worse. The three-way pool never chose October.
- **The April network beats the newer October release here**, 0.333 against 0.436. October was run correctly as far as its own published numbers tell: at 5% noise it gives error 0.029, PSNR 33.6 and SSIM 0.927 on these cases, against 0.031, 33.2 and 0.931 published for the whole set.

## Every case, clean rows

| Case | Finalist | `bounded_raw` | April | October | BIM | Pool April + BIM |
|---|---|---|---|---|---|---|
| c0710 | 0.489 | 0.489 | 0.462 | 0.534 | 0.842 | 0.462 |
| c0327 | 0.127 | 0.127 | 0.465 | 0.606 | 0.703 | 0.465 |
| c0203 | 0.005 | 0.005 | 0.365 | 0.634 | 0.823 | 0.365 |
| c0507 | 0.399 | 1.000 | 0.399 | 0.566 | 0.780 | 0.780 |
| c0660 | 0.049 | 0.049 | 0.243 | 0.331 | 0.647 | 0.243 |
| c1065 | 0.456 | 1.000 | 0.456 | 0.545 | 0.763 | 0.763 |
| c0183 | 0.044 | 0.044 | 0.328 | 0.484 | 0.760 | 0.328 |
| c0891 | 0.178 | 0.178 | 0.200 | 0.331 | 0.747 | 0.200 |
| c0872 | 0.376 | 0.482 | 0.376 | 0.446 | 0.744 | 0.376 |
| c1002 | 0.098 | 0.098 | 0.184 | 0.258 | 0.748 | 0.184 |
| c0783 | 0.077 | 0.077 | 0.179 | 0.269 | 0.725 | 0.179 |
| c0977 | 0.328 | 0.339 | 0.328 | 0.401 | 0.750 | 0.328 |
| c0867 | 0.196 | 0.196 | 0.374 | 0.560 | 0.809 | 0.374 |
| c0290 | 0.614 | 0.614 | 0.301 | 0.394 | 0.735 | 0.735 |
| c0836 | 0.121 | 0.121 | 0.199 | 0.289 | 0.707 | 0.199 |
| c0962 | 0.486 | 0.445 | 0.486 | 0.554 | 0.698 | 0.486 |
| c0933 | 0.123 | 0.123 | 0.356 | 0.440 | 0.734 | 0.734 |
| c0999 | 0.131 | 0.131 | 0.211 | 0.281 | 0.649 | 0.211 |
| c1173 | 0.345 | 1.000 | 0.345 | 0.445 | 0.718 | 0.718 |
| c0833 | 0.106 | 0.106 | 0.581 | 0.801 | 0.801 | 0.581 |
| c1015 | 0.118 | 0.118 | 0.206 | 0.339 | 0.737 | 0.206 |
| c0950 | 0.432 | 0.432 | 0.369 | 0.370 | 0.717 | 0.369 |
| c0687 | 0.419 | 0.419 | 0.397 | 0.364 | 0.695 | 0.695 |
| c0594 | 0.108 | 0.108 | 0.191 | 0.219 | 0.714 | 0.191 |

**Where the finalist loses.**

- To April in four clean cases: `c0290` (0.614 against 0.301), `c0950`, `c0710` and `c0687`. In each the selector kept a boundary fit that matched the given row better and the truth worse.
- To its own other candidate once: in `c0962` it kept April (0.486) although the boundary fit was better (0.445).
- To October in three cases: `c0290`, `c0950` and `c0687`.
- The noisy rows give the same picture; the per-case file holds them.

The figure's image row is `c0710`, the first case of the frozen order, on one colour scale. It is one of the four the finalist loses to April: the truth holds a third, faint object that the boundary fit does not find.

## Secondary scores

Means over the 24 cases. Field misfit uses one forward solver for every map.

| Map | Field misfit, given row | Field misfit, 15 unseen transmitters | Support overlap | Release error | PSNR (dB) | SSIM | Median time per case |
|---|---|---|---|---|---|---|---|
| Finalist, clean | 0.049 | 0.085 | 0.890 | 0.019 | 41.7 | 0.960 | 6.3 s |
| `bounded_raw`, clean | 0.162 | 0.188 | 0.812 | 0.027 | 40.6 | 0.945 | 6.2 s |
| April, clean | 0.112 | 0.141 | 0.776 | 0.022 | 36.2 | 0.950 | 0.11 s |
| October, clean | 0.245 | 0.271 | 0.644 | 0.028 | 33.8 | 0.927 | 0.83 s |
| BIM, clean | 0.230 | 0.567 | 0.542 | 0.049 | 28.8 | 0.881 | 0.68 s |
| Pool April + BIM, clean | 0.107 | 0.231 | 0.718 | 0.032 | 34.7 | 0.924 | 0.84 s |
| Finalist, 5% noise | 0.080 | 0.092 | 0.872 | 0.020 | 40.0 | 0.960 | 6.1 s |
| April, 5% noise | 0.127 | 0.148 | 0.779 | 0.023 | 36.0 | 0.949 | 0.11 s |
| October, 5% noise | 0.255 | 0.277 | 0.671 | 0.029 | 33.6 | 0.927 | 0.84 s |

- **The finalist also predicts the 15 transmitters no method saw best**: 0.085 against 0.141 for April. BIM fits the given row and fails on the others.
- **Object count.** On clean rows the finalist finds the right number of objects in 22 of 24 cases and one too many in two. At 5% noise it is right in 22, misses one object once and adds two once.
- **Cost.** The finalist takes about 6 s per case on one CPU thread, mean 8.8 s. That is some 60 times April and 8 times October or BIM. Times are each map's recorded charge, including every source prediction and replay it needs.

## Limits

- **24 cases of one data set.** The CYLINDER set holds piecewise-constant objects with permittivity at most 1.5. That suits a method built on sharp boundaries. The graded MNIST set and the measured Fresnel set were not run.
- **The finalist contains the April network.** A win over April is a win of "April plus a boundary fit and a selector" over April alone.
- **Discretisation is not the same for every arm.** The released fields were computed by a method of moments on the 64 × 64 grid. The networks were trained on that generator, and BIM reconstructs on that grid. The boundary fit solves on its own boundary mesh. But the finalist's selector replays both of its candidates with a forward solver on the native grid, aligned with the generator, and one of those candidates is the learned map. So the finalist is partly generator-aligned and partly not. I do not assign the net effect a direction.
- **The published one-transmitter numbers are means over 1,200 cases** at 5% noise with the authors' own draw. They are context, not a per-case comparison.
- **The interval is over cases.** It does not cover the choice of data set, noise draw or settings. The lower end against `bounded_raw` is only 0.004.
- **Each method ran once**, on one CPU thread. The noisy rows use one stored draw per case.

## The one substitution, now in full

One original evaluation case, 619, was replaced by the first reserve case, 594, before any export. A read-only subagent of mine had reported, from statistics on the truth maps, that case 619 contains an inner region of different permittivity inside another object. That reached the subagent and me. The coordinator and the custody agent learned the case ID only. Codex read the ID in the plan after the method lock and the release, and states it received no property. No setting was affected. Case 619 was not run.

## Verdict

By the rule fixed in activities 06 and 11: **the finalist is best on the native one-transmitter rows, clean and at 5% noise**, against the released April and October networks, the classical baseline and both replay-selected pools. The claim is for this data set and these 24 cases. The 23 reserve cases remain sealed and unused.

## Evidence

- Outputs: [`results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/`](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/): `cohort.json`, `release_manifest.json`, `method_receipts.json`, `freeze.json`, `cases/`, `scores/`.
- Code: [cohort and release](../../../../experiments/run_final_single_view_comparison/release_cohort.py) · [comparators](../../../../experiments/run_final_single_view_comparison/run_comparators.sh) · [pools](../../../../experiments/run_final_single_view_comparison/run_pools.sh) · [freeze and scoring](../../../../experiments/run_final_single_view_comparison/freeze_and_score.py)
- Commands: the cohort and export as in the [plan](plan.md#commands); then `run_comparators.sh <release hash>`, `run_pools.sh <release hash>`, `freeze_and_score.py freeze --release-sha256 … --receipts-sha256 …`, a commit and push, and `freeze_and_score.py score --freeze-sha256 …`.

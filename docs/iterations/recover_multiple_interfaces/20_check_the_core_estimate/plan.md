# Check air against a fitted core at the accepted boundary

Written 1 December 2026 by `investigator-claude`, before any new forward solve.
It follows the [fine-mesh test](../19_test_the_fine_mesh/results.md). There, three rings were missed by both arms on one test alone: the fitted core came out a little above the 1.15 air ceiling while the nested map had the hole in place.

This is a conditional diagnostic on scenes and receivers that are already open. It is not a blind test and tunes nothing.

## Question

Keep the fitted boundary and host as they are. On the eight held-back receivers, is a core of air as good as, better than, or worse than a core value fitted to the 24 training receivers? Is the answer different for the real rings and for their filled copies?

## Who chose what

| Choice | Who |
|---|---|
| The fixed-boundary air against fitted-core check. I own the plan, code, all runs, scoring, report and evidence; W7 reviews read-only | The user, through the coordinator, 1 December 2026 |
| The activity 19 original 64-node nested endpoints of the three shared clean misses, scenes 183, 271 and 296, and of their three filled copies, clean and at 5% stored noise: twelve observations | The coordinator |
| Freeze each observation's own outer and inner curves and its fitted host for both arms. Compare a core fixed at 1 with a one-parameter core fit bounded to 1 to 2.5 on the 24 training receivers, one start at the saved core. Replay the saved core as a baseline check. Neither geometry nor host refitted | The coordinator |
| Sign and label the difference on the eight held-back receivers, with ties, estimates, convergence and bound hits, and measured costs. Do not tune 1.15, claim a blind win or start a cohort | The coordinator |
| The optimiser, the tie width and the reading below | Me, fixed here |

## Inputs, all saved

| Item | Source |
|---|---|
| Twelve observation files | Activity 19 inputs for scenes 183, 271 and 296: ring and filled copy, clean and 5% noise. The file of each is named in its opened cohort record |
| Twelve endpoints | `cases/original/<file>/outer_plus_nested/result.json` of activity 19: the fitted outer curve, inner curve, host and core |
| Receivers | The same split as every fit: 24 training receivers, and receivers 3, 7, …, 31 held back |

The forward model is the same boundary solver at 64 nodes per curve, with the same units, source strength and co-located receiver as the fits.

## Three evaluations per observation

The outer curve, the inner curve and the host value are those of the saved endpoint in all three.

| Name | Core | Solves |
|---|---|---|
| **Saved** | The saved fitted core | One forward. Its training and held-back misfits must reproduce the saved ones to 1e-9. A check, not a hypothesis |
| **Air** | Fixed at 1.00 | One forward. Nothing is fitted |
| **Fitted** | One free number in 1 to 2.5 | A bounded quasi-Newton search (L-BFGS-B) on the squared relative misfit of the 24 training receivers, started once at the saved core. The slope is a central difference of step 1e-4, one-sided over the actual step at a bound. At most 50 iterations. Then one forward at the result. It is a one-start estimate |

The held-back receivers enter no search and no stopping rule. They are read, for all three cores, only after the training-only search has returned its estimate.

**Recorded for the fitted arm:** the estimate, the start, the optimiser's stop message, iterations, forward solves, the final slope, whether the estimate sits on a bound and the inward slope of the training misfit there, any failure, whether it ends worse on training than its start or than air, and time.

## Reading, fixed now

The number compared is the held-back misfit: the norm of the error on the eight receivers over the norm of their data.

**Signed difference:** fitted minus air. Positive means air predicts the held-back receivers better.

| Label | Condition |
|---|---|
| **Tie** | The fitted core is within 1e-6 of 1.00, a numerical tie; or the difference is within ±0.02. Only a fitted core of exactly 1.0 is the same model as air |
| **Air helps** | Difference above +0.02 |
| **Air hurts** | Difference below −0.02 |
| **Unresolved** | The search failed or did not report convergence, a value or the slope is not finite, the saved endpoint is not reproduced, or the fitted core ends with a training misfit above the saved start's or air's. The row keeps its raw values and gets no sign |

The 0.02 width is the diagnostic threshold used since activity 15. The raw differences are listed whatever the label.

**What would support a follow-up.** A rule that reads a cavity from "air fits no worse at the accepted boundary" is worth a prespecified blind test only if both hold on the clean rows:

1. on at least two of the three rings, air ties or helps;
2. on all three filled copies, air hurts.

If any clean row is unresolved, the aggregate reading is withheld. The noisy rows are reported beside them as a check. If the copies do not separate from the rings, the idea is not supported: it would call holes in solid objects.

Also listed: the fitted core against the 1.15 ceiling, without any use of it as a new call.

## What may be claimed

- How air and a fitted core compare on these twelve saved endpoints, and whether the pattern separates rings from copies.
- Nothing about a rate, a blind result or a better rule. The scenes, the receivers and the endpoints were all seen before.
- The 1.15 ceiling and every frozen result stand.

## Run budget

Twelve observations; two single forwards and one bounded search each, well under 100 forwards per search. No fit of geometry or host. One run.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -B -m experiments.check_core_estimate.core_check method   # freeze the method and reading first
$PY -B -m experiments.check_core_estimate.core_check run
$PY -B -m experiments.check_core_estimate.core_check figure
```

On a fresh checkout, first extract `inputs.tar.gz` in the activity 19 results folder.

## Outputs

`results/multiple_interfaces/2026-12-01_check_the_core_estimate/`: `method.json` with the code hash and the fixed reading, `results.json`, `per_observation.csv`. The report is `results.md` here, with one figure.

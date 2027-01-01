# Joint adaptive inverse scattering

## Mission

Find out whether adapting continuous transmitter and receiver locations to the evolving Fourier boundary improves reconstruction of a penetrable 2D target with unknown permittivity. Identify the noise, size, contrast and shape regimes where the extra work pays off. A convincing negative result is a useful outcome.

**Primary question.** With the same measurement and online time limits, does a policy that updates position, frequency and boundary order together recover a more accurate shape than the strongest fixed design and the best independently tuned combination?

**Mechanism.** A new observation might make a previously ambiguous boundary mode distinguishable from material contrast. Releasing the mode might then change which observation is most useful. Test both directions. A better final reconstruction alone cannot establish this feedback.

## Start here

Work in the existing local project. Follow its existing scope and preserve prior results. Put this file in a dedicated experiment directory, or explicitly ask the local agent to follow it. Do not replace a repository-wide instruction file. Use the existing solver, conventions and entry points. Keep new experiment records in the project's results area.

1. Read the latest run decision and the short experiment docs. Locate just the forward call, inversion runner, data reader and scoring interface needed for the next experiment. Map actual commands, units, noise, defaults and capabilities in a short local note. Never assume a flag or a historical metric name has a particular meaning.
2. If the companion package is present, read PROTOCOL.md and DATASETS.md. Use RUN.md for each batch and SHAPES.md for fresh contours. Run `python check_tm_circle.py` as an independent physics check and `python score.py --self-test` as an accounting check. Neither tests the local solver.
3. First execute R00, then launch the smallest paired R01 timing comparison that fits available resources. Continue automatically through the queue below. If a dataset is inaccessible, record the exact missing input, keep that test pending and continue the independent experiments. Use actual measurements for measured-data claims.
4. On resume, take the next unresolved experiment from the ledger. Continue from the last complete paired block, preserving failed and negative runs. A run is one versioned experiment with matched cases across all arms. A case is one shape, physical condition and noise realization.

## Success criteria

These are proposed project defaults. Calibrate feasibility on development cases, document any changes and freeze them before confirmation. Never move a target after seeing its test result.

| Goal | Default decision rule |
|---|---|
| Accuracy, primary | Minimize mean shape loss E = 1 − IoU. Require at least 5% relative reduction against each of the frozen fixed and independently tuned rivals at equal caps, with the paired 95% interval for the absolute improvement strictly positive. |
| Reliability | Count invalid, missing or late-only estimates as E = 1. A failure is an invalid outcome, E ≥ 0.25 or relative permittivity error > 20% where truth exists. Require the upper paired 95% bound on extra failure rate ≤ 2 percentage points. Report any trade-off in material error or p90 shape loss. |
| Efficiency, alternative | Preselect either time or complex readings. Seek ≥ 20% less at equivalent accuracy, with the upper paired 95% bound on added mean E ≤ 0.005, positive evidence of savings, and the same reliability check. Label this as an efficiency result. |
| Feedback | At fixed compute allocation, estimate the position × order interaction. Also beat a control that breaks the link between current shape and next measurement. Report evidence separately for interaction, practical gain and adaptive compute. |
| Transfer | Repeat the frozen comparison on unfamiliar shape families, larger electrical sizes and measured replays. Report each domain separately. |

**Default main budget.** At most 5 distinct Tx/Rx placements, 25 complex Tx/Rx/frequency readings and T5 seconds per case. Set T5 once from the measured p90 online time of a viable tuned fixed-layout reference on development data, on the target machine. Also report 4/20 and 6/30 with their own reference times. Use the same cap within each comparison. When testing 5 placements, give frequency selection more than 5 available frequencies in fresh simulation. If every available frequency is always acquired, only the order of use can change. Track physical sweeps separately.

**Every result must show** paired mean difference, relative gain, uncertainty, median and p90 shape loss, invalid/failure counts, permittivity error, boundary distance, placements, readings, wall time, time to next decision, matrix factorizations, right-hand sides and peak memory. Report residual as a diagnostic. Show the historical area metric alongside IoU only after verifying its definition. Preserve absolute units.

## Experiment queue

| ID | Question and minimum comparison | Next decision |
|---|---|---|
| R00 | Can we trust data, derivatives, time and scoring? Use a circle, a smooth shape and an indented shape. Verify noiseless predictions, gradients, units, hidden measurements and budget enforcement. | Fix failed checks before performance claims. |
| R01 | What did adaptation actually cost? Compare a terminal multistart fixed fit, sequential fixed refits and the historical adaptive scheme. Replay identical data to isolate refitting. Compare 16, 8 and fewer later restarts plus the carried fit. | Select a viable reference, calibrate caps, identify the largest cost. Archive historical numbers separately. |
| R02 | Can local diagnostics predict failure? Compare residual alone, curvature, Jacobian conditioning and disagreement across plausible fits. Evaluate on held-out development shapes at equal accepted fraction. | Keep only indicators that reduce harmful approvals and help downstream fits after their cost. Drop a failed indicator and continue. |
| R03 | Do decisions interact? First replay identical readings with early/late insertion × fixed/adaptive release. Then run all eight position × order × frequency settings at fixed compute allocation on fresh shapes. | Estimate interactions and test object specificity. Distinguish acquisition timing from acquisition location. |
| R04 | Can a joint rule beat strong alternatives? Compare tuned fixed, independently tuned, same-data batch multistart, best single decision, and joint policies. Test a two-action look-ahead only when complementary actions justify the cost. | Keep the simplest development winner. Cross all eight arms with fixed/adaptive compute for a four-factor claim. |
| R05 | Does it survive new data? Freeze the policy, rivals, seeds, budgets, scoring and analysis. Run fresh in-distribution and shifted simulations plus Fresnel and Manitoba replays where feasible. | Report wins, losses, uncertainty and where the claim stops. Never use the same test set to develop a rescue. |

## Rules for an autonomous iteration

- Before every batch, record one hypothesis, the one intended change or named factorial design, controls, split, caps, expected direction, practical threshold, falsifier, command, seed and run cost estimate. Start small. Estimate the full cost from measured seconds per case before scaling.
- Use paired base geometries and noise streams. Group repeats by underlying object. Pilot on 8 smoke shapes, screen on 32 development shapes and recheck finalists on fresh development or validation blocks. Choose final sample size from development variance. Keep test cases sealed until the analysis is frozen.
- Give the policy only acquired complex data, public geometry, the declared prior and remaining resources. Hide truth, unmeasured entries and evaluation-only scores. Charge all selection, derivative, probe, restart, rejected-step and fitting work. Keep data generation and scoring outside online time for all arms.
- Optimize free Tx and Rx coordinates continuously in simulation. A fixed uniform ring is a control. For recorded data restrict decisions to actually observed tuples and label the result as replay. Log co-location, test physical separation and calibration sensitivity, and justify any restriction. Do not silently force separation.
- Treat 2ka as a scale estimate. Check absolute noise-whitened sensitivity and ambiguity with other parameters before releasing modes. Curvature is a risk indicator. A small residual, a local covariance or the 10% per-angle threshold cannot certify recovery.
- Inspect the worst paired regressions, one typical case and one win. Diagnose geometry, noise, model mismatch, solver convergence, mode timing or overhead. Change one mechanism, predict its effect and rerun paired controls. After three unsuccessful development revisions to one mechanism, archive it and test the next explanation. Retain the incumbent.
- End each batch with **keep**, **revise**, **retire**, **inconclusive** or **blocked**, a one-sentence reason, the next discriminating test and its exact command. Continue while an authorized, affordable next step exists. When a resource limit is reached, save a resumable checkpoint. Do not count partial experiments as confirmation.
- For parallel work assign one owner to the run ledger, splits and final evaluation. Other agents can work on simulation, measured-data adapters and policy variants in separate outputs. Benchmark timing on an isolated device. Never tune against the final evaluation.

## Decide what to optimize next

| Observation | Next test |
|---|---|
| Mean E improves but p90 or failures worsen | Inspect the worst paired cases. Compare a fallback to the previous valid fit against more restarts under the same deadline. |
| Selected data are good in a batch fit but the online result is poor | Hold readings fixed. Change release timing, frequency continuation or allocation of final refinement. |
| Both fits lose on selected data | Hold the fitter fixed. Change the selection score or test whether the omitted modes bias the choice. |
| Estimates are confident but wrong | Test source/receiver calibration, model discrepancy, multiple basins and propagation of material uncertainty. |
| Accuracy ties while adaptive time increases | Profile selection and refitting. Test cheaper updates. Retire complexity that still buys no accuracy, time or measurement savings. |
| Benefits occur only on concave or high-contrast targets | State a narrower hypothesis and test it on a fresh cohort. |

## Report after each batch

Use a compact table of method, N independent shapes, mean E, paired change and interval, p90 E, failure rate, material error, pairs/readings, median and p90 seconds, and factorization/RHS counts. State which caps bound performance. Finish with what the evidence changed and what will run next.

A valid conclusion can be that a tuned fixed layout wins, that adaptation only saves readings, or that benefits concentrate in a specific regime. An interval spanning zero leaves the comparison unresolved unless a prespecified equivalence test supports a tie.

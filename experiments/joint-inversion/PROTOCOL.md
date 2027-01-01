# Experiment protocol

Use this alongside AGENTS.md. The numeric tolerances are starting decisions for a project with no specified deployment deadline. Record any pilot adjustments in the lock file. Keep observed results, inherited estimates and proposed targets distinct.

## One comparison

A case means a physical object, its pose, material, noise realization and acquisition constraints. A batch evaluates every registered method on those same cases under a single cap. Use separate batches for different caps. Start every method with the same allowed information and the same admissible prior. When a common initial set is required, charge it to everyone. Also allow a separately optimized fixed design to choose its own starting locations in the end-to-end comparison.

**Online resources.** Start the timer before case-specific initialization. Stop after the deployable estimate is ready. Synchronize accelerators and include selection, uncertainty, all trial increments, rejected fits, curvature probes, failed restarts, realization-specific preprocessing and transfers. Record cold setup and shared offline preparation separately. Separate cache hits from new matrix factorizations. Log frequency, matrix size, right-hand sides, forward/adjoint calls, peak RAM and device memory. One factorization may serve many sources. Do not compare raw iteration counts across algorithms.

**Measurement resources.** Count a returned complex scalar for a new (Tx, Rx, frequency) as one reading. A simultaneous multichannel sweep costs every scalar it exposes and one sweep. Record physical moves, distance, unique ordered placements, frequencies and sweep time separately. A deliberate repeat with fresh noise costs a reading. Reusing an existing value costs zero reads. A moved position is new unless it is the same instrument location to published precision. Never count reciprocal or duplicate values as free independent data. Log simulator time separately as acquisition emulation. For real hardware report elapsed acquisition and end-to-end time in addition to online compute.

**Budget enforcement.** Profile the fixed solver without time truncation in R01 on development cases, after a warm-up. Predeclare a finite maximum work schedule for that solver. For each placement budget freeze the corresponding reference p90 clock cap on that hardware. Start with 4/20, 5/25 and 6/30. In R04 also compare at 0.5 and 2 times T5 to identify crossovers. Match the device, precision, thread count, cache rules and tuning effort. Randomize paired order across cases and interleave methods. Repeat timings on a small subset to estimate jitter.

Reserve time to return the last valid estimate by the deadline. Save timestamped intermediate estimates. If only a late result exists, score failure. A method finishing early keeps its actual spend. A breach of the reading or placement limits invalidates the comparison and requires repair. A stalled process must still appear in the ledger. For a reproducible secondary comparison repeat with a matched work cap, such as the reference p90 number of factorizations at fixed matrix size, plus a right-hand-side cap. If sizes vary, benchmark factorization and RHS costs by size on the same device and freeze their weights. Report actual elapsed time even then.

## R00 — establish trust

- Write a data contract for units, angle conventions, complex sign, polarization, incident/total/scattered field, noise covariance, position units and permittivity parameterization. Verify a hand-computable case and a circle against independent predictions with matched physics. Check finite-distance line sources separately from plane waves.
- Reproduce the companion circle checks. At q = 4, the 14th harmonic can rank differently in absolute and per-angle normalized units. For x = ka moving from 9.323 toward 9.336, the local curvature estimate 0.02944 exceeds the true gap 0.013 while local descent initially moves away. This is a counterexample to a guarantee, not an estimate of risk in the working band.
- Check directional derivatives of shape, material and free coordinates with central differences at several step sizes on nondegenerate cases. A practical double-precision target is relative error below 1e-3 in the stable range. Compare real and imaginary parts. Refine the forward discretization until a further refinement changes the noiseless observation by much less than the modeled noise or a prespecified numerical tolerance.
- Score identical sets, translations and an invalid polygon. IoU of equal sets is one. Never realign a prediction to truth after fitting. Verify counters on a short hand-traced run. Replace all unobserved values by different sentinels and confirm the action up to each reveal is unchanged. Keep seed streams separate.
- Exit with a passing smoke trace, or a concrete failed check and its fix. Instrumentation failure is grounds to rerun all affected arms. A poor prediction from a working method stays in the results.

## R01 — measure the price of adaptation

Treat the earlier mean area errors 0.1036 and 0.0942 over 4–6 pairs as historical references. The claimed 9.07% is relative. The reported 8,722 versus estimated 3,500 factorizations and the proposed 1.8× cost are hypotheses. Do not score recovery of those numbers as new evidence.

1. On the same 8 smoke cases and one noise draw, collect each fixed sequence once. Replay the exact same readings with one final fit versus refits at each addition. Use the historical first-fit budget if available, reportedly 32 starts. Try 16 and 8 later random starts plus one carried solution. Log terminal fitting, incremental refitting and selection separately. If the original protocol differs, preserve it as an additional named arm.
2. Time actual adaptive choice, then replay its sequence without the selector. Compare to a one-shot fit on that same data. This diagnoses overhead and path dependence. The borrowed sequence uses information acquired by the selector, so this cannot serve as a free acquisition baseline.
3. On the 32 development shapes use the same arms and 2 noise draws. Add 4, 2 and carried-only starts if the previous reduction preserves quality. Prefer a simpler version within 0.005 added mean E and without a material rise in failures. For screening, inspect paired estimates and uncertainty. Reserve formal acceptance for confirmation.
4. If refitting dominates, test warm starts, incremental updates and restarting only on disagreement. If selection dominates, test factor reuse, batched RHS and local refinement of continuous angles. If high-frequency solves dominate, record cost by frequency before changing any schedule.

**Output.** A timing breakdown, verified fixed-reference caps, error per budget and a decision about which restarts to keep. If original data are unavailable, label this a fresh replication under documented settings.

## R02 — test predictive risk before using it

Construct a development log of candidate decisions. At saved states branch to a proposed frequency, level or measurement and run the identical bounded follow-up fit. Record features *before* the action, including data residual normalized for noise and dimension, local directional curvature, spectral conditioning and disagreement between plausible fits. Use only development truth to label the resulting fit. Sample some actions that the proposed gate would reject. Otherwise the cost of unnecessary rejection cannot be learned.

- Start from residual alone. Compare curvature alone and the incremental value of curvature, conditioning and fit disagreement on top of that baseline. For a unit direction v in consistently scaled parameter coordinates, try risk feature z·sqrt(vᵀΣv)/Δ(v), with Δ(v) = (π/4)·‖Jv‖/‖D²F[v,v]‖ in whitened data units. Log degenerate or unidentifiable directions explicitly. Include joint shape/material directions. Select z and the threshold on development data only.
- Split by underlying object. At one common acceptance fraction, initially 80%, report failures among approved actions, fraction of failures approved, successful actions wrongly rejected, class counts and precision–recall curves. Define the outcome horizon before running. Record both final failure and any increase in E above 0.02 compared with the matched fallback after the same horizon.
- Test no gate, the best cheap rule and the proposed rule in actual closed-loop rollouts with the same caps, including all probes and fallback decisions. If vetoed, try a smaller frequency increase, a new observation at the current band or refinement of the current model. Always define a stop action.
- Keep a gate for validation only if it lowers bad approvals at matched acceptance and improves downstream E or reliability at equal budget. If failures are too rare, report the uncertainty and use a separate stress cohort. Never pool stress prevalence into headline failure rates. Continue R03 with a simple ladder if curvature loses.

## R03 — demonstrate or falsify feedback

**First isolate timing.** Reconstruct one fixed set of readings with the fourth pair introduced early or late, crossed with the same fixed versus adaptive order schedules. The earlier star example is a regression case only. Hold final data, warm starts, noise and total work fixed. Varying the time of revealing one known reading tests scheduling. Choosing a different location tests geometry.

**Then cross the actual decisions.** Encode an arm as P,O,F,C, in that order. Change exactly the indicated decisions. Freeze the component rules before combining them.

| Factor | 0 | 1 |
|---|---|---|
| P, position | Best development-tuned fixed sequence of continuous coordinates | Choose continuous Tx and Rx from the current state |
| O, order | Best tuned deterministic release schedule | Release or defer modes from acquired data and current ambiguity |
| F, frequency | Tuned fixed ladder or subset | Select the next usable frequency from current data |
| C, compute | Preassigned fractions for refinement, scoring and starts | Reallocate remaining work among those actions online |

Start with the eight P/O/F combinations at C=0 on development data. No method can borrow free probes or buy more readings by changing C. Cross all eight with C=1 to study four decisions. Keep the same total caps and predeclare a specific compute contrast, for example 1110 versus 1111. An adaptive compute increment alone does not imply a four-way interaction.

**Primary interaction.** At F=0, C=0 compute I = E1000 + E0100 − E0000 − E1100 per case. I > 0 means combined loss is lower than predicted from adding the two separate improvements. Estimate I again at F=1. Their difference measures how frequency adaptation changes that interaction. A precise negative I is evidence of interference. A wide interval around zero leaves the issue open.

**Break the feedback deliberately.** Compare the full method with an otherwise identical selector that sees only the low-order reconstruction even after the fitter has released modes. As a second control, replay a schedule chosen on an independent donor of comparable *public* acquisition conditions, with no target truth used for matching. Freeze donors and account separately for their offline cost. At selected development states, hold old data fixed and ask whether adding a reading changes conditional mode uncertainty and whether releasing the mode changes the next chosen pair. Quantify the actual downstream gain of following that changed choice.

**What would change the conclusion?** A strong joint policy with no measurable interaction supports practical performance only. If joint and disconnected policies tie precisely, the feedback mechanism lacks support. If interactions differ in sign across size or shape families, report that heterogeneity. Do not choose a favorable subgroup after seeing test results.

## R04 — compete against strong alternatives

Include a uniform ring, a globally tuned fixed layout with tuned order/frequency/compute, the best isolated adaptive component, independently tuned components combined without retuning, a fixed-design batch multistart fit using all its allowed data simultaneously, and the coupled method. Allocate equal development tuning budgets or report the imbalance. An optional unrestricted dense survey is a reference with its actual resources. It cannot win a sparse-budget comparison. Select the fixed and independent primary rivals on validation before test.

A candidate method can estimate expected shape-risk reduction per marginal cost for measuring, releasing a mode, adding a frequency, taking an optimizer step or stopping. Compare it first with a plain greedy rule. Use a full joint covariance including unknown permittivity. For complex data stack real and imaginary residuals and whiten with their joint noise model. Evaluate information about shape after marginalizing nuisance parameters. Compare absolute sensitivity across candidates, rather than normalizing each pair by its own peak. Previously fixed modes need a credible prior uncertainty when testing release. Predicted variance reduction is a proxy to check against actual shape error.

Compare one-action and two-action decisions on development data under identical caps. Charge hypothetical rollouts, new frequency factorizations and all failed candidates. Do not use unrevealed true measurements during look-ahead. If a free continuous search collapses to Tx = Rx, compare co-located, unconstrained and a physically justified gap, with and without a shared calibration/noise model. Report angular separations and held-out errors. The best result may legitimately be co-location.

## R05 — lock, confirm and report

Freeze hashes of splits, settings, methods, data and analysis code. Freeze baselines, compute device and caps, primary endpoint, practical margins, analysis weights, noise draws, seed streams, sample size and multiplicity handling. Run the test once. A software bug that changes the estimand requires a documented new lock and untouched cohort. Preserve the original record.

Use mean E over repeats within each base shape and equal weight per independent shape for the main effect. With paired per-shape difference D = E_reference − E_candidate, report mean D and 100·mean D / mean E_reference. Resample whole shapes and all arms together, using at least 5,000 replicates. If the mean reference error is zero, the relative gain is undefined. Compare both primary rivals. For simultaneous uncertainty on two efficacy contrasts use 97.5% two-sided intervals for each or a prespecified joint procedure. Other exploratory comparisons need labels. Check rare-event bounds independently of normal or bootstrap approximations.

Plan N from the independent development differences. A rough paired estimate for 80% power at two-sided 5% is N ≈ (2.8·SD(D)/δ)² for a target absolute difference δ. Replace 2.8 by about 3.1 for two Bonferroni comparisons. Also size the reliability endpoint, round up to balance families and simulate the planned analysis if tails are heavy. Start feasibility planning at 128–512 fresh shapes and at least 2 noise draws. If unaffordable, narrow the claim or report an exploratory study. Record an inconclusive outcome if precision is inadequate. An upper bound below the practical gain rules out that gain within the tested regime. Equivalence requires its own margin.

Report per-domain paired error curves, failure-versus-budget curves, median and p90 times, error versus readings and time, interaction plots, calibration diagnostics and representative wins and regressions. Avoid collapsing equipment time and solver work into an arbitrary weighted number. In a final table identify exactly which claims survived and the cheapest next experiment capable of changing each unresolved conclusion.

## Why these comparisons matter

- [Ammari, Chow and Zou](https://doi.org/10.1137/15M1043959) relate target Fourier resolution to angular and frequency design. Test a strong offline design before attributing value to online feedback.
- [Mercier, Boehm and Maurer](https://doi.org/10.1093/gji/ggaf117) combine source selection with model-space compression. Use a fixed reference model in the corresponding baseline. [Their later QR work](https://doi.org/10.31223/X5PJ4N) distinguishes individual observations and grouped simulation costs.
- [Fouda and Teixeira](https://arxiv.org/abs/1401.1092) motivate a sequential covariance-based baseline. [Mercier and colleagues](https://neurips.cc/virtual/2026/loc/paris/166477) motivate continuous receiver updates with repeated inversion.
- [Faucher and colleagues](https://doi.org/10.1190/geo2019-0251.1) give the directional curvature estimate in equations 32–34. [Askham and colleagues](https://arxiv.org/abs/2308.00559) motivate nonmonotone frequency controls for concave objects. Their physics and assumptions differ. Label any local adaptations explicitly.

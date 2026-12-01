# Compare accepted scenes when the fitting budget ends

Written 1 December 2026 before any activity 07 data run. Codex owns this method comparison. Claude agreed to retain the original development/evaluation split, neutral inputs, truth-only scoring and external baselines in [activity 06](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md). The coordinator explicitly authorized this revision after reviewing the first four development cases. Evaluation remains sealed.

## Why this change

On the first four clean development scenes, all eight raw/projected trajectories reached the work limit while proposing another interface. Each of those eight endpoints passed the geometry checks. In case 2 the two-body fit reduced training error to 0.00448, but activity 06 required the solver to complete before the selection receivers could test it. In case 3 the final three-body move was still reducing training error. These are distinct from nonfinite fields or unresolved interface clearance. The first four image errors averaged 0.580 for one body and 0.532 for both addition methods. [Original receipts](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/development_v1/frozen_first_four.json) · [Independent preliminary scores](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/scores/development_v1_first_four_preliminary.json)

## Hypotheses

1. Giving the same receiver confirmation rule access to a valid, improved last-accepted scene at the work limit will reduce mean development contrast-image error compared with the completed-only policy. It could also create excess interfaces or increase image error. Report both outcomes.
2. The projected search will outperform unprojected matching only if its change to the selected interface improves held-out-sample image quality. Compare raw and projected under each budget policy. A budget-policy gain alone cannot establish the projection contribution.
3. An advantage over an external method requires an independent comparison with that named method on identical native arrays. The one-body and raw arms measure components of our method.

## Frozen change and controls

A numerical work limit may return its original accepted endpoint for consideration if the scene exactly matches the last accepted record, includes a true accepted move, has finite improved common training loss and passes the existing geometry checks. Record the genuine stop reason. Keep numerical failures, mismatched or missing accepted records and clearance failures ineligible. Apply the same rule to the final all-receiver refit, with its own starting loss.

Keep the one-transmitter inputs, receiver groups and predeclared gain thresholds from [activity 06](../06_reconstruct_single_view/plan.md). Retain one centred homogeneous starting image, one field-map update and at most one nonlinear refinement per addition. Keep positive refitted materials, 49 × 49 proposal map, 0.20 observability fraction, 64 nodes, band 2 with band-1 warm-up, 16 accepted moves per stage, 160 fit units, at most three proposals and one all-row refit per arm. A projected or raw addition needs its finite nonlinear gain on both receiver groups after the geometry checks. No threshold or step bound changes.

## Runs, scoring and stop

Use the existing 16 development cases, the clean and stored 5% arrays, and all three arms. Maximum 96 case-arm-condition runs, four fits and 640 charged work units per run. First check the four designated cases (2, 3, 8, 81). Include actual support count, false additions and misses, contrast error, receiver gains, geometric failures, cap stops, fallback, work and runtime. Preserve and push each run by path. Reuse the completed-only outputs from 06 for the paired comparison.

Use the EMNerf interpreter, one BLAS thread, and `PYTHONPATH=solvers:.`. The CLI is `python -m experiments.reconstruct_single_view.run --arm projected --budget-endpoint last_accepted --input CASE.npz --output RUN_DIR`; also run `raw` and `one`. Keep outputs under `results/multiple_interfaces/2026-12-01_compare_budgeted_endpoints/{development,development_noise05}_v2/<case>/<arm>/`. Freeze one complete manifest per condition before truth scoring. Put the development report here.

A development improvement is provisional. Keep evaluation sealed until the actual comparator results warrant a method lock. For any authorized evaluation use Claude's 24-case list, identical input and settings for each arm and the locked paired contrast-error test. Report any distinction that survives, including the noise condition, and where it fails. A new approach after these results goes into the next numbered activity. Acquisition changes or thin structures require their own fixed tests.

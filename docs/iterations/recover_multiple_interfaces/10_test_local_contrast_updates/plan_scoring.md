# Independently score local contrast updates

Investigator-codex assigned scoring on 1 December 2026. The ordered 16 and reused development 24 have two paired conditions each. The activity 09 predictions, inputs, and scores have already been published. Only the activity 10 method owner produces new predictions. [Activity 09 scoring plan](../09_correct_learned_images_with_boundary_fits/plan_scoring.md)

## Cases, methods and release

Verify both published condition manifests for each cohort before reading its development truth and only after investigator-codex releases that cohort. Bind each case to the same neutral input SHA and 09 freeze, and each new endpoint to its published method, settings, image, cost and failure receipt. Require all four new arms and every ordered case in both conditions. A digest or identity mismatch stops scoring of that cohort.

Score local_projected, local_raw, april_local and april_gain_local. Reuse published standalone April, clipped April, bounded BEM, selector and scalar scores and match their prediction hashes. Pair each new arm with the others and the frozen controls. Primary contrasts subtract local_projected from selector, scalar, local_raw, april_local and april_gain_local. Positive contrast-error differences favor local_projected. The two April arms respectively match the local stage budget and the full correction budget. Their realized work can differ.

## Scores and inference

Primary is float64 relative contrast error on the native 64 by 64 grid. Retain release RRMSE, PSNR and SSIM, four-connected component count and support IoU above each map’s own half-peak contrast. Report TX0 error against the stored observation, clean TX0 error, and joint error on the 15 unused transmitters. Check the truth-map forward replay against the clean reference columns. Background-score every frozen failure, retain returned fallbacks and record actual incurred cost.

Within each cohort and condition use the 09 paired bootstrap, seed 20261201, 10,000 common case-index draws, 2.5 and 97.5 percentiles. Publish per-case deltas, signs, means, medians and intervals. Keep cohorts and noise conditions distinct. Carry local_projected only if all five primary contrast-error differences have a strictly positive lower interval endpoint on reused fresh24 in each of the two conditions. Otherwise retain selector in both. This is the single decision published at d422d4891. [Activity decision](plan.md)

Report component undercounts and overcounts, both-constituent errors and recovery or newly introduced count errors against the scalar start. Quantify movement away from the April–BEM chord on final returned maps, along with the accepted update, fallback and numerical projection diagnostics from the frozen receipt. Use the published numerical definitions for comparisons with its recorded values.

## Work and manufactured checks

Split end-to-end prediction time into charged source predictions, inherited scalar correction where used, April gain fit and local stage, preserving actual elapsed values and measurement scope. Report exact native forward, tangent and adjoint RHS counts by stage and total. Retain available BEM work lower bounds and April network/physics counts in their native units. Include memory/device, shared or cached work and actual failed attempts. Scoring replays are independent of prediction cost.

For april_gain_local verify the clipped-April starting image, bounded gain in [0.5,1.5], and image formula capped at 1.5. Check the 09 receiver split, three linearizations, damping, trial fractions and 10-forward/3-tangent ceiling against the method settings and receipts. The subsequent unprojected stage uses 24 receiver adjoints and at most three trial forwards. Verify inward shrink and outward saturation at the public upper bound on manufactured arrays before scoring. Record exceptions and stopping reasons rather than replacing actual work with ceilings.

## Commands and budget

Use the EMNerf Python and one numerical thread. Score once per released cohort. The maximum is 128 new frozen endpoints on original16 and 192 on reused fresh24. Reuse identical map replays within a case. The scoring task has zero inference runs.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
SCORER=experiments/single_view_development_baselines/scoring_activity10.py
$PY -B "$SCORER" check --cohort COHORT --clean-freeze CLEAN_COMMIT --noisy-freeze NOISY_COMMIT \
    --clean-sha256 CLEAN_SHA --noisy-sha256 NOISY_SHA
$PY -B "$SCORER" score --cohort COHORT --clean-freeze CLEAN_COMMIT --noisy-freeze NOISY_COMMIT \
    --clean-sha256 CLEAN_SHA --noisy-sha256 NOISY_SHA
```

Write the signed comparisons, costs, source receipts and diagnostics under results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/COHORT. Record the cross-condition decision and limitations in results_scoring.md. Publish only the assigned activity 10 paths under the shared lock.

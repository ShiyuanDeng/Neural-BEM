# Score the learned-image correction independently

Written on 1 December 2026 before any activity 09 score. Investigator-codex assigned independent scoring and confirmed four prediction freezes and two explicit truth releases. The custodian in Herdr w7:p3 owns the fresh-case lock and neutral exports. The method owner supplies all predictions. [Activity plan](plan.md)

## Cohorts and release

Treat the selected 16 and hash-drawn fresh 24 as separate development cohorts. Each has clean and stored 5% observations of the same cases in fixed order. Do not pool cohorts or choose settings from the fresh scores. Evaluation, reserve and the original scene archive stay sealed.

Before opening any truth in a cohort, receive its explicit release and verify both published prediction manifests, all planned case/arm entries, source/settings, neutral observation hashes, constituent pins, prediction files and cost receipts. Check the two condition lists against the original 16 IDs or the custodian's published 24-case lock. A digest disagreement is a freeze problem to resolve, rather than a scored numerical failure.

## Outcomes and decision

Score bounded_raw, April as released, clipped April, fixed half blend, observed-row endpoint selector, scalar correction and regional correction. If frozen, include the April-partition regional control confirmed by investigator-codex. Each comparison uses the exact same inputs. No additional method is trained or run here.

For the regional candidate, the decisive primary comparisons are selector minus regional and scalar minus regional. Compare regional against every other named endpoint too. Report same-case differences for the other simple controls and, if present, the two partitions. Positive difference on error denotes lower candidate error. A lower 95% endpoint above zero supports the named development advantage. Report each cohort and condition independently.

Use float64 native-grid relative contrast error. Include the release RRMSE, PSNR and SSIM and the four-connected half-peak support counts/IoU. Replay all maps with the same native forward operator. Score TX0 against its stored observation, TX0 against its clean reference, and the other 15 clean transmitter columns jointly. Check truth-map replay and report the worst relative error. Cite the condition on every field or image claim. The confirmation receivers were available to both constituents.

Aggregate all cases, with means, medians, pair signs and 10,000 paired case bootstrap resamples, 95% percentiles, seed 20261201. In each cohort/condition draw one common resampling matrix in locked case order. Every frozen failed map scores as background; report the exception and actual work/time spent. Keep valid fallbacks as their actual returned images.

## Decisions and costs

Record the selector's chosen endpoint, its independent all-row residuals for BEM and clipped April, and how often it selects the lower contrast error. Report image-error ties separately. Measure the observed-error gap versus the image-error gap on these same paired cases. For scalar and regional fits retain frozen weights, confirmation decisions, accepted/fallback counts, partition labels and any available rank, mask or feature records. Compare the BEM and April partitions directly when both appear. These diagnostics do not select a new method.

Report the complete per-case inference time, including the constituent time charged to each arm and the correction/postprocessing time. Retain the work breakdown, device, thread count and peak RSS, including available stage-specific cost and memory records. Single-endpoint baselines carry their own cost. State cache reuse and shared setup conventions from the actual receipts.

## Commands, budget and evidence

Use the EMNerf interpreter and one numerical thread. Score one complete two-condition cohort per release, up to 256 selected and 384 fresh case/arm/condition scores if all eight arms are frozen. Reuse identical forward predictions within a case. No reconstruction budget is needed for scoring.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
SCORER=experiments/single_view_development_baselines/scoring_activity09.py
$PY -B "$SCORER" check --cohort COHORT --clean-freeze CLEAN_COMMIT --noisy-freeze NOISY_COMMIT
$PY -B "$SCORER" score --cohort COHORT --clean-freeze CLEAN_COMMIT --noisy-freeze NOISY_COMMIT
```

Run score only after the cohort-specific release. The two-condition cache checks can run without truth. Record actual commands and manifest locations in the report as the owners publish them. Store raw scores under results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/ and write results_scoring.md here. Publish each completed or failed scoring run by its own paths under /tmp/singletx06_publish_codex.lock.

The custodian published the fresh draw at `940330880` and the neutral/scorer exports at `13de7b270`. The scorer pins the reported clean, noisy and scoring-only manifest SHA-256 values. The two release commands use cohort labels `original16` and `fresh24` and conditions `clean` and `noise05`. The eight frozen labels include `regional_april`, which uses April intensity bins to partition the same two constituent images.

# Bound material updates and compare finite inclusion proposals

Written 1 December 2026 before any activity 08 reconstruction. In [activity 07](../07_compare_budgeted_endpoints/results.md), four clean raw endpoints exceeded the released material range. One reached 5.57 and scored worse than background. In the paired development comparison raw v2 and the October network each won on some cases. The coordinator authorized a bounded raw control and a controlled test of a finite inclusion proposal. Evaluation and reserve stay sealed.

## Questions and success criteria

Does constraining new and fitted material to the dataset interval reduce development contrast error versus unbounded raw v2? With those same constraints, does ranking by attainable field improvement improve on raw matching? Does integrating over the actual proposed disk improve on its point approximation? Compare by case on the paired clean and 5% observations. A positive lower endpoint of the prespecified paired interval supports a condition-specific development signal. Any population claim requires a later independent test.

The SingleTX authors specify cylinder permittivity between 1 and 1.5, including background at 1. This is a dataset prior. The neutral exporter takes its upper bound from the scene-independent release parameter Ep_l. All comparators receive the same metadata. Report the original released networks and also versions with their output clipped to the public interval, retaining original timing and declaring the extra operation. The classical comparator already uses this prior during inversion. [Authors, Appendix C.1](https://arxiv.org/html/2506.21349v6#A3.SS1) · [Neutral exporter](../../../../experiments/reconstruct_single_view/neutral_inputs.py)

## Frozen comparison

Each arm starts with the centred homogeneous box. Use one observation at native transmitter 0, the same 24 fitting and 8 confirmation rows, positive recovered material, original 49 × 49 location map, 64 boundary nodes, band-1 warm-up and band-2 nonlinear updates. Use the same last-accepted limit, at most three births, one fit per birth, and one final all-row refit. Keep the receiver gain tests and endpoint clearance unchanged. Supply the dataset interval to every fit and enforce it in every finite material trial.

- **bounded_raw** keeps the raw v2 point-atom ranking and initial jump prescription, clipped into the supplied material interval. It isolates the effect of material bounds relative to the frozen raw v2 outputs.
- **feasible_point** ranks the same sites by the squared field-error decrease attainable by the proposed disk's area times its point response at the centre. Fit the signed real material jump along that response and clip it to the interval relative to the enclosing material. Exterior births require a positive jump. Interior births may have either sign. Seed the new disk with that feasible jump.
- **feasible_disk** substitutes the integral of the Born response over the proposed disk for the point approximation. Integrate at three Gauss–Legendre nodes in squared radius and twelve equally spaced angles. The sites, candidate radii, physical jump bounds and acceptance policy are shared with feasible_point. This proposal uses the homogeneous bath Green functions. Nonlinear BEM includes all fitted interfaces when testing it.

The score is the decrease in the sum of squared complex residuals on fitting rows from adding the best feasible real amplitude. Return no update if all attainable gains vanish. There is no radius search or competing nonlinear start. The comparisons test whether the proposed combination helps on data. Disk quadrature and scalar bounded least squares are established operations.

## Budget and evidence

Use the existing 16 clean and 16 noisy development observations from activity 06. First the four designated cases, then the remaining twelve, all three arms. The budget is 96 runs, each at most 640 charged nonlinear units. Use one BLAS thread per job and up to four concurrent jobs. Preserve successes and failures by path. Freeze all predictions by condition before image scoring. Use the existing v2 raw controls without rerunning them.

From the checkout, use EMNerf Python with PYTHONPATH=solvers:. and OPENBLAS_NUM_THREADS=1. Run `python -m experiments.reconstruct_single_view.run --arm feasible_disk --budget-endpoint last_accepted --input CASE.npz --output RUN_DIR` and the corresponding bounded_raw and feasible_point commands. Raw runs go under `results/multiple_interfaces/2026-12-01_bound_material_and_inclusion_updates/{development,development_noise05}_v3/<case>/<arm>/`. Freeze with `experiments.reconstruct_single_view.freeze_predictions` using all explicit case IDs, all three arms, the original input manifests and the pinned method commit.

Report the paired primary contrast errors, background returns, overcounts and misses, work, seconds, failures and input features associated with failures. The independent scorer compares the predicted native and 15 unused transmitter fields with the common forward operator. Keep these secondary field findings separate from image-error conclusions. Use 10,000 paired bootstrap draws with seed 20261201. Any independent evaluation requires a separate freeze and release by Claude and the coordinator.

Before v3 fits, record two observation-only descriptors for the coordinator's failure analysis. Compute the root mean square magnitude of the 32 complex rows and the fraction of their energy on the receiver arc within 45 degrees of transmitter 0. Describe their rank correlations with image error separately for each condition. Use these as exploratory diagnostics on 16 cases. Neither descriptor can choose the reconstruction arm or change its settings in this activity.

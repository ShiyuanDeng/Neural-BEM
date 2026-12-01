# Compare topologies on whole held-out views

Frozen 1 December 2026 before synthetic fitting or held-out scoring. The coordinator released step 4 after all three one-start activity 04 fits passed. Codex owns the reusable experiment-side comparison and nine known-scene fits. Claude owns the physical comparisons. [Settled step 4](../01_design_pipeline_extensions/results.md) · [Activity 04 cases and limits](../04_fit_supplied_topology/plan_independent_checks.md)

## Question and public comparison

Do the training-only fits predict sufficiently different complex fields on two complete unseen transmitter views to distinguish one body, two separate bodies and a body with a core?

```python
scores = score_whole_views(observed, predictions_by_model, heldout_keys=sealed_keys)
decision = simplest_supported(scores, comparisons=comparisons, margins=margins,
                              fit_checks=fit_checks, control=control)
```

Use explicit acquisition, frequency, transmitter and receiver keys. Give every candidate exactly the measured receiver rows of each reserved view. Score its complex residual norm divided by that view’s observed norm. Keep both view scores, row counts and paired gains. Freeze split, noise, calibration, candidate specifications, stopping rules and every endpoint before opening the held-out scattered fields.

For each simpler-to-richer comparison, the gain is the simpler model’s error minus the richer model’s. Predeclare a smallest worthwhile gain and an uncertainty bound in the same units. On **each** reserved view:

- Support the addition if gain minus uncertainty exceeds the smallest worthwhile gain.
- Support an adequate simpler model if gain plus uncertainty is below that threshold for every viable addition. A verified collapse counts as the simpler effective candidate. A collapse alone cannot establish adequacy.
- A missing margin, failed fit, active endpoint bound, failed required control, or interval crossing the threshold gives **unresolved** for the affected claim. Report the actual gains and plausible alternatives. Retaining a simpler working model in that case carries no affirmative topology inference.

Separate and nested are peers. Compare them directly if claiming one placement over the other. If both beat one body and their head-to-head comparison is inconclusive, report support for additional structure with placement unresolved. Averages and training loss cannot break a view disagreement.

## Nine known-scene fits

Generate independent circular-series data at 3 GHz. Eight unit point sources and 32 equally spaced receiver positions share a 1.67 m ring. Keep relative angles 60° through 300°. With zero-based transmitter IDs use **0, 1, 3, 4, 6, 7 for training** and **2, 5 for evaluation**. Train generation materializes only training rows. Derive each view’s complex Gaussian noise from PCG64 seed `20261201 + 100*truth_index + source_id` and scale its norm to 0.001 of that view’s clean norm.

| Family | Truth in mm and relative permittivity | One starting template for all three truths |
|---|---|---|
| Disk, index 0 | Radius 23 at (2, −3), material 2.4 | Radius 30 at the origin, material 2 |
| Siblings, index 1 | Radii 16 and 15 at (0, −35) and (0, 35), materials 2.8 and 2.4 | Radii 15 at (0, −32) and (0, 32), independently free materials both starting at 2 |
| Nested, index 2 | Radius 40 at the origin, material 1.45. Radius 15.5 core at (−3, 4), material 3 | Concentric radii 38 and 13, materials 1.6 and 2.3 |

Fit each candidate to each truth using the opt-in nodal solver, CPU, one BLAS thread, 96 nodes per interface, 0.05 m per unit and band 1 on each free curve. All curves stay in the same ±75 mm box. All interior materials have the same positive domain and log-step bound of 0.25. Air is fixed at 1. Use the existing harmonic step bounds, lower-loss accept rule and resolved-clearance check. One start, 22 accepted moves and 240 charged work units per fit. The ceiling is **9 fits and 2,160 fit work units**. Keep failed endpoints and stop records. No score-driven retries.

Use a smallest worthwhile gain of 0.01 and uncertainty `2*0.001/(1-0.001)`. For frozen predictions, the triangle inequality bounds the perturbation of the paired residual-norm difference by twice the view’s noise norm, with the observed norm as denominator. Require an affirmative winner’s error at most 0.03 on each view. First apply the rule to the known disk. A false or unresolved disk control prevents an affirmative structural claim on the other truths.

Check completion and full-training B5 loss. Require improvement above 64 machine epsilons times the larger loss, or both losses at most half the squared relative noise level. Flag endpoints within 0.10 mm of the box or within 0.10 mm above the solver's pair or antenna clearance limit.

An interface is a collapse candidate when its absolute log-permittivity jump is at most 0.01 or its equal-area radius is at most 2 mm. Remove it only if the resulting topology is valid and each **training** view’s prediction changes by at most 0.001 of its observed norm. Preserve the original endpoint and its score. A negligible core, or a transparent shell enclosing a visible core, can reduce to one body. A differing initial guess or an intermediate rejected step is no collapse evidence.

## Physical comparisons owned by Claude

- At 5 GHz on `FoamDielIntTM`, fit three exact circular families with centre/radius/material coordinates and the independent series. The homogeneous disk has four parameters. A concentric core adds radius and material while sharing the host centre. An offset core adds two centre offsets. Compare core versus disk and offset versus concentric separately, and check offset versus disk. A circular-model verdict has that scope. Free-boundary claims need a comparably flexible one-body competitor.
- Claude freezes six whole training and two evaluation views and their IDs from acquisition metadata before inspecting scattered scores. Check scan direction from acquisition records. Estimate calibration from incident fields only; freeze it across candidates, including evaluation views. Copied empty-scene rows are one calibration reference. Before any fit, document antenna type, source angle, possible calibrated swap-pair evidence and its limits. Use training or independent uncertainty data only. A systematic error common to both views can survive a swap. [Measurement and control design](../01_design_pipeline_extensions/review_claude.md)
- Use the same host-centre, host-radius and material bounds, physical box, clearance rule, objective weights and effort for shared freedoms. The equal-material limit gives a homogeneous disk; zero displacement gives a concentric core. Initialize additional parameters from the simpler training fit with one declared core radius. Record actual bounds, starts, fit quality and collapse tolerances in Claude’s physical plan before calibration or fits.
- At 5 GHz on the known 2001 single rod `dielTM_dec8f`, apply the same three-model comparison with its own incident-only calibration, view split and source-angle rule (proposed current reader, 10° per label minus 2.5°). Core support is a false positive. An unresolved control cannot support an affirmative target claim. Its acquisition cannot set the 2005 uncertainty margin. Without defensible same-acquisition margins, publish comparative errors and an unresolved physical verdict.
- Proposed physical budget is six primary/control fits. If the primary result and control support the claim, independently refit the three target models at **4 and 6 GHz**, six more fits. Freeze tolerances for core radius, material and offset consistency before unblinding. Report each frequency separately.
- The SingleTX outcome is a separate 5 GHz fit with **one declared training transmitter** matching the released subset and additional complete views reserved for evaluation. Propose three more target fits and, for an affirmative one-view claim, three matching one-view single-rod control fits. Decide whether to include this branch and freeze its endpoints before opening any shared evaluation views. Otherwise defer it. A six-view verdict does not transfer to one view. Claude and the coordinator will set the physical work-unit cap and authorize any conditional fits before scoring.

## Commands and evidence

Use `experiments/compare_interface_topologies/run_known.py train --output "$OUT" --truth <family> --model <family>` once per pair. Commit and push each run’s inputs, settings, training checks and endpoint by path. Then run `freeze --output "$OUT"` to hash all nine endpoint records and checks. Only `score --output "$OUT"` may generate the two reserved synthetic fields. It must verify the manifest first.

Set `OUT=results/multiple_interfaces/2026-12-01_compare_held_out_views`. Keep per-view arithmetic, fit eligibility and explicit decision reasons beside the frozen endpoints. Write the known-scene report in this activity. Claude keeps a separate physical plan and report.

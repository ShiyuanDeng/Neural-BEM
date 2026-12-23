# Review of E1 plan 01 · choose views on the measured nested target

**Hold before production.** The data check can admit a clearly worse fit, and the
held quantity can change during a refit. Both can change the first pick. Keep E2.

Reviewed by `reviewer-codex` on 23 December 2026 at [plan](plan.md) revision
`af0d130aa`, against the [updated brief](../brief_reviewer_codex.md), the
[investigator brief](../brief_investigator_fable.md) and the local
[instructions](../source_experiment_instructions.md#e1-choose-views-on-the-measured-nested-target-replay),
lines 8–42. I checked saved records and CPU geometry only. No fits or GPU.

## Must fix before running

### 1. Set the data check independently of known rod errors

Lines 64–65 and 131 say the two cutoffs were set knowing which fits placed the
rod. That leaves a route from the published object into the decision to use a
rival. Freezing the code now prevents later tuning but cannot remove that choice.

**Change the factor of two.** Twice the best root mean square misfit permits
four times its squared misfit M at the same eta. It can call two poor fits
rivals when neither explains the row well. The best residual includes fitting
and model error. It does not measure the noise separately.

For example, on view 4 the [saved hosted endpoint](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/part_a/FoamDielInt/host_1view/host_1view_tx04/record.json)
has relative misfit 0.429 and the [single-view fit](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/maps/boundary_fit/FoamDielInt_tx04/receipts/all_rows/result.json)
has 0.247. The former clears twice the latter. This is a pairwise illustration
at 64 nodes, before the new lone fit and the other checks.

I recommend reusing [activity 04's existing 1.05 multiplier](../../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md#L79)
as a **relative tie** for this screen. It predates this choice. Its original
use was model selection. It has no statistical coverage claim. Keep absolute
misfits and ratios visible even when no rival qualifies. Do not tune for coverage.

Filter invalid scenes first. At each resolution compare root mean square misfits
to the best valid value there on S. Require both object 1 and the rival to pass
at both resolutions. Pick the lowest 64-node misfit among eligible states, then
the lowest eligible differing state. Fix ties by a stable state ID. Flag a
disagreement leaving no eligible best as unresolved.

For distance use the acquisition wavelength divided by ten, computed from the
row wavenumber alone, about 6 mm. Keep the disclosure of prior exposure. Do
not justify the cutoff by the published rod or observed placement errors.

### 2. Match the held quantity to what makes the states differ

**Holding place and outline with size free is a restricted test of place.**
It suppresses ways the rival could fit. Even with perfect search it can
overstate separation compared with holding just the centre.

- For a centre dispute, hold the rival's mode-zero centre, leave its other
  shape changes free where possible, and check the achieved centre on every
  retained solution. Identify the wall before changing materials. If the
  quantity is the *densest* centre, a different wall becoming densest can undo
  the constraint. Check the same densest rule again, including ties.
- If only wall count differs, hold the count and let centres and shapes move.
  A fixed topology already preserves the formal count. Flag walls that lose
  contrast. State which dispute takes precedence if both differ, for example
  centre first. Use the same constraint in quick and full refits.
- If exact centre-only fitting is unavailable, declare the band-0 restriction
  as an approximation before running. Report its extra restriction and check
  drift against a fixed numerical tolerance. Do not call it a free outline
  refit or assume it fixes the normalised outline exactly.

The [B6 coordinates](../../../reference/inverse_information_chain.md#b6-optimizer-coordinates--complete-trial-geometry-derivatives)
are normal moves. [Slider preparation](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92)
maps them to curve coefficients. [C10](../../../../solvers/bem_inverse/region_update.py#L218)
applies the move. E1 uses this region path, outside the default TG-002 fit.

I applied one +1 mm band-0 move to the densest wall of each saved
`host_1view` endpoint and activity 37 single-view scene. Over 16 outlines,
mode-zero drift stayed below 0.000001 mm. After removing the centre and
matching coefficient norms, the remaining coefficient difference reached
0.0265 mm on activity 37 view 8. This checks one move, not a whole refit.

### 3. Fix the stop decision and the failure cases in advance

Use the **first added view** for the decision. All rules then face the same
seven alternatives at each start. Show the same two tests at steps two and
three against each rule's current alternatives. Later results cannot replace
the first verdict.

Keep the user's six of eight and strictly lower mean on **all eight** starts,
including prescribed fallback picks. Separately show how often a rival was
used, how often it changed the farthest pick, and the paired outcomes there.

| First added view | Decision |
|---|---|
| Information gain passes | Report its pass independently of rival coverage. |
| Information gain fails, full gap used a rival at least four times | Apply the full rule's eight-start result. If it fails too, stop the active line and keep E2. |
| Information gain fails, full gap used a rival fewer than four times | Report the eight-start rule result **by fallback** and the full gap **not tested on this target**. Keep E2 and refer the active decision to the user. Do not declare both failed or advance on fallback. |

Four is a reporting convention. Even four real picks can leave fallback
decisive. Show the counts if information gain passes too. No rival found in
this pool cannot establish uniqueness or a missed fit. Remove that inference
from line 132.

Keep failed slots in the record. Apply the 512-point crossing check to all
retained scenes, including shared solutions, full-gap minima and read-outs.
A missing candidate score, failed search or incomplete reference ranking is
an incomplete comparison. Never make it a large gap, a dropped start or an
ordinary no-rival fallback. Fix candidate-score ties before seeing outcomes.

### 4. Guarantee six different starts and isolate each choice

A lone wall held at band 0 has no other walls or materials to change. Several
listed starts then coincide. If its material already equals one of the five
values, even the original plus those five give at most five distinct starts.
Deduplicate by actual scene, add a fixed reserve list within bounds and record
six valid distinct launches per candidate before sharing. Count the unchanged
rival itself among feasible scores so the search cannot return a worse minimum.

Share only predictions and solutions from the same S, object pair and
constraint. Never share measured refits from a larger set. The two extra
starts may come from other candidates' synthetic rows. Record their sources.

## Decisions on the nine choices

| # | Decision | Reason or change |
|---|---|---|
| 1 | Accept with a check | Use only the exact S, from starts in S. Include the named warm-up and single-view scene only for their own row. Deduplicate. Keep the hosted read-out separate from the best state used to choose. |
| 2 | Change | Use the pre-existing relative tie above. Show both node counts and the best absolute residual. |
| 3 | Change the basis | Use wavelength alone for distance. Treat wall count as its own dispute. |
| 4 | Change | Match the disputed quantity in both scores. Label a band-0 approximation and verify what stayed fixed. |
| 5 | Accept | Use the stated metre and log-permittivity scales consistently in H. Keep the prior out of M and the data check. Information gain uses object 1 with nothing held. |
| 6 | Accept | First addition decides. State the fallback decision above before running. |
| 7 | Accept | Restart from j's warm-up each time to reproduce activity 04. Check the saved warm-up and all 32 base cases as proposed. |
| 8 | Accept | Only the full rule's own path needs full scores. Score every remaining candidate there. The hosted tree still supplies every reference rank. |
| 9 | Omit the extra fits | A state failing the data check answers a different question. Up to 1,152 more fits cannot rescue an untested score and invite a second apparent verdict. Save the closest excluded state's misfit ratio and reason only. |

## What can reach a pick

I found **no direct dependence on an unopened scattered row** in the stated
pool, eta or farthest fallback. Use the old rows' norms and residuals only.
For a new row use known geometry and object 1's predicted norm, fixed across
starts and refits. Use that same scale in every candidate score. Treat eta as
a residual scale. It cannot support a noise probability.

There is a code boundary to check. [Activity 04's driver](../../../../experiments/join_measured_views/candidates.py#L263)
reads all eight rows and saves all-row residuals. Its [endpoint choice](../../../../experiments/join_measured_views/candidates.py#L292)
indexes only the fitted rows. The [frozen calibration](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py#L129)
uses incident fields across the table, independent of the target scattering.

Give the picker only S, eligible scenes and acquisition geometry. Do not pass
all-row diagnostics, truth scores, maps or measured candidate norms. Test by
masking unopened scattered values and truth scores after caching the fits.
The eligible states, scales, scores and picks must be unchanged. Lock picks
before truth scoring. Farthest ties use cyclic order from j.

## Checks and reporting notes

- Counts agree at 512 hosted and 232 lone fits, 92 decision sets and at most
  1,152 full-rule fits for eight launches per candidate. The saved Part A
  records average 6.2, 11.8, 14.9 and 4.3 seconds for hosted one, two, four
  and lone two views. The two full-gap timings support an estimate, never an
  eight-second ceiling. There is no hard deadline.
- Count wall time, factorisations and individual right-hand sides for the
  tree, scoring, checks and held refits. On this non-default region path,
  [B7's reciprocal batch](../../../../solvers/bem_inverse/continuation/region_forward.py#L88)
  reuses the factors with one column per receiver, 241 here. A batch is
  neither one right-hand side nor a new factorisation.
- E1 replays measured data. The prediction at a is the specified noise-free
  look-ahead. No simulated target is being generated for recovery.
- Use strict midrank comparison with the middle rank, including fractional
  ties. At six candidates rank 3.5 is exactly middle. The stated chance
  numbers check for independent uniform picks without ties. Report the
  random path average separately from the same-S mean used to judge each pick.
- Add the exact launch and reporting commands before production. Fix the
  plan's code link to [candidates.py](../../../../experiments/join_measured_views/candidates.py).

# Review of the activity 38 plan before the freeze

**Verdict: hold.** Five findings must be fixed before the freeze (1 to 5). None needs a fit or a new scene, and none changes the question. Freeze once one commit carries them.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 12:20 to 13:10 UTC.
- Reviewed: [`plan.md`](plan.md) at `5d0ae96d4`, the code and saved scores it names, and the coordinator's decisions of about 12:30 UTC (`9e8ad8a72`). Read-only. Nothing was read outside the checkout, and no fit or solve was run.
- I also looked at step 0's output, [`control_ranges.json`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/control_ranges.json) (radius 0.16 to 0.39 m, extent 0.92 m), because it changes findings 1 and 2. I did not review the uncommitted runners in `experiments/test_off_distribution_cylinders/`.
- The user's measure is image error, or area error, of the material map. The plan follows it.

## Must fix before freeze

**1. The pixel solver's iteration limit was set for contrast up to 0.5. In the high-permittivity groups, BIM and the selector can fail on that limit rather than on their method.** Must fix before freeze.

- BIM's forward solver is the 64 × 64 pixel solver ([`classical.py:104`](../../../../experiments/single_view_development_baselines/classical.py)). So is the selector's replay ([`prior_correction.py:24`](../../../../experiments/reconstruct_single_view/prior_correction.py)). It allows 40 × 10 GMRES steps to a relative tolerance of 1e-9, and raises an error otherwise ([`classical_geometry.py:47-51`](../../../../experiments/single_view_development_baselines/classical_geometry.py)).
- At contrast 0.5 or less it needed 60 to 164 steps ([activity 07](../07_compare_budgeted_endpoints/results_classical_development.md), line 13). The +2.0 group has contrast 2.0 to 2.5 on discs up to 0.78 m across. That is about two wavelengths inside the material. BIM's own iterates may reach the new limit of 4.0.
- What a failure does under this plan:
  - A failed BIM run is scored as the empty map, 1.0 ([plan.md:163](plan.md)). Then "ours beats BIM" in that group comes from the step limit.
  - A failed replay of the fit's map makes `_select` keep the April map ([`prior_correction.py:217`](../../../../experiments/reconstruct_single_view/prior_correction.py)). The selector then reports April's map, clamped at 1.6, and the 0.5 rule reads that as "ours does not recover".
- The plan sets neither the limit for this activity nor how such failures are read. Step 2 allows "a code fault … is fixed" but bans setting changes. A higher limit found during the throwaway run could be called either one.
- **Fix:**
  - Before the freeze, set one limit for this activity. Use it for BIM, for the replay and for the field check alike.
  - Test it on the worst case the draw allows: two 0.39 m discs at 3.5, and a 0.39 m disc at contrast 4.0 for BIM.
  - Report forward-solve failures per method and group.
  - Write the rule now: a lead over a comparator whose run failed numerically on more than a set number of rows is reported as "the comparator failed numerically", not as an advantage.

**2. The series' order limit of 140 cannot be reached in double precision for close discs, and a scene that fails "stops the run" with no rule after that.** Must fix before freeze.

- [`cylinder_series.py:96`](../../../../experiments/predict_separated_rods/cylinder_series.py) evaluates `hankel1(m - n, k·b)` for |m − n| up to twice the order. At order 140 this exceeds the double range for any two centres closer than about 1.95 m, which is nearly every pair in the box. I estimated this from the large-order form of the Hankel function; I did not run it.
- At the 0.0635 m gap the overflow starts near order 95 for two 0.16 m discs, and near order 105 to 113 for pairs with a 0.39 m disc.
- A rough estimate of the coupling decay suggests a 0.39 m disc 0.0635 m from another needs an order above 100 to reach the 1e-9 change of [plan.md:93](plan.md). The loop raises the order 27, 47, … 107, so such scenes may fail after the freeze. With step 0's radii, the 48 multi-disc geometries will hold such pairs.
- [plan.md:64](plan.md) ("the series converges at a moderate order") was written before step 0 measured radii up to 0.39 m. The fallback had 0.25 m.
- **Fix:**
  - Before the freeze, run the generator's own loop on the worst case of the draw: two 0.39 m discs and a 0.16/0.39 m pair at the minimum gap, at 1.5 and at 3.5, and one tight cluster of three.
  - If they fail, change the rule now. For example: a 1e-7 change target, still far below 5% noise; a gap that grows with radius; or bounded Hankel ratios.
  - Correct the limit number.
  - Say what happens if a scene still fails after the freeze. For example: the run stops, and a new draw rule or seed is frozen before any method sees any row.

**3. The data-format check cannot see two conventions that would shift every group: the noise size and the grid.** Must fix before freeze.

- **Noise.** [plan.md:61](plan.md) leaves out the ÷√2 split between the real and the imaginary part. The release's definition has it ([activity 06 plan](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md), line 127; [`neutral_inputs.py:78`](../../../../experiments/reconstruct_single_view/neutral_inputs.py)). Without the split the noise is 7.1% instead of 5%.
  - The field check compares clean rows only.
  - The network check allows 0.15, about two standard errors (finding 10). It would very likely pass.
  - The "control" would then lie outside the networks' training noise, and every comparison against it would carry that.
- **Grid.** The October runner takes `grid_x_m`/`grid_y_m` from the input file as its input coordinates ([`october.py:94-95`](../../../../experiments/single_view_development_baselines/october.py)). The truth map is drawn on the same arrays.
  - The field check uses those arrays on both sides, so a half-pixel offset or a 2/64 against 2/63 spacing passes it.
  - The coarse network check would likely pass it too.
- **Fix:** add two tests to step 2:
  - The generator's noise, for a given clean 32 × 16 block and seed, equals the activity 06 rule exactly: level × RMS ÷ √2, `standard_normal((2, 32, 16))`, column 0 kept.
  - Every non-field entry of an input file is byte-identical to an activity 06 development export: grid, receivers, source, strength, frequency, wavenumber, and the time, incident and axis conventions.

**4. The noise group runs the October release at 5% when that release also offers weights trained at 30%. The advantage wording would then mislead.** Must fix before freeze.

- [plan.md:84](plan.md) calls 30% "the release's own second noise level", and [plan.md:258](plan.md) leaves those weights out.
- The wording table ([plan.md:194](plan.md)) would still write "Off the training distribution, ours leads" for this group. For October, 30% noise is inside what the release trained on.
- **Fix:** write the noise group's wording now. It reads "against the 5%-trained weights; the release's 30%-trained weights were not run", and this group is not called off the release's training distribution for October.
- Running the 30% weights instead would need a retrieval outside the checkout. That is for the user (see the list at the end).

**5. The plan at `5d0ae96d4` does not carry the coordinator's later decisions or step 0's numbers, and one reference number is still open.** Must fix before freeze.

- Write these into `plan.md` and "Who chose what" before the freeze, so that `freeze.json`'s plan commit holds them:
  - Step 0 may read the 64 open scenes' truth through `neutral_inputs.load_archive`. So the fallback in [plan.md:72](plan.md) is no longer a live branch.
  - Each method's absolute error norm per group is reported as a diagnostic.
  - BIM is named "BIM, 10 updates".
  - Step 0's ranges (0.16 to 0.39 m, extent 0.92 m), with their effect on findings 1 and 2.
- [plan.md:108](plan.md): "its saved development rows are added by the same rule" leaves October's reference open. Write the rows (the two one-cylinder development rows, if those are meant) and the final mean and spread before the freeze.

## Notes

**6. Inverse crime: none.** Note.
- The data come from the exact series, which uses numpy and scipy only ([`cylinder_series.py:23-24`](../../../../experiments/predict_separated_rods/cylinder_series.py)).
- The fit solves with our boundary elements. BIM and the replay use the 64 × 64 pixel solver. The networks were trained on that pixel solver's fields. No method shares the generator.
- Two leanings remain, and the plan states both ([plan.md:97](plan.md), [plan.md:252](plan.md)):
  - The fit's shape class is the scenes' class: true circles of one material.
  - The pixel methods meet exact rather than pixel-solver fields.
- Put the twin-row network difference beside every lead over a network in the report.

**7. Truth and test range: they reach no method.** Note.
- The 1.0 to 5.0 bound reaches the fit through the input file ([`run.py:146`](../../../../experiments/reconstruct_single_view/run.py)), the same in every group.
- April keeps its own 1 to 1.6 clamp from its settings file, not from the input.
- October reads only the field and the grid ([`october.py:84-95`](../../../../experiments/single_view_development_baselines/october.py)).
- BIM's contrast limit of 0 to 4.0 matches the bound. The locked package, which knows the range, is a diagnostic only.
- The fit does not read the noise level. [plan.md:124](plan.md) "No method is told a scene's group" is nearly right: the noise entry states the level, so the 30% group is visible, though no method uses it. Make `case_id` and `dataset` group-neutral as well.

**8. The fit has a starting limit of its own.** Note.
- A new body starts at most 1.5 × the host above the host, so at ε ≤ 2.5 in air, before the bound is applied ([`single_view.py:71-79`](../../../../solvers/bem_inverse/single_view.py)).
- In the +2.0 group (3.0 to 3.5) every body starts below the truth and must climb in the refit. That is not a leak.
- If the fit loses in that group, the report should name this limit. The fit's gain thresholds and work limits were also set on scenes at 1 to 1.5.

**9. The plan's numbers check out.** Note.
- April's reference, 0.296 ± 0.194 on 20 rows, and the shares 20, 20 and 21 of 64: activity 34 [`per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/per_row.csv), 5% rows. 137 cylinders from 1.003 to 1.500.
- October's reference, 0.407 ± 0.192 on 10 rows: activity 12 [`per_case.csv`](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/scores/per_case.csv), `evaluation_noise05`, arm `october`.
- April's 0.410 on 14 rows ([activity 34](../34_diagnose_the_cylinder_misses/results.md), line 19).
- The 2.6 and 2.1 standard errors. The clamp line, 0.40 at 2.0 and 0.70 at 3.0.
- The 0.0635 m gap, which is two pixels of 0.031746 m.
- 0.10 as activity 34's large miss, and 0.5 as activity 37's "not a recovery".
- The budget sum of 18 + 360 + 72 = 450.
- I did not check the investigation total of 5,153.

**10. The network check catches only gross faults, and that is acceptable.** Note.
- With standard errors near 0.06 to 0.07, a true shift of 0.15 would pass about half the time.
- It catches flips, swaps and scale. The field check carries the convention test.
- Finding 3 covers what neither check sees.

**11. Area error at the truth level compares different supports across groups.** Note.
- The true support is the pixels at or above half the scene's largest contrast ([`rescore.py:89-90`](../../../../experiments/rescore_blind_tests/rescore.py)).
- Example: in a control scene with discs at 1.05 and 1.45, the weaker disc is outside the support. At +0.5 (1.55 and 1.95) it is inside.
- April's area error in the +1.0 and +2.0 groups is set largely by its clamp.
- Area enters no rule, so this is only for the report. The "every cylinder" reading already in `rescore.py` would show it.

**12. Near-invisible discs in the control favour the fit.** Note.
- The noise scales with each scene's own field, so a disc at 1.011 is seen at full signal-to-noise. On release scene `c0910` the fit scored 0.003 and April 1.00.
- About one control disc in ten is below 1.05. This raises the networks' control error, so their change from the control looks smaller.
- The coordinator's absolute-norm diagnostic helps. Also say it in the report.

**13. Reading rules: sound, with three small gaps.** Note.
- **What is sound:**
  - Settings come before scenes, and maps are locked before scoring.
  - A run is repeated only if its process died, and the first output stands.
  - Failures count as empty maps.
  - The interval method and seed are fixed.
  - An advantage needs all three comparators, and ours must be below 0.5.
  - All eight group-and-method readings are reported.
- **Gaps:**
  - State that the summary names the fit and the selector side by side in each group, so no headline comes from the better one alone.
  - State whether the 0.5 floor also applies to the control group's reading ([plan.md:199](plan.md)).
  - Report the gap to the clamp line beside every lead over April in the +1.0 and +2.0 groups. That lead is largely the clamp, as the plan says.

**14. Pairs closer than the fit can draw.** Note. The draw allows a 0.0635 m gap, but the fit keeps its bodies about 0.08 m apart ([plan.md:64](plan.md)). Report how many geometries have such a pair, and their errors apart.

**15. Power is enough.** Note.
- With 72 paired geometries and the paired spreads seen before (0.2 to 0.3), intervals are about ±0.05 to ±0.07.
- That resolves leads of 0.1. "Keeps" is resolved for changes under about 0.04; otherwise the result is "unresolved", which is the honest reading.

## Fine as written

- Questions, groups and shifts. The shifts come from documented ranges only, and are paired by geometry, one change per group.
- The independent generator and the convergence and interface checks.
- The data-format check as a stop before any fit, with conjugate and reversed-order comparisons.
- One wide bound for every method that takes one.
- The thin runners around frozen cores, tested against saved maps.
- The locked package kept as a diagnostic.
- Truth kept in `truth_scoring_only/`, and the order of work.

## Checks that need a read outside the checkout (for the user)

1. Whether the release draws cylinder truth maps by "grid node inside the disc". This sets the networks' best possible error on our truth maps.
2. Whether the April release has 30%-noise weights, and the retrieval of October's 30%-noise weights (finding 4).
3. The paper appendix's count, radius and position ranges, to confirm that step 0's measured ranges stand for the training ranges.
4. The hashes of the outside code in the freeze: `eispy2d`, the April release and the Gau-Gal loader.

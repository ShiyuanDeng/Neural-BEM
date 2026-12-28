# Check the geometric explanation on the earlier shapes

28 December 2026. The user's “go” covered shape-model error and
curvature warnings. I chose a follow-up on previously released results
to see whether [the calculation](../10_explain_straight_probe_warnings/results.md)
depends on one object's geometry. The original band hits and warnings
are known. No new observations, solver calls, profiles or tuning.

## Questions and comparisons

1. Apply the same second-order normal displacement and area adjustment
   to all four earlier A and C comparisons in
   [activity 08](../08_check_a_wider_shape_family/results.md#what-the-controls-say).
   Use the original 100 local draws in every row. The earlier objects
   were selected after coverage failures. Report them individually.
2. Does the explanation pass the same descriptive check on the weakest
   direction? For each C row require smaller median absolute log error
   than the original and both signs within a factor of two for more than
   half of candidates. Retain unavailable directions as failures and
   also report the fraction among pairs with both probes evaluated.
   Compare the joint distances where truth has coordinates.
3. Repeat the [signed error decomposition](../09_separate_shape_bias_from_noise/plan.md)
   and width swaps for both families on shared candidates. Count
   unresolved projections separately. Keep the original hit and
   abstention counts on all attempts.
4. Would accounting for geometry in just the warning make the returned
   outline bands reliable? For a diagnostic count only, divide the
   observed rise on every joint axis by the geometric prediction in
   place of the linear one. Retain the original factor limits, scalar
   checks, additional warnings and candidate requirements. Missing
   values and invalid probes still block a return. Compare the original
   and hypothetical sets with every attempt in the denominator. Show
   gains, losses and misses. Include 10's controls using the saved
   probe readings. A newly admitted miss disproves a guarantee on these
   cases. No new coverage rate can be inferred from these selected cases.

## Records and commands

Read the 400 earlier pairs from 03 and 08, and the 400 comparisons
already scored in 10. Check input hashes. Use a single CPU thread.
The new [files](../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/)
contain the summaries, scores and input hashes. Reuse the already
checked geometry and test the warning substitution on known inputs.
Keep all original files unchanged.

```bash
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 PYTHONPATH=solvers:.
py=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$py" -B -m unittest experiments.check_archived_shape_warnings.test_report
"$py" -B -m experiments.check_archived_shape_warnings.report
```

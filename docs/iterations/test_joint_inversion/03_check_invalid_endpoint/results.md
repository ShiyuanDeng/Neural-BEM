# Keep the last valid estimate and charge all exposures

1 January 2027 · [Plan](plan.md) · [Offline check](../../../../results/joint_inversion/2027-01-01_check_invalid_endpoint/check.json) · [Original trace](../../../../results/joint_inversion/2027-01-01_check_local_solver/check.json)

**Keep.** The corrected check separates four paid links from the
three-link fallback. At 16,384 points the final outline crosses itself.
The last prior outline is simple. The deployable estimate had loss 0.0422,
historical area error 0.0432, relative material error 0.00194 and boundary
p95 of 5.14 mm (0.103 radii). The rejected outline alone scores loss 1.
This single circle has no paired comparator or population interval.

Both hidden fills gave the identical choice. All six pairs of endpoint
losses reproduced. The small Jacobian call used five factorizations
and 60 right-hand sides. The original budget checks passed. Identity,
translation and invalid-polygon scores passed. Offline wall time 2.29 s,
peak RSS 712,688 KiB. No refit.

The three shapes agreed across reference calculations within 3.3 × 10⁻¹²
noise SD. Zero-scatter amplitude was below 1.5 × 10⁻¹⁷. Across both
representable shapes and both meshes the largest relative derivative
error at the two smaller steps was below 4.9 × 10⁻⁷. Tx and Rx derivatives
used independent modal differences. Shape and material used nodal columns.

Proceed to [paired timing](../04_time_paired_fits/plan.md) with
`bash experiments/joint-inversion/local/cpu.sh timing.py --pairs 5`.

# Check the eight supplied shapes

1 January 2027 · Parent [16](../16_test_double_time/results.md) · Coordinator

User “do the new geometries now” and “do it quick”. This authorizes
the supplied contours and fresh simulated validation for this study.
Keep the one centred start, no grid, no measured data or TG reserve.
I take over the new blocks and ledger while Placement is idle.

Do the earlier gains from fixed quadrants plus 45° survive changes
in geometry? Expect an improvement over adaptive positions and uniform
spacing. Retain the staged schedule, frequency-only combination and
full joint rule as controls. Use the unchanged activity 14 methods,
contrast 4 (interior 16, outside the nominal range), ring radius
300 mm and noise seed 2027010102. Five pairs, 25 readings and
0.9265184944088105 s online. Nine available frequencies. Charge
choosing and fitting, exclude simulation and scoring. No retuning.

Use all eight starter smoke contours, one noise draw. Manifest SHA-256
e8dc6c3dda6093636e4178b2f44bbac5c81fcebe3b373b14d9feffb9ae543ba0.
Verify hashes, orientation, physical clearance, vertex reconstruction
and forward refinement. Draw equivalent radii 55–75 mm, offsets
22–38 mm and independent pose angles with seed 20270117 and split
and index. Preserve original polygons for scoring. Use opaque IDs.
Check all exposures and deadlines. Keep failures. Compare loss as
one minus IoU. Failure means invalid, loss at least 25% or material
error above 20%. Look for a 5% relative mean reduction with positive
paired interval and no higher failures. Smoke checks execution only.

Source 3353e85ed plus fresh.py. Use float64 with one thread per
worker on distinct CPUs, one matched block per worker, shuffled
methods. Parallel timing is exploratory. Allow 30 s and 20 MB for
48 paths. No duplicate launches. Resume only missing complete blocks
with --resume after checking hashes and processes. Output under
results/joint_inversion/2027-01-01_fresh_smoke. Run from repo root.

`bash experiments/joint-inversion/local/cpu.sh fresh.py smoke`

## 12:30 UTC · Repair the warm-up clock before screening

Initial smoke finished with six warm-up overruns and two starts
outside the permitted ring. Keep the complete first pass, including
its errors. Check the same clock before each warm-up factorization
using the same 50 ms return allowance. Timeouts without a checkpoint
and invalid starts get loss one. Keep original solver decisions.
Repeat all 48 paths in 2027-01-01_fresh_smoke_checked with
`bash experiments/joint-inversion/local/cpu.sh fresh.py smoke`
after the driver update. Allow another 30 s. Use that driver for 18–19.

# 51 · Choose links that can cancel a shared angular response

31 December 2026 · investigator-fresnel · before scoring [50][50]

The coordinator asks for a credible repeatable result on fresh choices,
including the alternative centre and shape only. The primary 5% goal
remains the area at publication without alignment. No choice or tuning
may use a reference or any withheld score. Keep [46's constraints][46],
[49's adaptive smoothing][49] and [50's calibrated forward model][50].

## Why this test

In [50's acquired evidence][fresh] a fourth link with the original
separation moved the radius by 0.04 mm. Opening another separation
moved it by 0.56 mm and a second reading there moved it back by 0.56 mm.
[The replay][replay] kept a 2.26 mm local shift, compared with 0.16 mm
on [fixed][fixed]. In [the three starting phases][phase] position can
be estimated conditionally on common angular response without knowing a
complex gain. Can that cancellation guide more stable fresh choices?

## Single proposed policy and replication

- Change choice only. Fit with exactly 50's general radial shape, free
  material, gain, angular phase adjustment and stage rules. For ranking
  alone allow an arbitrary common complex factor at each frequency and
  signed separation. Take angular differences of the relative complex
  derivative to eliminate it. Weight by predicted amplitude squared over
  46's working variance. This is the projected data information after
  removing the two common real columns. Unknown measurements never enter.
- A first reading at a new separation has zero information under this
  conservative rule. Rank all available candidates and retain these zeros.
  It favours matching existing angular separations and may lose material
  accuracy. Do not impose the fixed directions. Use 49's worst prior-link
  deletion radial risk in the remaining physical coordinates, with
  50's current widths. Check all nonzero scores by a direct projection.
  Save the winning grid before decoding. Recompute after every purchase.
- Start with the full measured pool less 144 held keys and used readings.
  As a predeclared replication, use two complementary transmitter masks
  for additions only. One allows nominal multiples of 20°, the other
  those ending in 10° modulo 20°. This produces two disjoint sets of
  additions without relying on any earlier winner. Keep all three paths
  and show overlaps. Each uses exactly six links. No pooling or picking.
  Reuse 50's fixed control and previously computed identical prefixes.
- Check repeatability using the three actual returned polygons, their
  pairwise symmetric difference divided by mean area, centre distances,
  material, acquired error and deletion sensitivity. For an alternative
  5% result require every fresh path to reach 5% against that reference.
  Report shape only separately with the same criterion. Neither replaces
  the primary test. This is sensitivity on one archive, not three rods.
  Check the withheld field cost of giving up separation diversity.

## Budget

Three fresh paths, at most nine new stages. Limits as in 50. One thread,
same three-link fit, 120 accepted moves and 300 trials per stage at most,
actual 48/96 fields and shifted geometry checks. Save clocks, steps,
checks and failures. Freeze, commit and push before the one report on the
144 links. Prior summaries have been seen. No shape translation and no
use of reference data for selection, fitting or tuning. No page or shared
changes. Run in [46's environment][46] and [keep all records][out].

```bash
python -m experiments.choose_next_pair.matched_rod freeze
python -m experiments.choose_next_pair.matched_rod score
```

[46]: ../46_recover_coarse_rod/plan.md
[49]: ../49_stabilize_rod_outline/plan.md
[50]: ../50_check_rod_phase_and_position/plan.md
[fresh]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/fixed/return.json
[replay]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/replay49/return.json
[phase]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/phase_position.json
[out]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/

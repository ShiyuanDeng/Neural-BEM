# 57 · Diagnose the small rod movements and sparse score map

31 December 2026 · investigator-fresnel · [Film under discussion][56]

“youd thought this is a easy scene? but the shape stopped moving after
first stage, and the information gain heatmap shows mostly blank. also
i cant see the candidates curves. investigate why”

Use only saved [50 fixed][fixed] and [51 full][full] stages and grids.
Trace the centred start, band-1 warm-up, three-link return and each added
link. Check accepted steps, decreasing cost, stops, actual boundary motion
in mm, shape departures and smoothing. Distinguish repeated information
from a stall. Count positive, zero, missing, withheld and used keys.
Compare the actual objective and saved states with earlier candidate curves.

One read-only check from the repository root in gf5. Use Python to read
the stage paths in both return.json files and the three choice files,
evaluate the stored radial series at matching angles, and count saved
cells. Use `rg -n` on the linked drivers for the method. Success means
accounting for all 20 steps per side and every grid cell and explaining
which candidate outlines existed. Write results.md here. No fits, ranking,
withheld access, page or default edits. The coordinator checks the film.

[56]: ../56_show_place_and_size_of_measured_rod/results.md
[fixed]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/fixed/return.json
[full]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/return.json

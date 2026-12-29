# Time one separate kite draw

29 December 2026, 20:57:32 UTC · [Plan](plan.md) and code pushed at
`dc6205bbe` before simulation. Draw 0 only, one CPU worker and one
numerical thread. Draws 1–100 have **not started**.

The [command][log] took **52.4 seconds** including startup. The
[worker][state] used 49.6 CPU seconds. Search and width matching took
44.1 seconds elapsed, the stand-ins 4.8 and scoring 0.9. Allow
**about 8–12 minutes** for 100 draws on twelve such workers. At this
one draw's cost the work is about 1.38 CPU hours, or nine batches of
about 50 seconds each. Variation across fits and shared CPU load could
change that estimate.

The [classification][classification] was saved before [scoring][score].
Four of 16 initial sides stopped without a bracket. The [expansion][search]
met both stability checks. The true state passed at both resolutions
(36.894 against 43.773). At **5.660 mm mean width each**, both the
expanded range and the plain band held all 4,096 true samples.

The [local check][check] found gaps despite stability. At **5.660 mm**
the expanded range held 141 of 146 passing scattered shapes and 90 of
100 passing edge shapes. The largest misses were 0.74 and 1.32 mm.
This one draw is excluded from the coverage test. No rules changed.

[log]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing.log
[state]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing/state.json
[classification]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing/classification.json
[score]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing/scores.json
[search]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing/0/expanded/state.json
[check]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/timing/0/standins.json

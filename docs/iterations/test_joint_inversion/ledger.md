# Test joint inversion on TG-002

Investigator-placement owns local checks, paired runs, splits and evaluation.
The coordinator owns [01, supplied examples](01_check_supplied_examples/plan.md).
Use only TG-002, one centred start. No grids, restarts or external sets.
The package's independent cohorts are outside this scope.

[Smoke](smoke.json) has eight seen objects. [Reserve](reserve.json) has two
other TG-002 objects. Keep them out of development. All repeats of a
shape stay together. These ten historic objects cannot support a fresh
population claim. Seed 2027010101 assigned opaque IDs. Only the evaluator
and simulator open the manifests. Treat the earlier 0.1036 and 0.0942 area
errors and 8,722 versus estimated 3,500 factors as historical claims only.

| Batch | Parent | Split and comparison | Gain in shape loss | Time ratio | Added failures | Decision and next |
| --- | --- | --- | --- | --- | --- | --- |
| [R00 local](02_check_local_solver/results.md) | 01 | First three smoke cases, one circle fit | — | — | One crossing | Revise the checkpoint assertion in 03 |
| [R00 fallback](03_check_invalid_endpoint/results.md) | 02 | Same saved trace, 2.29 s wall | — | — | Invalid endpoint kept | Keep fallback, charge 4 links. R01 main cap next, about 75 s |
| [R01 five links](04_time_paired_fits/results.md) | 03 | Eight smoke shapes, uniform terminal vs adaptive. Wall 63.34 s | 0.0109 [−0.0146, 0.0409] | 2.43 | 0 | Keep controls, freeze T5 0.9265184944088105 s. R02 saved actions about 5 s then matched timing and order |
| [R02 diagnostics](05_check_action_risk/results.md) | 04 | 32 saved transitions, 7.27 s wall | 1 hard harm, residual caught it | — | No live change | Inconclusive, no veto. R03 five-link timing and order, about 1 min per draw |
| [R03 timing and order](06_compare_link_and_mode_timing/results.md) | 05 | Eight smoke, draw 0, fixed to early held. Wall 49.38 s | Hard four −0.0016 [−0.0048, 0.0000] | Hard median ratio 1.30 | 0 | Inconclusive. Fixed held gained 0.0269 on hard four, driven by star. Repeat all in 07 unchanged, 65–90 s |
| [R03 paired repeat](07_repeat_on_paired_noise/results.md) | 06 | Eight smoke, draw 1 wall 60.12 s. Both draws, fixed to early held | Hard +.02180 [≈0, .06538], −.00303 vs X | 1.318 | −1 of 8 | Retire early held. Late gained .05134 vs fixed, driven by star. Check late on four untouched hard draws in 08 |
| [R03 check late](08_check_late_on_fresh_noise/results.md) | 07 | Hard four only, fresh draws 2–5, fixed to late, 93.96 s | +.04622 [−.00078, .13877], +.01286 vs X | 1.498 | −3 of 16 | Keep late as incumbent, X as position control. Star beat both terminal controls 4/4, lost to X 3/4. Late held failed hook 3/4. Calibrate 4 and 6 in 09, about 35 s |
| [R01 other clocks](09_calibrate_four_and_six_links/results.md) | 04, 08 | Eight smoke, fixed, draw 0, wall 27.70 s | Calibration only | p90 ratio 1.06 | 0 | Keep T4 .9502000230248085 s and T6 1.0071000597410602 s. 10 and 11 separate, about 50 s each |
| [R03 four links](10_compare_at_four_links/results.md) | 09 | Hard four, draws 6–7, fixed to late, wall 45.82 s | +.00434 [−.00002, .01304], +.01492 vs X | .874 | 0 | Keep late, gain on C shape draw 6 alone. Fixed held failed 3, late held 1. Six links in 11, about 50 s |
| [R03 six links](11_compare_at_six_links/results.md) | 09 | Hard four, draws 6–7, fixed to late, wall 52.32 s | +.01064 [≈0, .03193], −.00391 vs X | 1.712 | 0 | Late regressed on star draw 7. Keep late held at six only. Check intermediate frequencies in 12, about 25 s |
| [R00 extra frequencies](12_check_intermediate_frequencies/results.md) | 02, 11 | Three smoke objects, four added frequencies, wall 20.07 s | Field checks only | — | 0 | Keep menu for 13. Cross eight position, order and frequency settings at five links |
| [R03 joint decisions](13_cross_position_order_and_frequency/results.md) | 08, 12 | Hard four, draws 8–9, late to full, wall 129.03 s | −.08075 [−.16192, .00041] | 1.043 | +2 of 8 | Retire order rule. Fixed quadrants plus 45° had .05080 vs X .05810. Test new draws in 14, about 150 s |
| [R04 nonuniform repeat](14_recheck_nonuniform_layout/results.md) | 13 | Hard four, fresh draws 10–13, late to quadrants plus 45°, wall 170.65 s | +.00824 [−.00171, .01818], +.03070 vs X | .593 | 0 | Keep layout. Independent frequency version narrowly lowest at .04769, joint failed 5/16. Half time in 15, about 55 s |
| [R04 half time](15_test_half_time/results.md) | 14 | Hard four, draws 10–11, late to quadrants plus 45°, wall 33.00 s | +.18082 [.04266, .36469], +.08349 vs X | .959 | −4 of 8 | Keep nonuniform layout, frequency version narrowly lowest. X reached three links only. Double clock in 16, about 100 s |
| [R04 double time](16_test_double_time/results.md) | 14, 15 | Hard four, draws 10–11, late to quadrants plus 45°, wall 61.59 s | −.00842 [−.03046, .01031], +.02707 vs X | .531 | 0 | Keep late at double time. All methods bought all five links. Stop at evidence limits, reserve sealed |

## 1 January 2027 · New geometry request

User “do the new geometries now” and “do it quick” expands the TG-only
scope above to fresh simulated contours. Coordinator owns these blocks.
No test, shifted or TG reserve data. Methods and plans frozen before
the first smoke pass. These screens use parallel CPUs and new poses.

| Batch | Parent | Comparison | Mean loss change | Failures | Decision |
|---|---|---|---|---|---|
| [17](17_test_supplied_contours/results.md) | 16 | Eight supplied smoke shapes, 48 fits per pass | Uniform 87.50% to crossed start 3.42% on repeat | 7 to 0 | Repair warm-up deadline, repeat all. Screen dev next |
| [18](18_screen_new_shapes/results.md) | 17 | 32 development shapes × 2 draws × 13 methods | Uniform to crossed +.24638 [.10069,.39644], time ratio 1.015 | 36 to 21 / 64 | Joint missed both controls. Check frozen methods on independent validation |
| [19](19_check_fresh_shapes/results.md) | 18 | 32 independent validation shapes × 2 draws × 6 methods | Uniform to crossed +.30810 [.16303,.45564], time ratio 1.024 | 37 to 20 / 64 | Keep crossed start as control. Joint missed. Stop, test sealed |
| [20](20_repair_crossed_fits/results.md) | 18–19 | 32 development shapes × 2 draws × 6 methods | Adaptive 32.42% to five crossed 6.76% | 24 to 2 / 64 | Freeze five for regression and fresh check |
| [21](21_recheck_crossed_fits/results.md) | 20 | All 64 original cases then 32 new shapes × 2 | Original 26.28% to 5.60%. New 25.05% to 4.96% | 20 to 2, then 18 to 0 | Keep five crossed. Both remaining failures on star 29 |
| [22](22_diagnose_joint_failures/results.md) | 18, 20–21 | Saved development failures and original star 29 only, no refits | 111 failures .8819 vs five .0852 on those draws | 41 vs 2 of 64 dev | Revise joint work limits. All 41 stopped at three links. Test five’s limits on 111 in development only, next assignment with coordinator |
| [23](23_rebuild_joint_choices/results.md) | 20, 22 | Four early views, full factorial dev, 64 cases. Smoke cache failure retained | Five to joint +.01260 [.00170,.02613], time ×1.087 | 2 to 2 | Revise. Repeat with modal counters corrected and test reuse in 24 |
| [24](24_reduce_repeated_work/results.md) | 23 | Corrected repeat plus reuse and short warm-up | Five to cached joint +.01279 [.00170,.02656], time ×.995 | 2 to 2, short joint 4 | Keep reuse. Test earlier detail and cheaper six-step warm-up in 25 |
| [25](25_resolve_detail_earlier/results.md) | 24 | Earlier release × cheaper six-step warm-up | Five to earlier joint +.01677 [.00532,.03050], time ×.790 | 2 to 1 | Keep both for screening. Test smaller jumps and plateau stop in 26 |
| [26](26_shorten_frequency_jumps/results.md) | 25 | Joint frequency increment × final stop | Deterministic early to stop +.00710 [.00016,.01578], time ×1.078 | 2 to 1 | Keep stop. Reject shorter jump, check components in 27 |
| [27](27_compare_separate_choices/results.md) | 26 | 13 arms, common stop and full factorial | Tuned fixed to joint +.00711 [−.00061,.01738] at 97.5%, time ×1.102 | 2 to 1 | Keep for fresh check, no interaction established |
| [28](28_check_joint_transfer/results.md) | 27 | Regression 64, separate 160 new × 2 | New tuned fixed to joint −.02821 [−.05018,−.01100], time ×1.113 | Regression 0 to 6, new 2 to 19 | Retire delayed purchase. No tuning. Separate hypothesis from 24 in 29 |
| [29](29_choose_before_warmup/results.md) | 24, 28 | New dev poses, purchase before warm-up | Delayed to early +.02253 [−.00547,.07175], time ×1.003 | 5 to 4 | Check independently, fixed still ahead |
| [30](30_recheck_early_choices/results.md) | 29 | Separate 160 unseen × 2, seven paired methods | Delayed to early +.01840 [.00528,.03453], time ×.956. Tuned fixed to early −.00100 [−.01044,.00828] at 97.5% | Delayed 17 to early 7, fixed 9, frequency alone 6 | Keep tuned fixed as reference. Early repairs the delayed method but misses the joint win. Stop |

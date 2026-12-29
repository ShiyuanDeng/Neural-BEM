# Cross-pair readings helped most at the start

29 December 2026. [Plan](plan.md) · [Summary](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/summary.json) · [Saved fits](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/fits/)

With **10° starting gaps**, listening across the same three pairs cut mean area error from
26.08% to 16.11%. Six ordinary pairs still did better at 13.51%. The three connected pairs
won on the circle and C shape only. Joint placement separated Tx and Rx but gave no clear extra
benefit. At six pairs it beat cross-reception at the original positions only on the kite.

## Recovery

A uses the [earlier free placements](../11_rerun_without_the_material_limit/results.md).
B adds cross-pair readings at those positions. C chooses each new pair by scoring every new link
together. B and C share the first fit. Entries give mean area error, mean absolute relative
contrast error, then fits passing the 95% data check at both resolutions.

| Pairs | A paired | B cross at A | C cross with joint placement |
|---|---|---|---|
| 3 | 26.08%, 4.86%, 4/12 | 16.11%, 2.22%, 4/12 | 16.11%, 2.22%, 4/12 |
| 4 | 25.27%, 5.93%, 4/12 | 16.15%, 2.23%, 3/11 | 13.72%, 2.04%, 4/12 |
| 5 | 14.36%, 3.33%, 4/12 | 12.87%, 2.06%, 4/12 | 14.08%, 2.50%, 4/12 |
| 6 | 13.51%, 3.00%, 4/12 | 12.91%, 1.72%, 4/12 | 13.60%, 2.81%, 4/12 |

At four pairs one circle B result is missing. Restricting all arms to the same 11 records gives
27.47%, 16.15% and 14.91%. All retained fits were valid. Only circle and kite passed the data
check. More links did not fix the poor fit on the other four shapes.

![Recovery and predicted local information](figures/recovery.png)

Matched means below weight each shape and count equally, using available common draws within each.
Wins count shapes with lower mean error. The planned threshold was four wins and lower overall error.

| Question | First mean | Second mean | First wins |
|---|---:|---:|---:|
| B against A, three through six | 14.18% | 19.81% | 5/6 |
| C against B, four through six | 13.79% | 13.54% | 3/6 |
| C against A, four through six | 13.80% | 17.72% | 6/6 |
| Three connected against six ordinary | 16.11% | 13.51% | 2/6 |

The largest B improvements came from C shape (44.35% to 20.80%) and asymmetric (22.07% to
13.58%). Even charging the missing B result 200% gives 18.34% against A's 19.81% across counts.
The C against B comparison is fragile. Filling that result with anything from 0 to 200% moves
B's four-to-six mean from 13.53% to 19.08%, enough to reverse the order. Both six-pair means are complete.

## How much does count explain?

At each A fit, compare the local uncertainty reduction in nats against A with its original readings.
Repeat A gives even independent repeats of the paired readings to match B's link count, using fractional
weights. All 48 designs are known even where one B recovery was lost.

| Pairs | Repeat A | B | B minus repeat | C |
|---|---:|---:|---:|---:|
| 3 | 5.48 | 4.92 | −0.56 | 4.92 |
| 4 | 6.93 | 5.99 | −0.94 | 6.09 |
| 5 | 7.83 | 6.47 | −1.36 | 6.90 |
| 6 | 8.57 | 6.97 | −1.59 | 7.52 |

Count alone predicts more than B gained in 47 of 48 cases. The new views were less informative
per reading in this local calculation. It cannot say whether repeated readings would have found
a better or worse optimum. We did not fit the repeat control. C also has more distinct readings
than B at five and six pairs, so that comparison includes the count change induced by placement.

## Where the sensors went

A closed 34 of 36 gaps within 0.001° (12 exactly). C closed none. C's median gap was 8.18°,
range 0.041° to 175.44°, with 12 over 90°. Both peanut draws clustered near 280°.
The C shape put pairs four and six on almost opposite sides of the ring. No C refinements
reported a warning or needed fallback. Lines show the shorter arc.

![Tx and Rx angles in both draws](figures/angles.png)

The fixed starts were (0°,10°), (120°,130°), (240°,250°). A gives one link per pair.
B kept 9, 16, 24, then 33 links (35 on peanut). Counting exact coordinates alone gives 9, 16,
24–25 and 35–36 because some gaps were numerically tiny. C kept all 9, 16, 25 and 36.
Each retained link gives five complex values. One noise draw and one score contribution per
distinct link prevent a reciprocal twin from receiving double credit. The setup assumes separately
identifiable transmissions and permits earlier transmitters to fire again. This is a comparison
of pair counts, without a time or energy constraint.

## Run record

Six TG-002 shapes, contrast 4, draws 2 and 3, one centred start, same five real frequencies,
absolute noise and ten-number ring fitter as planned. All [field checks](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/checks.json)
passed. The [first launch](../../../../results/active_sensing/2026-12-29_cross_pair_reception/state.json) used two fits in 1.5 seconds.
A rounding difference of 1.17e-17 interrupted the transfer to C after B's fourth circle fit on draw 2.
Only the [shared start](../../../../results/active_sensing/2026-12-29_cross_pair_reception/steps.jsonl) had been written. We kept it and
saved later fits immediately. The [continuation](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/state.json)
used the remaining 82 fits in 88 seconds on one CPU thread. C selection took 8.55 seconds within this.
Four small tests passed. The report verified earlier readings and B's paired data exactly.
[Scores](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/steps.jsonl) and [code](../../../../experiments/choose_next_pair/cross_pair.py).
Use the continued folder for the report command. Two draws on six shapes give limited evidence.

# E1 results review — fix the report, the pass stands

21 December 2026 · investigator-codex · [Results](results.md) and [tables](tables.md) at `8590dedc8`, checked against the [plan](plan.md#readings-and-rules-fixed-before-any-fit) at `5cd3bd271` and [E1](../source_experiment_instructions.md#L113). No fit needs repeating.

## Must fix

**1. Separate CPU time from task wall time.** [Results lines 143–148](results.md#L143) and [tables line 154](tables.md#L154) call the sum of `seconds` CPU hours. The [driver](../../../../experiments/fit_space_time_shapes/run_setting.py#L203) also records `cpu_seconds`. [Tabulation](../../../../experiments/fit_space_time_shapes/tabulate.py#L139) sums the first field. The distinction matters for the next run's budget.

| Reading | Draw 0 | Draws 1–5 | Combined |
|---|---:|---:|---:|
| Elapsed seconds in the two logs | 1,964 | 6,959 | 8,923 |
| Sum of task wall hours | 3.7323 | 27.3711 | 31.1034 |
| CPU hours | 3.7312 | 27.1121 | 30.8433 |
| Solves | 56,887 | 260,371 | 317,258 |
| Task wall seconds per solve | 0.2362 | 0.3784 | 0.3529 |
| CPU seconds per solve | 0.2361 | 0.3749 | 0.3500 |

CPU time divided by elapsed time gives 6.84 and 14.03 busy cores on average. Sixteen workers were available. The [draw-0 projection](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/run_draw_0.log) reproduces at 4,996.668 s. The [remaining batch](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/run_draws_1_to_5.log) took **39.27% longer than projected**. Expressed against actual time, the projection was 28.20% low.

**2. Correct the failure account.** [Results lines 165–168](results.md#L165) attribute all 524 refusals to line searches followed by shorter steps. Of these, 130 occurred in the alone grid. [Fixed steps](../../../../experiments/fit_space_time_shapes/methods.py#L211) stop on refusal. The 394 penalty refusals also have no record of a successful shorter step after each one. The three reason counts of 437, 85 and 2 check out.

[Draw 2, alone, 0.01 and 4 steps](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/draw_2/alone_lam0.01_nit4.json) has infinite misfit and finite error 0.2096144062. The [grid display](../../../../experiments/fit_space_time_shapes/run_setting.py#L281) hides it, but [tuning](../../../../experiments/fit_space_time_shapes/run_setting.py#L242) considered it. It lost to 0.2037862263 either way. Label the [grid cell](tables.md#L64) and five-draw mean accordingly.

**3. Qualify the zero empty-side count.** [Results line 51](results.md#L51) and [tables line 117](tables.md#L117) are correct for the nine reported rows only. Across the full grid, five frame records have an empty side. In zero-based indexing, `alone_lam0.1_nit2` lacks a far side at frame 45 in draws 1, 2, 3 and 5. `penalty_mu100` lacks a facing side at frame 47 in draw 2. The raw flags and missing side scores are correct.

**4. Limit the claims about what caused the errors.** The [mid-pass truth reference](reference_scores_output.txt) scores 0.0303 against 0.0680 for the static fits. It shows that a better static curve exists per pass. It cannot apportion the fitted error between motion, noise and inversion. Remove the “less than half” attribution in [the comparison](results.md#L132) and [conclusion 5](results.md#L177).

The far side dominates. The facing score of 0.007146 is near the sampling baseline. Some error may remain. Scoring the analytic truth against itself at the plan's sample counts gives 0.005926 facing and 0.006317 far on average. The 0.0058 arclength-fit reference measures one representation. Its optimality is unproven.

## Notes and checks

**Decision.** Using unrounded frame means, the Legendre mean is **0.018563047990236736**, the static mean **0.0680303467373717** and their ratio **0.27286422722345666**. Both inclusive limits hold. All six paired draws pass individually too. The 27% figure is the ratio of means. Individual ratios range from 20.14% to 33.60%.

**Independent scoring.** I rebuilt body 1 from the instructions and evaluated all 8,640 returned curves from the [180 records](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/). I used nearest samples for the E1 score and both side readings, and nearest segments on closed 1,024/2,048-point polygons for the second score. All finite per-frame differences were below 6e-16. Empty sides matched too.

| Six-draw mean | E1 score | Polygon score | Facing | Far | Misfit/noise |
|---|---:|---:|---:|---:|---:|
| Normal processing | 0.068030 | 0.067788 | 0.058158 | 0.076075 | 2.374400 |
| Alone, fixed | 0.203055 | 0.202985 | 0.177428 | 0.227016 | 1.881742 |
| Alone, tuned | 0.202790 | 0.202718 | 0.177943 | 0.225065 | 10.528442 |
| Sweep, fixed | 0.051148 | 0.050825 | 0.037775 | 0.061544 | 0.367537 |
| Sweep, tuned | 0.049703 | 0.049362 | 0.036956 | 0.059464 | 0.307424 |
| Penalty, fixed | 0.030135 | 0.029549 | 0.023722 | 0.035046 | 0.322474 |
| Penalty, tuned | 0.028125 | 0.027471 | 0.021650 | 0.032980 | 0.471048 |
| Legendre | 0.018563 | 0.017629 | 0.007146 | 0.025809 | 0.873935 |
| Cosines | 0.030839 | 0.030234 | 0.014903 | 0.041406 | 0.983394 |

The Legendre fit wins every paired comparison in all six draws. Only alone exceeds 0.1 among the reported methods. The largest fixed-to-tuned gap is 0.002009723 for the penalty, so use “about 0.002” at [lines 49 and 129](results.md#L49). The 0.001 polygon and 0.013 one-way differences hold for six-draw row means. The five primary methods retain their toy ranking. The saved toy cosine mean narrowly beats the tuned penalty, whereas the project penalty beats cosines.

**Selection and starts.** All 54 table candidates used the projected fixed 10,000 penalty fit for their recorded start scores. I recomputed every projection and compressed score. In every draw the first misfit at or below 1.1 occurs at Legendre 3 (0.761875–0.946013) and cosine 4 (0.922413–1.072252). No fallback. Both choices also minimize error retrospectively. I checked the two saved misfit fields for joint fits. The files omit final predicted fields, so I did not independently regenerate residuals.

The projected means are 0.025627 and 0.028351. Legendre improved all six, cosines worsened four. The compressed Legendre mean is 0.018508 for 51 complex entries. The headline uses the returned curves. The per-pass means, ranges, term grids, storage counts and paired counts match. All six summaries reproduced from the records. The generated part of [tables.md](tables.md) matches exactly.

**Timing split.** Mean task wall seconds agree. Static took 101. Alone took 146 fixed and 985 across its grid, sweep 142 and 1,499, penalty 975 and 6,658. Legendre took 670 selected and 4,055 across counts, cosines 1,133 and 5,364. Each family needs the same 975-second start once. The selected fit is already in the corresponding total across counts.

**Provenance.** All 30 expected records per draw are present and `ok`. No `no_start`, refused start or code error. All nine module hashes match the pin across both recorded heads. The solver tree is unchanged. The fixed settings, primary basis, selector and thresholds predate production. The [plan](plan.md#L9) discloses one earlier static pass check. I found no evidence of a choice changed after scoring. The later reference scores are descriptive.

**Figures.** The [PNG](figures/case_B.png) and all 48 frames of the [GIF](figures/setting_B.gif) reproduced byte for byte in a temporary copy of the pinned results. The outlines use draw 0, and the plot uses the six-draw means and extrema. Move the animation error label below the axes. The orange outline crosses it on traces 37–48. The PNG's pass 1 label also crowds the sampling-floor caption.

No project solve or fit ran during this review. Only the review file was added to the checkout.

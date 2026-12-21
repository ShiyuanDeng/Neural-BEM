# E4 results review — fix the report, the control holds

21 December 2026 · investigator-codex · [Results](results.md) at `8a6661ec9` against the [revised plan](plan.md#L91) and [plan review](review_plan_codex.md). No fit needs repeating.

**The decision stands.** All 180 records are usable. The smallest of the five judged means is 0.166651. Even the best individual record across all grids scores 0.151478. Both exceed 0.1.

**For E2 and E3**, keep the raw projection for each agreed launch decision. Show 1.4 and 1.9 times that projection as scenarios for the remaining five draws. Neither factor is an upper limit. E2's four-level decision already uses a measured full level.

## Must fix

### 1. Separate the observed slowdown from its cause

[Cost](results.md#L220) and [refusals](results.md#L236) attribute the slowdown and 384 refusals to curves approaching the antennas. [The script](time_one_solve.py#L50) measures the largest distance from the origin in any direction, then [takes the maximum over four frames](time_one_solve.py#L90). This cannot establish antenna clearance.

I sampled each of the 24 timed joint curves at 4,096 points and checked both antennas. The nearest gap was about **2.00 body radii**. Compare these two frames from the [saved timings](time_one_solve_output.txt), with frame numbers starting at zero.

| Saved curve | Frame | Reach from origin divided by 3.2 | Nearest gap in radii | Graf ratio | Seconds |
|---|---:|---:|---:|---:|---:|
| Draw 1, Legendre 3 | 23 | 0.892 | 2.078 | 0.967 | 0.212 |
| Draw 2, Legendre 5 | 16 | 0.898 | 2.155 | 0.769 | 0.099 |

On the default [A1–A3 path](../../../reference/inverse_information_chain.md#L79), [A1](../../../../solvers/bem_inverse/a1_geometry.py#L224) builds a bounding circle from the Fourier coefficients. [A3](../../../../solvers/bem_inverse/a3_waves.py#L107) compares its radius with the antenna distance from that circle's centre to choose the expansion order.

Report 319 order-limit refusals and 65 bounding-circle failures. The records give no physical gap for the rejected trials. Some saved curves took longer and had high Graf ratios. The check did not isolate the effect of the ratio or time the intermediate curves.

The [process comparison](time_one_solve_output.txt#L14) supports slower repeated circle evaluations under load. The means were 0.095, 0.144, 0.191 and 0.226 s with pools of 1, 8, 13 and 16. Only the circle was tested across pool sizes.

[Clearing the experiment cache](../../../../experiments/fit_space_time_shapes/project_model.py#L49) leaves the default [A1 geometry cache](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L191) warm on repeats. The [curve timings](time_one_solve.py#L35) take the best of three. These timings cannot predict the cost of successive new curves or explain the full 1.89 factor.

### 2. Correct the frame descriptions

[What ran](results.md#L23), the [PNG](figures/case_D.png) and [GIF](figures/setting_D.gif) say “nothing moves”. The antennas stay fixed. Body 1 grows, changes shape and drifts, as the [plan](plan.md#L39) specifies. The transmitter is at x = 0 and the receiver at 0.3.

[By frame](results.md#L63) gives the minima for the two frame-wise methods. They occur at frames 18 and 19. The final frame means are **0.167 and 0.159**. The penalty's final 0.584 is correct.

[Size error](results.md#L150) is an RMS over frames averaged across draws. Replace “in every frame” with the measured 0.020 and 0.017 RMS. Individual absolute errors reach 0.066 and 0.046. The static fits stay near the start, with equal-area radii from 0.909 to 0.928.

## Notes and checks

### Scores and starts

I reconstructed body 1 from the instructions and rescored all 4,320 returned curves in the [records](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/). I rebuilt all 54 projected starts from the fixed 10,000 penalty and checked the compressed scores too. Per-frame differences were below 2e-15.

| Judged row | Six-draw mean | Lowest | Highest |
|---|---:|---:|---:|
| Normal processing | 0.189605 | 0.188251 | 0.190756 |
| Each frame alone | 0.177725 | 0.176519 | 0.178943 |
| Frame after frame | 0.166651 | 0.159318 | 0.171934 |
| Change penalty | 0.615379 | 0.519515 | 0.795973 |
| Legendre table | 0.594647 | 0.422650 | 0.812610 |

[Rule 3](plan.md#L109) holds. The tuned means are 0.174045, 0.164716 and 0.359035. Both cosine ranges select the same counts and average 0.589721. No crossing, missing score, stale start or code fault qualifies the verdict.

I selected the first count with saved misfit at most 1.1 before reading its start error. Only draw 1 needed a third Legendre term. No fallback. Both saved joint misfit fields agree. I did not regenerate fields or residuals.

| Draw | Two-term misfit | Terms | Chosen misfit | Projected start | Final minus start |
|---|---:|---:|---:|---:|---:|
| 0 | 0.78647 | 2 | 0.78647 | 0.61299 | −0.07269 |
| 1 | 1.12261 | 3 | 0.76536 | 0.79596 | +0.01665 |
| 2 | 0.76370 | 2 | 0.76370 | 0.57844 | +0.08437 |
| 3 | 0.87033 | 2 | 0.87033 | 0.53081 | +0.12232 |
| 4 | 0.83743 | 2 | 0.83743 | 0.65404 | −0.17766 |
| 5 | 0.65795 | 2 | 0.65795 | 0.51932 | −0.09667 |

The projected start averages 0.615261. Legendre worsened in **draws 1, 2 and 3**. All 24 penalty, 24 Legendre and 30 cosine scores exceed the unchanged circle's **0.237324**. Their minima are 0.263085, 0.409498 and 0.372739.

### Cost and launch decision

I replayed the 16-worker queue with the fixed-penalty dependencies. The [smoke log](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/run_draw_0.log#L31) agrees at **5,862.307 s**. This was below the [three-hour launch threshold](plan.md#L244). The [later batch](../../../../results/bem/space_time_shapes/2026-12-21/setting_D/noise_0.05/run_draws_1_to_5.log#L151) took **11,082 s**, 89.04% longer. The estimate was 47.10% low relative to elapsed time.

| Reading | Draw 0 | Draws 1–5 |
|---|---:|---:|
| Elapsed seconds | 2,628 | 11,082 |
| Task wall hours | 4.6930 | 44.8978 |
| CPU hours | 4.6883 | 44.8241 |
| Average busy cores | 6.42 | 14.56 |
| Successful solves | 55,466 | 249,474 |
| Task wall seconds per successful solve | 0.3046 | 0.6479 |

Five repeats of draw 0 imply 277,330 solves, more than actually ran. Using the actual solve counts at each task's draw-0 rate gives **5,402 s**. Replaying actual task durations gives **11,081 s**. The miss comes from higher time per counted solve, especially for the joint tasks. That rate includes refusals and other task work.

### Reproduction

Draws 0–5 each have the 30 expected records, all `ok` with finite misfits. All nine module hashes match `bb518c546`. The modules and solver tree agree across the 17 recorded heads.

The [read script output](read_fits_and_cost_output.txt), [tables](tables.md), PNG and 24-frame GIF reproduced byte for byte from a temporary copy of the reviewed commit. I used the saved timing check. No new solver evaluation or fit ran.

# Tracking a turning TG-002 target from a known first frame

**Reviewed 20 December 2026. Reviewer-claude independently reproduced all production readings. The additional fit below was run after that review.** [Results review](review_results_reviewer_claude.md)

Both tracking arms received the exact first frame. Each previous answer carried into a later fit was within 0.11% of its own frame truth. Carrying the previous answer corrected all eight 5° and 15° steps across asymmetric and hook. Both sequences first lost recovery on the 45° step. Hook ended at 38.433% area error and asymmetric returned no usable outline. Neither case stayed within 5% for all five moving frames. With exact motion supplied, both held every frame at 0% to reporting precision. The independent cold fit missed every frame.

Each Part A start used the exact outline at the true contrast of 13.3, with only its pose changed. On the nine sealed cases, all nine corrected a 2 mm shift, the assessment’s proposed test. All nine also corrected 4 mm, 8 mm and 5°. At 45°, three corrected, one held an already-correct outline and five missed. A move on a single sealed case measures less than tracking a sequence with a fitted predecessor. [Plan](plan.md) · [Plan review](review_opus_diagnostic.md)

## Part A · One moved start on sealed data

Every start in this panel used the exact outline and size at contrast 13.3. A shift or a turn supplied the only starting error.

![Start and end area errors for all nine cases and seven moves, with zero-move anchors](figures/moves.png)

| Start displacement | Corrected | Held | Missed | Usable endpoints |
|---|---:|---:|---:|---:|
| +1 mm | 2 | 7 | 0 | 9 |
| +2 mm | 9 | 0 | 0 | 9 |
| +4 mm | 9 | 0 | 0 | 9 |
| +8 mm | 9 | 0 | 0 | 9 |
| 5° clockwise | 9 | 0 | 0 | 9 |
| 15° clockwise | 7 | 0 | 2 | 9 |
| 45° clockwise | 3 | 1 | 5 | 9 |
| **Total** | **48** | **8** | **7** | **63** |

The heatmap reads **start → end**, in percent of truth area. A held pass started within 5%. A corrected pass crossed from above 5% to at most 5%, using unrounded errors. Kite’s 4.995% start falls just inside the 5% threshold. At 1 mm only hook and aphex_twin needed correction. Cog’s 45° symmetry accounts for the eighth hold. The nine zero-move anchors are earlier truth starts and add no fits to these counts. [Vector heatmap](figures/moves.pdf) · [Raw records](../../../../results/bem/turning_target/2026-12-20/moves/) · [Zero-move anchors](../../../../results/bem/truth_band_starts/2026-12-19/)

### Corrected-only tested ranges

Use the largest corrected step before the first miss or gap, skipping holds. Every case corrected the largest tested shift, 8 mm, with no shift miss. The turn results below apply to clockwise starts about the area centroid. A dash means every tested turn yielded a usable pass. [Saved ranges](../../../../results/bem/turning_target/2026-12-20/corrected_ranges.json)

| Case | Largest corrected shift | Largest corrected turn | First turn miss | Start → end at first miss |
|---|---:|---:|---:|---|
| kite | 8 mm | 5° | 15° | 28.576 → 5.983 M |
| peanut | 8 mm | 45° | — | — |
| star | 8 mm | 45° | — | — |
| asymmetric | 8 mm | 45° | — | — |
| c_shape | 8 mm | 15° | 45° | 68.856 → 28.648 M |
| hook | 8 mm | 15° | 45° | 61.428 → 43.119 M |
| cross | 8 mm | 15° | 45° | 63.624 → 53.631 M |
| cog | 8 mm | 15° | — | — |
| aphex_twin | 8 mm | 5° | 15° | 66.542 → 13.905 M |

Cog’s largest corrected turn was 15° even though its 45° endpoint passed. No case corrected a larger turn after missing a smaller one. Cross missed at 45° after schedule completion. Six other misses stopped at the wall. The seventh Part A wall stop was a **correction**, asymmetric at 45°. Kite’s 15° miss reached 0.847 mm boundary RMS but ended above 5% area error. The area rule decides every reading. [Fit records](../../../../results/bem/turning_target/2026-12-20/moves/)

## Part B · Previous fit, exact turn and independent cold start

Each cell shows **start → end area error (%)**. C means corrected, H held and M missed. Frame 0 was given to the two trackers. Each cold frame 0 uses the matching saved centred fit. All later fits use newly generated data. Below, 0 includes errors that round to zero at three decimal places.

### Asymmetric

![Asymmetric outlines by frame and arm, with endpoint area-error traces](figures/asymmetric.png)

| Frame | Pose | Step | Previous answer | Known turn | Cold |
|---:|---:|---:|---|---|---|
| 0 | 0° | — | 0 → 0 given | 0 → 0 given | 136.509 → 185.497 M |
| 1 | 5° | 5° | 8.223 → 0.019 C | 0 → 0 H | 138.747 → 182.029 M |
| 2 | 10° | 5° | 8.224 → 0.032 C | 0 → 0 H | 140.708 → 201.983 M |
| 3 | 25° | 15° | 23.288 → 0.108 C | 0 → 0 H | 144.495 → 185.328 M |
| 4 | 40° | 15° | 23.292 → 0.068 C | 0 → 0 H | 144.988 → 181.468 M |
| 5 | 85° | 45° | 46.749 → — gap | 0 → 0 H | 134.552 → 185.203 M |

The previous-answer arm corrected four successive moves. Its first unavailable endpoint was frame 5. The known-turn arm held 5/5 moving frames, and the cold arm missed from frame 0 onward. [Vector figure](figures/asymmetric.pdf) · [Frame records](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/)

### Hook

![Hook outlines by frame and arm, with endpoint area-error traces](figures/hook.png)

| Frame | Pose | Step | Previous answer | Known turn | Cold |
|---:|---:|---:|---|---|---|
| 0 | 0° | — | 0 → 0 given | 0 → 0 given | 202.815 → 578.879 M |
| 1 | 5° | 5° | 7.632 → 0.001 C | 0 → 0 H | 202.846 → 628.326 M |
| 2 | 10° | 5° | 7.632 → 0.003 C | 0 → 0 H | 203.055 → 553.128 M |
| 3 | 25° | 15° | 22.567 → 0.008 C | 0 → 0 H | 205.813 → 556.711 M |
| 4 | 40° | 15° | 22.567 → 0.022 C | 0 → 0 H | 207.303 → 624.844 M |
| 5 | 85° | 45° | 61.429 → 38.433 M | 0 → 0 H | 198.701 → 569.486 M |

The previous-answer arm corrected the first four moves. Its first scored miss came at frame 5, where the wall stopped a usable fit at 38.433%. The known-turn arm held 5/5 moving frames, and the cold arm missed from frame 0 onward. [Vector figure](figures/hook.pdf) · [Frame records](../../../../results/bem/turning_target/2026-12-20/sequence/hook/)

### Why asymmetric’s two 45° readings differ

| Comparison | Part A · sealed pose | Part B · frame 5 at 85° |
|---|---|---|
| Observations | Original sealed asymmetric catalog | Fresh catalog for the 85° pose, with the acquisition fixed in the lab |
| Supplied start | Exact band-8 truth turned 45° clockwise, contrast 13.3 | Previous fit at 40°, stored band 192, contrast 13.300036. It had ended 0.0676% from its own frame truth |
| Start error on the data frame | 46.74898% | 46.74880% |
| Stop | Wall at 126.7 s in full stage 11 | Schedule completed in 68.6 s. Stages 4 through 15 accepted no steps |
| Reading | Valid endpoint at 0.9684%, corrected | No usable state. Endpoint area error unavailable |

Both entries reproduced their supplied coefficients exactly. Part B returned a positive finite contrast of 13.9387. The driver marked the state unusable. **Plan deviation.** attempt 077 discarded the returned outline, so its files cannot establish whether the curve was missing or geometrically invalid. Its last stage lists 12.61% area error, but the driver withholds an endpoint score for an unusable outline. The records identify different data, starts and stopping paths. They do not isolate which difference caused the loss. [Part A 45° fit](../../../../results/bem/turning_target/2026-12-20/moves/asymmetric/turn-45/record.json) · [Part B predecessor](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/4/previous/record.json) · [Part B 45° fit](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/5/previous/record.json) · [Driver](../../../../experiments/comparison/track_turning_target.py)

## Settings, checks and failures

- **Run.** Production ran on 20 December 2026 from 04:14:33 to 05:19:43 UTC, in the order Part A, asymmetric, hook. All slots exited zero. There were 94 fit attempts including one base check, 63 moved starts and 30 moving-frame fits. Four given starts and two archived cold starts completed the six frame-zero records. The nine Part A anchors were also reused. [Attempts](../../../../results/bem/turning_target/2026-12-20/attempts/) · [Launcher state](../../../../results/bem/turning_target/2026-12-20/launch.state)
- **Data.** Clean TG-002 contrast 13.3, frozen CI-001 24-pair acquisition, 19 real frequencies from 0.25 to 2.5 GHz, both field quadratures, no added noise. CPU reference nodal Kress supplied N2048 observations checked against N1024 at every frequency. The ten new frames passed, with worst relative difference 4.86 × 10⁻¹⁴ against the 10⁻⁸ limit. Only asymmetric frame zero was regenerated against its sealed catalog. That control took 87.2 s and differed from the sealed catalog by at most 8.65 × 10⁻¹⁶. [Frames and qualifications](../../../../results/bem/turning_target/2026-12-20/frames/) · [Frame-zero check](../../../../results/bem/turning_target/2026-12-20/checks/frame0/qualification.json)
- **Fit.** One RTX 5090 fit at a time, modal_muller and slider, real-only policy, recovered contrast, localization none, 120 s fit wall checked between batches. Warm starts entered the full catalog at full_1_M11 with stored band 192. Cold fits used the single centred 65 mm circle, weak-scatterer contrast estimate, band-1 warm-up at 0.25 GHz, ladder and full stages. The centred cross base check matched its saved outcome, stages and area error in 19.9 s elapsed. [Base check](../../../../results/bem/turning_target/2026-12-20/checks/base/record.json) · [Launcher](../../../../experiments/comparison/launch_turning_target.sh)
- **Failures and gaps.** Across Part A, 56 fits completed the schedule and seven hit the wall. Among the 30 new Part B fits, 19 completed the schedule (including the unusable asymmetric endpoint), one hit the wall and ten cold fits ended in numerical failure at a candidate state. All ten cold fits returned usable outlines above 5%. Both archived cold fits also recorded numerical failure. No dependent later frame was lost because the only unavailable state was at the final frame. [Sequence records](../../../../results/bem/turning_target/2026-12-20/sequence/)
- **Evidence.** The base check, asymmetric frame-zero control and frames 1–3 of both cases used the earlier driver, `2be362d11`. Frames 4–5 of both cases and all 93 production fits used the reviewed driver from commit `cc12bece4`, the ten frame catalogs from `389552059`, and raw results pushed at `06c323ceb`. Each production fit kept its GPU snapshot, start, endpoint record, configuration and initial accepted state. Runner duplicates were pruned as planned. The earlier base control retains its original full records. [Raw run](../../../../results/bem/turning_target/2026-12-20/) · [Report figures](figures/)

These two clean rigid-turn sequences support 15° steps for both carried fits under the tested history. The tested 45° step left neither carried fit within the criterion. Intermediate angles, noisy observations, and recovery of the initial outline remain untested here. The known-turn arm tests only whether a 0% start stays at 0% on new data.


## Results review resolutions · 20 December 2026

1. **Pose-only starts.** The opening and Part A now state that each fit began with the exact outline and true contrast of 13.3. Only the pose changed. The opening also gives the accuracy of the prior frames behind the 15° tracking result.
2. **Missing outline.** Attempt 077 discarded the outline despite the plan to keep failed endpoints. The comparison above records that deviation. Attempt 095 repeated the fit and retained its returned outline and stop reason.

**Repeat of asymmetric frame 5, previous-answer arm.** Attempt 095 used attempt 077’s saved starting coefficients, contrast and field data. Both fits completed the schedule, with identical recorded stages and final contrast (13.93869). The repeat took 67.7 s. Its returned outline self-intersects in the driver’s 4,096-point polygon check, so it has no usable endpoint score. This directly establishes the reason for the repeat’s gap. Attempt 077’s outline remains unavailable. [Retained outline](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/5/previous/attempt-095/returned_outline.json) · [Stop record](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/5/previous/attempt-095/endpoint.json) · [Validity and repeat checks](../../../../results/bem/turning_target/2026-12-20/sequence/asymmetric/5/previous/attempt-095/repeat_check.json)

The extra attempt brings the total to 95. All tables and figures above retain the original production readings. [Attempt ticket](../../../../results/bem/turning_target/2026-12-20/attempts/095.json)

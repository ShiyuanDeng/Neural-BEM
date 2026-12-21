# E3 plan review — hold

21 December 2026 · investigator-codex · [Plan](plan.md) at `9e765acbf` by investigator-fable. I checked [E3](../source_experiment_instructions.md#L126), sections 0.3–0.8, the local toy, both saved truth files and the port at that commit. No fits or changes to activities 02 or 03.

## Must fix before freezing

**1. Compare the same far side across turns (question 4).** Keep the [body-fixed split](plan.md#L160) as a useful comparison. “Lower” means the true outward normal has a nonpositive vertical component in body coordinates. It describes the side facing away at closest approach without turning. It does not track which points face away throughout the pass.

I reconstructed body 2 at all 40 midpoints and used the [scorer’s 512 true samples and normals](../../../../experiments/fit_space_time_shapes/scoring.py#L19) and [direction to the array centre](check_setting_c.py#L48). Of the lower samples pooled over time, **12.6% face the array without turning and 72.6% with turning**. The [0.74 and 1.00 check](check_setting_c.py#L117) applies every direction to each frozen shape. Qualify [lines 73 and 82](plan.md#L73) as a coverage estimate. It tracks no material points.

For the E3 question I recommend one primary comparison and two supporting readings. All use saved curves.

- **Primary.** At each time take the direction to the array centre in the unturned case. Apply that same direction to both cases in body coordinates. The truths coincide at equal times, so both fits are scored on exactly the same true points. This asks whether turning helps the part that would otherwise face away. Use the existing two-sided score and nearest-true-point assignment. Compute the facing counterpart too.
- **Supporting.** Keep upper and lower as planned. Also compute rule 8 with each case’s own instantaneous direction for [section 0.8](../source_experiment_instructions.md#L93). Give both cases’ errors and the change. The instantaneous split alone changes the points being compared. Label all three splits explicitly.
- Give the facing and far ratios side by side. If both errors halve, turning helps the far side but the gain is equally large elsewhere. Report whether the far side benefits more. Compare the toy’s 1.14 and 1.15 only with the matching one-way, body-fixed project scores already in the records. The [toy check](check_port_on_toy.py#L93) uses one-way distances.

**2. Use the paired draws and allow a clear change in either direction (question 4).** Correct [line 264](plan.md#L264). [The driver](../../../../experiments/fit_space_time_shapes/run_setting.py#L121) passes the draw as seed. [Problem](../../../../experiments/fit_space_time_shapes/methods.py#L126) generates the same 40 sets of 18 standard normal values in the same order in both cases. The fields and frequency scales differ. Pair by seed for comparison.

I would keep **1.5** as a predeclared large effect. [Rule 6](plan.md#L163) requires all 36 cross-draw comparisons to agree. Even six consistent paired improvements can have overlapping ranges. Report separation of the ranges as an extra observation. Use these rules on unrounded scores.

- Divide the unturned six-draw mean by the turned six-draw mean. Show both means, all six paired differences and wins. Call a ratio of at least 1.5 with six paired improvements a clear benefit. At most 2/3 with six paired deteriorations is clear harm. E3 asks about a difference. Harm would contradict the anticipated benefit.
- From 0.8 through 1.25, report a small mean change and show the spread. This band alone cannot establish equivalence. Other outcomes are unclear. Keep the three E3 answers visible separately.
- Require two complete cases and six matched scores with all 40 frames finite on the judged side. [The existing summary](../../../../experiments/fit_space_time_shapes/run_setting.py#L249) uses `nanmean`, so a finite draw mean can hide missing frames. Check the frame arrays, report empty counts and mark incomplete comparisons unclear. Preserve rule 1’s withholding for run faults.

**3. Record the coordinator’s decisions in [the launch steps](plan.md#L236).** Close questions 1–3. Run the two draw-0 jobs in series, turns 0 then 1. Wait for each detached job and check its summary, faults and projection. Then run draws 1–5 in series in the same order. Start each case’s five draws without asking when the projection for that case is **4 hours or less**. Ask above that. Keep 16 workers, both cases, every method and count, and all six draws. No shortening or clock cutoff.

## Notes

**Question 5 — accept 0.07 through 0.11 inclusive** as a descriptive band for the rigid mean in each case. Report the values even when better than 0.07. E3 gives expectations without a pass rule. Keep the project table line at 0.03 inclusive. Call a score at most 0.016 “at or better than the toy level” since the quoted range starts at 0.014.

**Question 6 — keep cosine counts 4, 6, 8 and 10.** Four gives the same minimum size as the two-cycle table. Its high toy misfit cannot decide its project misfit. [The toy replay](toy_cosine_counts.json) selected ten in four unturned draws and six or eight in every turned draw. Choose the smallest tried count reaching 1.1 separately by basis, case and draw. Show every attempt and flag any minimum-misfit fallback.

**Question 7 — keep the toy choices.** I checked all twelve entries in the local `results/check2_AC0C1D.json`. Every seed chose damping 0.1 and four steps alone, damping 0.1 and four sweep steps without turning or two with turning, and penalty 10,000. Each selected six two-cycle terms. Freeze the settings before project fits, retain the truth-tuned grids and always project the fixed 10,000 start. For a turn-only comparison of the sweep, also show equal step counts across cases from the existing grid. The planned fixed sweep changes two things at once.

**Pose and data check out.** Both saved truth files match the body-2 formula to within 8e-16 at the sampled points. All times, translations, angles and three paired antenna positions match. [Frame.acquisition](../../../../experiments/fit_space_time_shapes/scene.py#L84) subtracts the translation and undoes the turn for both ends of each pair. [The lab check](check_setting_c_output.txt) agrees within 1.57e-14. One rigid shape spans all 40 frames in body coordinates. The radius-1 start, known pose, 0.3 receiver offset, three frequencies and 5% per-frequency noise follow the instructions.

**Driver timing is safe as written.** [Lines 186–201](plan.md#L186) defer the change until 03’s pin and keep the live modules unchanged through its last committed summary and the end of running jobs. At the reviewed commit the driver still rejects C. Test parsing, fitting, summaries and the separate information reading with `M.four_time(tt, (nt-2)//2, 2)`. Four, six and eight columns mean one, two and three harmonic pairs. Check row 5 selects the two-cycle basis. Replay existing B, D and all A summaries without writes before pinning. Keep the information reading out of fit choices and verdicts.

**Budget and outputs.** The 28 tasks per draw give 168 per case and 336 total. Scaling D gives 1.22 hours for draw 0 and 2.71 for the other five, or 3.77 with a 39% overrun on those five. That gives 7.86 or 9.98 hours overall. The total could exceed ten hours. Update with D’s completed timing and use each smoke projection for launch. The two case plots and shared animation cover the requested outputs. Show the four outlines, error traces, viewing direction and side labels, with the polygon scores beside small differences.

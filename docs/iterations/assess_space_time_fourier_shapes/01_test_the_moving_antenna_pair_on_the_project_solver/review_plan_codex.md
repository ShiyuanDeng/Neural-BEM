# E1 plan review — hold

21 December 2026 · investigator-codex · [Plan](plan.md) at `c6c53b969` by investigator-fable.
The five comparisons and both E1 thresholds are right. Fix the handling of failed starts, the side errors and the budget before freezing.

## Must fix

1. **Define what happens when a projected start fails.** [Plan line 132](plan.md#L132) says the toy already handles every refusal. It handles a bad *trial*. A valid penalty fit can still give an invalid curve after time projection. In `stb.py:86–99,167–169,239–245`, that gives infinite cost and a missing linearization that the table loop tries to unpack. There is no step to reject yet.

   Check each projected start before iteration. Record a failed candidate and its reason, retain all attempted term counts and select only among valid finite fits. If a draw has no usable Legendre fit or no static comparator, flag the missing comparison and withhold a six-draw pass. Never drop that draw or substitute a tuned start. Keep unexpected code errors separate from solver refusals.

2. **Report the requested two-sided error on each side.** [Section 0.8](../source_experiment_instructions.md#L95) asks for the same boundary error split by side. [Plan line 165](plan.md#L165) faithfully copies `stb.py:158–164`, but that helper only measures truth to fit. An extra lobe on the recovered curve can be missed.

   Keep the toy diagnostic labelled one-way. For the two-sided split, assign each true point by its upward normal and each recovered point by its nearest true point's side. Combine the two directional mean squares within each side as in `bdry_err`. State how empty sides are flagged. This leaves the overall E1 score unchanged.

3. **Correct the run budget and guard.** [Lines 195–211](plan.md#L195) call 57,000 evaluations per draw and 1.2 hours overall upper limits. The joint loops allow eight trial costs followed by up to three restore costs per step (`stb.py:247–256,282–291`). Even with accepted evaluations cached, the nine table runs alone allow 190,080 frame evaluations for trials and restores, before initial costs. Two per step is an estimate.

   Label those totals as estimates. Keep draw 0 and the three-hour decision. Project elapsed time from measured task times including the wait for the fixed penalty start, retries and the remaining five draws. The [current guard](../../../../experiments/fit_space_time_shapes/parallel.py#L34) bypasses the 8 GB check whenever no task is running. Enforce the stated limit on the first submission and after idle periods too.

## Notes

- **Port.** The [default project physics](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L112) supplies A1–A4 and [B7](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L336). The toy supplies B6 and the fit loop outside the default path. The existing [one-frame check](check_one_frame_output.txt) used the project slider. Pass all 34 real coefficient directions explicitly to [linearize](../../../../experiments/fit_space_time_shapes/frame_forward.py#L87) so its default cannot silently choose that slider. Checks 5–7 are still pending at this commit.

- **Slider.** Keep the 96 samples, parameter-angle basis, pin, ridge and speed weight in `stlib.py:29–57`. The removal of the restore's normal component is in **`stb.py:102–107`**, outside the slider. Preserve its arclength-weighted least squares before either the full fixed step or the adaptive restore trials. The six-seed toy replay is a useful check.

- **Scene and noise.** [Body 1 and setting B](../../../../experiments/fit_space_time_shapes/scene.py) match the toy's 48 midpoints and alternating passes. The three specified wavenumbers, known contrast, centred 0.9 start and [N1024 truth](../../../../results/bem/space_time_shapes/2026-12-21/setting_B/truth_data.json) agree with the plan. Say explicitly that the span applies to transmitters. With the fixed positive offset the last receiver reaches 5.8. Keep the saved geometry.

- **Noise units.** The planned 5% per-frequency scale over pooled real and imaginary components matches `stb.py:118–141`. The truth JSON's `rms_field` is the complex magnitude RMS. Using 5% of that for each component would double the noise power. Share each draw across all methods. Report data-only mean squared residual in noise units, excluding the change penalty.

- **Comparisons.** The static fit resets once per pass. The two-stage fits, three sweeps, full-frequency table refinement, Legendre 2–5 and cosine 2–6 match the reference. For each draw choose the first term count at or below 1.1, flagging the minimum-misfit fallback if needed. Only Legendre enters E1. Compare the six-draw means using both inclusive limits, half the static mean and 0.025. Range overlap cannot override that decision or establish a tie on paired draws.

- **Fixed and tuned.** The saved B results confirm the fixed choices for alone (1, 4) and sweep (0.1, 2) appeared four and six times respectively. The fixed penalty of 10,000 is the prescribed table start even though 100,000 won four draws. Keep both eight-point grids and all four penalties. Choose each tuned winner by its 48-frame mean within each draw, as in `verify_settings.py:63–91`. Report the winning step count too.

- **Which curves count.** Score the returned frame curves as in `verify_poly.py:16–23`. The frame-specific slider and restore can move them outside the time basis. From the saved seed-0 `check2b_B_curves.npz`, I get 0.011360 for the returned curves and 0.011107 after reconstructing from their three-term Legendre fit. Keep any compressed-curve score separate. [Line 167](plan.md#L167) mixes real and complex counts. In complex entries the counts are 68 per four static fits, 816 for free frames and 17 per time term, hence 51 for three terms.

- **Outputs.** The planned per-setting records, summary, timing, four outlines, error bands and animation cover E1 with the side split above. Count the fixed penalty start once in table runtime and distinguish the time to select the term count from the selected fit alone. The 30 tasks per draw already include the fixed settings. No additional fit is needed.

Reviewed the local [instructions](../source_experiment_instructions.md), [report](../source_report_space_time_fourier_shapes.md), [toy code and saved results](../pitch/spacetime-fourier-pitch/toy-checks/) and committed project evidence. The local sources are untracked. No solver run or change to the plan.

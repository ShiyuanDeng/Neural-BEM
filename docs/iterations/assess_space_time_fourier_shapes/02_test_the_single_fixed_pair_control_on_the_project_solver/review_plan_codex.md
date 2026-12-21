# E4 plan review — hold

21 December 2026 · investigator-codex · [Activity 02 plan](plan.md) at `cdee8e315` by investigator-fable.

## Must fix before freezing

**1. Use strictly below 0.1 for a finding and specify incomplete outcomes.**
[E4](../source_experiment_instructions.md#L131) gives an expectation and says “clearly better than 0.1”. It leaves the decision rule open. [Rule 2](plan.md#L89) would award a finding to six scores of exactly 0.1. The test on the mean adds nothing once every draw passes.

I recommend the following conservative reading. Use the unrounded 24-frame mean for each draw. Report the six-draw mean, range and distance below or above 0.1 so readers can see the size of the effect. Six consistent draws alone say little about how large the gain is.

- **Withhold** while any expected task record is missing, a code error remains, or this is only the smoke run. Check for seeds 0 through 5 exactly once.
- **Finding** if at least one of the five preselected rows has six usable scores, all strictly below 0.1. The same row must succeed throughout. A different row's solver refusal cannot erase that finding.
- **Control holds for the five judged rows** if all five have six usable scores and every row's six-draw mean exceeds 0.1. Report individual crossings even then.
- **Unclear** otherwise, including equality at the mean, a mean below the line with a draw on or above it, or an incomplete judged row with no other finding. Show partial means with counts only. A refusal supplies no error value.

Keep the truth-tuned and cosine results visible as [rule 6](plan.md#L93) promises. If one crosses the line, qualify the headline. The toy used tuned baselines and the 2–4 cosine choice, so “every method stayed above 0.1” would then be misleading.

**2. Cover a failed fixed start in the driver check.**
At [run_setting.py lines 154–159](../../../../experiments/fit_space_time_shapes/run_setting.py#L154), a code error in the fixed penalty task leaves nine dependent tables with `no_start`. [Retrying errors](../../../../experiments/fit_space_time_shapes/run_setting.py#L178) replaces only `error` records. If the penalty retry succeeds, all nine old records are still skipped. The summary could mistake an unrun table for evidence about D.

Before pinning, test this sequence. Withhold while a usable fixed penalty has stale `no_start` dependants. Specify how to preserve those records and rerun just the affected tasks after repair. A genuine solver refusal of the fixed start remains a recorded failure. This can be a recovery procedure outside the fit code.

**3. Correct the elapsed-time claim.**
[Line 179](plan.md#L179) counts 3.6 hours for all six draws. Replaying the [submission order](../../../../experiments/fit_space_time_shapes/run_setting.py#L62) with the plan's step counts, 16 workers and 0.24 seconds per solve gives **1.44 hours for draw 0, then 3.56 hours for draws 1–5**. That is about 5.01 hours if both batches ran at those counts. The second projection would trigger the planned pause.

These are scenarios. The 142,448 step evaluations exclude start checks, stage initialization and any extra final scoring solves. Solver time varies and the memory guard can wait. Keep the measured draw-0 projection and the three-hour decision for the remaining five.

## Notes

**The truth reading is isolated.** Keep it as decided. [information.py](../../../../experiments/fit_space_time_shapes/information.py#L95) runs separately and calls the driver to build the problem. It writes only `information_at_truth.json` for D and B. The driver and methods never import this module or read its output. The fixed start, damping, term selection and verdict have no input from it.

The helper constructs draw 0 and [computes a residual](../../../../experiments/fit_space_time_shapes/methods.py#L98), but [retains only the sensitivity](../../../../experiments/fit_space_time_shapes/information.py#L40). It uses the default [B7 data derivative](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L336) with the toy's B6 directions. This extra analysis lies outside the default fit path. The prior is fixed at 0.3. The truth supplies the curves where the sensitivities are evaluated.

**Limit the interpretation.** [Lines 100 and 115](plan.md#L100) claim the reading separates missing information from solver failure. It estimates local uncertainty under a chosen prior. A small value can coexist with a poor time approximation or another shape that fits the data. Compare the same basis and term count, show the floor alongside it, and identify the counts selected by the fits. The printed minimum includes a one-term model that no table fit tries. Avoid attributing any gain to multiple scattering alone, as [line 218](plan.md#L218) already explains.

**Pin after B finishes.** The proposed summary-only change is sound in scope. The new code is absent at this commit. The [current summary](../../../../experiments/fit_space_time_shapes/run_setting.py#L300) applies E1 to every setting and writes the file. At this commit B's saved summary covers draw 0 only. Wait for the final six-draw B summary to be committed. Compare its existing keys recursively in memory with writing disabled. Leave B's records intact.

Check the eight unchanged module hashes and the driver diff against B's run. Test D's exact threshold, missing and refused rows, mixed outcomes, unrelated task errors and the retry case above. Read the [selected candidate's saved start errors](../../../../experiments/fit_space_time_shapes/run_setting.py#L165) only after misfit selection, and count worse outcomes over matched draws. No new fit is needed for that comparison.

**Scene and methods check out.** The [scene check](check_setting_d_output.txt) confirms the fixed pair, changing body 1, 24 frames, three wavenumbers, exact-curve data and 5% component noise. The toy's `scenes.py:50–52` and `verify_settings.py:26–27` use one fixed direction, one window-wide static fit and a 0.9 circle. Only the antennas stand still. The saved D records confirm the two fixed choices occurred in five and four draws. The 30 tasks cover both grids, four penalties, Legendre 2–5 and cosines 2–6. Reapply the misfit rule within 2–4 for the toy comparison.

**Reference scores are guides.** The [41 sampled shapes](check_setting_d.py#L84) do not bound every static curve. Matching the circle's mean error does not establish what a fit recovered. Likewise the [toy replay](check_port_on_toy_output.txt) establishes agreement here and differences from saved results. It does not isolate rounding as the cause.

Read-only review of the plan, committed evidence, local instructions and toy. No experiment, live-run change or edit to the source files.

# Review of the results: tracking a turning target from a known first frame

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [results.md](results.md) at `6f85a3aca` (`investigator-codex`). Also:
- the raw run `results/bem/turning_target/2026-12-20/` (`06c323ceb`, frames at `389552059`) and the [plan](plan.md) at `cc12bece4`;
- `visualiser-claude`'s slides `figures/slide_moves.png`, `slide_sequence_asymmetric.png` and `slide_sequence_hook.png`.

I ran no fit and generated no data.

## Verdict: fix (wording and one slide subtitle)

- **Every number recounts**, and the plan's held, corrected and range rules were applied as written.
- **Two caveats are not stated plainly.**
  - The Part A starts are the exact outline at the true contrast, moved: pose error only.
  - Asymmetric's 45° gap rests on an outline that was not kept.
- **The two sequence slides do not overstate.** The moves slide puts its main caveat only in the footnote.

## How I checked

- **Script:** [review_results_recount_reviewer_claude.py](review_results_recount_reviewer_claude.py), with its [output](review_results_recount_reviewer_claude_output.txt).
- **What it reads:** the raw records, the sealed TG-002 truths, and the frame truths and qualifications.
- **What it rewrites:** it shares no code with the driver. It writes again the curve evaluation, the rigid moves, the area error (16384 samples, invalid rings filled even-odd as in the scorer), the reading rule and the range rule.

**What recounts:**

- **Base check:** the centred cross repeats its saved stages, outcome and area error (difference 0), in 19.9 s.
- **Frame-zero control (asymmetric):** the same 19 frequencies, and a largest relative field difference of 8.65 × 10⁻¹⁶, recomputed from the two catalogs. Its N1024/N2048 check gives 2.2 × 10⁻¹⁴.
- **The ten new frames:**
  - all qualified; the worst N1024/N2048 difference is 4.86 × 10⁻¹⁴;
  - each frame's truth is exactly the sealed truth turned by its angle about the area centroid (coefficient difference 0).
- **Part A:**
  - every start is exactly the truth moved: +x shift, or a clockwise turn about the centroid;
  - every start and end area error recounts to three decimals;
  - the readings agree with the records in 63 of 63: 48 corrected, 8 held, 7 missed, 0 unusable;
  - the per-step counts and the nine corrected-only ranges match the table and `corrected_ranges.json`;
  - outcomes: 56 completed, 7 at the wall (six misses and asymmetric at 45°, a correction);
  - entry differences are 0 in all 63.
- **Part B:**
  - every frame of every arm recounts;
  - each tracker's start is its predecessor's endpoint, turned exactly in the known-turn arm, with its contrast carried;
  - known-turn starts and ends round to 0.000%;
  - cold contrasts are 0.28 to 0.41 (asymmetric) and 0.16 to 0.39 (hook), as on the slides.
- **Counts:** 94 attempt tickets (1 base, 63 moves, 30 sequence), no slot repeated. Also recounted: 19 completed, 1 wall stop and 10 cold numerical failures among the 30, and kite's 15° miss at 0.847 mm RMS.

## Must fix

1. **Results text: the Part A starts carry pose error only. Say it where the counts are read.**
   - Each start is the exact band-8 truth outline, moved, at the true contrast 13.3.
   - The opening paragraph reads "all nine corrected a 2 mm shift, the assessment's proposed test", and neither it nor the Part A section says so. Only the asymmetric comparison table does ("Exact band-8 truth turned 45° clockwise, contrast 13.3").
   - **Add one sentence to both:** "Each start is the exact truth outline at the true contrast, moved: these readings test pose error alone, with no error in shape, size or contrast."
   - The same holds for Part B's tracking arms. Frame 0 is the truth, and each carried endpoint was within 0.11% of its frame. The closing "recovery of the initial outline remains untested" covers this, but it belongs next to the 15° reading.

2. **Asymmetric's 45° gap: the outline that explains it was not kept, so "failed polygon validity" is inferred, not shown.**
   - **What the record holds:** the entry checks out (differences 0) and the contrast is finite (13.9387). Stages 4 to 15 accepted no steps after stage 3 ended at 12.63%.
   - **What it lacks:** the driver writes `final_curve: null` for an unusable endpoint, in both `record.json` and `attempt-077/endpoint.json`, and `fit_result.json` and every stage file were pruned. So the driver's other way to "unusable", a missing final curve, cannot be ruled out from the files.
   - The 12.61% the last stage lists comes from the stage's own curve. If that outline was invalid, the number is the scorer's repair of it.
   - **Plan deviation:** the plan asks to commit the end outlines of failed runs. That is not listed as a deviation, and the one failed endpoint is the one this section explains.
   - **Reword:** "the driver's test marked the outline unusable, most likely as an invalid polygon; the outline itself was not kept". List the deviation.
   - The comparison table is otherwise accurate and honest. It recounts (46.74898% against 46.74880%; wall at 126.7 s in full_11 against completion in 68.6 s), and it says the records do not isolate the cause.
   - **For the coordinator:** rerunning that one slot with the endpoint kept would show the outline.

3. **`slide_moves.png`: move the pose-error caveat into the subtitle.**
   - The title sets "a known shape moved 8 mm comes back in 9 of 9" against "a centred start: 1 of 10".
   - The subtitle says "our default fit (recovered contrast)". But each moved start begins at the exact outline and the true contrast 13.3, while the centred start knows neither.
   - The caveat is there, but only in the first footnote line.
   - **Put "start: the exact outline and true contrast, moved (pose error only)" in the subtitle.**

## Notes

1. **Which driver made what.** The base check (attempt 1), the frame-zero control and frames 1 to 3 of each case were made by the pre-review driver (`2be362d11`). All 93 production fits and frames 4 and 5 used `cc12bece4`.
   - The two versions share the fit call and the frame generator; the diff touches only readings, records, pruning, the GPU snapshot and the Part A turn sign.
   - "Production used the reviewed driver" is true. Name which driver made the checks and the first three frames of each case.
2. **Only asymmetric's frame 0 was regenerated against its sealed catalog.** This is what the plan asks ("one complete frame"). Hook's frames rely on the same generator.
3. **On `slide_moves.png`, asymmetric's 45° correction also stopped at the wall** (126.7 s), but only the misses are marked "wall". Mark it as well, for example "corrected · wall".
4. **The bottom row of `slide_moves.png` counts holds as passes.** That is fine: 45° reads 4 of 9 with cog's symmetric hold labelled, against "3 corrected, 1 held" in the results.
5. **In the results' own heatmap (`moves.png`), held and corrected cells share one colour.** The text marks them, so it is readable. A slide should use the visualiser's version, which separates them.
6. **The two sequence slides recount and do not overstate.** Titles, cell values, the cold contrasts, "one turn sequence, one case", the given frame, noiseless data and the known-turn control's meaning are all on them. "Up to 15°" is right for steps of 5°, 5°, 15° and 15° in one sequence.
7. **Kite's 1 mm start is 4.995%, so it is held.** It sits 0.005 points under the line. The rule reads it correctly; it is worth knowing when citing "7 held at 1 mm".

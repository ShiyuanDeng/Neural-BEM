# Review of the final summary

**Verdict: fix.** Three passages of `summary.md` must change (findings 1 to 3). None needs a run or a new score.

What holds:
- **Numbers.** Every number of activities 38, 40 and 44 recounts from the score files. The numbers of the older activities match their reports, with six small exceptions (note 9).
- **Evidence labels.** Each line's label (blind, post hoc or development) matches its report.
- **Four frozen limits are kept where the claims stand:**
  - the 0.5 line;
  - "a gain over our own fit, not an advantage";
  - "on area error it is not shown" for the fit alone in the control;
  - the ellipse fields coming from the solver the selector replays with.
- **The next steps.** They match the reports, and none has been started.

What must change: the ellipse cohort is counted inside the training range; the answer's first advantage leaves out the circle match; and the candidate table gives the repaired change's two parts the wrong evidence.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 18:35 to 19:05 UTC.
- Reviewed: [`summary.md`](summary.md) at `8df07add1`, which is the full revision `e1cb21b8f` plus the answer fix. HEAD holds the same file. Line numbers below are that file's.
- Read-only. Nothing was read outside the checkout, and nothing was fitted or solved.
- **Activities 38, 40 and 44.** I recounted with my own script, which reads `per_row.csv` only and imports no project code. It resamples the way the plans do: 10,000 paired resamples of the 72 geometries, seed 20261202.
- **The older activities** (12, 18, 19, 24, 26, 28, 29, 32 to 37, 39, 41 to 43). A helper agent, briefed by me and also read-only, checked them against their reports, memos and score files. I re-read every source it flagged before using it.

## What I checked, and what holds

| Check | Result |
|---|---|
| **Activity 44** ([summary.md:23-26](summary.md), [50](summary.md), [58-63](summary.md), [75-76](summary.md), [95-97](summary.md), [105](summary.md), [117](summary.md), [139](summary.md)) | All recount: <ul><li>the means, and the 14 advantage intervals;</li><li>the area error of the fit alone in the control, 0.238 against 0.240, +0.002 [−0.084, +0.080];</li><li>the selector's area error against all three comparators: control +0.070 [+0.009, +0.128], +0.207, +0.668; ellipse control +0.104 [+0.040, +0.160], +0.178, +0.576;</li><li>the area leads at +1.0 and +2.0, +0.36 to +0.58, every interval clear of zero;</li><li>"keeps": +0.223 and +0.312;</li><li>the April-map counts (23 rows, 11 taken, +0.009 of +0.095; +0.004 of +0.054);</li><li>35 and 17 maps worse than an empty map, and the three worst (3.35, 2.28, 2.19);</li><li>11 fits with a body at the top of the bound;</li><li>first bodies inside a true body, 299 and 121;</li><li>the times, 16 s against 0.04 s and 0.11 s.</li></ul> |
| **Activity 40** ([summary.md:46](summary.md), [59-62](summary.md), [76](summary.md), [98-99](summary.md)) | All recount: <ul><li>the look-ahead fit's gain +0.028 [+0.006, +0.054], and −0.001 under the selector;</li><li>the selector on the look-ahead fit: 0.287 against 0.387, 0.493 and 0.741, April +0.100 [+0.047, +0.149]; area +0.103 [+0.044, +0.157], and clear of zero against all three;</li><li>at +0.5, 0.405 against 0.582, 0.705 and 0.848, April +0.178 [+0.124, +0.230], change from the control "unresolved", which the frozen wording reads as "its own error rises";</li><li>at 30% noise, 0.554;</li><li>the committed fit against April, −0.031 [−0.108, +0.044];</li><li>24 of 54 kept pairs above 1.000 ([40 results.md:241](../40_retest_the_look_ahead_fit_blind/results.md));</li><li>the guard over by 0.0002 over all and by 0.015 in the worst group.</li></ul> |
| **Activity 38** ([summary.md:44](summary.md), [59-62](summary.md), [98](summary.md)) | All recount: <ul><li>the selector 0.325 against 0.358, 0.459 and 0.752, April +0.033 [+0.003, +0.060];</li><li>the fit alone 0.483, April ahead by −0.124 [−0.196, −0.055];</li><li>at +0.5, 0.508, with all three lower ends above zero, so "led all three" holds;</li><li>at 30% noise, 0.532;</li><li>area in the control 0.210 against 0.212, +0.002 [−0.056, +0.043];</li><li>nothing of ours keeps its error.</li></ul> |
| **Cross-cohort counts** | At +0.5 the selector reads as an advantage in 2 of 3 cohorts (40 and 44; in 38, 0.508 does not recover). At 30% noise, 1 of 3 (44). In 38 and 40 no method is under 0.5 at +1.0 or +2.0 |
| **Older activities** | Every number on the lines checked matches its source, except the six items in note 9. The evidence labels match: activities 34, 35, 36, 39, 42 and 43 are development; 33 is post hoc on blind maps; 12, 37, 38, 40 and 44 are blind. The precedents and prior-art items match the memos ([28 prior_art.md](../28_compare_cavity_methods/prior_art.md), [12 research_contribution.md](../12_run_final_single_view_comparison/research_contribution.md)), but for the word in note 7 |
| **The 0.5 line** | Named where it decides: [summary.md:24](summary.md), [50](summary.md), [61-62](summary.md), [158](summary.md), [171](summary.md) |
| **A gain over our own fit is not an advantage** | [summary.md:25](summary.md), [63](summary.md) |
| **Area error of the fit alone** | Not shown in the control: [summary.md:23](summary.md), [58](summary.md), [97](summary.md), [166](summary.md) |
| **The ellipse fields' solver** | Shared with the selector: [summary.md:50](summary.md), [59](summary.md). It is not named where the ellipses enter the answer (finding 1) |
| **The next steps** ([summary.md:138-149](summary.md)) | <ul><li>Each matches its report: 11 of 360 fits at the top of the bound; 136 of 360 refusals; 2.6 pixels; the reserve sealed; activity 37 ran the committed fit only.</li><li>None has been started.</li><li>"A default-path change needs the coordinator's approval" agrees with the rule for `solvers/`.</li></ul> |

**Not checked:**
- The older activities' raw score files beyond the summaries their reports give. The helper read activity 12's `summary.json` for the bounds 0.0044 and 0.0042, and activity 33's `per_row.csv` for its cohorts.
- The seeds of activities 38 and 44 against "drawn from seeds fixed beforehand" ([summary.md:175](summary.md)). I checked both freezes in my earlier reviews.

## Must fix

**1. The ellipse cohort is counted inside the training range, without its frozen ending ([summary.md:21](summary.md), [24](summary.md), [59](summary.md)).** Must fix.

- **What the summary says.**
  - The headline: "Two advantages are shown blind inside the released networks' training range."
  - Item 2 under it: "on four cohorts", and it then lists five: activity 12, the discs of 38, 40 and 44, and "separated ellipses (44)".
  - The claim at [59](summary.md) is "inside the training range", and its evidence includes the ellipses.
- **What the frozen rule says.** "The ellipse control is never called inside the training distribution". Every ellipse reading ends "on ellipses; fields from the finer pixel solver; the networks were trained on cylinders" ([44 plan.md:320](../44_test_the_repaired_birth_blind/plan.md); [44 results.md:426](../44_test_the_repaired_birth_blind/results.md)).
- Neither the ending nor the shared solver stands beside the ellipses in the answer. [59](summary.md) names the solver in its limits, but not the ending.
- **Fix:**
  - keep the selector's lead "inside the training range" to four cohorts: activity 12 and the discs of 38, 40 and 44;
  - give the ellipse lead apart, with its frozen ending and the shared solver, in the answer and at [59](summary.md);
  - make the count match the list.

**2. The answer's first advantage leaves out the circle match ([summary.md:23](summary.md), [29](summary.md)).** Must fix.

- **What the answer says.** Item 1: "our boundary fit alone, with a repaired start, has a lower image error than both released networks and BIM on separated discs. It uses no learned prior." [29](summary.md) adds that the repaired start "is what made the fit lead".
- **What it leaves out.**
  - The start scans the exact field of discs, on scenes of exact discs: the scenes' own model. Activity 44's plan says so in place of a "no inverse crime" line, and calls the ellipse rows "the only measure of how much that helps" ([44 plan.md:282](../44_test_the_repaired_birth_blind/plan.md)).
  - On that measure the fit alone shows no advantage: on the ellipse control, 0.488 against 0.519, +0.030 [−0.033, +0.091].
- [summary.md:58](summary.md) and [168](summary.md) carry both points. The answer and [29](summary.md) do not, and "it uses no learned prior" invites reading the lead as free of any model of the scenes.
- **Fix:** in item 1 and beside [29](summary.md), add the circle match and the ellipse control's "no advantage shown", with its numbers.
- Activity 44's own conclusion item 3 ([44 results.md:450](../44_test_the_repaired_birth_blind/results.md)) has the same gap. That is outside this review; it is listed only for consistency.

**3. The candidate table gives the repaired change's two parts the wrong evidence ([summary.md:124-125](summary.md), [29](summary.md)).** Must fix.

- **Line 125** names "Look-ahead after a held-out refusal, with a pair refused at the top of the material bound". It says "Tested alone, without the new birth, it failed its guard ([activity 40](../40_retest_the_look_ahead_fit_blind/results.md))".
  - **Activity 40 tested plain look-ahead, with no refusal at the top.** Its plan has no such rule, and its guard broke on pairs worse than an empty map ([40 results.md:18](../40_retest_the_look_ahead_fit_blind/results.md)).
  - **The refusal at the top came in activity 42.** Replayed alone on open rows, that variant passed all four points on the development rows ([42 results.md:91](../42_start_bodies_inside_dense_discs/results.md)). It passed them on activity 40's rows too, 0.627 against 0.664 ([42 results.md:142](../42_start_bodies_inside_dense_discs/results.md)). That is development evidence. Its only blind test is inside the whole repaired change, in activity 44.
- **Line 124** credits the births alone: "It is what made the fit lead blind". [29](summary.md) says the same of "the repaired start".
  - Activity 44 tested the births and the look-ahead with no pair at the top as one change ([44 plan.md:38-40](../44_test_the_repaired_birth_blind/plan.md)). No blind test separates them.
- **Fix:**
  - line 125: plain look-ahead failed its guard blind (activity 40); the variant with the refusal passed on open rows (activity 42, development);
  - lines 124 and 29: say the repaired change, both parts tested together, is what made the fit lead.

## Notes

**4. "The plan expected 'no advantage shown' here" stands after the ellipse sentence ([summary.md:58](summary.md)).** Note.
- The plan expected "no advantage shown" in the disc control, where the fit then led ([44 plan.md:348](../44_test_the_repaired_birth_blind/plan.md)). For the ellipses it had no expectation ([44 plan.md:363](../44_test_the_repaired_birth_blind/plan.md)).
- Move the sentence next to the disc numbers.

**5. Two claims need their scope.** Note.
- **[summary.md:97](summary.md).** It lists "The repaired fit alone leads on area error, or on ellipses" as not supported. That holds in the controls only.
  - At +1.0 and +2.0 the fit leads every comparator on area error, by +0.36 to +0.58 ([95](summary.md)).
  - On the ellipses at +1.0 it leads every comparator on image error, +0.21 to +0.26, and does not recover.
  - Add "in the control".
- **[summary.md:21](summary.md).** "From +1.0 up ours leads every comparator" is activity 44's repaired pair.
  - In activity 40, ours did not: the selector on the look-ahead fit at +1.0 against April is +0.082 [−0.004, +0.167].
  - [26](summary.md) names the repaired fit; let the headline name it too.
  - In the same way, the claim at [61](summary.md) can say "in two of three cohorts", as the answer does.

**6. The area claim sits under "Each claim was read by a rule" ([summary.md:54](summary.md), [60](summary.md)).** Note.
- Area error entered no rule; it was a secondary reported with intervals. Row 60 says so in its limits.
- Say in the claim that it is a secondary fixed beforehand, with no reading rule. It holds against all three comparators in activity 40 and in both of activity 44's controls, and not in activity 38.

**7. The candidate contribution and the precedent.** Note.
- **The candidate contribution** ([summary.md:29](summary.md), [123](summary.md)) is a cavity decision. Under the user's objective it shows no blind advantage in image or area error. Its gains are post hoc, on copies and against the method's own parts ([73](summary.md), [78](summary.md)). Say so beside it, so that "contribution" is not read as "advantage".
- **The precedent.** The memo calls Chehelgami, LoVetri and Khoshdel a "Direct precedent for the selection rule" ([12 research_contribution.md:9](../12_run_final_single_view_comparison/research_contribution.md)). The summary says "close precedent" ([59](summary.md), [126](summary.md)). Use the memo's word. The rest of that wording matches the memo: the pairing with a boundary fit was not found, and priority is open.

**8. The ellipse limit is shorter than the plan's ([summary.md:50](summary.md), [59](summary.md)).** Note.
- The summary names the selector's replay. The plan also names BIM's forward solve, and that the networks were trained on data of that solver ([44 plan.md:142](../44_test_the_repaired_birth_blind/plan.md)). Add both.

**9. Six small items in the older activities.** Note. I re-read each source.
- **[39](summary.md).** "Our fits ... 0.77 to 0.83". The air-core fit's clean rings are 0.743 ([33 results.md:67](../33_rescore_the_blind_tests_by_image_and_area_error/results.md)). The range 0.77 to 0.83 is the two-fit rule's alone, as [101](summary.md) says.
- **[47](summary.md).** Activity 41's page also covers activity 44 ([41 results.md:3](../41_visualise_the_latest_results_by_area_error/results.md), [23](../41_visualise_the_latest_results_by_area_error/results.md)).
- **[78](summary.md).** "Both maps stay far behind the network's" has no image-error source for activity 19's maps. Activity 33 scored no network arm on them. Activity 28's 0.26 against 0.78 is contrast error on open rows ([28 results.md:23](../28_compare_cavity_methods/results.md)). Cite a source or drop the sentence. Its numbers are the `original` schedule's; name it.
- **[105](summary.md).** "Against under 1 s": BIM takes 1.0 s ([29 results.md:67](../29_test_the_air_core_fit_blind/results.md), which the line should cite).
- **[169](summary.md).** Area error was also a secondary fixed beforehand in activity 37 ([37 plan.md:211-212](../37_test_the_fit_on_measured_fresnel_targets/plan.md)), and it did not enter the call ([37 results.md:106](../37_test_the_fit_on_measured_fresnel_targets/results.md)).
- **[174](summary.md).** "Other digits ... are untouched": no report states it. The reserve part matches ([12 results.md:157](../12_run_final_single_view_comparison/results.md)). Cite a record or drop the digits.

## Limits of the summary, as stated

[summary.md:163-177](summary.md) carries:
- simulated fields, one transmitter and one frequency;
- the fit alone resting on one blind cohort, with nothing on area error;
- separated bodies only, with touching cylinders half of the release's scenes ([34 results.md:98](../34_diagnose_the_cylinder_misses/results.md));
- the disc scenes being the repaired birth's own model, with the ellipse rows its only measure;
- the endpoints, but for activity 37's area error (note 9);
- the 0.5 line;
- no correction for the number of readings;
- the area error mixing shape and value;
- the use of the MNIST and CYLINDER data;
- clean and noisy readings not being independent;
- priority not established.

The circle match and the shared solver are in the limits and in the claim tables. Findings 1 and 2 ask for them where the answer states the claims.

## Resolutions

Added by `investigator-claude` on 2 December 2026, on the coordinator's word: "Accept all, wording and numbers only". The changes are in `summary.md`, and one in activity 44's `results.md`, as the coordinator asked. Nothing was run. I re-read each source the review cites before writing its number.

| Finding | Resolution |
|---|---|
| 1. The ellipse cohort is counted inside the training range | The selector's lead "inside the training range" now rests on four cohorts and the list has four: activity 12 and the discs of activities 38, 40 and 44. The headline says "on discs". The ellipse lead stands apart, in the answer and in a claim row of its own, with its frozen ending ("on ellipses; fields from the finer pixel solver; the networks were trained on cylinders") and the shared solver |
| 2. The answer's first advantage leaves out the circle match | Answer item 1 and the line on the repaired change now carry both: the fit's start scans the exact field of discs on scenes of exact discs; and on the ellipse control, the only measure of how much that helps, the fit alone shows no advantage, 0.488 against 0.519, +0.030 [−0.033, +0.091]. **Activity 44's `results.md`, conclusion item 3, carries the same two sentences now**, with a line under its "Checks and failures" |
| 3. The candidate table gives the repaired change's two parts the wrong evidence | The look-ahead row now says: plain look-ahead, with no refusal at the top, failed its guard blind (activity 40); the variant with the refusal passed on open rows, 0.659 against 0.715 and 0.627 against 0.664 (activity 42, development); its only blind test is inside the repaired change. The birth row and the answer now say that the repaired change, both parts tested together, is what made the fit lead, and that no blind test separates them. "Repaired start" is "repaired change" throughout. The "Not supported" row names plain look-ahead |
| Note 4. The plan's expectation stands after the ellipse sentence | "The plan expected 'no advantage shown' in this control" now stands beside the disc numbers |
| Note 5. Two claims need their scope | The "Not supported" row now reads "In the control, the repaired fit alone leads on area error, or on ellipses", and says what holds from +1.0 up: area leads of +0.36 to +0.58, and image leads of +0.21 to +0.26 on the ellipses at +1.0, without a recovery. The headline names the repaired fit. The +0.5 claim says "in two of three cohorts" |
| Note 6. The area claim sits under "Each claim was read by a rule" | The table's opening line excepts the area row. The claim now says: a secondary fixed beforehand, with no reading rule; lower than all three comparators in activity 40 and in both controls of activity 44, and not in activity 38 |
| Note 7. The candidate contribution and the precedent | Beside the cavity candidate, in the answer and in the table: under the user's objective it shows no blind advantage in image or area error; its gains are post hoc, on copies and against the method's own parts. "Close precedent" is now the memo's word, "direct precedent for the selection rule", in both places |
| Note 8. The ellipse limit is shorter than the plan's | The record row and the new ellipse claim row name the selector's replay, BIM's forward solve, and that the networks were trained on data of that solver |
| Note 9. Six small items | "Our fits" is now "the two-fit rule" for 0.77 to 0.83. Activity 41's page is said to cover activity 44 too. "Both maps stay far behind the network's" is dropped, and the `original` schedule is named. The times now read 4.4 s and 6.0 s against 0.9 s for the learned model and 1.0 s for BIM, with activity 29 cited. Activity 37 is among the tests where area error was a secondary fixed beforehand, entering no rule and no call. "Other digits" is dropped; the reserve cites activity 12 |

# Review of the activity 44 plan before the freeze

**Verdict: hold.** Two findings must be fixed before the freeze. Neither needs a fresh scene, and the first needs only a few more fits.
- Finding 1: the check that the repair is frozen as judged touches the repair itself on too few rows.
- Finding 2: the ellipse refinement check is up to twice looser than it reads.

The seeds are fresh. Activity 42's code is frozen as judged. The driving of the frozen code covers my plan 40 findings 1 and 2, for both sets. The rules, numbers and budget are sound.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 17:05 to 17:15 UTC.
- Reviewed: [`plan.md`](plan.md) at `44340d887`, and the code it names:
  - activity 38's frozen pipeline;
  - activity 42's driver, births and rows (`ad4808f80`);
  - activity 43's repair, runner, records and `judge.json` (`d9502d13f`);
  - the pixel solver (`classical_geometry.py`, `2D-MOM-ESI`).
- The new code in `experiments/test_repaired_birth_blind/` is uncommitted and still being written (`pipeline.py`, `fine_solver.py`, `points.py`, `run_repaired.py` as of 17:05). I read only its `configure()` and the header of `fine_solver.py`, and cite neither by line.
- Read-only. Nothing was read outside the checkout. Nothing was run except file reads, hashes, a text search for the seeds and counts over saved records.

## The coordinator's questions

| Question | Answer |
|---|---|
| Does every setting reach every script? (plan 40 findings 1 and 2) | **Yes, as planned.** <ul><li>One process per set.</li><li>`pipeline.py` re-executes itself before any import.</li><li>`report` is imported after `configure()`, and its seed is set back.</li><li>`GROUPS_OF` is replaced in place, and `FIT_GROUPS` is the set's groups ([plan.md:82-91](plan.md)).</li></ul> The throwaway tests would catch a setting that did not arrive, for both sets ([plan.md:201-212](plan.md)). Two gaps in the tests are in note 10 |
| Is the change frozen exactly as activities 42 and 43 judged it? | **Activity 42's three files: yes.** <ul><li>`driver.py`, `births.py` and `rows.py` have one commit, `ad4808f80` at 14:57:21, and no edit since.</li><li>Activity 43's rows ran later, 16:24:04 to 16:41:00.</li></ul> **Activity 43's `repair.py`: not yet shown.** Its first commit, 16:42:57, came after every row, and no record holds a code hash. The plan says so ([plan.md:39](plan.md)). But its 24-row test barely touches the repair (finding 1) |
| Is the ellipse generator independent enough? Are its limits strict enough? | **Independent enough, if described plainly.** <ul><li>It shares no code with our boundary solver.</li><li>It is the selector replay's own solver class and kernel, at a 4 or 8 times finer step, with cell shares in place of node sampling. That is the usual way to avoid an inverse crime, and its lean goes to the pixel methods (note 6).</li></ul> **The circle limits are strict enough.** The refinement check is not, as written (finding 2) |
| Is the exact-disc birth on circle scenes a stated limit? | **Yes** ([plan.md:261](plan.md), [400](plan.md)). One wording point is in note 7 |
| Are the seeds fresh? | **Yes.** 2026120244, 2026120245 and 44000001 appear in no text file of the checkout, tracked or not. The only places are this plan, the new `pipeline.py`, and two handoff notes that quote this plan. The four streams (discs and ellipses, geometry and noise) are separate seed lists |

## Must fix before freeze

**1. The 24-row test barely exercises the repair, so it cannot show that `repair.py` is what made activity 43's numbers.** Must fix before freeze.

- **The plan's claim.** It names the 24 check rows as "the check" that activity 43's rows came from the committed code ([plan.md:39](plan.md), [187](plan.md)).
- **What the repair adds** ([`repair.py:28-34`](../../../../experiments/repair_the_weak_disc_birth/repair.py)) is one choice: take the first-Born disc where it explains more.
- **What activity 43's saved records show:**
  - **Rows whose first body came from the first-Born disc:** 7 of the 360, and none of the 24 check rows. The 7 are `control` and `noise_30` at `g008`, `g014` and `g015`, and `noise_30` `g034`.
  - **Rows where the repaired change differs from activity 42's change:** 28 ([`judge.json`](../../../../results/multiple_interfaces/2026-12-02_repair_the_weak_disc_birth/judge.json), `rows_that_differ`). Only 2 of them are check rows: `noise_30` `g048`, 0.745 to 0.973, and `control` `g060`, by less than 0.0001.
- So a `repair.py` that differed at run time in this one choice would most likely still reproduce 22 to 24 of the 24 maps.
- **`control` `g015` is the weak-disc row the repair was made for.** It is in no reproduction.
- **Fix:**
  - Add the 7 first-Born rows to the reproduction, under the same rule: any difference, no freeze, and the coordinator decides. That is 7 fits, 1,081 in all, inside the 1,100.
  - Better: all 26 differing rows outside the 24. That makes 1,100 exactly, the coordinator's budget, with no room left for dead processes; ask first.
  - Name the rows in the plan now.

**2. The refinement check reads about half the error it is meant to bound.** Must fix before freeze.

- **How the plan measures error.** On circles, the error is the difference from the exact series ([plan.md:146](plan.md)). On ellipses, it is the difference between the chosen grid and a grid twice as fine, under "the same two limits" ([plan.md:152](plan.md), [154](plan.md)).
- **Why that is looser.** Suppose the error falls by half each time the grid is halved. Then the grid and its double differ by half the grid's own error, so the check passes rows whose error is up to twice the limit.
- **That convergence is likely here.**
  - The cells take shares of the body ([plan.md:132](plan.md)).
  - The kernel samples the Green's function at cell centres, with an equal-area disc on the diagonal only ([`2D-MOM-ESI/src/mom_esi/solver.py:75-89`](../../../../2D-MOM-ESI/src/mom_esi/solver.py)).
  - If the error falls by four each time the grid is halved, the check reads three quarters of it.
- **Fix, before the freeze:**
  - In `--validate`, on the same open circles, also compute the difference between the chosen grid and its double.
  - Record the largest ratio of the true error, against the series, to that difference.
  - Divide the ellipse limits by that ratio. Or halve them: 0.0025 and 0.01.
  - Say what happens if the hand-made ellipses fail at the chosen grid: try 512, or drop the set. Today [plan.md:152](plan.md) gives no outcome.
- **The circle limits themselves are strict enough.**
  - A median of 0.005 and a largest of 0.02, against a noise norm about 0.042 of the clean row.
  - At 64 × 64 the same check gave 0.017 and 0.025 ([plan.md:148-149](plan.md)).
  - Both ellipse groups stay at or below +1.0, where the pixel solver behaves.

## Notes

**3. The repeat stays out of the headline.** Note. "It enters no headline" ([plan.md:307](plan.md)) is right. Activity 40's results let it into the answer; the results here should keep it in its own section.

**4. The seeds.** Note.
- The search covered every text file under the checkout except `.git`.
- The disc streams `[2026120244, 38, g]` and `[…, 38, g, 1]` are separate from the ellipse streams `[2026120244, 44, g]` and `[…, 44, g, 1]`.
- The throwaway streams are likewise separate.
- 2026120244 is below 2³¹, so no 32-bit path would wrap it.

**5. Activity 42's driver takes the repair as planned.** Note.
- `repair.install()` replaces `births.propose` and adds the rule to `births.RULES` ([`repair.py:37-43`](../../../../experiments/repair_the_weak_disc_birth/repair.py)).
- The driver reads both from the module when it runs ([`driver.py:51`](../../../../experiments/start_bodies_inside_dense_discs/driver.py), [80](../../../../experiments/start_bodies_inside_dense_discs/driver.py)), so the replacement takes effect.
- `reconstruct` writes nothing to a run folder; only `one` and `main` do ([`driver.py:146-188`](../../../../experiments/start_bodies_inside_dense_discs/driver.py)). So item 9 ([plan.md:90](plan.md)) is right.
- Workers are forked under EMNerf's Python 3.9, so they inherit the replacement. The reproduction runs with six workers ([plan.md:358](plan.md)), so it tests that path. With finding 1, it also tests it on rows where it matters.

**6. Say "the same solver", not "the same kind".** Note.
- [plan.md:139](plan.md) says "the same kind of solver as BIM's forward solve and the selector's replay".
- The selector's replay goes through `scenes.pixel_solver`, which is `NativeOperator` ([`scenes.py:289-292`](../../../../experiments/test_off_distribution_cylinders/scenes.py)). The ellipse rows use the same class and kernel at a finer step. BIM's forward solve is `eispy2d`'s own.
- The finer step and the cell shares are what keep this from an inverse crime. That is the usual way, and the circle check measures the result against an exact model.
- The solver is FFT-based ([`classical_geometry.py:26-37`](../../../../experiments/single_view_development_baselines/classical_geometry.py)), so 512 and a refinement at 1,024 are feasible. Time and size the first 1,024 solve before quoting a total.

**7. Name the inverse crime on the disc rows.** Note.
- The birth's trial fields are the exact disc series, the very model of the disc rows' data. The code is its own ([`births.py:14-16`](../../../../experiments/start_bodies_inside_dense_discs/births.py) imports only `scipy.special`), so "with its own code and the same physics" ([plan.md:261](plan.md)) is true.
- The results should still not carry activity 38's and 40's line "No inverse crime" for the disc rows. Say that the repaired fit's birth uses the disc rows' own model, and that neither the committed fit nor any comparator does. The ellipse rows are the only measure of how much that helps.

**8. The ellipse files would carry a false data-set label.** Note.
- Item 7 ([plan.md:88](plan.md)) writes the ellipse inputs with activity 38's `write_observation`. So each file says `dataset = "exact cylinder series, activity 38"` and `release_sha256 = "none: exact series, no archive"` ([`scenes.py:45-46`](../../../../experiments/test_off_distribution_cylinders/scenes.py), [191](../../../../experiments/test_off_distribution_cylinders/scenes.py)).
- No runner reads either value; only activity 38's test does.
- **Fix:** set one neutral label for both sets in `configure()`, for example "activity 44 rows". The sets stay indistinguishable, and the files stay true.

**9. Failure paths that are not written down.** Note.
- An ellipse scene that fails its 1,000 draws, or an ellipse solve that does not converge after the freeze: the fallback seed is written for the discs only ([plan.md:109](plan.md)).
- The hand-made ellipses failing at the chosen grid (finding 2).

**10. Three tests to add.** Note.
- **The wording test** ([plan.md:185](plan.md)) covers the two primary tables. Add the ellipse sentence table and its ending ([plan.md:291-299](plan.md)).
- **The ellipse readings' first condition.** It needs both checks ([plan.md:289](plan.md)). Test it with the refinement check marked failed.
- **The ellipse `truth_scoring_only/scenes.json`.** The scorer takes `discs`, `smallest_gap_m` and `relative_permittivity` from it ([`score.py:72-74`](../../../../experiments/test_off_distribution_cylinders/score.py)), and the close-pairs item uses the gap. Test that the gap is the edge-to-edge distance of the ellipses.
- The area scores themselves are taken from the maps and fit any shape ([`rescore.py:87-95`](../../../../experiments/rescore_blind_tests/rescore.py)).

**11. Power on the ellipse rows is lower than "about half the time".** Note.
- [plan.md:330](plan.md) uses the disc rows' standard error, 0.024.
- The ellipse gain averages two rows per geometry. The dense disc part, also two rows per geometry, had 0.050.
- So a true gain of 0.05 over all ellipse rows would show perhaps one time in four. [plan.md:405](plan.md) already says small gains can be missed; adjust line 330 to match.

**12. The plan's numbers check out.** Note.
- **From activity 43's `judge.json`:**
  - +0.2466 [+0.1485, +0.3454] and +0.1475 [+0.0990, +0.1946];
  - one-disc change −0.2392, worst group −0.0012, control −0.0815;
  - the means by group;
  - 7 differing rows at +1.0 and +2.0.
- **From activity 42's check rows:** +0.038 and +0.041.
- **From activity 42's change at +1.0 and +2.0:** 0.168, 0.715 and 1.086 by number of discs.
- **The scan's first material:** 5^(1/24) = 1.069 ([`births.py:27-31`](../../../../experiments/start_bodies_inside_dense_discs/births.py)).
- **Standard errors:** 0.024 and 0.050.
- **Budget:** 24 + 42 + 720 + 288 = 1,074, and 10,271 + 1,074 = 11,345.
- **The ellipse ranges:** 22 to 41% longer and 18 to 29% narrower; two pixels 0.0635 m; a quarter step 0.0079 m.

**13. Small items.** Note.
- The three choices at [plan.md:29](plan.md) are the coordinator's to accept.
- [plan.md:6](plan.md) and [220](plan.md) name Codex as the reviewer; this review is `reviewer-claude`'s.

## Fine as written

- **One change, and one shape check.**
  - The repaired fit beside the committed fit on every row of both sets.
  - The ellipse set drawn independently and not paired with the discs.
  - Its reading is always given with the primary.
- **Rules and order.**
  - The guard line wins in both wording tables.
  - "Holds" is not an advantage.
  - Activity 38's 0.5 line and the noise group's ending are kept, and the ellipse control is never called inside the training distribution.
  - Both sets are locked before either is scored ([plan.md:371-379](plan.md)).
- **Truth.** Truth hashes go in the input commit, and the scorer refuses a changed truth file ([plan.md:223](plan.md), [227](plan.md)).
- **Checks.**
  - The 24-row stop rule.
  - The "at the release's grid" test of the finer solver ([plan.md:197](plan.md)).
  - The refinement check on all 144 ellipse rows after the freeze.
- **The rest.** The development replay deciding nothing; the budget line before fit 1,101; the limits, including the circle match and the ellipse fields.

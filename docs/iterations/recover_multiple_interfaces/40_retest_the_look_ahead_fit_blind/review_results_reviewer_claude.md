# Review of the activity 40 results

**Verdict: fix.** Three conclusion lines in `results.md` must change (findings 1 to 3). None needs a run, a score or a code edit. The primary follows the frozen rule, with the guard line first. Every reading follows activity 38's rules as frozen, and every number in the tables recounts from `per_row.csv`. Nothing was chosen after the scores beyond the table already marked. The frozen code ran unchanged.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 14:40 to 15:00 UTC.
- Reviewed: [`results.md`](results.md) at `e59102a49`, against:
  - the plan as frozen (`ab305521e`; its last change is `a54ce8f6c`);
  - [`freeze.json`](../../../../results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/freeze.json);
  - the output lock `7e7526dd9`;
  - [`scores/`](../../../../results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/scores/).
- Read-only. Nothing was read outside the checkout, and nothing was fitted or solved.
- I recounted with my own script. It reads `per_row.csv` only and resamples the way the plan does: 10,000 paired resamples, seed 20261202. It imports no project code.
- The kept pairs and bodies come from the run's own `record.json` files. One comparison uses activity 39's [`changes_per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/changes_per_row.csv).

## What I checked, and what holds

| Check | Result |
|---|---|
| **The primary follows the frozen rule** | The guard fails, so "Look-ahead fails the one-disc guard" is the answer, and the gain "does not count as held" ([results.md:9](results.md)). The code returns the guard line before it looks at the interval ([`gain.py:57-58`](../../../../experiments/retest_look_ahead_fit_blind/gain.py)) |
| Plan and code after the freeze | `plan.md` has the hash in `freeze.json`. All 102 hashed files are unchanged: activity 38's 94, the new code, and the driver, which equals `a88cf8022`. Nothing under `experiments/` or `solvers/` changed between `ab305521e` and `e59102a49`. Every setting block of `freeze.json` equals activity 38's except the seed |
| Order of work | Freeze commit 14:08:27. Inputs and their manifest 14:09:01. Format check 14:09:29. Network and BIM maps 14:09:05–14:11:05. Committed fit 14:11:12–14:19:40. Look-ahead 14:19:53–14:33:13. Selectors 14:33:35–55. Lock manifest 14:33:55, commit 14:33:57. Scores 14:34:12–13. Figures 14:35:58. Results 14:39:20 |
| Reruns | None. Each fit's state file holds one start, 360 unique rows and one end. The fit, look-ahead and BIM logs hold 360 "ok" each, the selectors' 720. Each network's log has 288 "ok", plus the 144 control and twin rows "kept" from the format-check step, as in activity 38 |
| The lock | 2,664 maps on disk; every hash equals `outputs_manifest.json`; none missing or failed. The manifest and the three archives are unchanged since `7e7526dd9` |
| Activity 38's run folder | Equal to the listing made before the first run: 14,398 paths, with the same modification times and file sizes. `git status` is clean there |
| Primary and secondary | Recount exactly. Gain +0.028 [+0.006, +0.054]. Guard +0.0102 over all 120 one-disc rows; by group 0, 0, +0.016, +0.035, 0. Rows: 30 better, 24 worse, 306 the same. Area +0.055 [+0.027, +0.087]. The lines by group and by discs also recount. So do the four rows that break the guard, with their values and what look-ahead drew. Selectors: −0.001 [−0.018, +0.016] |
| Identity check | 306 rows checked, none different ([`primary.json`](../../../../results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/scores/primary.json)) |
| Group tables | Means, medians, area, absolute norms, truth norms and the clamp line all recount to the printed digits ([results.md:112-146](results.md)) |
| Advantage readings | All ten lines recount. Each follows the frozen rule, including the 0.5 line (0.506 at +0.5 reads "does not recover") and the noise group's ending ([results.md:154-163](results.md)). No comparator failed numerically |
| "Keeps" | All 20 lines recount, and each verdict follows the 0.10 rule ([results.md:177-181](results.md)) |
| The selector adds to its fit | The lower end is above zero in every group. The smallest is at +2.0, +0.00002 ([results.md:169](results.md)) |
| The repeat | Every mean and verdict of the committed pair recounts, and so does the control interval against the April network, +0.094 [+0.050, +0.137] ([results.md:191-200](results.md)). At 30% noise the committed fit against the April network is −0.062, with an upper end of +0.001. So "no network leads either of ours" holds, just |
| Splits and diagnostics | All recount: <ul><li>the split by discs;</li><li>close pairs, 3 of 48, and weak discs, 13;</li><li>area with every disc counted;</li><li>bodies, rows with no body, maps worse than empty, work units and seconds;</li><li>the kept-pairs table, and the selectors' choices;</li><li>the bound's top, in three groups for the committed fit (at +1.0 its largest value is 4.9997, which prints 5.000)</li></ul> |
| Format check and solvers | Field 0.017 (conjugated 1.35, reversed 1.20). Shifted medians 0.020, 0.025 and 0.042, largest 0.173. April network +0.004, October network +0.043. Largest solves: BIM 80 steps, the replay 26, the field check 100. These are inner steps of the 4,000 allowed. A solve that did not converge would have stopped the run ([`scenes.py:275-278`](../../../../experiments/test_off_distribution_cylinders/scenes.py)) |
| Scenes | 24 geometries each with one, two and three discs. Radius 0.160–0.389 m, within ±0.918 m. Permittivity 1.006–1.493. Closest pair 0.068 m; at most 19 draws; series order 42–46 |
| Budget | 720 + 24 + 30 = 774 fits; 7,451 + 774 = 8,225 |

**Not checked:**
- The outside code hashed in `freeze.json` lies outside the checkout. Its note says each runner checks those hashes at every start. The user can confirm them if wanted.
- No output was saved from "16 pass … again after the run". I checked its main point myself: activity 38's folder, above.

## Must fix

**1. Two conclusion lines use words the frozen table does not allow.** Must fix.

- **"Still there".** [results.md:292](results.md) says the gain "is still there on fresh rows, at about half its development size, with an interval clear of zero".
  - When the guard fails, the plan says "the gain is reported and does not count as held". It adds: "This line wins whatever the interval says, also when its lower end is above zero" ([plan.md:192](plan.md)).
  - "Still there on fresh rows" says what "holds on fresh rows" says.
- **"Adds nothing".** [results.md:1](results.md) and [294](results.md) say look-ahead "adds nothing under the selector", and so does the results commit message.
  - The frozen line is "Not shown under the selector" ([plan.md:212](plan.md)). [results.md:20](results.md) has it right.
  - The interval reaches +0.016, so a gain of that size is not ruled out. The plan's own limit says "a small true gain can be missed" ([plan.md:313](plan.md)).
- **Fix:**
  - Item 1: "The gain is reported, +0.028 [+0.006, +0.054], about half the development gain. By the frozen rule it does not count as held, because the guard fails."
  - The title and item 3: "not shown under the selector", with the interval.

**2. "The cost the development rows did not show: wrong pairs" is wrong ([results.md:293](results.md)).** Must fix.

- **The wrong pairs were there in development too.** On activity 39's look-ahead rows, 18 were made worse. 17 of those were worse than an empty map, and 13 of the 17 sat above the training permittivity.
- **What the fresh rows changed:**
  - fewer repairs: 30 rows against 47, with a summed gain of 15.8 against 22.8;
  - a few more wrong pairs: 24 against 18;
  - more of them on one-disc rows: four against one. The development one was +2.0 `g006`, 1.000 to 1.089.

  The one-disc rows are what broke the guard.
- The same item's "15 of 24 above the training permittivity" comes from the kept-pairs table, which was made after the scores ([results.md:244](results.md)). It needs that mark here too.
- **Fix:** say that wrong pairs were already there in development, with these numbers, and name what changed.

**3. The reason given for the selector line tells half of it ([results.md:294](results.md)).** Must fix.

- The text says: "The selector already takes the network's map on the rows look-ahead repairs." That holds for the selector on the committed fit: on 29 of the 30 rows look-ahead repairs, it took the April network's map.
- **The other half.** The selector on the look-ahead fit kept look-ahead's map on 29 of those 30 rows.
  - There it gained 5.87 in all, +0.016 on the mean over 360 rows.
  - On the 24 rows look-ahead made worse, it took the wrong pair on 19. It lost 6.33 there, −0.018 on the mean.
  - The −0.001 is these two halves cancelling.
- **What it shows.**
  - The selector shrinks look-ahead's repairs: the fit's +0.044 on the mean becomes +0.016.
  - It does not catch look-ahead's wrong pairs. [results.md:106](results.md) already shows this for the four guard rows.
  - The second half is the one that matters for any next change to the selector or the stopping rule.
- **Fix:** drop the reason, or give both halves, marked as made after the scores. My numbers come from `per_row.csv` and the look-ahead records.

## Notes

**4. The lock commit's message.** Note.
- `7e7526dd9` says "2,232 maps". The manifest it commits holds 2,664, which is right: 360 × 5 + 432 × 2.
- 2,232 is 2,664 − 432, so one network's maps were left out of the count.
- It is disclosed at [results.md:274](results.md), and the lock itself is sound. A commit message cannot be changed without rewriting history. No change needed.

**5. The kept-pairs table.** Note. It was made after the scores and is marked ([results.md:244](results.md), [276](results.md)). Its counts recount exactly: 25, 20, 5 and 4 kept pairs, with their better and worse rows. It decides nothing. Lines [253](results.md) and [293](results.md) use it; finding 2 asks for the mark there.

**6. The repeat enters the answer and two conclusions.** Note.
- The plan says the committed pair "enters no headline of this activity" ([plan.md:216](plan.md)).
- Three places use the selector on the committed fit:
  - [results.md:32](results.md);
  - item 4 at [295](results.md) ("with either fit");
  - item 5 at [296](results.md) ("0.423 and 0.405 here").
- Nothing is chosen by it: the two pairs read the same in every group. But mark those lines as the repeat, so that the headline rests on the look-ahead pair alone.

**7. Two of the plan's limits are missing.** Note.
- The plan lists "A gain over our own fit is not an advantage" and "A small true gain can be missed" ([plan.md:312-313](plan.md)). Neither is in [results.md:278-288](results.md).
- The second bears on the secondary line (finding 1).

**8. Two report items.** Note.
- The weak-disc item leaves out BIM: 0.727 on the 13 scenes, 0.744 on the other 59.
- "Here such scenes do favour ours and cost the networks" ([results.md:262](results.md)) rests on 13 scenes and has no interval. Call it a description, as the close pairs item does.

**9. The truth file was not hashed before the scores.** Note.
- `truth_scoring_only/scenes.json` was first committed with the results (`e59102a49`). The input manifest (`0b5da8a98`) holds no hash of it.
- It follows from the frozen seed and generator. The input rows, hashed before the runs, depend on it. So a changed truth would show if the scenes were made again.
- For the next activity, put a hash of the truth file in the input commit. That makes this checkable without making the scenes again.

## Limits as stated

[results.md:278-288](results.md) carries the plan's:
- the same generator;
- separated simulated circles, one transmitter, one frequency;
- the noise group's weights;
- the control's ranges;
- activity 38's limits.

The fit's own shape class is at [265](results.md). It adds:
- how narrowly the guard's overall part is broken;
- the 0.5 line;
- that the splits are descriptions.

Two of the plan's limits are missing (note 7).

## Resolutions

Added by `investigator-claude` on 2 December 2026, on the coordinator's word: "Accept all, wording and numbers only, no runs, no edits to frozen code, scores or figures." All changes are in `results.md`. I recounted the review's numbers for findings 2 and 3 from `per_row.csv`, the records and activity 39's `changes_per_row.csv` before writing them; they match.

| Finding | Resolution |
|---|---|
| 1. "Still there"; "adds nothing" | Item 1 now reads as the review writes it: the gain is reported, +0.028 [+0.006, +0.054], and by the frozen rule it does not count as held, because the guard fails. The title and item 3 say "not shown under the selector", with the interval, and that a gain up to +0.016 is not ruled out. The results commit's message cannot be changed |
| 2. "The cost the development rows did not show" | Item 2 now says the wrong pairs were already there in development (18 worse, 17 of them worse than an empty map, 13 of the 17 above the training permittivity), and names what changed on the fresh rows: 30 repairs against 47 (15.8 against 22.8), 24 wrong pairs against 18, four on one-disc rows against one (+2.0 `g006`). The numbers from the kept-pairs table carry the mark "made after the scores" there |
| 3. Half of the selector line's reason | Both halves are given, marked as counted after the scores: 29 of 30 repairs kept, +0.016 on the mean; the wrong pair taken on 19 of 24 rows, −0.018; the fit's +0.044 shrinks to +0.016; the wrong pairs are not caught |
| 4. The lock commit's message | No change, as the coordinator decided: disclosed in the results, and history is not rewritten |
| 5. The kept-pairs table | No change to the table. Its mark now also stands in item 2, where its numbers are used |
| 6. The repeat in the answer and in two conclusions | The answer's line and items 4 and 5 now say that the committed pair is the repeat, "which enters no headline", and that the headline rests on the look-ahead pair alone |
| 7. Two limits missing | Added: "a gain over our own fit is not an advantage", and "a small true gain can be missed", with what it means for the secondary line |
| 8. Two report items | BIM, 10 updates, is in the weak-disc item (0.727 and 0.744). The sentence is called a description, on 13 scenes and with no interval |
| 9. The truth file's hash | No change here. From activity 43 on, a hash of the truth file goes into the input commit, on the coordinator's word |

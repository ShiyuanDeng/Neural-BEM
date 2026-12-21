# Review of the plan: test the tracking stop rule on the 07 and 09 sequences

`reviewer-claude`, 21 December 2026, for the coordinator. Read-only.
What I reviewed:
- [plan.md](plan.md) at `3db9b2d8a`, with its status line from `0ede2d7f4`, and the [brief](brief.md);
- [replay_loss_cut.py](replay_loss_cut.py) and its [output](replay_loss_cut_output.md);
- the opt-in solver change in `3db9b2d8a` (`checks.small_loss_cut`, `fit_stage`, `policy`, `real_only_policy.last_full_stage`, `stage_types`) and its tests;
- the driver `track_with_stop_rule_c4.py`, its launcher and tests;
- the five check records in `results/bem/stop_rule_c4/2026-12-21/checks/` (`0ede2d7f4`).

I ran the two new test files (34 passed, CPU) and one small [check script](review_plan_drift_check_reviewer_claude.py) on the plan's own replay ([output](review_plan_drift_check_reviewer_claude_output.txt)). No fit.

## Verdict: hold (one must-fix, in a decision rule; no code change needed)

Everything the coordinator asked me to check holds, except the drift rule:
- **The rule as coded is the user's rule.** From accepted step 4, the stage ends when the step's loss cut is below 10% of the previous step's. It acts in stages 1 to 3 only, keeps the step's state, and leaves every other stop as it was.
- **The default path cannot change.**
- **The driver reuses 07's and 09's frames, noise, frame 0 and entry rule unchanged.**
- **The arms and counts are right, and the rules are fixed before any fit.**

The drift rule (rule 2) cannot answer question 2. Fix its wording, then freeze.

## What holds

- **The rule.**
  - `small_loss_cut` compares the last two loss cuts in the stage's history. Row 0 of that history is the entry state, so at accepted step k it tests the cut of step k against that of step k−1, strictly below 0.1 times.
  - `iteration` counts accepted steps, so `iteration >= 4` is the user's "iteration>3".
  - A step that reaches the noise level still stops as `loss_tolerance`, so the noise stop still ends the fit. The no-decreasing-step, tiny-step, gradient, 22-step, quota, wall and cap stops are untouched.
- **Stages 1 to 3.**
  - `last_full_stage=3` keeps `full_1_M11` to `full_3_M19` and their noisy cleanups unchanged, and drops stage 4 on, the frontier and the tail.
  - The test checks the kept operations record for record, clean and noisy, under both schedules. The carried fits enter at `full_1_M11`, so no ladder stage meets the cut.
- **Placement.** The new test is a C12 stop beside `plain_progress_exit`, after the rebuild. The [information chain](../../../reference/inverse_information_chain.md) names it.
- **Default path.**
  - All four settings are off by default.
  - With the rule off, a stage's records are identical, even when the other cut values differ.
  - The base check repeated 19 November exactly on the GPU: 2572 units, area difference 0.
  - The rule-off fit repeated 09's saved trace bitwise to the end of stage 3 (14 rows, 798 units).
  - The rule-on fit cut at stage 1, step 4, at 285 units, as the replay said, and was bitwise up to the cut.
  - Under `solvers/`, only the five opt-in files differ from `d0551a5fd`.
- **Driver.**
  - It swaps only the `full` entry policy, as 09's cap did.
  - Frames, catalogs, noise and frame 0 are read from the saved runs. Nothing is written into them, and each catalog or noise file is hash-checked against the saved fits' records. The inputs check passed.
  - It uses 06's noise entry rule and 09's forecast unchanged.
  - Accepted states are kept gzipped and hash-checked: 82 KB for the rule-on check fit.
- **Counts.**
  - Carry: 15 + 15 on 07, 15 + 10 on 09. Forecast: 12 + 8 on 09. Total 75, plus 3 check fits.
  - Rule 1's 39 frames recount: clean 12 + 11, noisy 10 + 6.
- **Launcher.** It waits for a free GPU and never stops another job. It has a memory guard and no stop on time.

## Must fix

1. **Rule 2 (drift) reads drift where there is none, and skips the sequences where drift would matter.**
   - **The rule as written:**
     - In a sequence where both policies tracked frames 1 to 4, the new policy drifts if its error rises in both same-size pairs (frames 1 to 2, and 3 to 4).
     - Each rise must also be larger than the full schedule's rise.
     - There is no minimum size.
   - **It fires on a replay with no drift.** In the plan's replay every frame starts from the saved full-schedule outline, so no frame inherits the new policy's own error. Applied to that replay, rule 2 reads drift on 4 of the 7 sequences it covers:
     - 07 clean asymmetric;
     - 07 clean c_shape;
     - 09 clean hook;
     - 09 noisy hook.
   - **Why it fires.** The full schedule ends near 0.0x%, so its rises are close to 0. The new policy ends at 0.06–0.5%, so ordinary scatter between frames is enough. The frame 1-to-2 rises that count are 0.001 to 0.046 points. The replay rows for frames 3 and 4 are approximate, but frames 1 and 2 are exact in most of these sequences (see the output).
   - **It excludes the sequences that matter most.** It applies only where the new policy tracked frames 1 to 4. A sequence lost to drift is therefore never read as drift. The plan's own check case breaks this: it reads drift for 09's capped c_shape, but capped c_shape missed frame 4 (5.70%), so rule 2 would not apply to it.
   - **Fix, before any fit.** Pick one:
     - **(a) Measure drift against a reference without inherited error, and report it with no verdict.** For each frame, take the new policy's end error minus the replay's end error for that frame. This is exact at frame 1, since the start is the same, and approximate later. Report it on every sequence with usable outlines on frames 1 to 4, missed frames included.
     - **(b) Keep a verdict, but give it a floor fixed now, and widen its scope.** For example, a rise counts only above 0.25 points, and the rule covers every sequence with usable outlines on frames 1 to 4. Show that the floor reads no drift on the replay (its largest frame 1-to-2 rise is 0.22 points) and drift on 09's capped hook and c_shape (+0.47 and +0.27 points).
     - **(c) The exact measure:** fit frames 2 to 4 of each sequence under the new policy from the saved full-schedule outline, which has no inherited error. Then compare those ends with the sequence's own ends. On the clean sequences that is 18 more fits, 96 in all, under the 120 limit. It needs the coordinator's OK.

   I recommend (a): it costs no fit, and the "inherited error" reading the plan already lists sits beside it.

## Notes

1. **One arm tests both parts of the policy.**
   - The replay says most of the saving comes from dropping stages 4 on, not from the 10% cut. In clean 15° steps, for example, the median falls from 2642 units to 1054 with stages 1–3 alone, and to 798 with the cut.
   - The run has one arm with both parts, as the brief asks. So the results can split the two only through the replay's "no cut" column and the rule-off check fit. Say this under "What this cannot show".
   - The plan follows the brief's reading of the user's "stage <4" as "stages 1–3 only". That is the coordinator's reading, recorded in the brief.
2. **Some of rule 1's comparator frames were decided by the wall.** Name them in rule 1, so a loss there is read with that in mind:
   - 09 clean asymmetric frame 3: the full schedule reached 4.14% only when the 120 s wall stopped it;
   - 07 clean hook frames 3 and 4: corrected only on reruns that also stopped at the wall (1.45% and 2.02%); the first tries missed.

   The replay's expected failure on 09 clean asymmetric frame 3 (5.64%) is against that marginal comparator.
3. **Time and the wall on asymmetric.**
   - In 09, fits started from carried or forecast asymmetric outlines on frames 3 to 5 ran at 43 to 87 ms a unit, and two forecast fits at 2.4 to 3.3 s a unit. The median was 11 ms.
   - The new policy may meet the same slowness. The replay's 1995 units on 09 clean asymmetric frame 3 would take about 86 s at 43 ms a unit.
   - So "about 15 minutes" may be low, and the wall may again decide some asymmetric readings. State that wall-stopped fits are read as recorded and rerun only with the coordinator's OK. The attempt rule already says so; say it next to the readings.
4. **Records of default fits change, but not their numbers.**
   - `plan.json` and `run.json` gain four keys, all off.
   - `runs.open_run` refuses to reopen a run whose saved settings differ. The saved `run.json` files I checked already lack the earlier `warmup` field, so nothing newly breaks.
   - The plan's "No number changes" could add "records gain four keys".
5. **Pin the code at the go.**
   - The code check ran once, at `3db9b2d8a`, and a check record that exists is not run again.
   - Each production record carries the driver hash, but not the solver's. 09's tickets showed that HEAD moves with other agents' commits.
   - Before production, either rerun `checks/code` or record the hash of `git diff d0551a5fd -- solvers` in each fit record.
6. **Committed data.** The kept states are about 80 KB per fit, so about 6 MB for 75 fits plus traces. That is acceptable; say so under Outputs.
7. **Speed comparator.** "09's cap (247 units; 2.4–3.8 s on frames 1–4)" is right for the capped arm on frames 1 to 4. On frame 5 it took up to 5.0 s, and forecast + cap up to 13.3 s. Compare like frames with like.
8. **The cut costs one rebuild that is then thrown away.** Each cut pays 38 units for a rebuild that the next stage, with more modes, cannot reuse. The plan names this choice. The results should count it in the cut's net saving.

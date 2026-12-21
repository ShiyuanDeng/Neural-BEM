# Review of the results: the user's tracking stop rule on the 07 and 09 sequences

`opus-diagnostic` (Opus 5.5, Herdr w6:p2), 21 December 2026, for the coordinator. Read-only.

What I reviewed:
- [results.md](results.md) at `d14b15928`;
- [plan.md](plan.md) as frozen at `3f9fa6d68`, its [review](review_plan_reviewer_claude.md) and the [brief](brief.md) with the user's words;
- [summarise_results.py](summarise_results.py) and its [output](summarise_results_output.md);
- the raw records in `results/bem/stop_rule_c4/2026-12-21/` and the saved 07 and 09 comparators.

My own [check script](review_results_opus_diagnostic_checks.py) wrote [this output](review_results_opus_diagnostic_checks_output.md). It runs on the CPU in about 8 s, with no fit. It does not use the summary script. It re-scores every start and end from the saved outline and truth, and applies the frozen plan's rules with its own code.

## Verdict: fix (one must-fix, wording only)

- **Everything recounts exactly from the records:**
  - every reading;
  - the rule 1, 2 and 3 verdicts;
  - the cost tables, and the 56% and 5% split;
  - the wall-decided frames;
  - the shape-change replay;
  - the code pin.
- **Nothing was chosen after the scores.**
- **One cause is stated wrongly.** The 6-point gap on 09 clean asymmetric frame 3 is read as inherited error. The records show it starts inside that frame's fit, at a loss cut, from two nearly identical starts. No verdict changes. The wording of the Answer, rule 1 and rule 2 should.

## Must fix

1. **09 clean asymmetric frame 3: the gap is not inherited error. The two fits part at a cut.**
   - **What results.md says:**
     - Rule 1: "the policy loses this frame even without inherited error, and inheritance makes it worse".
     - Rule 2 reads drift on 09 asymmetric.
     - The Answer says the cut "changes the end error by a median of 0 points (largest +0.15)".
   - **What the records show** ([checks, section 9](review_results_opus_diagnostic_checks_output.md#9-carry-against-no-inheritance-on-the-frames-above-the-floor-starts-loss-drop-ratios-stops)):
     - **The starts are nearly the same.** The carry and no-inheritance starts are 0.47% apart (area error between the two outlines). Their start errors are 23.297% and 23.291%, and their contrasts 4.0006 and 4.0000. The summary's inherited error for this frame is +0.01 points.
     - **Stage 1 runs alike for nine steps.** Each step's loss drop is 0.5–1.0 times the step before, in both fits.
       - At step 10 the carry's drop is 0.050 times step 9's, so the cut ends the stage at 12.81%.
       - The no-inheritance fit's step-10 ratio is 0.83. It runs to step 16 and ends stage 1 at 11.81%.
     - **Stage 2:**
       - The carry cuts at step 5, right after a rebound (ratios 34.1, then 0.026), at 11.75%.
       - The no-inheritance fit takes 3 steps, to 9.13%.
     - **Stage 3:**
       - The carry finds no decreasing step at all.
       - The no-inheritance fit takes 13 steps, to 5.64%. Its ratios rise above 1 twice. At step 6 one ratio is 0.103, just above the 0.1 line.
     - **So the 6.11 points arise inside the frame-3 fit.** The cut fired on one small drop in a ragged loss curve. No fit ran from this start without the cut, so the cut's share is not measured. But the gap did not build up over earlier frames.
     - **Frame 4's +5.65 points** is frame 3's miss carried forward: the starts are 11.2% apart. Every tracking arm misses frame 4 (the full schedule ends at 23.38%); only cold recovers it.
   - **07 clean hook, for contrast, is error carried forward, and it comes from stopping after stage 3:**
     - From the saved start, frame 3 ends at 3.72% after stages 1–3 alone. The cut changes that by −0.00 points.
     - The full schedule reached 1.45% only in stages 4 and later, on a rerun the wall stopped.
     - The carry's frame 4 starts 3.96% away from the no-inheritance start. It ends at 8.34%, against 2.97%.
   - **Fix (wording only):**
     - **Rule 1, 09 asymmetric frame 3:** replace "inheritance makes it worse" with the mechanism above: near-identical starts, then the stage-1 cut at step 10 against step 16.
     - **Rule 2:** say what the two drift readings rest on.
       - 07 hook: frame 3's shortfall from stopping after stage 3, carried into frame 4.
       - 09 asymmetric: frame 3, where the fits parted at a cut, and frame 4, which every tracking arm misses.
     - **Answer, the two parts:**
       - Say the cut's "median 0, largest +0.15" was measured on the 29 fits that share a saved start.
       - Name 09 asymmetric frame 3 as the carried frame where the cut ended stages 1 and 2 on single small drops.
       - Say where each clean loss comes from. From the saved start, 09 asymmetric frame 3 already misses after stages 1–3 alone (5.49%). 07 hook's loss is stage 3's shortfall carried forward.

## Checked and holds

- **Readings.** I re-scored all 89 fits from their saved outline and truth:
  - Every end and start area error equals the record exactly (difference 0), and every reading agrees.
  - The end closest to the line is 07 noisy hook frame 3, at 5.0005%: a miss.
- **Rule 1:**
  - Clean: 23 comparator frames, 2 lost. 07 hook frame 4 ends at 8.3373% against 2.0152%; 09 asymmetric frame 3 at 11.7546% against 4.1361%.
  - Noisy: 16 frames, none lost.
  - The per-sequence counts agree.
- **Wall-decided frames.** Exactly three comparator frames stopped at the wall: the plan's three (07 clean hook frames 3 and 4, both reruns; 09 clean asymmetric frame 3). Both lost frames are among them.
- **Rule 2.** My own rule code gives the summary's verdict on all six clean sequences.
  - Frames above the 0.25-point floor: 07 asymmetric 4; 07 hook 4; 09 asymmetric 3 and 4; 09 c_shape 4.
  - 07 hook also loses frame 4 while its no-inheritance fit holds it.
  - Every no-inheritance fit starts from the saved previous frame's outline and contrast, and its recorded hash of that record matches.
- **Rule 3:**
  - Clean: 1 of 8 frames lost, asymmetric frame 3 (7.7120% against 2.1236%).
  - Noisy: none of 5 lost.
  - On hook and c_shape, the forecast ends within 0.038 points of carry.
- **The 29 fits that share a saved start:**
  - All repeat the saved rows exactly, from the same outline and contrast, at least to the end of their first cut stage.
  - **Units:** 58,721 for the full schedule, 25,631 for stages 1–3 alone, 22,705 with the cut. That is 56.35%, then a further 4.98% of the full schedule (11.42% of stages 1–3). No fit was left out, and the cut never cost units.
  - **Area change from the cut:** median 0.0000 points, range −0.0003 to +0.1536.
  - **The replay:** it matches the fits' units on 28 of 29 (07 clean hook frame 3 is 38 more) and their areas within 0.0015 points.
- **Cost.** The rule 4 table recounts.
  - Setup: median 2.87 s (2.80–3.14) for this run; 2.82–2.85 s for the cap's fits.
  - Fit clock: a median of 10.18 ms a unit. 09 clean asymmetric frames 3 and 4 ran at 43.6 and 109.6 ms.
- **Stops and outcomes:**
  - The stage-stop counts agree. Outcomes: 78 completed, 3 at the noise level, 3 at the wall, 5 numerical failures.
  - All five failures are on 09 frame 5 (three carry, two forecast). The carry fits on clean c_shape and noisy hook failed at the saved unit counts (247 and 361).
- **Shape-change replay:**
  - The counts agree: same step 74, not by the stage end 57, earlier once (5.890% against 5.641%).
  - Every kept-state file matches its hash and keeps each stage's entry state and every accepted step.
- **Code pin:**
  - **Solvers:** all 89 records carry one solvers diff hash (`b47398d9c2a2`). It equals the hash of `git diff d0551a5fd 3f9fa6d68 -- solvers`, and the hashes in `checks/code` and `checks/code_at_go`. Each fit ran in its own process (89 distinct process ids), so this per-fit hash is what pins the solver.
  - **Drivers:** the activity's driver hash is the same in all 89 records and equals the driver at the pin. The two other driver hashes each record carries (`track_turning_target.py`, `track_turning_target_c4.py`) are constant too.
  - **Commits:** HEAD took six values during the run. None changed `solvers/` or the imported `experiments` folders from the pin.
- **Nothing chosen after the scores:**
  - The driver, launcher, replay and drift-rule check are unchanged since the pin.
  - The plan's only change after the pin adds the "Production" line.
  - The wall-decided list and the 0.25-point floor are as frozen. My independent code reproduces the summary's verdicts.
  - The two choices the plan left open change nothing. Rule 4's medians over the frames the full carry tracked equal the new carry's medians over every fitted frame. The split's wall exclusion left out no fit.
- **Budget:**
  - 92 tickets, with unique attempt numbers and no rerun.
  - Every fit had the GPU alone, and every record carries the rule's settings.

## Notes

1. **The split by data set.**
   - Clean (24 fits): 59.6% from dropping stages 4 on, a further 5.1% from the cut.
   - Noisy (5 fits, all frame 1): 9.1% and 3.0%.
   - So "56% ... 5%" is in effect the clean figure.
   - Dropping stages 4 on raises the end error by a median of +0.14 points, but by up to +2.27 (07 clean hook frame 3, 1.45 → 3.72%) and +1.35 (09 clean asymmetric frame 3). Give the range: these are the two frames behind the clean losses.
2. **Rule 3's lost frame.**
   - Its comparator, the saved full-schedule forecast at 2.12%, also stopped at the wall.
   - Three asymmetric forecast fits started from the latest outline, because the forecast was refused (self-intersection): clean frames 4 and 5, and noisy frame 4. The saved full-schedule forecast fell back on clean 4 and noisy 4 too. Say so; all three frames miss or have no usable state in every tracking arm.
3. **Rule 4: "every arm on the same frames"** holds for the new and full carry only.
   - The capped, forecast + cap and new forecast columns use 09's frames only.
   - On 09's frames alone, the new carry's medians are 684, 855, 712.5 and 826.5 units. That is still 2.8–3.5 times the cap's 247.
   - The seconds medians use only fits with the GPU alone: for the full carry, 9 of 12, 9 of 11, 6 of 10 and 4 of 6. Give n, as the summary does.
4. **The shape-change replay.**
   - All 74 "same step" stages were ended by the cut.
   - Of the 57 where the shape form had not fired by the stage end, 40 were ended by the cut. The shape form would have run those stages longer, by an amount the kept outlines cannot show.
   - "It never stops sooner" holds. Add that it is looser on those 40 stages.
5. **The replay as the noisy drift reference.**
   - Its test on the 29 shared-start fits includes only 5 noisy fits, all frame 1. No noisy row for frames 2–4 was checked against a fit.
   - Say so beside "a good stand-in".
6. **Small wording:**
   - Answer, "6–8 s on the fit clock": the medians are 6.2–8.4 s.
   - Rule 3, "2–4 points lower": the gaps are 1.91–3.85 points (c_shape frame 3 is 1.91).
   - 07 noisy hook frame 3 is listed under "did better". It ends at 5.0005%, a miss by 0.0005 points, and its frame 4 has no usable state.
   - "HEAD moved through six other agents' commits": HEAD took six values, `d1ec98c3f` (the go note) and five later commits, mostly coordinator notes.

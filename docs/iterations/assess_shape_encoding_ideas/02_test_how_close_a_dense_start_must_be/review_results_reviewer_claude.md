# Review of the results of plan 02

- **Reviewer:** `reviewer-claude`, 19 December 2026, for the coordinator.
- **Reviewed:** [results.md](results.md) at `c1366cc6d`, against the [plan](plan.md) as frozen at `b74d6f893`. Raw fits in [`results/bem/truth_band_starts/2026-12-19/`](../../../../results/bem/truth_band_starts/2026-12-19/) at `f06971e82`. Report script [`report_truth_band_starts.py`](../../../../experiments/comparison/report_truth_band_starts.py).
- **How:** I ran no fit. I wrote my own recount from the raw records, without the driver's `summarize`: [review_results_recount_reviewer_claude.py](review_results_recount_reviewer_claude.py), [output](review_results_recount_reviewer_claude_output.txt). It rescores every start and end curve against the truth with `area_score`, works out each ending from the outcome and the stages entered, and applies the plan's rules as written.

## Verdict: fix

The readings, the counts and the verdict "mixed" stand, and every number in the arms table recounts. Three sentences go beyond the evidence or misstate what decides it. All three are wording fixes.

## Must fix

### 1. "No case is beyond the default" is not shown

[results.md:10](results.md) reads more into the three question-1 readings than they hold. The truth was held:

- by the last stages on all nine cases;
- by the stages after the warm-up on four;
- by the whole unchanged default on two, kite and peanut.

On asymmetric, cross and cog, every start the unchanged default can take in missed. Each one's `band4` is "the closest start the unchanged default can take in" ([plan.md:68](plan.md)): asymmetric 9.7%, cross 18.4%, cog 17.1%. No start that enters the warm-up ended well on those three.

**Fix.** Say what was shown: once at the truth, the fit stays there in every set of stages tested. On asymmetric, cross and cog, no start the warm-up can hold ended well.

### 2. "The best case for any start source is five of nine" undercounts, and is not a bound

[results.md:24](results.md) counts recoveries only. Peanut's `band3` cut is the truth, and the whole unchanged default held it. So a start source that gives the band-4 outline with the true size, place and contrast ends well on six of nine: kite, peanut, star, C-shape, hook and Aphex Twin.

It is also not a best case "for any start source". The Fourier cut is not the closest band-4 curve, and no start between 5% and the band-4 cut was tried.

**Fix.** Write instead: "From the starts tried, the unchanged default ends well on six of nine. It recovers five from a start above 5%, and holds peanut from its band-3 cut, which is the truth."

### 3. The added precedence decides eleven fits, not one

[results.md:158](results.md) says the precedence "decides one fit, hook `band3`". But the same clause also covers the ten wall stops after `full_6_M37` ([plan.md:116](plan.md), [:208](plan.md)). They read as misses only because they entered that stage.

Read as "not finished" instead, those ten change the counts:

- Peanut, asymmetric and cross would no longer count towards closing, so the close count falls from 3 to 0.
- The open count stays at 4, and the verdict stays "mixed".

**Fix.** Say so, and add why the 120 s wall did not decide a reading. From `full_6_M37` to the wall, each of the ten moved by less than one point of area error. The nearest to the 5% line, cross `band3`, stayed between 10.3% and 11.1% from `full_2_M15` on.

## Notes

1. **Two ranges in "Where a start is kept or lost" are off.**
   - Peanut `disc`, full catalog ([results.md:112](results.md)): 62.0% to 64.0%, not 62.0% to 62.7%. `full_3_M19` is at 64.0%.
   - C-shape `band3` ([results.md:113](results.md)): 77.8% to 79.9%, not 78.7% to 79.9%. `full_2_M15` is at 77.8%.
2. **"The exact discs repeat the disc starts of 19 November"** ([results.md:29](results.md)). The 19 November starts were different discs: kite, for example, had 33.48 mm and contrast 11.64, against 30.6 mm and 13.3. Both end at the same place, to four decimals on kite and cog. Say "end where those ended" and that the starts differed. That they still meet says these endpoints draw fits in.
3. **The base check ran on the first driver, the arms on the second.**
   - Base check: `9131fd6d3`, file hash `465f4087…`. Arms: `9f17056dd`, hash `2866fe13…`.
   - The change between them only decides which runner records are deleted (16 lines). The fit call is the same, so the check still covers the arms' code.
   - Say this beside "one file hash for all 46 records" ([results.md:128](results.md)).
4. **Aphex Twin's question-2 cell** ([results.md:45](results.md)) names the skipped disc but not the band-3 cut with no valid start. [plan.md:138](plan.md) says both are named.
5. **The deviations hold.**
   - **Records deleted.** Keeping only two runner records was decided before the first arm: `9f17056dd` at 22:24:44, first arm at 22:25:43. It is disclosed. I redid the entry check from the two kept files, and the difference is 0 in all 41 fits. The fit record keeps every stage's curve and numbers. Only the step-by-step history and trials are gone, and no reading uses them.
   - **Three commit values.** The two commits made during the run (`977e71157`, `7dfa29e5b`) change only handoff notes. The driver hash is the same in all 46 records, and `solvers/` has no change from `b74d6f893` to `c1366cc6d`.
   - **`--run-date` and the second script** change no number. My separate recount agrees with `summary.json`.
6. **The precedence was fixed before the run, and is sound.** The frozen plan counts any fit that entered `full_6_M37` as finished ([plan.md:116](plan.md)) and says so at [:208](plan.md). The driver applies exactly that ([check_truth_band_starts.py:199](../../../../experiments/comparison/check_truth_band_starts.py#L199)). A fit that entered `full_6_M37` has run every fixed stage; what follows is the measured tail.
7. **The 5% line.** The nearest miss is cross `band3` at 10.9%, a close outline with fine wiggles (see the figure). The nearest recovery is hook `band3` at 3.7%. Putting both in the limit at [results.md:176](results.md) shows how wide the margin is on each side.

## What I checked and found right

- **Slots.** 46 records: 41 fits, four pointers and one cut with no valid start.
  - Each pointer's coefficient difference is 10⁻¹⁶ to 10⁻¹⁴, under its 6–9 × 10⁻⁷ limit.
  - All 46 exits were 0, and the launch log has no exception.
- **Entry.** Every start equals the runner's entry curve in both kept records, with a difference of exactly 0. The first stages are `warmup_real`, `ladder_1_real` and `full_1_M11`, stored at bands 4, 8 and 192.
- **Endings.** My endings match the records' and the plan's rules: 27 completed, 10 wall stops after `full_6_M37`, 1 numerical failure after it (hook `band3`), 2 not finished (cog `band8`, Aphex Twin `disc`) and 1 failed (hook `disc`, "initial state is not solver-ready" on entering `full_1_M11`, with no accepted step). No start was refused.
- **Area errors.** Rescored start and end errors equal the recorded ones exactly. Every row of the arms table matches: error, contrast, last stage, seconds and reading.
- **Question 1.** 15 fits on truth starts, all hold, with end error at most 4 × 10⁻¹⁷ and contrast 13.3000.
- **Question 2.** Every range, under the plan's order within the unchanged default:
  - kite recovers from 34.3%, no miss;
  - peanut recovers from none, misses from 22.0%;
  - star recovers from 16.6%, misses from 30.9%;
  - asymmetric recovers from none, misses from 9.7%;
  - C-shape recovers from 13.4%, misses from 16.0%;
  - hook recovers from 28.5%, misses from 80.4%;
  - cross recovers from none, misses from 18.4%;
  - cog recovers from none, misses from 17.1%;
  - Aphex Twin recovers from 19.1%, no miss, with its disc skipped.

  No case is "not ordered".
- **Counts.** The disc is enough on 1 case. An outline start recovers on 4 (star, C-shape, hook, Aphex Twin), against 5 needed. Three cases count towards closing (peanut, asymmetric, cross), against 5 needed; cog is out because its `band8` fit did not finish, and kite is left out. So the verdict is "mixed".
- **Turned discs.** They do not change a reading: star 30.56% and 30.34%, cog 43.20% and 45.28%, all misses.
- **Stage paths.** Every value quoted at [results.md:26–27](results.md) and in the table at [:110–116](results.md) matches, except the two ranges in note 1.
- **Base check.** The same six stages, accepted steps and losses, and 154.2401% area error in both. The three circle throwaways end at 0.000%.
- **Time.** 2,410 s of fitting, 3.1 to 151.4 s a fit, 58.8 s on average. The launcher ran from 22:25:38 to 23:08:28. That is 45 fits in all, against the 60 allowed.
- **"Does the verdict hang on a choice?"** The cog `band8`, peanut `band1` and turned-disc points are right as written.
- **The figure** matches the readings, start and end errors, contrasts and last stages.

# Review of the activity 40 plan before the freeze

**Verdict: hold.** Three findings must be fixed before the freeze (1 to 3). They are about how the frozen activity 38 code is driven, and about one claim on the driver's history. The design, seed, rules and numbers are sound. No fit and no new scene is needed. Freeze once one commit carries the fixes and their tests.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 13:50 to 14:30 UTC.
- Reviewed: [`plan.md`](plan.md) at `650d57d7b`; activity 38's code (`experiments/test_off_distribution_cylinders/`) and freeze; activity 39's driver, judge, results and run folder (`50eb67400`).
- `experiments/retest_look_ahead_fit_blind/` does not exist yet, so no new code was reviewed.
- Read-only. Nothing was read outside the checkout, and nothing was run except file reads, hashes and modification times.

## The coordinator's three questions

| Question | Answer |
|---|---|
| Is the frozen 38 code reused unchanged? | **The files, yes.** All 94 files in activity 38's freeze still have their hashes. **The way they are driven, not as written.** Two runners restart under another interpreter, and several values are fixed when a module is imported. So patching activity 38's `scenes` module and calling `main()` will not reach every script (findings 1 and 2) |
| Is the look-ahead driver identical to what activity 39 judged? | **The committed text has not changed:** `driver.py` has one commit, `a88cf8022`, and no edit since. **But 24 of the 360 judged look-ahead rows were made before that commit** (finding 3). The planned 24-row reproduction test is exactly the check for them |
| Is the seed fresh? | **Yes.** 20261240, 40000001 and 20261241 appear in no file of the checkout except this plan and two handoff notes. The draws `[20261240, 38, g]` and `[20261240, 38, g, 1]` are separate numpy streams from activity 38's `[20261202, 38, g]` |

## Must fix before freeze

**1. Two runners restart under another interpreter, so `pipeline.py`'s settings never reach them. The planned tests would not notice.** Must fix before freeze.

- The plan has `pipeline.py` set the run folder, seeds, plan path and methods on activity 38's `scenes` module, then call the script's `main()` ([plan.md:64](plan.md)).
- `run_networks.py` re-executes itself when the interpreter differs ([`run_networks.py:124-125`](../../../../experiments/test_off_distribution_cylinders/run_networks.py)). The October network needs `envs/up2you` ([`run_networks.py:28-29`](../../../../experiments/test_off_distribution_cylinders/run_networks.py)). `run_bim.py` does the same for BIM's interpreter ([`run_bim.py:150-151`](../../../../experiments/test_off_distribution_cylinders/run_bim.py)).
- Launched from the EMNerf python as the commands show ([plan.md:235-238](plan.md)), both start a fresh process that imports `scenes` unpatched. Then:
  - `SC.root()` is activity 38's folder;
  - `require_freeze` checks activity 38's freeze, which passes;
  - every row's folder already exists there, so the runner prints "kept" and writes nothing ([`run_networks.py:138-139`](../../../../experiments/test_off_distribution_cylinders/run_networks.py), [`run_bim.py:169-170`](../../../../experiments/test_off_distribution_cylinders/run_bim.py)).
- Activity 40 would then lack every October and BIM map. The plan scores a missing map as the empty map and counts it ([plan.md:144](plan.md)). So "ours leads October and BIM" could come from missing maps.
- The re-execution also passes `pipeline.py`'s own arguments to activity 38's parser.
- **The planned generator test cannot see this.** It runs with activity 38's seed and checks that activity 38's geometries come back ([plan.md:112](plan.md)). A patch that never arrived returns the same thing. The same holds for the scorer and readings test ([plan.md:113](plan.md)).
- **Fix:**
  - `pipeline.py` re-executes **itself** under the runner's interpreter before it imports and patches anything, so activity 38's script never re-executes.
  - Add tests in the fresh configuration that fail if a setting did not arrive, run on the throwaway set through `pipeline.py` for every script:
    - The geometries differ from activity 38's and equal a direct draw from `[40000001, 38, g]`.
    - Every map is written under activity 40's run folder.
    - **Nothing under activity 38's run folder is created or changed**: `git status` clean and modification times unchanged.

**2. Some values in activity 38's code are fixed at import, and three runners default to the locked-range rows the plan leaves out.** Must fix before freeze.

- **Resampling seed.** [`report.py:33`](../../../../experiments/test_off_distribution_cylinders/report.py) sets `SEED = SC.SEED` at import. The plan says the interval seed stays 20261202 ([plan.md:145](plan.md)). That holds only if `read.py` imports `report` before patching `SC.SEED`. `check_format.py:110` reads `SC.SEED` at call time, so the twin-row interval there will use 20261240. That one is a diagnostic, but say so.
- **Methods and groups for the lock and the scores.** [`lock_outputs.py:17-18`](../../../../experiments/test_off_distribution_cylinders/lock_outputs.py) fixes `GROUPS_OF` at import: five methods, with the locked rows for the fit, BIM and the selector. [`score.py:22, 94`](../../../../experiments/test_off_distribution_cylinders/score.py) imports that same dict.
  - Setting "the list of methods" on `scenes` does not add the look-ahead fit or the second selector to the lock or the scores.
  - The lock will expect locked-row maps that the plan does not make.
- **The locked rows.** The generator still writes them ([plan.md:52](plan.md)). `run_fit.py`, `run_bim.py` and `run_selector.py` default to `SC.FIT_GROUPS`, which includes `control_locked` ([`run_fit.py:47`](../../../../experiments/test_off_distribution_cylinders/run_fit.py), [`run_bim.py:164`](../../../../experiments/test_off_distribution_cylinders/run_bim.py), [`run_selector.py:71`](../../../../experiments/test_off_distribution_cylinders/run_selector.py)).
  - The planned commands pass no `--groups` ([plan.md:239](plan.md)). So the committed fit would run 72 more fits, plus 3 in the throwaway.
  - That makes 849 fits against a planned 774, past the "ask before 801" line ([plan.md:215](plan.md)). BIM and the selector would also run on those rows.
  - [`report.py:178`](../../../../experiments/test_off_distribution_cylinders/report.py) would then compute a locked diagnostic the plan dropped.
- **Fix:** write in the plan exactly how each import-time value is set, for `report.SEED`, `GROUPS_OF`, `OURS`/`METHODS` and the slot mapping of `read.py`, and in which order. Pass `--groups` with the five groups in every command, or set `FIT_GROUPS` and say how. State whether the locked inputs are written at all.
- **Add tests:**
  - The resampling index used by the primary rule and by `reading()` equals `default_rng(20261202).integers(0, 72, (10000, 72))`.
  - The lock and the scores list exactly the seven arms over the planned groups.
  - `read.py`, given a `per_row.csv` whose look-ahead rows copy the committed fit's, returns activity 38's committed verdicts in the look-ahead slots.

**3. Not every judged look-ahead row came from the committed driver.** Must fix before freeze.

- [plan.md:102](plan.md) says the switch's code is `driver.py` "as it stood when the 360 development rows ran (`a88cf8022`)".
- The commit is at 13:19:06. In activity 39's run folder, **24 look-ahead records are older, from 13:16:47 on**. They are exactly the 24 `CHECK_ROWS`. The same is true for each of the other three switches.
- The full 360-row run kept them: `driver.one` returns "kept" when a record exists ([`driver.py:139-140`](../../../../experiments/find_why_the_fit_drops_discs/driver.py)). So `judge.json`'s look-ahead gain includes 24 maps from an uncommitted version of the driver. Activity 39's results say these 96 runs came before the addendum ([39 results.md:130](../39_find_why_the_fit_drops_separated_discs/results.md)), and no record carries a code hash.
- The other 336 look-ahead rows were written after the commit.
- **Fix:**
  - Correct [plan.md:102](plan.md).
  - Say that the planned reproduction on "activity 39's 24 check rows" ([plan.md:115](plan.md)) is the test of those pre-commit maps.
  - Write now that if any of the 24 differ, the freeze does not go ahead, and the coordinator decides. That would also mean activity 39's gain was measured partly on a different driver.

## Notes

**4. Leaks and inverse crime: none found.** Note.
- `driver.reconstruct` reads only the observation it is given ([`driver.py:35-131`](../../../../experiments/find_why_the_fit_drops_discs/driver.py)). It opens no truth or group.
- Activity 38's test checks that no input file names its group.
- The forward model, the fit's solver and the comparators' solvers are those of activity 38, so its reading holds: no inverse crime. Two leanings remain: true circles are the fit's own shape class, and the pixel methods meet exact fields.

**5. The plan's numbers check out.** Note.
- **Development look-ahead results, from activity 39's [`judge.json`](../../../../results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/judge.json):**
  - Gain +0.0504, interval +0.0229 to +0.0804, one-disc change +0.0007.
  - By group +0.127, +0.056, +0.022, +0.006, +0.041. By discs about 0, +0.106 and +0.046.
  - 0.356 against the April network's 0.358, and shifted means 0.588 to 0.947.
  - 295 rows the same.
- **Power:**
  - Standard error (0.080 − 0.023) ÷ 3.92 = 0.015.
  - A true gain of 0.05 clears zero about nine times in ten; one of 0.03 about half the time.
- **Other figures:**
  - The guard margins 0.01 and 0.02 are those of activity 39's plan (line 99).
  - The investigation total of 7,451 matches activity 39.
  - The budget sum, 24 + 30 + 360 + 360 = 774, is right; finding 2 is what would break it.

**6. Rules and room to choose: sound.** Note.
- The primary rule and its wording are fixed before any row.
- The headline comes from the look-ahead pair only. The committed fit's repeat "enters no headline" ([plan.md:184](plan.md)), which closes the obvious way to choose after seeing.
- The fallback seed is named now.
- The development replay is on open rows and decides nothing.
- Two small gaps:
  - Say which wording wins when the guard fails and an interval also clears zero (the guard line first, I suggest).
  - Say now what a broken identity check ([plan.md:186](plan.md)) does to the primary. For example: the gain is also given with those rows set to the committed map, and the rows are listed.

**7. Two wording slips.** Note.
- [plan.md:58](plan.md): "Their freeze hashes them". Activity 39 has no freeze file. The driver's reference hash comes from git at `a88cf8022`, as [plan.md:118](plan.md) says.
- [plan.md:102](plan.md): "It holds no constant of its own". It holds `MAX_BODIES = 3` ([`driver.py:31`](../../../../experiments/find_why_the_fit_drops_discs/driver.py)), which matches the committed fit's three attempts.

**8. Do not call activity 38's figure script.** Note. [`plot_results.py:28`](../../../../experiments/test_off_distribution_cylinders/plot_results.py) writes into activity 38's `figures/`. The plan's own figure script ([plan.md:192](plan.md)) avoids that, so keep it separate.

**9. The three choices the coordinator did not name** ([plan.md:29](plan.md)) are the coordinator's to accept: leaving out the locked diagnostic, the second-selector line, and the development replay. I see no fault in any of them.

## Fine as written

- One change, the fit, on a fresh seed, with both fits on every row so the gain is paired.
- Activity 39's rule unchanged, and its gain set beside the fresh one.
- The order of work: settings before scenes, maps before scores.
- Truth kept apart.
- The failure and rerun rules.
- Reading all ten "ours" lines, and leaving out the arms and pools named.
- The statement that "holds" is not an advantage, and the limits, carried from activity 38.

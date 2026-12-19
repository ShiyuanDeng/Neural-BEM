# Results: the fit holds the truth on all nine cases; a coarse outline start recovers four of six; the gate reads "mixed"

Run on 19 December 2026 by `investigator-claude`, under the [plan](plan.md) at `b74d6f893` and the coordinator's go.
Fits from 22:25:38 to 23:08:28 UTC, one at a time on the GPU. The reading rules were fixed before the run and are applied as written.
**A diagnostic, not a benchmark result: every start is read from the truth.** Nothing under `solvers/` changed.

## Answer

1. **The fit stays at the truth, in all three ways it was asked.** All nine `truth` starts hold through the full-catalog stages. The four `band8` starts that are the truth hold from the first ladder stage. Kite and peanut hold under the whole unchanged default. Every one of these 15 fits ends at 0.000% area error and contrast 13.300.
2. **So the nine misses are failures to reach the truth, not to stay there.** No case is beyond the default.
3. **A right disc is enough on 1 of the nine cases**: kite, from a start error of 34.3% to 0.09%.
4. **A band-3 or band-4 outline start recovers on 4 of the 6 cases that have one**: star, C-shape, hook and Aphex Twin, from start errors of 13.4% to 28.5%. Asymmetric misses from 9.7%, and cross from 18.4%.
5. **Ideas 3 and 4, by the plan's rule: mixed.** "Open" needed an outline start to recover on five cases; it does on four. "Closed" needed five cases to count towards closing; three do (peanut, asymmetric, cross). The plan gives a mixed result no claim, so the two ideas are neither opened nor closed for this line.
6. **How close a start must be is not one number.** Hook recovers from 28.5%, and asymmetric misses from 9.7%.

![Every arm of every case: truth, start and end](figures/starts_and_ends.png)

Dashed: the truth. Blue: the start. Thick: where the fit ended.

## What the numbers support beyond the rule

These are descriptions of this run. None is a claim about ideas 3 and 4.

- **The best case for any start source is five of nine.** With every start read from the truth, the unchanged default recovers kite from the disc, and star, C-shape, hook and Aphex Twin from a band-4 outline. A real source would also miss the size, the place and the contrast.
- **On the other four, no start above 5% recovered.** Peanut misses from its disc and its ellipse; asymmetric from all three starts; cross from its disc and its band-3 outline; cog from both discs. Cog's 9.2% start did not finish.
- **Where a near start is lost, it is lost in the early stages.** Asymmetric from 9.7%: 10.0% after the warm-up, then 24.2%, 29.1%, 35.9% and 41.0% through the four ladder stages, with the contrast at 15 to 16. Cog from 9.2%, entering at the ladder: 19.3% after its first stage, 46.4% after the second. The cause was not tested.
- **The same stages hold the truth.** Asymmetric's truth, entering at the first ladder stage, stays at 0.000% through all four ladder stages.
- **The parameter origin did not change a reading.** Star's two discs end at 30.6% and 30.3%, cog's at 43.2% and 45.3%: all four miss.
- **The exact discs repeat the disc starts of 19 November.** Kite 0.0901% in both; cog 43.2018% in both; star 30.56% against 30.57%; cross 30.73% (completed) against 30.99% (stopped at the wall).

## Case by case

"Holds", "recovers" and "misses" are the plan's readings. The three question-1 starts are the `truth` arm, `band8` where it is the truth, and `band3` where it is the truth.

| Case | Truth start: last stages / after the warm-up / whole default | Right disc | Turned disc | Outline starts | Question 2, unchanged default | Counts towards closing |
|---|---|---|---|---|---|---|
| `kite` | holds / holds / holds | recovers | – | none | recovers from 34.3%, no miss | left out |
| `peanut` | holds / holds / holds | misses | – | none | recovers from none, misses from 22.0% | yes |
| `star` | holds / holds / – | misses | `band3` misses | `band4` 16.6% recovers | recovers from 16.6%, misses from 30.9% | no |
| `asymmetric` | holds / holds / – | misses | – | `band3` 13.8% misses, `band4` 9.7% misses | recovers from none, misses from 9.7% | yes |
| `c_shape` | holds / – / – | misses | – | `band3` 16.0% misses, `band4` 13.4% recovers | recovers from 13.4%, misses from 16.0% | no |
| `hook` | holds / – / – | misses | – | `band3` 28.5% recovers, `band4` 20.5% recovers | recovers from 28.5%, misses from 80.4% | no |
| `cross` | holds / – / – | misses | – | `band3` 18.4% misses, `band4` 18.4% misses | recovers from none, misses from 18.4% | yes |
| `cog` | holds / – / – | misses | `band3` misses | none | recovers from none, misses from 17.1% | no |
| `aphex_twin` | holds / – / – | not finished | – | `band4` 19.1% recovers | recovers from 19.1%, no miss; skipped `disc` (not finished) | no |

- **Kite** has no start between 5% and its disc, so it is left out of the close count, as the plan says.
- **Cog does not count towards closing** because its `band8` fit, a start above 5%, did not finish.
- **Star's and cog's `band3` are discs** and are read with the disc, not as outline starts.

## Every arm

Start error and end error are area errors against the truth, by `area_score`. "Contrast" is the fitted value at the end; the truth is 13.3.

| Case | Arm | Start error | Enters at | Ended | Last stage | End error | Contrast | Seconds | Reading |
|---|---|---|---|---|---|---|---|---|---|
| `kite` | `disc` | 34.3% | whole default | finished: `COMPLETED_SCHEDULE` | `full_6_M37` | 0.09% | 13.30 | 25 | **recovers** |
| `kite` | `band3` | 0.0%, the truth | whole default | finished: `COMPLETED_SCHEDULE` | `full_6_M37` | 0.00% | 13.30 | 3 | **holds** |
| `kite` | `band4` (as `band3`) | 0.0%, the truth | whole default | finished: `COMPLETED_SCHEDULE` | `full_6_M37` | 0.00% | 13.30 | 3 | **holds** |
| `kite` | `band8` | 0.0%, the truth | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_6_M37` | 0.00% | 13.30 | 3 | **holds** |
| `kite` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_6_M37` | 0.00% | 13.30 | 3 | **holds** |
| `peanut` | `disc` | 47.4% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_13_M79` | 62.65% | 33.11 | 120 | **misses** |
| `peanut` | `band1` | 22.0% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_8_M49` | 63.11% | 31.94 | 132 | **misses** |
| `peanut` | `band3` | 0.0%, the truth | whole default | finished: `COMPLETED_SCHEDULE` | `full_8_M49` | 0.00% | 13.30 | 4 | **holds** |
| `peanut` | `band4` (as `band3`) | 0.0%, the truth | whole default | finished: `COMPLETED_SCHEDULE` | `full_8_M49` | 0.00% | 13.30 | 4 | **holds** |
| `peanut` | `band8` | 0.0%, the truth | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_8_M49` | 0.00% | 13.30 | 4 | **holds** |
| `peanut` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_8_M49` | 0.00% | 13.30 | 4 | **holds** |
| `star` | `disc` | 30.9% | whole default | finished: `COMPLETED_SCHEDULE` | `full_15_M91` | 30.56% | 17.95 | 103 | **misses** |
| `star` | `band3` | 30.9%, a disc | whole default | finished: `TRIAL_WALL_LIMIT` | `full_15_M91` | 30.34% | 17.49 | 120 | **misses** |
| `star` | `band4` | 16.6% | whole default | finished: `COMPLETED_SCHEDULE` | `full_15_M91` | 0.06% | 13.30 | 74 | **recovers** |
| `star` | `band8` | 0.0%, the truth | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_14_M85` | 0.00% | 13.30 | 7 | **holds** |
| `star` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_14_M85` | 0.00% | 13.30 | 7 | **holds** |
| `asymmetric` | `disc` | 25.3% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_15_M91` | 37.22% | 16.11 | 120 | **misses** |
| `asymmetric` | `band3` | 13.8% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_15_M91` | 39.66% | 15.73 | 120 | **misses** |
| `asymmetric` | `band4` | 9.7% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_13_M79` | 43.46% | 17.09 | 120 | **misses** |
| `asymmetric` | `band8` | 0.0%, the truth | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_9_M55` | 0.00% | 13.30 | 5 | **holds** |
| `asymmetric` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_9_M55` | 0.00% | 13.30 | 4 | **holds** |
| `c_shape` | `disc` | 63.4% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_14_M85` | 98.84% | 185.82 | 120 | **misses** |
| `c_shape` | `band3` | 16.0% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_15_M91` | 80.00% | 66.18 | 120 | **misses** |
| `c_shape` | `band4` | 13.4% | whole default | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.00% | 13.30 | 43 | **recovers** |
| `c_shape` | `band8` | 1.5% | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.00% | 13.30 | 22 | **holds** |
| `c_shape` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.00% | 13.30 | 6 | **holds** |
| `hook` | `disc` | 80.4% | whole default | failed: `NUMERICAL_FAILURE` | `full_1_M11` | 414.66% | 3.10 | 7 | **misses** |
| `hook` | `band3` | 28.5% | whole default | finished: `NUMERICAL_FAILURE` | `full_14_M85` | 3.68% | 13.37 | 118 | **recovers** |
| `hook` | `band4` | 20.5% | whole default | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.07% | 13.30 | 79 | **recovers** |
| `hook` | `band8` | 2.2% | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.00% | 13.30 | 30 | **holds** |
| `hook` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_11_M67` | 0.00% | 13.30 | 5 | **holds** |
| `cross` | `disc` | 32.1% | whole default | finished: `COMPLETED_SCHEDULE` | `full_15_M91` | 30.73% | 8.70 | 105 | **misses** |
| `cross` | `band3` | 18.4% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_14_M85` | 10.92% | 13.64 | 121 | **misses** |
| `cross` | `band4` (as `band3`) | 18.4% | whole default | finished: `TRIAL_WALL_LIMIT` | `full_14_M85` | 10.92% | 13.64 | 121 | **misses** |
| `cross` | `band8` | 1.5% | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_10_M61` | 0.00% | 13.30 | 38 | **holds** |
| `cross` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_10_M61` | 0.00% | 13.30 | 5 | **holds** |
| `cog` | `disc` | 17.1% | whole default | finished: `COMPLETED_SCHEDULE` | `full_13_M79` | 43.20% | 21.72 | 89 | **misses** |
| `cog` | `band3` | 17.1%, a disc | whole default | finished: `TRIAL_WALL_LIMIT` | `full_11_M67` | 45.28% | 22.60 | 121 | **misses** |
| `cog` | `band4` (as `band3`) | 17.1%, a disc | whole default | finished: `TRIAL_WALL_LIMIT` | `full_11_M67` | 45.28% | 22.60 | 121 | **misses** |
| `cog` | `band8` | 9.2% | first ladder stage | not finished: `TRIAL_WALL_LIMIT` | `full_3_M19` | 54.48% | 24.92 | 120 | **not finished** |
| `cog` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_12_M73` | 0.00% | 13.30 | 5 | **holds** |
| `aphex_twin` | `disc` | 73.6% | whole default | not finished: `TRIAL_WALL_LIMIT` | `full_3_M19` | 106.52% | 64.02 | 151 | **not finished** |
| `aphex_twin` | `band3` | – | – | no valid start | – | – | – | – | no valid start |
| `aphex_twin` | `band4` | 19.1% | whole default | finished: `COMPLETED_SCHEDULE` | `full_12_M73` | 0.07% | 13.30 | 57 | **recovers** |
| `aphex_twin` | `band8` | 7.8% | first ladder stage | finished: `COMPLETED_SCHEDULE` | `full_12_M73` | 0.04% | 13.30 | 62 | **recovers** |
| `aphex_twin` | `truth` | 0.0%, the truth | full catalog | finished: `COMPLETED_SCHEDULE` | `full_12_M73` | 0.00% | 13.30 | 6 | **holds** |

## Where a start is kept or lost

Area error after each stage, with the fitted contrast in brackets. The full table for all 41 fits is in the run's [summary](../../../../results/bem/truth_band_starts/2026-12-19/summary.md).

| Case, arm | Start | After the warm-up | After ladder stages 1 to 4 | Full catalog, bands 11 to 37 | End |
|---|---|---|---|---|---|
| Asymmetric, `band4` | 9.7% | 10.0% (13.1) | 24.2%, 29.1%, 35.9%, 41.0% (15.3) | 42.9% to 43.8% (17.3) | 43.5%, a miss |
| Cog, `band8` | 9.2% | skipped | 19.3%, 46.4%, 44.2%, 37.9% (18.5) | 47.1%, 50.8%, 54.5%, then the wall | not finished |
| Peanut, `disc` | 47.4% | 129.3% (6.8) | 57.5%, 63.1%, 67.9%, 58.4% (29.3) | 62.0% to 62.7% (33.2) | 62.7%, a miss |
| C-shape, `band3` | 16.0% | 30.8% (11.3) | 108.9%, 71.6%, 76.8%, 78.9% (53.6) | 78.7% to 79.9% (66.1) | 80.0%, a miss |
| Cross, `band3` | 18.4% | 17.2% (12.8) | 32.8%, 22.0%, 25.4%, 21.5% (13.1) | 14.2% to 10.5% (13.6) | 10.9%, a miss |
| Star, `band4` | 16.6% | 16.0% (12.7) | 18.9%, 15.6%, 9.2%, 10.5% (12.4) | 6.9%, 2.3%, 2.2%, 0.7%, 0.3%, 0.3% | 0.06%, recovers |
| Hook, `band3` | 28.5% | 26.9% (12.1) | 35.7%, 31.1%, 16.2%, 14.1% (13.1) | 5.6%, 4.5%, 3.1%, 3.1%, 2.9%, 3.1% (13.4) | 3.7%, recovers |

## Settings as run

| Item | Value |
|---|---|
| Cases | The nine clean misses at contrast 13.3; sealed real data, 19 frequencies |
| Fit call | `fit(Problem(start, real, None, 13.3), ...)`, `modal_muller`, `slider`, `bem.EXECUTION`, `MaterialUnknown()`, no localization |
| Policies | `RealOnlyPolicy(fit_seconds=120)`; the same with `warmup=False`; the same with `frequency_schedule='simultaneous'` |
| Limits | 120 s wall, enforced; 13,412 work units |
| Starts | True area, true centroid, contrast 13.3; built as [check_starts.py](check_starts.py) builds them |
| Slots | 46: 41 fits, four pointers (`band4` to `band3` for kite, peanut, cross, cog), one cut with no valid start (Aphex Twin, band 3) |
| Driver | [`check_truth_band_starts.py`](../../../../experiments/comparison/check_truth_band_starts.py), one file hash for all 46 records; 11 tests pass |
| Launcher | [`launch.sh`](../../../../results/bem/truth_band_starts/2026-12-19/launch.sh), with its [state](../../../../results/bem/truth_band_starts/2026-12-19/launch.state) and [log](../../../../results/bem/truth_band_starts/2026-12-19/launch.log) |

- **Nothing was cropped.** In all 41 fits the start equals the curve the runner recorded on entry, in both of its records: the largest coefficient difference is exactly 0. The first stages stored bands 4, 8 and 192.
- **Time.** 2,410 s of fitting, 3 to 151 s a fit, 59 s on average; 43 minutes on the wall.
- **Budget.** 41 fits and four throwaways: 45 of the 60 the coordinator set.

## Before the arms

- **The base check passed exactly.** The default fit of `cross__c13.3` from the centred start repeats its saved fit of 19 November: the same six stages, the same accepted steps and losses in each, and 154.24009% area error in both. So the code changes since then do not move this comparison. [Record](../../../../results/bem/truth_band_starts/2026-12-19_throwaway/cross__c13.3__centred.json)
- **Three throwaways on `circle__c13.3`** ran the three entry stages. Each ended at 0.000%.
- **All nine saved default fits miss**, from the centred start: 74% to 579% area error ([saved fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)).

## How the fits ended

| Ending | Fits | Which |
|---|---|---|
| Finished, schedule completed | 27 | |
| Finished, stopped at the wall after entering `full_6_M37` | 10 | Read by their end error: all ten miss, at 10.9% to 98.8% |
| Finished, numerical failure after entering `full_6_M37` | 1 | Hook `band3`, in `full_14_M85`, at 3.68%: recovers |
| Not finished: the wall before `full_6_M37` | 2 | Cog `band8` and Aphex Twin `disc`, both in `full_3_M19`. Counted neither way |
| Failed: numerical failure before `full_6_M37` | 1 | Hook `disc`: "initial state is not solver-ready" on entering `full_1_M11`, at 414.7%. A miss |

- **No start was refused.** The one "no valid start" is the cut that crosses itself.
- **No fit broke the driver**: 46 exits of 0 and no worker exception.

## Does the verdict hang on a choice?

No. Each choice below was fixed before the run; none changes "mixed".

- **The precedence I added.** It decides one fit, hook `band3`. Read as a miss, hook still recovers from `band4`, so the open count stays four. Only hook's range would change, to "recovers from 20.5%, misses from 28.5%".
- **The two fits that did not finish.** Had cog's `band8` missed, four cases would count towards closing; five are needed. Aphex Twin recovers from `band4` whatever its disc does.
- **Peanut's `band1`.** It misses, so counting it for "open" would change nothing.
- **Turned discs.** Both miss, so reading them as outline starts would change nothing.

## Deviations from the plan

- **Runner records.** The plan said each fit's runner records would be kept. The runner writes a file per stage, about 1 MB for a six-stage fit. Kept: the two records the entry check reads, `configuration.json` and state 0 of `accepted.json`. The fit record holds every stage's outline and numbers, and lists the sizes of what was removed.
- **`--run-date`.** The driver takes the run date as an argument, so that a run crossing midnight keeps one folder.
- **The tables and the figure** come from a second script, [`report_truth_band_starts.py`](../../../../experiments/comparison/report_truth_band_starts.py), so that the driver's file did not change during the run.
- **The `commit` field differs between records** (three values): other commits landed on the branch during the run. The driver's file hash is the same in all 46.

## Limits

- **One fit per start, clean data, one centred acquisition.** No repeat, no noise.
- **Truth starts are a best case.** Each has the true size, place and contrast; a start source would not.
- **Six cases have an outline start, and the starts are few.** Each case has two to four start errors, so each range is coarse. Peanut and kite have no band-3 or band-4 outline start at all.
- **The `truth` and `band8` arms run a changed schedule**, and the `truth` arm's last stages get the whole 120 s.
- **A 5% line decides the readings.** Hook `band3` ends at 3.7%, the only recovery above 0.1%.
- **The stage paths are descriptions.** Why the ladder moves a 9.7% start away, while it holds the truth, was not tested.
- **Area error is the judge.** The fitted contrast is shown beside it and never used in a reading.

## Evidence

- Raw fits, one record per slot: [`results/bem/truth_band_starts/2026-12-19/`](../../../../results/bem/truth_band_starts/2026-12-19/), commit `f06971e82`.
- The readings by the fixed rules: [summary.json](../../../../results/bem/truth_band_starts/2026-12-19/summary.json) and [summary.md](../../../../results/bem/truth_band_starts/2026-12-19/summary.md).
- Throwaways and the base check: [`2026-12-19_throwaway/`](../../../../results/bem/truth_band_starts/2026-12-19_throwaway/), commit `7c8c57e4e`.
- Code: the driver and its tests at `9131fd6d3` and `9f17056dd`; the report script with this file.
- The plan's [review](review_reviewer_claude.md) and the [start table](check_starts_output.txt).

# Plan: find a rule for the next sensor pair on a circle

Written 26 December 2026, 02:55 UTC, by `investigator-pairs` (lead) with `investigator-fits`.
Brief, with the user's words: [`../brief_next_sensor_pair.md`](../brief_next_sensor_pair.md).
Outside TG-002 by the user's word. Overnight job: final report near 10:45 UTC.

## Question

One transmitter and one receiver can sit anywhere on a circle around one buried body.
Which rule for the next pair gives a more precise answer for the same number of pairs, or the same precision in less run time?
The job ends with a rule that does better on shapes it was never tuned on, or with evidence that a named assumption of the setting or of the rules is wrong.

## Setting

| Item | Choice | Whose |
|---|---|---|
| Layout | ring of radius 0.30 m, centre 0; 72 angles (5 degrees); a pair is (i, j), i < j | user: circle; grid mine |
| Body | one, uniform background of permittivity 4, body 5 to 15 (ratio below 4) | user: contrast below 4 |
| Shapes | E2's draw: band-2 outline, mean radius 0.02 to 0.04 m; centre uniform in a 0.10 m disc | mine, near E2 |
| Frequencies | E2's five, 0.4 to 1.2 GHz; a pair gives 10 real numbers | mine |
| Noise | 5%: ONE absolute size for every shape, 4.445e-4, which is 5% of the typical echo of development seeds 0 to 63 | user: 5%; coordinator: one size |
| Fit | 10 numbers: family C of `quantify_shape_uncertainty` (centre, radius, ellipse, both second-order parts) and log permittivity | ours |
| Valid state | simple outline, within 0.22 m of the centre, permittivity 4.2 to 16 | ours |
| Passes | valid and misfit at most the 95% chi-square point of the count (E2's line) | E2's |
| Differ | areas 1.3 times apart or more (E2's); also counted by the image distance of the two maps, 0.5 or more | E2's; mine |

- Changed at 02:58 UTC, before any run: family C instead of A. The truth has a `c_2` term that family A has not; cutting it from seed 0 left an area error of 0.15 and moved the table by 2 noise sizes. With C every truth lies in the fit's family, so the fit favours these bodies.
- The noise size is the same for every shape, like a receiver's floor, so it tells nothing about unopened pairs. A shape's relative noise is then 2.6% to 25% (median 5%) and is reported.
- Data: `modal_muller` in table mode, checked at twice its resolution and against nodal Kress at 256 nodes, both to 1e-8.
  Fit: `investigator-fits`' own batched nodal model at another node count. So data and fits share neither route nor node count.
- No rule reads the truth or a pair that is not yet measured: a rule gets `case.measure(pairs)` only.

## Who owns what (`experiments/choose_next_pair/`)

| File | Owner | Holds |
|---|---|---|
| `scene.py`, `table.py`, `score.py`, `rules.py`, `standin.py`, `run_round.py`, `report.py`, `test_rules.py` | `investigator-pairs` | scene, truths, starts, data, errors, the rules |
| `model.py`, `fitter.py`, their round-0 scripts | `investigator-fits` | `predict`, `jacobian_table`, `fit`, `fit_many` |

Interface, agreed by message at 02:50 UTC:

- Shape and state: `line_scene.State`; fit numbers `q` (8) of family A. Records: `State.record()`, `q` as a list.
- Table: complex scattered field, axes (frequency, i, j); unit source `(i/4) H0(k r)`, time `e^{-i w t}`.
- Data of a pair list: axes (frequency, pair). Real rows: real parts, then imaginary parts (`scene.rows`).
- `model.predict(q)` gives (F, 72, 72), a batch (B, F, 72, 72); `model.jacobian_table(q)` gives (F, 72, 72, 8).
- `fitter.fit(pairs, y, eta, starts, settings)` and `fit_many(jobs)` return one record a start:
  `q, state, M, N, valid, problem, passes, stationary, predicted_drop, gradient_norm, steps, solves, seconds, start, stop` and more.
- The rules read state tables from `model.jacobian_table`; `table.modal_jacobian` (the data's route) is the stand-in and second opinion.

## Round 0, the practice check

Development seeds only, small first (16 shapes, then more if the time for one case allows).

1. Start layouts of 2 and of 3 pairs. Fit from many starts. Count the cases with two passing states that differ.
2. The ceiling: measure each pair of a coarse candidate set, refit, and score with the truth. Best pick against the average pick.
3. Stuck fits: a fit started at the truth with the same pairs; how often the many-start search misses what it finds.
4. Time one full case, on CPU and on GPU.

`investigator-fits` runs 1 to 4 with its fitter. I build the data, the errors and the rules, and score every rule on the same pools.
If there is no rival or nothing to gain, the scene or the start changes (fewer frequencies, smaller bodies, other start pairs), with the reason written down.

## Decided after the reviews (coordinator, 03:00 to 03:10 UTC), for round 1 on

- Best fixed layout: chosen for each total number of pairs, once with the common start pairs kept and once with all pairs free. Both are shown; the free one is the main comparison.
- Read-outs: area error first, image error second with its own interval. If they disagree, the claim is on area error and the disagreement is reported as a limit of the rule; a rule that is worse in image error is not called better.
- Beside each mean: the median, the share of shapes with area error below 0.10, and the same comparison on the shapes where no arm was stuck.
- The answer of a pool is its valid state of lowest misfit, in every arm, without the truth. A rule's extra starts and solves count in its run time.
- A rival is named from the data alone: passing states ordered by misfit, then start index; "two answers" compares the extremes; how often the best-fitting state itself has a rival is reported. Zero passing states, no rival and an invalid end all leave the shape in the comparison (the rule's fallback picks).
- The user's formula: both Jacobians at state 1, every number free, no prior and no damping; checked against plain least squares, a rank-deficient case included (`test_rules.py`). It has its own line in every round's table, with the share of picks where it was triggered.
- Starts: one bank a shape, drawn once and sliced. Noise fixed by shape and pair. Each arm is refitted on its own pairs and pays its own time.
- Confirmation: one primary claim, precision: lower area error than the free best fixed layout, 95% paired interval below zero. Speed is a second claim with an allowed loss in area error fixed beforehand; the number is proposed after the development rounds.
- Test still owed before round 1: with the opened values fixed, changing hidden values changes no pool and no pick.

## Round 1, written 03:50 UTC after round 0 ([`rounds.md`](rounds.md))

What round 0 changed:

- **Start layouts.** Main start `(0,2),(24,26)`: two close pairs with different mirror lines, so no rule wins by the symmetry alone.
  The mirrored start `(0,18),(36,54)` stays as a separate case with its own table; there the honest opponents are "any pair that breaks the mirror" and the free fixed layout. The two are never pooled.
- **Two answers** now means two passing states whose image distance is 0.5 or more (`rules.IMAGE_LINE`); the area ratio stands beside it. Each rival is labelled mirror twin or other (`valley.rivals`).
- **One valley.** Where the pool holds one answer, the gap rules take the two ends of the valley around it, in the direction that changes the map most (`rules.valley_ends`, linear; `valley.ends` by refits is the next step). Names: `<rule>@valley`.

Arms, main start, development seeds 0 to 63, 32 starts, 4 added pairs, candidates on the 10-degree grid:

| Arm | What it is |
|---|---|
| `fixed:close` | close pairs spread round the ring, in a fixed order; the reference until `layout-helper`'s best fixed layouts arrive |
| `random` | a random free pair |
| `information`, `outline_information` | information gain at the answer: all ten numbers, and aimed at the outline's map |
| `profiled@valley`, `held@valley`, `raw@valley` | the user's formula, its held version and the raw gap, on the valley's two ends |
| `profiled@image/fixed:close` | the user's formula as written, on two passing states that differ in image; `fixed:close` where there is no rival. Its line shows how often it was triggered |
| `mixture@valley` | information gain for the doubt "one of two states, each with its own valley": the gap counts only until the two are told apart |
| `aimed` | the cheap rule (coordinator, 03:35): the 10-degree pair nearest to the fitted centre, in a direction not within 30 degrees of a measured pair's. It reads the answer's centre and no table |
| `oracle` | a pick made with the truth's linear model; a reference, not a rule |

- Runs: `round1_main_start` (8 arms) and `round1_more_arms` (`aimed`, `profiled@image/fixed:close`, `mixture@valley`), the same shapes, starts and noise; one report over both.
- Mirrored start: `round0_mirrored_start`, 64 shapes, 2 added pairs, the gap rules on the image rival.
- The fixed layouts (`fixed:kept`, `layout:free` for each total number of pairs) join when `layout-helper` delivers; the free one is the main comparison.
- Ceiling on the main start (`investigator-fits`): the best of 137 candidates is flattered by luck, so the pick made with the truth is scored again on 3 fresh noise draws ("honest ceiling"), beside the median candidate and `(48,50)`.
- Decided beforehand: a rule goes on to the next round if its mean area error over the added pairs is at or below `fixed:close` and its image error is not worse; else its failure gets one of the five causes and one change.
- GPU: one queue (`gpu_slot.sh`, `investigator-fits`), two jobs at once. Run times in the report are taken alone on the card, in a separate timing run.

## Round 2, first part, written 04:05 UTC: does the fit know which shapes are still unsure?

Why: three results say that WHICH pair comes third hardly depends on the shape.
The honest ceiling (16 shapes, fresh noise): truth-chosen best pair 0.147, median pair 0.144, fixed `(48,50)` 0.119. Round 1 at n = 3: no rule below the fixed pair, medians all near 0.09. A fit from the truth has the same error as the search.
What does differ from shape to shape is how hard the shape is: the error follows the relative noise (rank correlation +0.8) and the fit's own predicted area error (+0.89 at n = 3, no truth read).

- Question: with one fixed order of pairs, does "go on while the fit's own predicted area error is above a line" give a lower mean area error than the same number of pairs for every shape, at the same mean number of pairs? Or the same error with fewer pairs?
- Run `round2_budget_curves`: one arm `fixed:kept12`, seeds 0 to 63 and 200 to 263, 32 starts, n = 2 to 12. The stop lines are tried afterwards on the saved answers, without new fits.
  `kept12` is `layout-helper`'s kept order of six pairs (chosen by fits on seeds 100 to 163), then six more by a greedy search with the truth's linear model on the same seeds. Changed at 04:12 UTC, before the run: my first order `close12` repeats its three axes from the other side, which the linear model rates 8% worse at 4 to 6 pairs.
- Run `round1_free_layouts`: `layout:free` (the helper's best layout for each count, 2 to 6) on the same 128 shapes. It is the main opponent of every rule, the stop rule included.
- The fair ceiling at n = 3 (`investigator-fits`, 16 shapes, start noise fixed, picks scored on fresh noise): with the truth 0.098, best fixed pair 0.111, `(48,50)` 0.110, an average pair 0.139. So a per-shape pick of the third pair can win 12% at most.
- The predicted area error is `rules.predicted_area_error` at the answer with the answer's own Jacobian: no truth, no unopened pair.
- Decided beforehand: the rule is worth a confirmation if, at a mean of 4 and of 5 pairs, its mean area error is below the fixed count's with a 95% paired interval below zero on the development shapes. The line is then fixed on these 128 shapes and tested on new seeds. The opponent in the confirmation is `layout:free` at the same mean count.
- It answers the user's second aim (the same precision in less run time). It is a rule for "another pair or stop", not for "which pair": I tell the coordinator before building on it.

## Round 2, second part, written 04:47 UTC: the rules against the helper's layouts, on new shapes too

The coordinator's points on round 1: the raw gap's -0.011 is one of seven arms against a weak order (corrected for seven comparisons the interval crosses zero), and its mean equals the helper's free layouts on other shapes. So:

- Opponent: `layout:free` (run `round1_free_layouts`), and `fixed:kept` from the 12-pair run, on seeds 0 to 63 and 200 to 263.
- Run `round2_new_shapes`, seeds 200 to 263 (never used to pick a rule): `raw@valley`, `information@valley`, `outline_information@valley` (information gain as the mean over the answer and the valley's two ends), `information`.
- Run `round2_valley_mean`, seeds 0 to 63: the two valley-mean arms; `raw@valley`, `information` and `oracle` there are round 1's (same start, starts and noise).
- Decided beforehand: only a rule whose mean area error over the added pairs is below `layout:free` on seeds 200 to 263, with the paired 95% interval below zero, goes to the confirmation.
- Added at 05:17 UTC, before any row of `round2_new_shapes` was read: 64 shapes may be too few. On seeds 0 to 63 the raw gap is 0.007 below `layout:free` with a standard error of 0.003, so a true difference of that size would be separated on 64 new shapes only about half of the time. So, once and only once: if a rule's mean on seeds 200 to 263 is below `layout:free` but its interval holds zero, that rule and `layout:free` are run on seeds 264 to 391 too (run `round2_more_new_shapes`), and the decision is taken on all 192 new shapes together. If its mean on 200 to 263 is at or above `layout:free`, the rule is closed. No other extension.
- The stop rule (first part): pairs saved and computing time are reported apart; the rule refits after every pair, a fixed layout fits once.
- When is a per-shape pick worth anything (coordinator, 04:50): a truth-based linear look, no fits, of the best pair of the shape against the best single fixed pair, for noise of 1, 2 and 5% and for bodies further from the centre or longer; then one run with fits where the room is clearly larger, against a fixed layout chosen for that setting. Changed settings are separate cases.

## Round 2, fourth part, written 05:27 UTC: three fixed pairs first, then information gain

What `round2_new_shapes` showed (seeds 200 to 263, against `layout:free`, mean over the added pairs): the raw gap +0.003 [-0.009, +0.018], so by the rule written above it is closed; information gain as the mean over the valley -0.011 [-0.018, -0.003]; plain information gain -0.006 [-0.017, +0.010]. Four arms were tried there, so the -0.011 is not yet a result.

Where the information rules win and lose, on both seed sets: at the third pair they are level with or above the fixed pair (0.138 against 0.115 on seeds 0 to 63, 0.165 against 0.165 on 200 to 263; also the fair table), at the fourth and fifth pair they are below the free layouts (plain information gain: 0.098 against 0.112 and 0.082 against 0.091; 0.113 against 0.148 and 0.091 against 0.102). That fits the cause of round 1 (the rule misleads while the fit is unsure) and `investigator-fits`' greedy sequence with the truth (the shape's own best pair differs from the fixed order mainly after the third pair).

- The one change: the rule starts later. Three fixed pairs `(0,2), (24,26), (48,50)` (the free layout of three), then the rule chooses pairs 4, 5 and 6.
- Run `round2_three_fixed_then_rule`: seeds 264 to 391, 128 development shapes that no run has used; `--start kept --first 3 --steps 3`; 32 starts. Arms: `layout:free` (the reference), `information@valley` (the primary rule), `information` (second), `oracle` (reference only).
- Decided beforehand: the rule goes to the confirmation if `information@valley` is below `layout:free` in mean area error over n = 4 to 6 with the paired 95% interval below zero on these 128 shapes. `information` is read beside it; if only `information` passes, it is reported as a second look and needs its own repeat. Image error is the second read-out; if area and image disagree in sign, the rule does not go on.
- If it fails: the fixed layout stays the answer for the pick, and the result is the evidence already listed (one answer, small room, the state too far from the truth).
- Added at 05:28 UTC by the coordinator, the line unchanged: (1) a swapped-picks control, run `round2_swapped_picks` after the rule's picks exist: each shape of seeds 264 to 391 gets the pairs 4 to 6 that `information@valley` picked for the shape 37 places further on in the seed list (`swap_picks.py`, arm `given:swapped`); start pairs, noise, starts and carried answer are the shape's own. If the rule beats `layout:free` but not its own swapped picks, the gain is a better spread of pairs and no adaptation, and a better fixed layout would take it. It is wanted before a go for the confirmation and as an arm of the confirmation. (2) The answer from the bank starts only is given beside the main one. (3) The result is reported by number of pairs as well as by the mean: on seeds 200 to 263 nearly all of the gain sat at n = 4 (by n: -0.003, -0.034, -0.003, -0.002).
- If the primary passes: rule, layout, line and code are frozen in one commit and sent to `reviewer-codex` and the coordinator together; seeds 1000 on stay closed until the coordinator's go.

## Round 2, fifth part, written 06:08 UTC: the search mend, on development shapes

The decisive run failed its line (rounds.md, round 2 part 4). What it taught: the rule is better in most shapes and a few failed searches eat it; a pool without a passing state is seen without the truth. The coordinator's term 1 for a confirmation: turn on the truth-free second search for every arm, on development shapes first, and record what it frees.

- The mend: when no state of a pool passes, the pool is fitted again from `scene.grid_starts(0.015)` (280 circle starts on a 1.5 cm grid in the disc, two permittivities) and the answer is taken over both pools (`run_round --retry grid --grid-spacing 0.015`). The same for every arm, `layout:free` included. It reads the pool's own misfits only.
- Run `round2_search_mend`: the nine shapes of seeds 264 to 391 that had a pool without a passing state in any arm (266, 319, 321, 324, 333, 358, 362, 363, 388), same settings and arms as `round2_three_fixed_then_rule`, with the mend on. Every other shape of that run is unchanged by construction (the mend acts only on a pool without a passing state), so the mended table of the 128 shapes is the old rows with these nine replaced.
- Recorded: pools fitted again, pools that then hold a passing state, the area error of each arm before and after, and the primary difference of the 128 shapes with the mend. It is a development number and no test: the line of part 4 stays failed.

## Round 2, third part, written 05:07 UTC: bodies further out, a separate case

The linear look (`room.py`, `rounds.md` round 2 part 2) gives the largest room for a per-shape pick to bodies further from the ring's centre: 25% [21, 30] at the third pair against 15% as now. One run with fits there, as the coordinator asked.

- Setting `further out`: truth centres uniform in a disc of 0.17 m in place of 0.10 m; the starts use the same disc. Ring, noise size, frequencies, fitter and lines unchanged. Chosen for a whole process by `NEXT_PAIR_SETTING='further out'`; its clean tables have their own cache and its run names carry `further_out`. Never pooled with the main setting.
- Fixed layouts for that setting: `layout-helper` chooses them on seeds 100 to 163 as for the main one (`fixed_layouts_further_out.json`): the kept order from `(0,2), (24,26)` and the free layouts for 3 to 6 pairs.
- Ceiling by fits: `investigator-fits`, seeds 0 to 15, third pair, six draws and the refinement (`round0_further_out/`).
- Run `round2_further_out_rules`: seeds 0 to 63, start `(0,2), (24,26)`, 4 added pairs, 32 starts. Arms: `layout:free` (the reference), `fixed:kept`, `raw@valley`, `information`, `profiled@valley`, `oracle`.
- Decided beforehand: a rule is better there if its mean area error over the added pairs is below `layout:free` with the paired 95% interval below zero. If none is, the case says that the larger room of the linear look cannot be reached without the truth, as in the main setting.
- Changed at 05:39 UTC, before the run: the ceiling by fits came first and shows the same fifth as in the main setting (0.086 against 0.110), not a quarter. The condition for this run (a setting where the room is clearly larger) is not met, so `round2_further_out_rules` is not run. The helper's layouts and the ceiling of that setting are kept as evidence.

Also by `investigator-fits`, in its own files: a greedy sequence that knows the truth (the per-shape best pair by the fair ceiling at each step, n = 3 to 6, against the kept order) to see whether the room adds up over a sequence; and a warm refit (`fitter.fit_next`: one fit from the last answer, the 32-start bank only when the warm fit's misfit is above the median of its chi-square) for the run-time aim. The stop rule's computing time is reported with the bank and with `fit_next`.

## Round 3, written 04:28 UTC: the user's formula where separate answers exist

Why: with five frequencies the pools hold one answer (and the mirror twin on a mirrored start), so the formula has nothing to tell apart. `investigator-fits` counted separate passing minima in poorer but still determined data (16 shapes, 32 starts): one frequency 0.8 GHz, 6 pairs: 1 of 16; 0.4 + 1.2 GHz, 3 pairs: 2 of 16; **one frequency 1.2 GHz, 6 pairs: 7 of 16**, and there the search often ends in the wrong one (median area error 2.3) while a fit from the truth passes in 16 of 16. With one high frequency the range to the body is known up to half a wavelength (6 cm in the ground) only.

- Setting, changed from the main one in ONE thing: the fit and the rules read 1.2 GHz only (`--frequencies 4`). Shapes, ring, noise and fitter as before. Start: the helper's kept six pairs; then 6 added pairs (n = 6 to 12); seeds 0 to 63.
- Corrected at 04:47 UTC, before the run (coordinator's point; `investigator-fits`' ceiling by fits and `fits.md` 4.3): after six close pairs at one frequency the pair that helps is a WIDE one, and it is nearly the same for every shape. So the honest opponent is a fixed order with wide pairs, `fixed:mixed12`: the kept six, then six by a greedy search with the truth's linear model at 1.2 GHz on seeds 100 to 163; it adds `(0,26)` and `(6,56)` first. `fixed:kept12` (close pairs only) stays as a second line, to show what "wide beats close" alone is worth.
- Corrected too: the search. The default misses the truth's basin in 8 of 16 shapes there, and no variant of the stages cures it (`investigator-fits`). So the first fit of a shape starts from a dense fixed grid (`scene.grid_starts`: centres 1.5 cm apart in the disc, two permittivities, 280 starts), and every later fit starts from the 32 bank starts and from up to 8 separate fitted states of the pool before (`--first-bank grid --carry 8`). The same for every arm; it reads no truth. Each row says whether the pool holds the basin of the fit from the truth, and the tables are split by it.
- Arms: `fixed:mixed12` (the reference); `fixed:kept12`; `random`; `information`; the user's formula as written on the two extreme passing states, `profiled@image/fixed:mixed12`; its held and raw versions; `mixture@image/information`; and for several rivals `committee/fixed:mixed12`, `committee_profiled/fixed:mixed12`, `committee_mixture/information` (every separate passing state; a gap counts only until two states are told apart); `oracle`.
- Read-outs: mean and median area error over the added pairs, the share of shapes below 0.10 (a body in the wrong minimum counts 2, so the share matters most here), image error, how often each gap rule was triggered, and the same on the shapes where it was triggered at least once.
- Decided beforehand: the formula has its use here if it is below `fixed:mixed12` and not above `information` in mean area error with the paired 95% interval below zero against the fixed order; if `information` does as well, the formula's rivals add nothing that the linear model at the answer does not already hold.
- Search: the fitter's default. If `investigator-fits`' check of an ellipse stage shows a clear gain in this setting, the round is run again with it for every arm (`--search ellipse`).
- This scene is ours, not the user's: same bodies, one frequency. It is reported as its own case and never pooled with the five-frequency rounds.

## Rules

The user's Profiled Gap as written (J and H at state 1, nothing held); the held version (J and H at the rival, disputed quantity held); the raw gap; information gain; the full refitted gap where affordable; random; evenly spaced; farthest; return to the strongest echo; the best fixed layout chosen on development shapes (the main comparison); the best pick with the truth (ceiling only).
Every arm has the same fitter, starts and data. Work spent on choosing is counted in solves and seconds.

## How a round is decided

- Read-outs: area error (missing plus excess area over the true area) and image error of the material map, against the number of pairs and against run time (fits plus choosing). Paired differences from the best fixed layout, with bootstrap intervals over shapes. Share of cases where the rule was triggered.
- Each failure gets one of the brief's five causes, with numbers: never triggered, the shortcut is wrong, wrong target, good pick but stuck fit, nothing to gain.
- One change follows, then the next round. Each round has an entry in `rounds.md`, failed ones included.

## Shapes and the confirmation

- Development: seeds 0 to 999. Confirmation blocks: seeds 1000 to 1999, then 2000 to 2999. A block is opened once.
- Before a block is opened: the rule, the fixed layout, the line and the code are frozen and committed, and the coordinator says go.
- Draft line, to be fixed after round 0: the rule's mean area error over the added pairs is below the best fixed layout's, with the 95% bootstrap interval of the paired difference below zero; or equal error within the interval at less run time.
- A failed confirmation is a result. The next one uses a new block. The count of rules tried is reported.

## Time and machine

- About 8 hours. Round 0 by about 04:30 UTC, rounds until about 08:30, confirmation until about 09:45, `results.md` by 10:45.
- One case is timed before any total is quoted. No launcher stops on time.
- Start small while the stuck-case run (process 271312) holds 20 workers. Together at most 20 CPU workers and 28 GB of GPU memory; 8 GB of main memory stays free. `nice -n 10`.

## Outputs

- `plan.md`, `rounds.md`, `results.md`, `figures/` here; `fits.md` by `investigator-fits`.
- Raw outputs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/`.

## The user's choices

The circle; precision and/or run time as the aim; shapes near BRG's or E2's; contrast below 4; about 8 hours without asking between rounds; the Profiled Gap formula; several runs at once if the GPU pays.
Everything else in the table above is ours and may change between rounds, with the reason in `rounds.md`.

## Confirmation, written 06:12 UTC (terms: the coordinator's message of 06:10 UTC; it opens only on its go)

It follows a failed development test (round 2 part 4), and `results.md` says so and counts every rule tried. Its use: to say on unopened shapes whether the rule is more precise than fixed layouts, as good for practice, or undecided.

- Shapes: seeds 1000 to 1511, 512 shapes, opened once. Setting unchanged: one body, the ring of 72 places, five frequencies, the fixed noise size.
- Three fixed pairs `(0,2), (24,26), (48,50)`, then pairs 4 to 6.
- Arms: `layout:free` (the reference: `fixed_layouts.json`, free layouts of 4, 5 and 6 pairs); `information@valley` (the rule: information gain of a candidate pair as the mean over the answer and the two ends of its valley; the pair of highest score among the 630 pairs of every second place, 10 to 180 degrees wide, that are not yet measured); `given:swapped` (each shape gets the pairs the rule picked for the shape 37 places further on in its run's seed list; `swap_picks.py`); `random` (a random pair each step).
- Search, the same for every arm: the fitter's default stages; the answer of a pool is its valid state of lowest misfit; the next fit starts from the bank and the carried answer; when no state of a pool passes, the pool is fitted again (the mend). Bank size and the mend's stages are fixed at the freeze from the development checks (`round2_search_mend`, `round2_search_mend_both`, `investigator-fits`' check of 16 starts with a carried answer) and written here before the run.
- The mend, fixed at 06:25 UTC from `round2_search_mend_both` (rounds.md, round 2 part 6): when no state of a pool passes, 32 starts round its best end with all ten numbers free, then the grid of 280 circle starts if still nothing passes (`--retry both --grid-spacing 0.015`). On the 128 development shapes it moved the rule from +0.003 to -0.005 [-0.014, +0.006] against the free layouts.
- The bank, fixed at 06:58 UTC from `investigator-fits`' carry check on seeds 200 to 263 (`round0/carry_kept_report_0200.json`): 32 bank starts at a shape's first fit (the three fixed pairs), then 16 bank starts and the carried answer at every later fit (`--starts 32 --later-starts 16`). At six pairs it gave +0.001 [0.000, +0.004] against 32 starts every step, for half the solves after the first fit. 16 starts at the first fit lost 3 of 64 shapes, so the first fit keeps 32. The same for every arm; a free layout's fit also starts from the answer of the layout before it.
- Dry run before the freeze, written 06:58 UTC: the launcher's own commands on development seeds 392 to 519 (128 shapes no run has used; `PREFIX=dry_confirm`), for the run's time and to test the whole path to the report. Its numbers are a development reading with no line; they go into `rounds.md` whatever they are.
- PRIMARY, one: `information@valley` less `layout:free`, mean area error over n = 4 to 6, paired 95% interval over the 512 shapes (10,000 resamples). Bands fixed now: interval wholly below zero = the rule is more precise, and we state the size; wholly inside -0.01 to +0.01 = as good for practice; both can hold; anything else = undecided, and we say undecided.
- Second read-outs, named as such: `layout:free` against `random`; the rule against its swapped picks; the share of shapes where the rule is better; medians; image error; the answer from the bank starts only; the result by number of pairs; the share of pools with two answers 0.5 or more apart in image, with its upper 95% limit, for these layouts and five frequencies only.
- Code: `confirm.sh` (two halves of 256 shapes, one a GPU slot; the swapped picks follow each half), `confirm_report.py` (the bands and the read-outs). Rule, layouts, search, lines and report code are frozen in one commit; `reviewer-codex` checks it; then the coordinator's go.
- Blind check before the freeze: `check_blind` on the three-pair start with the frozen arms and the mend on. Done: `checks/blind_confirmation_arms.json` and, with 16 later starts, `checks/blind_frozen_search.json`: hidden values scrambled, 27 pools and picks compared each, the same.

### The freeze, 07:15 UTC

Frozen from this commit until the confirmation's report is written; nothing in the list changes after the go.

| What | Where | Value |
|---|---|---|
| Shapes | `confirm.sh` | seeds 1000 to 1255 and 1256 to 1511, the truth draw and noise of `scene.py`, `table.py` as they are |
| Start | `run_round.py --start kept --first 3` | pairs (0,2), (24,26), (48,50) |
| Reference | `fixed_layouts.json`, arm `layout:free` | n=4: (0,2),(16,18),(24,26),(48,50); n=5: (0,2),(6,8),(12,14),(24,26),(64,66); n=6: (0,2),(6,8),(12,14),(18,20),(24,28),(32,34) |
| Rule | `rules.py`, arm `information@valley`; `valley.py` | information gain of each candidate pair at the answer and at the two ends of its valley, the mean of the three; the highest among the 630 pairs of every second place (`--grid 2`, the default) not yet measured |
| Controls | arms `given:swapped` (`swap_picks.py --shift 37`, within each half), `random` | |
| Search | `fitter.py` default settings; `--starts 32 --later-starts 16 --retry both --grid-spacing 0.015` | answer = valid state of lowest misfit |
| Lines | `confirm_report.py` | primary and bands as above; `BAND = 0.01`; `COUNTS = (4, 5, 6)`; 10,000 resamples |
| Launcher | `confirm.sh` with its defaults | dry run on development seeds 392 to 519: rounds.md, "Dry run" |

Correction after the run (`reviewer-codex`, 07:55 UTC; no number changes): the rule's "two ends of its valley" are two states estimated from a linear model round the answer (`rules.valley_ends`), never refitted or checked to fit the data; `valley.py` is not used by the rule.

Expected time from the dry run: 35 to 40 minutes on two GPU slots. If the run breaks, it is resumed with `--resume` from its last whole step, never restarted under a new name, and the break is reported.


### Before the launch, written 07:19 UTC (the coordinator's go of 07:16 UTC with three conditions; `reviewer-codex`' review of edc3ff075)

The review found no leak into picks, answers or retries, the same search for every arm, and no seed from 1000 on in any cache, manifest or saved row. It asked for what follows. No frozen code file changes; the freeze stays commit edc3ff075.

1. **The error of the primary is the frozen one**: the area error cut at 2 for each shape and count, and a missing answer counts as 2 (`report.CAP`). That capped mean decides the reading. The mean with the values as they are, and the numbers of missing answers and of cut values, stand right beside it as a second read-out, from a separate script (`confirm_check.py`, not a frozen file). If the two disagree in reading, `results.md` says so in its first lines.
2. The frozen grid of 0.015 m gives **276** starts, not 280 as written above.
3. **No reading of the verdict before a completeness check**: exactly 8,192 unique (seed, arm, count) rows = 512 seeds x 4 arms x counts 3 to 6, every seed 1000 to 1511 in every arm, and exit 0 of both halves and both swapped runs (`confirm_check.py <the four runs> --seeds 1000-1511`). `confirm.sh` does not stop on a failed half and `confirm_report.py` drops missing seeds silently, so a report written on fewer rows is void: the broken run is resumed with `--resume` and the report made again.
4. **Labels.** "Two answers" means the answer and another passing state 0.5 or more apart in image, not any two passing states. The report's column "fitted again from the grid" counts a pool fitted again in either stage of the mend (round the best end, or the grid); `confirm_check.py` gives the split. The "bank-only" answer has 16 bank starts at the counts 4 to 6.
5. **Blind check at the full freeze** (the earlier two ran at 8 and 4 starts with a coarse grid): three fixed pairs, 32 then 16 starts, both stages of the mend with the grid of 0.015 m, arms `layout:free`, `information@valley`, `random`, development seeds 266, 363, 392, 393, 456 (266 and 363 need the second search). Output `checks/blind_full_freeze.json`. If it is not the same: no launch, and the coordinator is told.
6. Launch once, no stop on time. Nothing is tuned after the first row is seen. Seeds from 1512 on stay closed.

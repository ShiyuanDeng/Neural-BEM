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

# Review of the plan: a wider outline on the paired readings

reviewer-fable, 29 December 2026. Reviewed before the run: [plan](plan.md) (`b63ad8669`, header
changed in `17fa51018`), the runner [replay_wider_a.py](../../../../experiments/choose_next_pair/replay_wider_a.py)
(`17fa51018`) and its one [timed fit](../../../../results/active_sensing/2026-12-29_time_one_wider_a/fits/peanut_2_3_A.json).

**Basis.** The user wrote "anything that can keep running without my input". The coordinator goes
ahead under the Iterations rule of `AGENTS.md`. This is not a user approval of this plan.

No fit was run. Two forward-only checks on saved readings took 0.7 and 0.4 seconds on one thread:
[first](review_plan_check.py) ([output](review_plan_check.txt)) and [second](review_plan_check_rule.py)
([output](review_plan_check_rule.txt)).

## Verdict: run with the named changes

The test can answer its question. The wider family holds an outline that passes the data check on
all 32 failing rows, at 48 and at 96 nodes, and the fit's own limits allow it. But as written the run
would be read wrongly in both directions. Passing the data check is nearly automatic with 28
numbers, and the acceptance rule throws results away because a local solve gave up.

## Required changes

1. **Acceptance rule.** Adopt the wider answer when it is valid and its cost (misfit plus penalty)
   is below the saved misfit at 48 and at 96 nodes. The saved answer has no penalty, so this is one
   cost for both. Do not require that it settled. Fix this before the batch.
2. **Keep the old rule as a second row.** Settled wider answers only, otherwise the saved one.
   Save the forecast and score of every wider fit, adopted or not. The runner now saves the
   forecast of the chosen fit only.
3. **Make the settle check able to answer.** Solve the local step problem to the end (finding 3).
   Use that step in the fit as well. A check that could not be computed is "not tested", never "not
   settled". Save the predicted drop of every fit.
4. **Count three outcomes** by shape and count: passes and settled; passes, not settled; fails.
   A fit that passes without settling enters the means. It does not count as "settled and passing".
5. **Do not read a pass as a recovery.** Beside each misfit give the number of values and how
   many numbers the readings fix (finding 1). Score every fit, saved and wider, on the cross readings
   at the same sites that no paired fit used (finding 2). Use the same 95% rule on them at six pairs.
6. **Name a size and report by shape and count.** "Lower" is met by any decrease from 12% to 46%.
   Replace the single yes or no over eight fits. My suggestion: improved when the area error at
   least halves, recovered when both six-pair fits also pass the check of change 5.
7. **Run the 16 passing circle and kite rows through the wider fit as well, never adopted.** It
   shows what 18 more numbers cost where they are not needed. About 16 seconds.
8. **Compare each cost with that of the right outline** (finding 5, values in the first output).
   A higher cost means the search stopped short. Truth is used for this label only.
9. **Remove the stop at 600 seconds.** The user's standing rule is no stop on time for runs that
   produce results. Forty-eight fits at about one second each need a minute or two.

Write these into `plan.md` before the run.

## Findings

### 1. Three pairs: the readings fix 15 to 21 of the 28 numbers

Counting gives 30 values and 28 unknowns. Measured at the right outline of each shape, with the
planned penalty, the readings fix fewer. The penalty holds the rest.

| Shape | Numbers the readings fix, three pairs | Six pairs | Values left over, three | Six |
|---|---:|---:|---:|---:|
| Peanut | 15.3 | 16.5 | 14.7 | 43.5 |
| Star | 21.4 | 25.1 | 8.6 | 34.9 |
| Asymmetric | 18.4 | 20.7 to 21.1 | 11.6 | 38.9 to 39.3 |
| C shape | 19.5 | 21.4 | 10.5 | 38.6 |

At the fit's own start (saved answer, new numbers zero) the count is 15.6 to 18.9 at three pairs.
Even six pairs do not fix all 28. So three pairs can say something, but less than the count suggests,
and the data check cannot show how much.

**The timed fit shows it.** Peanut, draw 2, three pairs: misfit 15.2 against a limit of 43.8. The
right outline has misfit 32.7 on the same readings. The fit is 17 units below the truth and its area
error is 8.05%. Its slowest point is 0.104 of the mean speed, at the floor of 0.1. The true peanut
has 0.52. The fit used its freedom to draw a sharp corner that follows the noise.

### 2. The pass test favours the wider fit. The penalty does not

The limit is the 95% point for all N values. A ten-number fit leaves about N − 10 values over. The
wider fit leaves N − 15 to N − 25. Its room below the limit is 29 to 35 units at three pairs and 35
to 44 at six, against 24 and 29 for the ten-number fit. A wrong outline has that much more room
to pass.

The penalty is fair to the ordinary fit. It can only raise the measured misfit of the wider one.
It charges the right outlines 2.2 (peanut), 29.9 (star), 9.8 (asymmetric) and 7.9 (C shape) units.
The star's order +6 is 6.25 mm against a penalty size of 1.25 mm, which is 25 of its 29.9. Keep the
penalty, since it was set in activity 07 without the truth. Report it by fit and order. If star
misses, check the penalty before blaming the readings.

**A fair test exists already.** Arm B of activity 15 saved the cross readings at A's own sites.
No paired fit used them: 60 values at three pairs and 300 at six. Mean square error in noise units,
where a perfect prediction gives about 1:

| | Three pairs | Six pairs |
|---|---:|---:|
| Saved ten-number fit, circle and kite | 1.03 to 1.88 | 0.88 to 1.10 |
| Saved ten-number fit, other four | 11 to 581 | 11 to 159 |
| Right outline of the wider family | 0.76 to 1.24 | 0.82 to 1.10 |
| Timed wider fit (peanut, draw 2) | 2.67 | not run |
| 95% line for that many values | 1.32 | 1.14 |

The timed fit passes the data check with ease and scores 2.67 here, six standard deviations from
1. This measure treats ten and 28 numbers alike and needs no truth. It also exists at six pairs,
where there is no next pair to forecast. At six pairs the right outline and all four circle and
kite fits are under the 95% line. At three pairs three of four circle and kite fits are over it,
so use it as a yes or no at six pairs only.

### 3. The acceptance rule and the timed fit

The settle check was not failed. It was not computed. The local step solver (SLSQP) stopped at its
limit of 100 rounds at both resolutions, and the code records that as an unknown drop. Solving the
same step problem exactly gives a predicted further drop of **0.0010** noise units and a largest
move of 0.13 mm. The tolerance is 0.000001. So the fit is truly short of the tolerance, by an
amount a thousand times below one noise unit.

The same failure happened 14 times inside the fit. Each one raised the damping tenfold, and that is
why the fit stopped with "no decreasing step". SLSQP's last point was in fact right: allowed, with
a drop of 0.00102 against 0.00102 exact. Accept its point when it keeps the limits, or use the
[exact solve](review_plan_check_rule.py) in the review script. The runner already patches a private
copy of the module, so `checked_fit.py` can stay unchanged.

Three reasons for change 1, none of them the area error:

- The saved ten-number fits enter A's means whether settled or not. Seven of the 32 failing ones
  are not settled. Requiring it of the wider fit only is unequal.
- The wider fit starts at the saved answer and only accepts lower cost. Its end is never worse in
  the fit's own measure.
- A fall-back hides what the wider fit does, in both directions. In activity 07 it hid 20 star
  fits whose area error rose.

The rule is being changed after one row's area error was seen. Say so in `results.md`. Reporting
both rules over all 32 fits removes any choice after the fact.

### 4. Continuing only the failed fits

All 32 failing rows are the four shapes and all 16 passing rows are circle and kite. So the rule
gives the wider fit exactly to the shapes that need it. That is allowed, since it reads only the
data check. But "all six" then holds for two shapes by construction, and nothing shows the cost
where detail is not needed. Activity 07 measured that cost for three extra orders: circle 1.02%
to 2.39%, kite 2.51% to 5.62%. Hence change 7.

The saved A fits already had one continuation in ten numbers. Seven of the 32 still had not
settled, nine stopped with no decreasing step and 13 sit at the speed floor. For those the wider
fit is also a second search. Report the seven apart from the 25 settled starts.

The sites of pairs four to six were chosen with ten-number fits. That is neutral or slightly
against the wider fit. The plan says the sites are frozen. Good.

### 5. Criteria met or missed for the wrong reason

| Could be | Why | Guard |
|---|---|---|
| Met wrongly | A pass is nearly automatic with 28 numbers | Changes 5 and 6 |
| Met wrongly | Any decrease counts as "lower" | Change 6 |
| Met wrongly | Circle and kite are unchanged by construction | Change 7 |
| Missed wrongly | The settle check gave up and the result was thrown away | Changes 1 to 4 |
| Missed wrongly | One fit of eight fails the single yes or no | Change 6 |
| Missed wrongly | The three-pair forecast dominates the mean of three | Report by count |
| Missed wrongly | The search cannot get there from the saved answer, as on star in 07 | Change 8 |
| Missed wrongly | The penalty holds the star's order +6 down | Finding 2 |

Change 8 works one way only. A fit whose cost is above the right outline's cost has stopped short,
since a lower point exists. A fit with lower cost shows nothing by that alone: the timed fit costs
17.0 against 34.9 and is still 8% off.

Three risks I checked and can rule out. The right outlines are allowed: their slowest points are
0.49 to 0.84 of the mean speed, far from the floor. The 48-node model is accurate on them: misfits
at 48 and 96 nodes agree to 0.1. The family's drawing error (at most 0.98%) does not spoil the
data check: all 32 rows pass.

## What was checked

| Check | Result |
|---|---|
| Plan table: drawing error of the common family | Recomputed: 0.00%, 0.01%, 0.98%, 0.82%. Matches |
| Penalty sizes | 5, 2.81, 1.8, 1.25, 0.92 mm for orders 3 to 7. Matches the runner |
| Right outline allowed and passing | All four shapes, both draws, three to six pairs, both resolutions |
| Numbers the readings fix | Table in finding 1, from the sensitivities and the penalty |
| Timed fit | Misfit, cost and stop reason recomputed. Settle check rebuilt and solved exactly |
| Unused cross readings | 60 and 300 values, saved fits of all six shapes, right outlines, timed fit |
| Runner, read | The decision reads no truth and no pending reading. Truth enters after it, for scoring |
| Not checked | No wider fit was run. Whether the search reaches the right outline is what the run must show |

# Review of the results: a wider outline on the paired readings

reviewer-fable, 29 December 2026. Reviewed: [results](results.md) (`7e953c937`), the
[runner](../../../../experiments/choose_next_pair/replay_wider_a.py) (`85cbf41ad`) and the
[saved records](../../../../results/active_sensing/2026-12-29_replay_wider_a/). The plan review is
[review_plan.md](review_plan.md). All nine of its changes are in the runner.

Checks: [recount and single fits](review_check.py) ([output](review_check.txt)),
[lines and all links](review_check_more.py) ([output](review_check_more.txt)),
[ladder probe](review_check_ladder.py) ([output](review_check_ladder.txt)). No batch. In all, 43
short fits on nine saved rows, one at a time, about 20 seconds. Truth scores and diagnoses only.

## Verdict

The four main statements recount exactly. Two things must be corrected for the user:

1. **"None recovered" rests on a line that was mine and too strict.** With the fit's own noise
   allowed for, peanut and C shape pass the unused readings on both draws (finding 3).
2. **The stuck searches have a cause that a short probe removed.** Fitting all five frequencies
   at once leads into a wrong valley. Starting from a circle and adding one frequency at a time
   reached the right valley on both rows tried (finding 2).

## 1. Recount

| Statement | From the records | Holds |
|---|---|---|
| Three of four shapes at least halved at six pairs | Peanut 12.11% to 4.29%, asymmetric 13.49% to 6.34%, C shape 18.68% to 2.51%. Star 32.23% to 32.81% | Yes |
| None recovered, by the line of 1.138 | Scores 1.450, 1.246, 195, 186, 1.656, 2.963, 1.587, 1.692 | Yes, see finding 3 |
| All 16 circle and kite answers worse | 16 of 16 larger area error. Neither rule adopted any | Yes |
| All 13 failures cost more than the right outline | 13 of 13 at both resolutions. Of the other 35, none | Yes |
| Outcomes | Cost rule 10 settled passes, 9 unsettled, 13 failures, 31 of 32 adopted. Old rule 10 of 32 | Yes |

I recomputed all 48 wider answers from their saved states: misfit at both resolutions, area error
and unused score agree to the last digit shown.

## 2. Why the search stops far above a cheaper allowed outline

**Where it stops.** Ten of the 13 failures end with their slowest point at 0.100 to 0.105 of the
mean speed, which is the floor. Of the 19 other answers of these shapes, three do. All 13 stop
with "no decreasing step" while the local model still predicts a drop of 7 to 714. Their misfit at
48 and 96 nodes differs by up to 141, so the field model is unreliable there. The search has drawn
sharp corners and cannot go on.

**Single fits on the three named rows.** Each entry is cost, then area error.

| Start or change | Star, draw 2, six pairs | Asymmetric, draw 3, four pairs | C shape, draw 2, three pairs |
|---|---:|---:|---:|
| As run | 1,909, 32.3% | 441, 31.5% | 3,221, 72.6% |
| Start at the right outline (truth, diagnosis) | 65.5, 2.55% | 25.2, 4.73% | 8.4, 6.56% |
| Start at the circle of the saved answer | 1,901, 34.0% | 1,510, 21.2% | 12,175, 118.7% |
| Every new order penalised at 5 mm | 1,984, 34.4% | 400, 32.8% | 3,221, 72.6% |
| Speed floor 0.02 | 2,147, 33.3% | 469, 31.2% | 3,221, 72.6% |
| Ladder of frequencies from the saved answer | 3,636, 19.0% | 25.2, 4.73% | not run |
| **Ladder of frequencies from its circle** | **65.5, 2.55%** | **25.2, 4.73%** | not run |
| Right outline, for scale | 93.3, 0.01% | 40.8, 0.98% | 44.9, 0.82% |

Reading this in the order asked:

- **Starting point alone: no.** A circle start with all frequencies at once is as bad or worse.
- **Penalty on order +6: no.** A flat penalty changes nothing. From the right outline the fit
  stays there and pays 30.9. The stuck star fits spend their penalty on orders −7 and −6 (43 and
  16 units), not on +6.
- **Speed floor: no.** With the floor at 0.02 the search goes to sharper corners (0.06 and 0.045)
  and stops again.
- **Damping: no.** The first proposals are allowed at moderate damping and the search takes 25 to
  61 steps before it stops.
- **Something else: yes.** The misfit has more than one valley when all five frequencies enter
  at once. The right valley exists and holds the fit. A local search from the saved answer or
  from a circle does not find it.

**The probe.** I fitted the 28 numbers to the lowest frequency, then added one frequency at a
time. No truth enters. From the circle of the saved answer it ended at the same answer as the
start at the right outline, to all digits shown, on both rows. From the star's saved ten-number
answer it stayed stuck. That answer is itself sharp-cornered (slowest point 0.113).

**C shape, draw 2, three pairs** is a third thing. The saved start is pinched: two parts of its
outline are 0.73 mm apart, a fifth of the spacing of the check points. The crossing test refused
every trial, down to moves of a billionth of a millimetre. The ten-number fit had stopped the same
way twice. The start is at fault here.

## 3. Why answers that pass still miss the unused readings

**They are the best answers these readings allow.** Starting at the right outline gives the
same answer as the run for peanut draw 2, both C shapes and asymmetric draw 2: same cost, area
and unused score. Peanut draw 3 is within 0.6 units. So there is no search fault and no second
rival shape. The paired readings do find the valley.

**The line of 1.138 had no room for the fit's own noise.** That line was my proposal in the
plan review and it was too strict. It allows for noise in the unused readings only. A fitted
answer also carries the noise of its own readings. From the local model:

| Answer at six pairs | Scored | Expected | 95% line | Inside |
|---|---:|---:|---:|---|
| Peanut, draws 2 and 3 | 1.45, 1.25 | 1.25, 1.23 | 1.51, 1.49 | Both |
| C shape, draws 2 and 3 | 1.59, 1.69 | 1.38, 1.36 | 1.75, 1.70 | Both |
| Asymmetric, draw 2 | 1.66 | 1.37 | 1.75 | Yes |
| Asymmetric, draw 3 (fails its own check) | 2.96 | 1.37 | 1.73 | No |
| Circle and kite, ten numbers | 0.88 to 1.10 | 1.14 to 1.17 | 1.35 to 1.44 | All four |
| Circle and kite, 28 numbers | 1.12 to 2.01 | 1.24 to 1.49 | 1.53 to 2.13 | All four |

A correct ten-number fit is expected to score 1.14 to 1.17, so the plain line fails it about
half the time. The four circle and kite passes were partly luck. With the right line, **peanut and
C shape pass on both draws**, asymmetric on one, star on none. All five passing answers lie above
their expected value, so a small part may be something else. The penalty's pull is not it: at
most 0.03.

**So the answer is freedom, not confusion between shapes.** Six paired readings fix 16 to 22 of
the 28 numbers. Noise carried through the rest moves the outline by a typical 0.5 mm (C shape),
1.0 to 1.5 mm (asymmetric) and 1.4 to 1.7 mm (peanut). That matches the area errors of 2.3% to 5%.
From the right outline the fits end at 2.3% to 5.0% on these three shapes and 2.6% on star. That
is what six paired readings allow in this family, against 0.7% and 1.9% for circle and kite in ten.

All 36 saved links at the same sites would cut that noise by a third to a half (0.5 to 0.3 mm on
C shape, 1.4 to 0.8 mm on peanut) and fix about two more numbers. One single fit on them took
C shape draw 2 from 2.27% to 1.67%. The star search stayed stuck on them too (14.2%).

## 4. What to correct in results.md

- "Neither rule recovered any of these four shapes": add that the line was too strict and say
  what the corrected line gives. Mark it as a change after the run, made by the reviewer.
- "These runs leave open whether the paired readings identify them": for peanut, C shape and
  asymmetric draw 2 they do. The remaining error is noise through loosely fixed numbers.
- "The penalty may affect the path": the single fits show it is not the cause.
- The cost of widening circle and kite holds. Their higher unused scores are within the noise
  that 28 numbers carry.

## 5. One next test

**Rerun the 32 wider fits with the ladder: start at the circle of the saved answer (centre,
radius and material kept), fit the lowest frequency, then add one frequency at a time.** Same
penalty, floor, checks and scoring. Cost: about one to two minutes on one thread.

Fix before the run: the unused-readings line per answer as in finding 3, and the comparison with
the cost reached from the right outline. Two of the 32 rows are no longer fresh, since I probed
them: star draw 2 at six pairs and asymmetric draw 3 at four. If the ladder holds on the other
30, the answer to the activity's question changes from "three of four improve" to a number for
each shape.

## What was checked

| Check | Result |
|---|---|
| Nine changes of the plan review | All in the runner. No time stop. Zero local step failures |
| All 48 wider answers recomputed | Exact |
| 13 failures: stop reason, floor, penalty by order | Finding 2 |
| Single fits on three rows, five variants each | Finding 2 |
| Start at the right outline on six six-pair rows | Finding 3 |
| Line for the unused score with the fit's noise | 20,000 simulated draws of the local model per answer |
| Noise move of the outline, paired and all links | Finding 3 |
| Not checked | The ladder on the other 30 rows. Other noise levels. Why the scores sit above their expected value |

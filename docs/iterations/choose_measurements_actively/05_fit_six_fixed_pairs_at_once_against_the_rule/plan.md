# Plan: six fixed pairs in one optimisation, against three pairs and then our rule

26 December 2026, 13:40 UTC. `investigator-pairs`, for the coordinator. Brief: `../brief_six_at_once_against_the_rule.md`.
It replaces the way activity 04 built both arms.

## The user's words

"why are you still adding sensor measurements one by one? for fixed you literally just dont add more sensors during
optimisation, and for our rule first three is optimised together", and "do simple shape first".

## Question

On one simple shape, with its noise: where does ONE optimisation on six even fixed pairs end, against an optimisation on
three pairs that goes on as our rule adds pairs 4, 5 and 6? One shape is an example, no evidence about the average.

## Settings, fixed before the run

- **Scene.** Seed 1282 with its saved noise (`Case.measure`), as in the confirmation run and in activity 04.
- **Starts.** The same 308 circles on both sides (32 of the shape's start bank, 276 on a grid), as in activity 04.
- **Fixed.** `(0,2), (24,26), (48,50), (12,14), (36,38), (60,62)`, all measured before anything starts. One fit of all
  six together from each circle, with the frozen fitter. No fit with fewer pairs anywhere.
- **Our rule.** `(0,2), (24,26), (48,50)` measured before anything starts; one fit of the three together from each
  circle. Then `information@valley` (the frozen code) picks pair 4 from the settled shape, and the fit **goes on from
  that shape** on all four pairs, all ten numbers free, one start, no circle. The same for pairs 5 and 6. No fit with
  one or two pairs.
- **The shown path** of a side is that of the circle whose end has the lowest misfit, chosen from that side's own data
  only (six pairs for the fixed side, three for the rule). The path is read off the frozen fitter by running it again
  with its step limit at 0, 1, 2, ...; its last state must equal the fit's end.
- **Check, not shown:** for the rule's pairs at 4, 5 and 6, a fit from the 308 circles; said if it ends lower.
- **Unsure area** at settled shapes only: fixed at the end, the rule at 3, 4, 5 and 6 pairs. The 200 refits of
  activity 04 are reused where pairs and data are the same; new ones are made the same way where they are not.

Nothing of this changes after a result is seen. No frozen file of activity 03 is changed.

## Runs and outputs

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.six_at_once
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_six_at_once --work <folder>

- Results: `results/active_sensing/2026-12-26_next_pair_on_a_circle/six_at_once/`.
- Video, side by side, time = the optimisation step: `figures/` here. Title "with noise"; the foot says one shape is an example.
- Give back first: each side's end misfit with its 95% line, area error, image error, steps; the rule's picks; the check.
- Budget: a few minutes of the GPU. No stop on time.

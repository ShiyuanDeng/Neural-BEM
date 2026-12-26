# Plan: our rule against six evenly spaced pairs that stay put, on one scene

26 December 2026, 13:15 UTC, changed 13:20 UTC. `investigator-pairs`, for the coordinator. Brief: `../brief_uniform_ring_comparison.md`.

## Question

On one scene, without noise, with every measurement kept and every fit started from circles only: how do the guess, its error and what
is still open change from 1 to 6 pairs, for six evenly spaced fixed pairs and for our rule?

One scene is an example. It is no evidence about the average; the average is the confirmation of activity 03.

## The user's choices

Their words: "why would you not include previous measurements in optimisation?", "you shouldnt start with anything other
than circle", "run on this scene, for both our rule and fixed uniform 6 sensor placement along the circle."
So: scene 1282, both arms, no measurement dropped, circle starts only. Then, through the coordinator: no noise.
The coordinator (13:10 UTC): the fixed side first.

## Settings, fixed before any result

Changed at 13:20 UTC, before any fit of seed 1282, on the user's word through the coordinator: **no noise**, no refits,
and the fixed side first.

- **Scene.** Seed 1282: the confirmation's truth and its clean data (`Case.clean` at the pairs). **No noise is added.**
  `ETA` stays only as the weight of the misfit and of the rule's information gain, the same in both arms. So a misfit
  M is in units of the noise that a real receiver would have; the 95% line means nothing here and is not used.
- **Fixed, even.** `(0,2), (24,26), (48,50), (12,14), (36,38), (60,62)` in this order: one pair every 60 degrees, each
  10 degrees wide (`SEQUENCES['close']`). Nothing moves.
- **Our rule.** `information@valley`: the same first three pairs, then three picks among the 630 pairs of every second
  place, each made by the frozen code from this run's own fit.
- **Fit, both arms, every count 1 to 6.** All pairs so far in one fit. Starts: 308 circles, the 32 of the shape's start
  bank and the 276 of the grid (0.015 m), the same at every count and in both arms. No answer of the step before, no
  start from the truth, none from another fit. The frozen fitter and its settings. Answer: the valid end of lowest M.
  The grid was the remedy of the frozen run; here every fit has it from the start, so there is no separate remedy.
- **Essentially zero (the coordinator's line).** M of 0.01 or less in total, the same in both arms and at every count.
  The ends of the circle starts with M <= 0.01 are the exact answers of a count; they show what the pairs leave open.
  If no end reaches the limit at a count, the lowest-M guess is shown and that is said.
- **Dropped:** the 200 refits with fresh noise and their two halves.

**Changed again at 13:30 UTC, the user's word through the coordinator: the noise comes back, in both arms.** The
noise-free fixed side above is run and stays in `results.md` as a finished check; its video and rule side are stopped.
- **With noise:** seed 1282 with its saved noise (`Case.measure`, as in the confirmation run), the same six even pairs,
  every measurement kept, the same 308 circle starts and nothing else, answer = the valid end of lowest M. Given back:
  M with its 95% line, M of the truth on the same pairs, area error, image error. The rule's picks are made again.
- **Unsure area:** 200 refits a count, each the measured data plus one more draw of the known noise, from its own 32
  circles and nothing else (the draw of a pair and a refit's circles are the same in both arms and at every count); one
  end kept as in `video_sample.py`. Two halves (refits 0 to 99, 100 to 199): a count is stable when their unsure areas
  differ by at most a quarter of their mean; "stable from count n" means at n and at every later count.

Scene, order, starts and the limit do not change after a result is seen. The fixed ring winning is reported as it
comes out.

## Runs and outputs

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring fixed
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring rule
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_even_ring ...

- Rows and refits: `results/active_sensing/2026-12-26_next_pair_on_a_circle/even_ring/`.
- Videos: `figures/` here: the fixed side alone first, then the two side by side.
- Give back, at 1 to 6 pairs: lowest M, area error, image error, how many circle starts reach M <= 0.01 and the spread
  of area error among those; whether the rule's picks differ from the saved 30-32, 38-40, 18-20 (those were with noise).
- Budget: a few minutes of the GPU in all. No stop on time. No frozen file of activity 03 is changed.

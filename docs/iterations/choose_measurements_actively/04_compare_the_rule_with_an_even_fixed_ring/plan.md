# Plan: our rule against six evenly spaced pairs that stay put, on one scene

26 December 2026, 13:15 UTC. `investigator-pairs`, for the coordinator. Brief: `../brief_uniform_ring_comparison.md`.

## Question

On one scene, with every measurement kept and every fit started from circles only: how do the guess, its error and the
unsure area change from 1 to 6 pairs, for six evenly spaced fixed pairs and for our rule?

One scene is an example. It is no evidence about the average; the average is the confirmation of activity 03.

## The user's choices

Their words: "why would you not include previous measurements in optimisation?", "you shouldnt start with anything other
than circle", "run on this scene, for both our rule and fixed uniform 6 sensor placement along the circle."
So: scene 1282, both arms, no measurement dropped, circle starts only. The coordinator (13:10 UTC): the fixed side first.

## Settings, fixed before any result

- **Scene.** Seed 1282 as in the confirmation: `table.make_case(1282)` gives the same truth, clean data and noise.
- **Fixed, even.** `(0,2), (24,26), (48,50), (12,14), (36,38), (60,62)` in this order: one pair every 60 degrees, each
  10 degrees wide (`SEQUENCES['close']`). Nothing moves.
- **Our rule.** `information@valley`: the same first three pairs, then three picks among the 630 pairs of every second
  place, each made from this run's own fit.
- **Fit, both arms, every count 1 to 6.** All pairs so far in one fit. Starts: the first 32 circles of the shape's start
  bank (`scene.draw_starts(1282, 32)`), the same at every count and in both arms. No answer of the step before, no
  start from the truth, none from a refit. The frozen fitter and its settings. Answer: the valid end of lowest misfit.
- **Remedy.** Where no end passes the 95% line: 276 more circle starts on a grid (0.015 m), the same in both arms; said
  in the table. The frozen run's other stage (starts round the best end) is left out: those are not circles.
- **Unsure area.** 200 refits a count. Refit k is the measured data plus one more draw of the known noise (the same draw
  for a pair in both arms and at every count), fitted from its own 32 circles (the same in both arms and at every count).
  One end of each is kept as in `video_sample.py`: at random with weight exp(-(M - least M)/2); with one pair every end
  under the 95% line counts the same. A refit whose least misfit is above twice the 95% line (a refit has twice the
  noise) gets the grid's 276 circles too; counted. Unsure area: the cells (1 mm) that 5% to 95% of the refits cover,
  over the true area.
- **Two halves.** Refits 0 to 99 against 100 to 199. A count is stable when the two unsure areas differ by at most a
  quarter of their mean; "stable from count n" means at n and at every later count.

Scene, order, starts, remedy and the stability rule do not change after a result is seen. The fixed ring winning is
reported as it comes out.

## Runs and outputs

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring fixed
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring rule
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_even_ring ...

- Rows and refits: `results/active_sensing/2026-12-26_next_pair_on_a_circle/even_ring/`.
- Videos: `figures/` here: the fixed side alone first, then the two side by side.
- Give back: area error, image error, misfit against its 95% line, unsure area with its two halves, at 1 to 6 pairs;
  whether the rule's picks differ from the saved 30-32, 38-40, 18-20.
- Budget: about 20 minutes of the GPU in all. No stop on time. No frozen file of activity 03 is changed.

# Film two fits that each choose their own pairs

30 December 2026, by the visualiser (Claude Opus 5.6), for the coordinator. The user wrote

> sensor location are picked along the way (after the first three) and is part of a fit, it is not a setting, not somethign to be carried over. the rule deciding it is, but not the sensors themselves.

> so, run and replace the visualisations of the mixed fits, with their own selected fits.

These films replace those of [activity 22](../22_film_paired_and_mixed_readings/results.md) on the same private page. Activity 22
stays in the repository as it is. **Drawing only: no new fit, reading or choice.** Everything drawn comes from
[activity 24](../24_choose_pairs_during_each_fit/plan.md). No position is taken from activity 21, 22 or any earlier run.

## Questions the films answer

1. How does a fit choose its next transmitter and receiver, before it has their readings?
2. Which pairs four to six does each fit choose for itself, and what does the fit become with them?

## What is compared

| | Left: paired | Right: mixed |
|---|---|---|
| Arm in activity 24 | A | C |
| Who hears whom | Each receiver hears only its own transmitter | Every receiver hears every transmitter |
| Pairs 1 to 3 | Both sensors at 0°, 120°, 240° | The same |
| Pairs 4 to 6 | Chosen by this fit | Chosen by this fit |
| What one choice scores | 1 new link | All 7, 9 or 11 new links together |
| Links at 3, 4, 5, 6 pairs | 3, 4, 5, 6 | 9, 16, 25, 36 |

Star and C shape, draw index 2 only. Same circle, same rule, same search, five frequency stages with 6, 12, 16, 22 and 28
numbers free. Contrast 4, estimated.

**"Same location" is no longer the name of the left side.** It holds for the first three pairs only. After that the two
sensors of a pair are free to separate, on both sides.

## The film, about 87 seconds

1. **Links, 17 s; start, 5 s; frequencies, 22 s.** As in activity 22.
2. **Pairs 4, 5, 6, 13 s each.** First the choice, with no new reading: the score of every transmitter and receiver
   angle, worked out from the fit on screen, then the pair it picks. Next the pair sends, the links fill, and the fit goes
   on from the outline on screen.
3. **End, 4 s.** Each side keeps its own six pairs.

Kept from activity 22: canvas, two halves, panels, colours, type, one outline fading out before the next fades in. New:

- The ring holds each side's own positions. A transmitter is a disc, a receiver a square, and they are drawn apart
  whenever their angles differ. The angles of a new pair are written out.
- While a pair is being chosen, the link matrix gives way to the saved scores on the 10° grid. The pick itself is
  refined off that grid.

## Success criteria

- `prepare` stops unless: every file has its recorded hash; both sides have the same first three pairs and circle; each
  choice started from the last saved outline of its own fit; its score recomputes from that outline and the readings held
  at the time; the pair measured is the pair chosen; earlier readings are unchanged; each stage starts where the last
  ended; misfit, limit, pass and area error recompute.
- A failed data check, a stuck search or an outline that crosses itself is shown and named, not hidden. Star is unranked.
- The MP4s play at full size, and the page works at desktop, tablet and phone width. The files on the private page have
  the same hashes as `page/` here.
- The grid and free reference page is unchanged.

## Outputs and commands

Code: `experiments/choose_next_pair/video_adaptive_pairs.py`, which uses the panels of activity 22's script unchanged.
Page and MP4s: `page/` here. Stills: `figures/`. Scratch files stay outside the repo. Drafts use made-up positions in
scratch until activity 24 is complete. Four render jobs while its fits run, up to twelve afterwards.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
film="python -m experiments.choose_next_pair.video_adaptive_pairs"
$film prepare --work W
$film render --work W --stills 10 30 47 50 55
$film render --work W --workers 12 --out docs/iterations/choose_measurements_actively/25_film_adaptive_placement/page
$film page --work W --out docs/iterations/choose_measurements_actively/25_film_adaptive_placement/page
```

**Chosen by the user:** each fit picks its own pairs by one shared rule, from the same three pairs and circle; replace the
films on the same page. **By the coordinator:** arms A and C, two shapes, draw 2, no claims about repeats or other
draws, places to save. **By me:** timing, panels, names of the two sides and page text.

# Film one fit on same-location readings beside one on mixed readings

30 December 2026, by the visualiser (Claude Opus 5.6), for the coordinator. The user wrote

> now for the same-location 3 sensor start, and a representative mixed 3 sensor setup, rener videos on star and C. for format reference https://claude.ai/artifact/PpspWdGXBVa8wzovGSS6MP

Drawing only. **No new fit, reading or sensor placement.** Every outline shown is a saved state of
[activity 21](../21_continue_one_fit_to_six_pairs/results.md). Nothing comes from activity 20.

## Questions the films answer

1. What do three sites give when each hears only itself, and when every receiver hears every transmitter?
2. How does one fit then grow from one circle through the five frequencies, and on through pairs four to six?

## What is compared

| | Left: same location | Right: mixed |
|---|---|---|
| Setup in activity 21 | A, ordinary | B, mixed at A |
| Sites | 0°, 120°, 240°, then the saved pairs 4 to 6 | The same sites |
| Links at 3, 4, 5, 6 pairs | 3, 4, 5, 6 | 9, 16, 25, 36 |

- Star and C shape, first noise draw (index 2) as in the reference. Contrast 4, estimated.
- In both shapes all six saved pairs have transmitter and receiver at one spot (gap below 0.00001°).
- Mixed also has more readings. Activity 21's control with repeated readings stays off screen, and the page names it.

## The film, about 70 seconds

1. **Links, 17 s.** The three sites. Then each transmitter sends in turn: orange out, green back to every
   receiver that listens. The link matrix and a transmitter-to-receiver diagram fill to 3 and 9.
2. **Start, 5 s.** The 65 mm circle at contrast 2, then the saved end of the warm-up at 0.4 GHz.
3. **Frequencies, 22 s.** 0.4, 0.6, 0.8, 1.0 and 1.2 GHz, with 6, 12, 16, 22 and 28 numbers free.
4. **Pairs 4, 5, 6, 22 s.** Place, listen, continue from the outline on screen. No restart.
5. **End, 4 s.**

**Only saved outlines are drawn**, ten a side: circle, warm-up, five stages, three pairs. One fades out before the
next fades in. No outline between two saved ones is made up.

Kept from the reference: canvas, title and caption, two halves, ring, square chart, close-up in true proportions,
distances all the way round, error row, key, colours and type. Its scores and doubts are replaced by saved facts:

| Place in the reference | Now |
|---|---|
| Score of every pair | Link matrix, from the saved list of ordered readings |
| Doubt on the outline | Gap between fitted and true outline |
| Doubt ellipsoid | Misfit per value as each stage starts and ends, with its limit |
| All ten axes | Size of each outline order, held or free |

**Labels.** Pass or fail is the saved data check, shown only once all five frequencies are in. The 1.21 line of the
first four stages is a stopping rule, not a pass. Star is marked as unranked.

## Success criteria

- `prepare` stops unless, for every state drawn: the source files have their recorded hashes; both sides share sites;
  the readings are 3 to 6 on the diagonal and all 9 to 36; each stage starts where the last ended; and misfit, limit,
  pass and area error recompute from the saved outline.
- No drawn outline crosses itself.
- The MP4s play at full size in a browser, and the page works at desktop, tablet and phone width.
- The reference page is unchanged.

## Outputs and commands

Code: `experiments/choose_next_pair/video_paired_and_mixed.py`. Page with the MP4s: `page/` here. Stills for the report:
`figures/`. A new private Claude artifact holds the same files. Scratch files stay outside the repo.
At most four render jobs.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
film="python -m experiments.choose_next_pair.video_paired_and_mixed"
$film prepare --work W
$film render --work W --stills 10 16 30 45
$film render --work W --out docs/iterations/choose_measurements_actively/22_film_paired_and_mixed_readings/page
$film page --work W --out docs/iterations/choose_measurements_actively/22_film_paired_and_mixed_readings/page
```

**Chosen by the user:** the two setups, the two shapes and the reference. **By the coordinator:** A against B, first
draw, saved states only, a long start, labels, places to save. **By me:** timing, panels and page text.

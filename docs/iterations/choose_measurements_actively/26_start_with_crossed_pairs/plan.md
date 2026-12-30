# Start with crossed pairs, and shorten the films

30 December 2026, by the visualiser (Claude Opus 5.6). The user wrote

> reduce the time at the beginning that shows how paired and mixed sensor works, dont delete it, just faster. also per iteration animation can be alittle faster too. then with this doc update, visualised another mixed but still with 3 measurement just initial Tx/Rx pairing iwth other pairs. i think we ran those

## Was it run before?

**Not in a form these films can use.** I searched every saved run for a start with three links between separated sensors.
[Activity 19](../19_start_with_separated_sensors/results.md) is the nearest. It put the receivers at 60°, 180° and 300°, six sites in
all, and used the older ten-number fit, begun again from the circle at every pair count. On star and C shape that fit failed
the data check every time. No run crossed the listening at the three sites of the films. So this activity runs it: two fits.

## The new start

| | Paired (saved, activity 24) | Crossed (new) | Mixed (saved, activity 24) |
|---|---|---|---|
| Sites at the start | 0°, 120°, 240° | The same | The same |
| Links at the start | 1→1, 2→2, 3→3 | 1→2, 2→3, 3→1 | All nine |
| Pairs 4 to 6 | Chosen by this fit, one new link each | The same rule and search | Chosen by this fit, 7, 9 and 11 new links |
| Links at 3, 4, 5, 6 pairs | 3, 4, 5, 6 | 3, 4, 5, 6 | 9, 16, 25, 36 |

Only the first three links are crossed. A later pair is again one transmitter heard by its own receiver, at two free angles.
Everything else is activity 24: star and C shape, draw index 2, one 65 mm circle at contrast 2, contrast 4 recovered, real
frequencies 0.4 to 1.2 GHz, 6, 12, 16, 22 and 28 numbers, noise 0.0004445 by ordered link, no localisation, no restart. The
three crossed readings are therefore exactly three of the nine that the mixed fit had. The fit and the rule are called
unchanged from `adaptive_pairs.py`. Truth makes the readings and scores the end, nothing else.

## The films

Four films of the same layout, chosen on the page: paired against mixed, and paired against crossed, each for both shapes.

| Part | Before | Now |
|---|---:|---:|
| How the sensors listen | 17 s | about 8 s |
| Circle and warm-up | 5.4 s | about 4 s |
| Five frequency stages | 21.6 s | about 16 s |
| Each added pair | 13.2 s | about 10 s, 8.6 s where no older transmitter sends again |
| Whole film | 88 s | about 62 s and 57 s |

Nothing is cut. The page keeps its address and replaces the films of [activity 25](../25_film_adaptive_placement/results.md), which
stay in the repository.

## Success criteria

- The run completes with every choice made before its reading, and the crossed start equals three of the saved mixed readings.
- `prepare` recomputes everything drawn, as in activity 25, now for three arms.
- Failed checks, stuck searches and crossing outlines are shown and named. Star stays unranked.
- All four films decode, play at full size, and the page works at desktop, tablet and phone width. The private page holds these
  files and no others.

## Budget, outputs and commands

Two fits, about ten seconds. No further shapes, draws or starts. Raw results: `results/active_sensing/2026-12-30_start_with_crossed_pairs/`,
in activity 24's format with arm X. Page and films: `page/` here. Up to twelve render jobs.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.crossed_start --out results/active_sensing/2026-12-30_start_with_crossed_pairs
film="python -m experiments.choose_next_pair.video_adaptive_pairs"
$film prepare --work W
$film render --work W --workers 12 --out docs/iterations/choose_measurements_actively/26_start_with_crossed_pairs/page
$film page --work W --out docs/iterations/choose_measurements_actively/26_start_with_crossed_pairs/page
```

**Chosen by the user:** a faster opening, slightly faster steps, a three-reading start with each transmitter paired with
another pair's receiver, on the same page. **By me:** the exact crossing, running it with the films' own method, reusing the mixed
readings, timings, and the name "crossed".

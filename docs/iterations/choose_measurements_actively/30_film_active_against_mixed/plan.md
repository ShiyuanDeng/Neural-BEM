# Film the Active EM sensing rule against our rule

30 December 2026, by the visualiser (Claude Opus 5.6). The user asked, through the coordinator, for

> another visualisation of comparing active em sening rule, and 6 uniform fixed same location sensor pairs with our cross listening
> mixed rule. so two extra visualisation docs, in the same format.

This is the first of the two. [Activity 31](../31_film_fixed_against_mixed/plan.md) is the second. Both share one script.

## Question

From the same three crossed readings, which pairs does each rule choose, and what does each fit become?

| | Left: rival rule | Right: our rule |
|---|---|---|
| Asks | Where would two shapes that both fit the readings differ, after refitting? | Which link shrinks the doubt around the fit most? |
| Source | [The Active EM sensing report](../source_report_active_em_sensing.md) and its [instructions](../source_experiment_instructions.md) | [Activity 24](../24_choose_pairs_during_each_fit/results.md) |
| Start | Links 1→2, 2→3, 3→1 at 0°, 120°, 240° | The same three readings |
| Pairs 4 to 6 | One link each, chosen from its own fit | One link each, chosen from its own fit |

Links after 3, 4, 5 and 6 pairs: 3, 4, 5 and 6 on both sides. No receiver ever hears all transmitters.

## Where the fits come from

**I run no fit and make no choice.** Every outline, reading, score and pick is read from activity 29
(`29_compare_adaptive_and_fixed_reception`, by investigator-placement), which uses activity 27's modal Müller and slider solver. Star and
C shape, draw 2, one 65 mm circle at contrast 2. The right side is new too: activity 26's fits used the older solver and are not
used here.

## What the film shows

Activity 26's layout, playback controls and panels, at its shorter timing. New in this film:

- Both sides are the same fit until the first choice. The film says so.
- **How the rival was looked for.** The user decided: "Allow multiple starts only for the rival search, keeping the main fit centred". So
  at each choice the left panel gives the number of starts, how many ended in a shape that passes the data check, and how many of those
  are distinct from the fit. The main fit on screen is still the single centred one.
- **A rival is drawn only if one was saved.** With no rival, the panel says "no rival", draws no score map, and names the fallback
  the run used. A map appears only where the run saved a score grid.
- An arm that stopped early stays on its last saved outline, with the reason on screen.

## Records the left side needs

Activity 29's format, with this in each `picks/` file of arm R. One file per choice, also when no rival is found.

- **The search:** which baseline it follows, the number of starts or samples, how they were drawn, seed, settings and any budget reached.
- **`pool`, one entry per start or sample, failures included:** q, misfit, fine misfit, limit, pass, valid, simple outline or not,
  distance to the main fit, and the line for "distinct" with its unit.
- **Counts:** run, passing, passing and distinct. `rival`: its pool index, or null. Whether the main fit itself passes.
- **`decision`** ("rival", "fallback" or a stop) with the reason and the exact rule name.
- **`grid_sites` and `grid_gains`:** the rule's own score on the 10° grid, transmitter by receiver, or null when nothing was scored.
  Then the pick, its score, and whether it was refined off the grid. For a fallback, the distance it maximised.

## Success criteria

- Every file activity 29 recorded matches its hash. Misfit, limit, pass, area error, score grid and picks recompute from the saved
  states. Both sides have equal readings and equal fits up to three pairs.
- Each choice was saved before its reading, and came from that side's own last fit.
- Failures, crossings, missing rivals and fallbacks are on the page and in `results.md`.
- Both films decode in full and play at 1280, 720 and 390 px, light and dark, and from disk. No sideways scrolling.
- A **new** private page holds these files, the same by hash as `page/` here. All older pages keep their versions.

## Budget, outputs and commands

No fits. Up to twelve render jobs, a few minutes. Page and films in `page/`, figures in `figures/`.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
film="python -m experiments.choose_next_pair.video_against_crossed"
$film prepare --film active --work W
$film render --film active --work W --workers 12 --out docs/iterations/choose_measurements_actively/30_film_active_against_mixed/page
$film page --film active --work W --out docs/iterations/choose_measurements_actively/30_film_active_against_mixed/page
```

**Chosen by the user:** two extra pages in the same format; the left rule, "the original rival-based rule from the Active EM sensing
report"; the right side, "three crossed readings at the start, then one link per new pair". **By the coordinator:** star and C shape,
draw 2, activity 29's fits only, new pages with every old one kept. **By the user, later:** several starts, in the rival search only.
**By investigator-placement:** the number and kind of those starts, the line for "distinct", and the fallback. **By me:** the names on screen, the "no rival" panel, one script for both films.

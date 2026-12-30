# Film the Active EM sensing rule against our rule

30 December 2026, by the visualiser (Claude Opus 5.6). The user asked, through the coordinator, for

> another visualisation of comparing active em sening rule, and 6 uniform fixed same location sensor pairs with our cross listening
> mixed rule. so two extra visualisation docs, in the same format.

This is the first of the two. [Activity 31](../31_film_fixed_against_mixed/plan.md) is the second. Both share one script.

## Question

From the same three crossed readings, which pairs does each rule choose, and what does each fit become?

| | Left: Active EM rule | Right: our rule |
|---|---|---|
| Asks | Where would the fit and a nearby shape that still fits differ most, after the fit adapts? | Which link shrinks the doubt around the fit most? |
| Source | The sibling repository `active-em-sensing` at `d7ce3e8`, as specified in [activity 29](../29_compare_adaptive_and_fixed_reception/plan.md) | [Activity 24](../24_choose_pairs_during_each_fit/results.md) |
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
- **How the left side finds its second shape.** The user decided: "shall we start with circle then from there compute 24 candidates?" So there is
  one centred fit, and at each choice 24 shapes are sampled around it. Each must still fit the readings. The one that differs most in area
  is compared with the fit. The panel gives how many of the 24 were usable, and draws the one used.
- **It is a local sample, not a rival solution.** It shows doubt around one answer and says nothing about a separate one. The film and
  page never call it a rival. This differs from the report, which asks for separate fits.
- With no usable sample this rule stops. There is no fallback. A score map appears only where the run saved a grid.
- An arm that stopped early stays on its last saved outline, with the reason on screen.

## Success criteria

- Every file activity 29 recorded matches its hash. Misfit, limit, pass, area error, score grid and picks recompute from the saved
  states. Both sides have equal readings and equal fits up to three pairs.
- Of the 24 samples at each choice, misfits, passes, distances and the one used recompute. The left score recomputes with activity 03's
  own profiled-gap function, not with the code that made the choice.
- Each choice was saved before its reading, and came from that side's own last fit.
- Failures, crossings, unusable samples and stops are on the page and in `results.md`.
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

**Chosen by the user:** two extra pages in the same format; the left rule, first as "the original rival-based rule from the Active EM sensing
report", then "for active em sensing you have the repo next to here", then the 24 candidates quoted above; the right side, "three crossed
readings at the start, then one link per new pair". An earlier answer, several starts for a rival search, is replaced by the 24 candidates.
**By the coordinator:** star and C shape, draw 2, activity 29's fits only, new pages with every old one kept.
**By investigator-placement:** the details of the 24 samples. **By me:** the names on screen, one script for both films.

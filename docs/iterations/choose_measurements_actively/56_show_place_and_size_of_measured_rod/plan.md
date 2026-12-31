# Show the overnight rod result, with place and size apart

31 December 2026, by visualiser (Claude Opus 5.6). The user wrote: “now visuialise if you havent done so”, after the overnight results on
the measured rod. The coordinator gave me this activity.

## Question and scope

[Activity 43](../43_update_measured_rod_film/results.md) filmed fits that did not settle. Overnight,
[activity 55](../55_count_shared_error_once/results.md) kept the method of [activity 51](../51_test_matched_phase_choices/results.md).
This activity shows that result. **Main question for the viewer: why is the same outline 34.93% off in one place and 4.71% in another?**

- **Left, fixed pairs:** the fixed path of [activity 50](../50_check_rod_phase_and_position/results.md), with 60°→180°, 180°→300°, 300°→60°.
- **Right, our rule:** the full online path of 51, with 310°→70°, 200°→320°, 40°→160°. Both sides use the same fit and the same first links.
- **The same private page** as 43, now version `1798670635-cd01`. Its files are in `43_update_measured_rod_film/page/`, with the same hashes.
- **No fit, no choice, no field solve, no change of defaults.** No other page, no other agent.

## What the film shows

The format of activities [34](../34_label_loss_and_keep_score_map/results.md), [36](../36_show_nodal_fits_on_both_pages/results.md) and 43:
sensor grid first, then “Score of the new link” at the top right with its pair, “Loss”, clocks, step controls and full screen.

- **Only recorded shapes:** the start, 3 warm-up steps and every accepted step after it, 21 on each side. None in between.
- **Clocks move at the end of a stage,** because times were saved per stage: warm-up, fit with three links, each choice, each fit.
- **Loss** is the saved cost at each recorded step, per reading, in 43's units. It includes the price for detail in the outline.
- **Three kinds of cell in the score map:** a score above zero, a score of exactly zero, and no score (never measured, used or withheld).
  Bars below the map show the few links above zero. The left map stays empty, because its places were fixed.
- **A close-up of the rod** with the published place and the estimated centre. The last three scenes compare the same final outline with
  the published place, the estimated centre, and the rod centred on the fit.

## What the page must say

- **The published place stays the main measure. The 5% goal was missed.** The two other measures are second to it.
- **The repeats:** 4.71%, 4.58% and 5.35%, so 5% did not hold in all. Leaving out one link moved the outline by up to 3.63%.
- **Limits:** the estimated centre used all readings, the withheld ones too. The same 144 links were scored in every activity of the night.
  Withheld errors exist at six links only. Fixed and our rule are equally good here.
- **How many versions were tried** overnight, with their scores, and how one was kept.

Area errors at 3, 4 and 5 links are worked out for this film from the saved outlines. That is geometry only.

## Success criteria

- `prepare` stops at the first difference in: file hashes, links, joined stages, falling cost, clocks, picks that were available and best, the
  three area errors at six links, withheld errors from the saved predictions.
- On the final film: it changes on the frame where the clock moves, and each map matches the saved scores, zeros and blanks apart.
- Clocks and tables agree with values worked out separately, seeking both ways and playing to the end.
- Page, full screen and fallback hold at 1280, 1920, 720, 390 and 844 px.
- Served files have the hashes of `page/`. The page stays private. Pages 26, 30 and 31 keep their versions.

## Budget, outputs and commands

No fits. One film, about a minute of rendering with 18 workers. Page in `page/`, figures in `figures/`. `W` is a work folder. The
environment is that of [activity 30](../30_film_active_against_mixed/plan.md).

```bash
film="python -m experiments.choose_next_pair.video_matched_rod"
$film prepare --work W
$film render --work W --workers 18 --out docs/iterations/choose_measurements_actively/56_show_place_and_size_of_measured_rod/page
$film page --work W --out docs/iterations/choose_measurements_actively/56_show_place_and_size_of_measured_rod/page
```

**Chosen by the user:** to visualise it, and in 43 the fixed pairs on the left. **By the coordinator:** the two paths, the same private page, the
published place as main measure, showing the 5% miss, the repeats and the limits. **By me:** the three closing scenes, the three kinds of
cell, the bars, and the close-up in place of the gap strip.

# Update the measured rod film with the repaired fit

30 December 2026, by visualiser (Claude Opus 5.6). The user wrote: “seems to me an agent could fix it. let it go on, and for updated doc
use fixed pairs on teh left.”

## Question and scope

[Activity 39](../39_film_measured_rod/results.md) filmed a failed test: the three-link fit collapsed and our rule never chose a link.
Activity 41, by investigator-fresnel, looks for the cause and repeats the test. This activity shows its result. I run no fit.

- **Left, fixed pairs:** the measured links 60°→180°, 180°→300° and 300°→60°, set in advance. **Right, our rule:** chooses its links.
- **Both sides** start with the same three measured links, 0°→120°, 120°→240° and 240°→0°.
- **The same private page** is updated, now version `1798663549-95d4`. Pages 26, 30 and 31 are not touched.
- **The failed version stays** in `39_film_measured_rod/page/`. The new page keeps a short note on it, with its numbers.

## Input

`results/active_sensing/2026-12-30_recover_fresnel_rod/film.json`, in the schema of activity 38. I read it only after investigator-fresnel
sends the final hash. Nothing is rendered from partial data, and nothing is updated online before its checks are in.

## Format

That of activities [34](../34_label_loss_and_keep_score_map/results.md), [36](../36_show_nodal_fits_on_both_pages/results.md) and 39:
sensor grid first, then “Score of the new link” at the top right, “Loss”, the gap to the published rod, clocks, controls and tables.
The left map stays empty, because fixed places are not scored. Blank cells on the right are links never measured, used or withheld.

## What the page must say, whatever the outcome

- **How the repair was found:** the cause, the change, how many variants were tried, and what decided between them.
- **Whether the withheld links were still unseen.** Activity 38 had already compared failed fits with them.
- **Any failure:** a crossing outline, a stopped side or unequal links are marked, and then nothing is compared.
- **No limit line and no pass or fail,** because the noise is not known. One rod and one run: no ranking and no speed claim.

## Success criteria

- `prepare` passes: links, picks that were available and scored best, joined stages, totals, area errors worked out again from the
  outlines, withheld errors worked out again at six links on both sides, crossings on two grids of 65,536 points.
- The film changes on the frame where the clock moves. The map on screen matches the saved scores, blanks included.
- Clocks and tables agree with values worked out separately, seeking both ways and playing to the end.
- Page, full screen and fallback hold at 1280, 1920, 720, 390 and 844 px.
- Served files have the hashes of `page/`. The three older pages keep their versions. The page stays private.

## Budget, outputs and commands

No fits. One film, under a minute of rendering with 18 workers. Page in `page/`, figures in `figures/`. `W` is a work folder. The
environment is that of [activity 30](../30_film_active_against_mixed/plan.md).

```bash
film="python -m experiments.choose_next_pair.video_measured_rod"
$film prepare --work W --source results/active_sensing/2026-12-30_recover_fresnel_rod/film.json
$film render --work W --workers 18 --out docs/iterations/choose_measurements_actively/43_update_measured_rod_film/page
$film page --work W --out docs/iterations/choose_measurements_actively/43_update_measured_rod_film/page
```

**Chosen by the user:** the repair, and the fixed pairs on the left. **By the coordinator:** the same address, the standard format, real
measured links, waiting for checked evidence. **By me:** the note on the first test, and saying openly how the repair was chosen.

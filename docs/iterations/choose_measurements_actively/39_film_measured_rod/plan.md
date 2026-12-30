# Film the measured Fresnel rod in the standard format

30 December 2026, by visualiser (Claude Opus 5.6). The user wrote: “yes go test that. also lets use current visualisation the standard
formate when i ask for it. make it for fresnel cylinder.”

## Question and scope

What does the adaptive choice of pairs do on real readings, next to pairs that were fixed in advance?
[Activity 38](../38_choose_fresnel_pairs/), by investigator-fresnel, runs the one comparison. I run no fit.

- **Target:** the single dielectric rod measured in 2001, 2 to 6 GHz, as checked in [activity 37](../37_check_fresnel_pair_geometry/results.md).
- **Both sides** start with the same three crossed links, 0°→120°, 120°→240° and 240°→0°.
- **Left, preset:** adds 60°→180°, 180°→300°, 300°→60°. **Right, our rule:** scores the links that were measured and takes the best one.
- **A new private page and one new film.** Pages 26, 30 and 31 are not touched.

## Kept from activities [34](../34_label_loss_and_keep_score_map/results.md) and [36](../36_show_nodal_fits_on_both_pages/results.md)

Two halves in step, the sensor grid at the beginning, then “Score of the new link” at the top right to the end, “Loss” on the y axis,
the gap to the true outline, the steps, full screen, the accumulated runtime and iterations under each half, and the tables with limits.

## What real data changes

| Panel | Simulated films | Here |
|---|---|---|
| Score map | Every 10°, both ways | 36 transmitter by 72 receiver places. Links that do not exist stay blank and are named as such |
| Left map | Empty | Empty: “This side never chooses”. The places are preset |
| Ring | One ring, 30 cm | Transmitters at 72 cm, receivers at 76 cm, turned as calibrated. The rod is drawn larger, with the factor on screen |
| Data check | Limit from the known noise | **None.** The noise is not known, so there is no limit line and no pass or fail |
| In its place | – | **Withheld prediction error:** the error on measured links that neither side ever used |
| True shape | Exact | The published rod: radius 15 mm, permittivity 3, centre 30 mm off the axis |
| Loss | In units of the noise | Relative squared error, as saved |

Any failed or stopped fit stays on screen with its reason. One target and one run: no ranking and no speed claim.

## Input

`results/active_sensing/2026-12-30_choose_fresnel_pairs/film.json`, in the schema agreed with investigator-fresnel. `prepare` stops when
a record breaks it: links that are not the ones before plus the new one, a pick that is not the best score or was not available, stages
that do not join, totals that do not add up, or an area error that differs from the one worked out again from the outline.

## Success criteria

- Every number on screen and on the page is found in `film.json`, and area errors are worked out again from the outlines.
- The film changes on the frame where the clock moves. The map on screen matches the saved scores of the pair it names, blanks included.
- Clocks and tables agree with values worked out separately, seeking both ways and playing to the end.
- Page, full screen and fallback hold at 1280, 1920, 720, 390 and 844 px.
- Served files have the hashes of `page/`. The three older pages keep their versions.

## Budget, outputs and commands

No fits. One film, a few minutes of rendering. Page in `page/`, figures in `figures/`. `W` is a work folder. The environment is that of
[activity 30](../30_film_active_against_mixed/plan.md).

```bash
film="python -m experiments.choose_next_pair.video_measured_rod"
$film prepare --work W
$film render --work W --workers 12 --out docs/iterations/choose_measurements_actively/39_film_measured_rod/page
$film page --work W --out docs/iterations/choose_measurements_actively/39_film_measured_rod/page
```

**Chosen by the user:** this test, on the Fresnel cylinder, in the current format. **By the coordinator:** the two sides, 2 to 6 GHz, a new
private page, no simulated limits. **By me:** the withheld error in the place of the data check, and the names on screen.

# The updated film shows six links on each side, with fixed pairs closer

30 December 2026 · [Plan](plan.md) · [Activity 41, the fits](../41_recover_fresnel_rod/results.md) · [Film script](../../../../experiments/choose_next_pair/video_measured_rod.py) · [Clock code](../../../../experiments/choose_next_pair/runtime_view/runtime.js)

**The page now shows the repaired fit in the standard format: fixed pairs on the left, our rule on the right.** With six links each, the left is
29.4% off on the withheld links and the right 31.1%. This is no verdict on the two ways to choose. Neither fit settled, and an earlier attempt
came out the other way round. I ran no fit.

![The last scene, six links on each side](figures/six_links_each.png)

## Where it is

| Page | Address | Version |
|---|---|---|
| 43, Measured rod, six links each | https://claude.ai/artifact/J4UVvVPr1icMiWwffBmiAL | `1798670635-cd01` |

Same address as activity 39, private to the user. Pages 26, 30 and 31 were not touched: `1798635371-ca19`, `1798636048-8fa9` and
`1798636052-d72e`. The failed version stays in [`39_film_measured_rod/page/`](../39_film_measured_rod/page/).

## What a viewer sees

| | Published rod | Shared, 3 links | Fixed, 6 links | Our rule, 6 links |
|---|---:|---:|---:|---:|
| Error on 144 withheld links | | 35.6% | 29.4% | 31.1% |
| Area error, published place | | 57.2% | 36.4% | 55.8% |
| Area error, estimated place | | 53.5% | 8.3% | 48.4% |
| Radius | 15 mm | 10.2 mm | 14.4 mm | 10.8 mm |
| Permittivity | 3 ± 0.3 | 5.42 | 3.87 | 5.07 |
| Accumulated runtime, iterations | | 0.92 s, 42 | 3.93 s, 256 | 6.97 s, 118 |

- **The right did not move at pairs 4 and 5.** Its three choices were all made from the same outline.
- **Both fits got stuck at pair 6,** then went on with a second step rule that was added after seeing this. The film and the page say so.
- **All three chosen links span 60°,** the edge of what was measured. The fixed links span 120°.
- **How the repair was found** has its own section, with the three attempts and their scores. The page also says that the withheld errors of
  activity 38 and the published rod were known before the repair.

![Our rule chose a link, but its fit found no better step](figures/right_side_does_not_move.png)

## The second area error

The published place is approximate. A [circle fitted earlier to all readings](../../../../results/bem/baseline_data/csi_adapter/2026-11-18/cylinder_info/cylinder_info.json)
lies 4.3 mm from it. If the rod did stand there, a perfect fit would still score 36% against the published place. So the film's large number is
hard to read alone, and the page adds the error against a 15 mm rod at that estimated place, as in
[an earlier activity](../../adapt_bem_to_baseline_data/11_test_measured_cylinder_schedule/results.md).

That circle used every reading, the withheld ones too. It is an estimate for judging, not the true place, and neither side used it.

![The final outlines with the published place and the estimated place](figures/two_estimates_of_the_place.png)

## Changes from the plan

- The film also says how each stage ended, in the line below the loss. The plan did not ask for this.
- The estimated place and the scores of the earlier attempts are new on the page. The scores come from
  [diagnostic_scores.json](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/diagnostic_scores.json), not from `film.json`.
- The coordinator asked for two wordings before the update. “No fit ever used” became “neither six-link fit used”, because the circle did use
  the withheld links. The heading no longer suggests a corrected place.

## Limits

- One rod, one start, one set of first links. No winner between the two ways to choose, and no speed comparison.
- The clocks leave out the failed and discarded attempts, and the setup outside the fitting loops.
- The uploaded page itself was not opened in a browser. It holds the tested files. Only Chrome was tested.

## Checks

| Check | Result |
|---|---|
| Hash of `film.json`, and the 97 hashes in `state.json` | All match. Three older source versions it names are in git |
| Links, scores, stages that join, totals, area errors, withheld errors at six links | Worked out again, all match |
| Withheld errors of the two earlier attempts, from their saved predictions | Match |
| Crossings, with 65,536 points on two shifted grids | None |
| Film decoded in full | 1,385 frames, as planned |
| The film on each frame where the clock moves | It changes there |
| Score maps against the saved scores, blanks included, at 39 moments | All match. The left map stays empty |
| Clocks and tables against values worked out separately, seeking both ways and playing to the end at four times the speed | 132 checks, none failed |
| Page, full screen and fallback at 1280, 1920, 720, 390 and 844 px, and from disk | Nothing cut off, no jumps, no sideways scrolling |
| Activity 39 with the changed script | `data.js`, `runtime.js` and `runtime.css` unchanged, byte for byte |
| Served files against `page/` | Same hashes, all 6 |

The map check first flagged pair 5 at five moments. The dashed line to the chosen link covers cells of a withheld transmitter there. Without
the cells under those lines, all 39 match.

## Rebuild

Use the plan's three commands. Rendering takes about half a minute with 18 workers. `index.html` is written by hand on top of `data.js`.

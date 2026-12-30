# The Active EM sensing rule against our rule, two films

30 December 2026 · [Plan](plan.md) · [Page](page/index.html) · [Script](../../../../experiments/choose_next_pair/video_against_crossed.py) · [Activity 29, the filmed fits](../29_compare_adaptive_and_fixed_reception/results.md)

**Later:** the page now also shows accumulated runtime and iterations ([activity 32](../32_show_accumulated_runtime/results.md)), at version `1798603433-aa9d`. The films were the same then.
**Since [activity 34](../34_label_loss_and_keep_score_map/results.md)** the films say “loss” for misfit per value and keep the score of the new link in view, at version `1798635376-b930`. No number changed.
**Since [activity 36](../36_show_nodal_fits_on_both_pages/results.md)** page and films show the nodal solver, at version `1798636048-8fa9`. Places, area errors and passes stay the same to the digits shown here. The runtimes fall to 1.61 to 4.15 s.

**From the same three crossed links, both rules end close together, and every fit passes the data check.** At six links the area error is
3.0% for the Active EM rule and 2.4% for ours on the C shape, and 3.7% against 3.8% on the star. This is one noise draw and one
start, so neither rule is ranked.

![The sixth choice on the star, where the Active EM rule separates the two sensors](figures/choose_pair_6_star.png)

## Where they are

- https://claude.ai/artifact/LJNhQktH9gMfq5KY2eJw8M · slug `9c4aa653-3009-4a8c-9c7b-826c7ee0079a` · version `1798601960-547c` · private to its owner ·
  title "Active EM rule against our rule". Six files: the page, its data, two films, two posters.
- [page/index.html](page/index.html): the same six files.
- The pages of activities 26 and 31 were not touched by this one: still at `1798597956-999c` and `1798600934-24e7`.

Each film is 57.7 s, 2560 by 1600 pixels, 24 frames a second, H.264, 5.3 to 5.4 MB, with activity 26's timing.

## What they show, draw index 2

Both sides are one and the same fit up to three links. Then each rule adds one link per pair from its own fit.

| Area error, data check | Star, Active EM | Star, our rule | C, Active EM | C, our rule |
|---|---:|---:|---:|---:|
| 3 links, the same fit | 5.9%, passes | 5.9%, passes | 5.6%, passes | 5.6%, passes |
| 4 links | 5.8%, passes | 3.9%, passes | 2.8%, passes | 3.9%, passes |
| 5 links | 4.7%, passes | 3.8%, passes | 2.7%, passes | 2.9%, passes |
| 6 links | 3.7%, passes | 3.8%, passes | 3.0%, passes | 2.4%, passes |

| Chosen, transmitter → receiver | Star, Active EM | Star, our rule | C, Active EM | C, our rule |
|---|---:|---:|---:|---:|
| Pair 4 | 284°, one spot | 40°, one spot | 220°, one spot | 209°, one spot |
| Pair 5 | 8°, one spot | 326°, one spot | 256°, one spot | 184°, one spot |
| Pair 6 | **33° → 274°** | 274°, one spot | 212°, one spot | 279°, one spot |

At all six of its choices, all 24 shapes sampled around the fit still matched the readings. The one compared with the fit had 2.0% to 4.5% of
missing plus added area against it. There was no stop, and no fallback exists.

## Limitations

- **The left rule looks at one answer only.** Its 24 shapes lie within 3 mm of the fit. They show doubt around it and say nothing about
  a separate shape that would match the readings as well. The run's records call the shape used a "rival". The film and page do not.
- **It is the sibling repository's rule, not the report's.** The report asks for separate fits from many starts. That was not run.
  Moved to this benchmark, the rule also requires the data check at two resolutions and refines the angles off the grid.
- **The two rules do not judge the same doubt.** All shapes on the left pass the data check. Our two trial shapes are stepped further out, and
  at five of our six choices neither passes. The scores have different units and scales.
- **One start, two shapes, one noise draw.** The order changes with the number of links on both shapes.
- Two stages stopped at their limit of 120 steps: the star with three links, which both sides share, and the left star with four.
  They pass the data check there.
- The search for the best angles ended on a precision warning at all six choices of the left rule (activity 29). The pick still beats
  every grid pair.

## Checks

| Check | Result |
|---|---|
| Hashes recorded by the run | All 91 match |
| Readings and outlines of both sides up to three links | Identical |
| Each choice made from the last fit and saved before its reading; earlier readings unchanged | Yes, all 12 |
| 32 stages, area error and pass or fail at 16 pair counts | All recompute (10⁻⁸ relative) |
| 144 sampled shapes: misfit at both resolutions, distance, pass, and which one is used | All recompute |
| Left score on the grid and at the pick, with activity 03's own profiled-gap function | All recompute (10⁻⁵ relative) |
| Our score on the grid and at the pick | All recompute (10⁻⁷ relative) |
| Both MP4s decoded in full | No errors, 1,385 frames each |
| Play in headless Chrome, 5 s: 1280 light, 720 dark, 390 phone width, and opened from disk | Full size, no dropped frames, no page errors except a missing tab icon on the test server |
| Seven step buttons, stop after each step, sideways scrolling, clipped buttons, small touch targets | All as they should be |
| Files of the private page against `page/` here | Same hashes, all six, and no others |

Each film was played for 2.5 s or more at a time, not end to end. The private page itself was not opened in a browser.

## Rebuild

Use the plan's commands. `prepare` takes 23 s and `render` about a minute with twelve workers. The page's own text holds typed
statements, such as the five of six above. Its tables and most numbers come from `data.js`.

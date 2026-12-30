# Six fixed pairs against our rule, two films

30 December 2026 · [Plan](plan.md) · [Page](page/index.html) · [Script](../../../../experiments/choose_next_pair/video_against_crossed.py) · [Activity 29, the filmed fits](../29_compare_adaptive_and_fixed_reception/results.md)

**Later:** the page now also shows accumulated runtime and iterations ([activity 32](../32_show_accumulated_runtime/results.md)), at version `1798603434-7096`. It also notes that the fixed star passes with [another schedule](../33_delay_shape_modes_on_fixed_pairs/results.md). The films were the same then.
**Since [activity 34](../34_label_loss_and_keep_score_map/results.md)** the films say “loss” for misfit per value and keep the score of the new link in view, at version `1798635380-d9e0`. No number changed.
**Since [activity 36](../36_show_nodal_fits_on_both_pages/results.md)** page and films show the nodal solver, at version `1798636052-d72e`. **The fixed star now passes, at 2.4% area error.** The rest of this report describes the modal run, where it failed.

**Both films are done and on a new private page.** On the C shape both sides pass the data check and end close together, at 3.1% area error
for the fixed pairs and 2.4% for our rule. On the star the fixed fit got stuck and fails. That is one noise draw and one start, so
neither shape is ranked.

![Six links each, from the C shape film](figures/six_links_each_c_shape.png)

## Where they are

- https://claude.ai/artifact/8KooZEYMwCLsimT2z3pXtN · slug `3b50339f-f63f-4f1c-a61f-ecf53bab6b33` · version `1798600934-24e7` · private to its owner · title "Six fixed pairs
  against our rule". Six files: the page, its data, two films, two posters.
- [page/index.html](page/index.html): the same six files.
- The page of activity 26 was not touched. It is still at version `1798597956-999c`.

Each film is 57.7 s, 2560 by 1600 pixels, 24 frames a second, H.264, 4.8 to 4.9 MB, with activity 26's timing.

## What they show, draw index 2

Left has all six links, 0° to 300° in steps of 60°, from the first scene and in every stage of its one fit. Right starts with 1→2, 2→3 and
3→1 at 0°, 120° and 240° and adds one link per chosen pair.

| Area error, data check | Star, fixed | Star, our rule | C, fixed | C, our rule |
|---|---:|---:|---:|---:|
| Right has 3 links | the same six links | 5.9%, passes | the same six links | 5.6%, passes |
| Right has 4 links | the same six links | 3.9%, passes | the same six links | 3.9%, passes |
| Right has 5 links | the same six links | 3.8%, passes | the same six links | 2.9%, passes |
| **Six links each** | **32.4%, fails** | **3.8%, passes** | **3.1%, passes** | **2.4%, passes** |

| Chosen by our rule | Star | C shape |
|---|---:|---:|
| Pair 4 | 40°, one spot | 209°, one spot |
| Pair 5 | 326°, one spot | 184°, one spot |
| Pair 6 | 274°, one spot | 279°, one spot |

## Limitations

- **The fixed star is a stuck search, not a verdict on six fixed pairs.** With 16 numbers free, its outline folds a loop and the
  loop's neck closes, at 37 misfit per value. With all 28 numbers the outline checks refuse all 15 trial steps, and it ends at 142
  against a limit of 1.32. The film marks it in red.
- **That outline crosses itself** from the third stage on, by 0.00005 mm². Only the check at 16,384 points sees it. It is drawn as saved.
- **Three things differ at once:** where the sensors stand, who hears whom, and when the readings arrive. The films cannot
  separate them. No link is the same on both sides.
- **Only the last row compares equal numbers of links.** Before that, the left has six and the right three to five.
- At five of our rule's six choices, neither trial shape behind the score passes the data check. At pair 6 of the C shape both do.
- The star's first full stage on the right stopped at its limit of 120 steps. It passes the data check there.

## Checks

| Check | Result |
|---|---|
| Hashes recorded by the run | All 60 match |
| Fixed side: one fit a shape, six links in every stage | Yes |
| Each choice made from the last fit and saved before its reading; earlier readings unchanged | Yes, all six |
| 26 stages, six score grids and picks, area error and pass or fail at ten ends | All recompute (10⁻⁸ relative, scores 10⁻⁷) |
| Both MP4s decoded in full | No errors, 1,385 frames each |
| Play in headless Chrome, 5 s: 1280 light, 720 dark, 390 phone width, and opened from disk | Full size, no dropped frames, no page errors except a missing tab icon on the test server |
| Seven step buttons, stop after each step, sideways scrolling, clipped buttons, small touch targets | All as they should be |
| Files of the private page against `page/` here | Same hashes, all six, and no others |

Each film was played for 2.5 s or more at a time, not end to end. The private page itself was not opened in a browser. One sentence of
the page was reworded after the browser tests.

## Rebuild

Use the commands of [activity 30's plan](../30_film_active_against_mixed/plan.md) with `--film fixed`. `prepare` takes 14 s and `render` 54 s with
twelve workers. The page's own text holds typed statements, such as the five of six above. Its tables and most numbers come from `data.js`.

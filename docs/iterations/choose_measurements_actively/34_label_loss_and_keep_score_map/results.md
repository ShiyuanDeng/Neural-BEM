# The y axis says “Loss”, and the score of the new link stays in view

30 December 2026 · [Plan](plan.md) · [Shared panels](../../../../experiments/choose_next_pair/video_paired_and_mixed.py) · [Film of page 26](../../../../experiments/choose_next_pair/video_adaptive_pairs.py) · [Films of pages 30 and 31](../../../../experiments/choose_next_pair/video_against_crossed.py)

**All eight films and all three pages are changed.** The y axis is labelled “Loss”. The sensor grid opens each film for 8 seconds, then the
score of the new link stays at the top right to the end. No fit was run, and no number changed.

![Left never chooses, right shows the latest score map](figures/loss_and_latest_score_map_fixed_star.png)

## Where they are

The same addresses, still private to the user.

| Page | Address | Version before | Version now |
|---|---|---|---|
| 26, paired, mixed or crossed | https://claude.ai/artifact/6DiAXcZUgN6BJHspjznhMq | `1798603431-101b` | `1798635371-ca19` |
| 30, Active EM rule against ours | https://claude.ai/artifact/LJNhQktH9gMfq5KY2eJw8M | `1798603433-aa9d` | `1798635376-b930` |
| 31, six fixed pairs against ours | https://claude.ai/artifact/8KooZEYMwCLsimT2z3pXtN | `1798603434-7096` | `1798635380-d9e0` |

## What a reader sees now

- **Loss:** “how far the predictions are from the readings, smaller is better”. It is the old misfit per value under a plain name: the
  squared gap in units of the noise, averaged over all values. Limits and the log axis are the same. Noise alone gives about 1.
- **[The first 8 seconds](figures/sensor_grid_at_the_beginning.png):** the sensor grid, with who listens to whom below it.
- **[From the start of the fit to the first choice](figures/no_score_yet_active_c_shape.png), 20 seconds:** an empty map that says “No score yet”. Nobody
  scored a link before pair 4, so there is no map to show.
- **From the first choice on:** always the latest saved map, with its pair in large type and “latest map: it chose pair 4”.
- **The side with six fixed pairs:** an empty map that says “This side never chooses”.
- The number of links heard now stands beside the ring.

On page 26 the mixed side says “Score of 7 new links”, then 9 and 11. Its score counts all new links of a pair together.

## Limits

- The times are those of the original runs. Pages 30 and 31 still show the slower modal solver here. The user has since asked for
  the older nodal solver on both. That is activities 35 and 36.
- Page 26 says that its times cannot be compared with the other two pages. Pages 30 and 31 do not say so beside their clocks.
- The updated private pages were not opened in a browser themselves. They hold the tested files. Only Chrome was tested.
- The published film of activity 22 still says “misfit per value”. To make it again, use the script as in commit `d6691e966`.

## Checks

| Check | Result |
|---|---|
| Saved records behind all eight films, worked out again by `prepare` | All match |
| `data.js`, `runtime.js` and `runtime.css` made again for all three pages | The same, byte for byte |
| Eight films decoded in full | No errors. Same number of frames as planned, 1,486 or 1,385 |
| The film against its clock, one frame before and on each of 12 changes, all films | Nothing moves before. The film moves on the very same frame |
| Colours of the map on screen against the saved scores of the pair it should show, 84 samples a film | All 672 as expected, empty maps included |
| Clocks and tables in Chrome, seeking both ways and playing each film to the end at four times the speed | 1,044 checks, none failed |
| Page, full screen and the fallback at 1280, 1920, 720, 390 and 844 px | Nothing cut off, no jumps, no sideways scrolling |
| Words of every step on all pages, wide and narrow | “Loss” is explained, no “misfit” is left, and the note on the later star run is unchanged |
| Files served by the three pages against `page/` | Same hashes, all 28 |

## Rebuild

Use the plan's commands. Rendering all eight films took 3 min 18 s with 18 workers.

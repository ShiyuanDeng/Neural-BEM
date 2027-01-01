# Show the star recovery on one page for the meeting

1 January 2027, by visualiser (Claude Opus 5.6). The user wrote: “i have a meeting 2pm today. so utilise your time and produce a
visually pitchable result when i wake up”. The coordinator gave me the page and keeps a separate talk deck.

## Question and scope

**What does a viewer see when the same star is fitted in the same time with all links fixed from the start, and with adaptive positions?**

- **Evidence:** only the saved runs of [activity 08](../../test_joint_inversion/08_check_late_on_fresh_noise/results.md), four new noise
  draws of [TG-002](../../../../experiments/benchmark/README.md) star, hook, cross and C shape. Summary in
  [hard_shapes.md](../../test_joint_inversion/hard_shapes.md).
- **Left, “Fixed from start”:** five links at 0°, 144°, 288°, 72° and 216°, sender and receiver together, all read before the fit.
- **Right, “Adaptive positions”:** 0°→120°, 120°→240°, 240°→0°, then links chosen one at a time from the current fit.
- **No fit, no new reading, no change to a solver or to an earlier page.** Simulated data only.

**Star draw 4 opens the page because it has the largest gap of the four,** 32.14% against 3.58% shape loss. So it is the best case, not the
typical one. The page says so and shows all four draws.

## What the page must not hide

- **The other three shapes got worse** with adaptive positions: hook 5.05 to 8.20%, cross 5.09 to 7.72%, C shape 3.39 to 5.04%.
- **The gain may not come from choosing places.** The fourth link chosen on draw 4 is at 74°, next to the fixed 72°. Adding the same fixed
  links later gives 4.47% on that draw. The two sides also start with different links.
- Adaptive used four links on draw 4, fixed used five. Both had the same limits: 0.927 s, five links, 25 readings.
- The interval for the mean gain over the four shapes includes zero. Four shapes seen before cannot show a general advantage.

## What it shows

The format of activities [34](../../choose_measurements_actively/34_label_loss_and_keep_score_map/results.md) and
[36](../../choose_measurements_actively/36_show_nodal_fits_on_both_pages/results.md): who hears whom first, then “Score of the new link” at
the top right with its pair, “Loss”, clocks, step controls, a step table and full screen.

- **A player drawn in the browser, not a video.** Text stays sharp on a phone and the file works offline.
- **Both sides share one clock,** slowed down. An outline changes only at a saved time. Nothing is drawn in between.
- **Target and fit** on the same axes in mm on both sides.
- **Loss** is the saved cost divided by the number of values, as in 34. The saved runs hold it at the end of each stage only.
- **Not saved, so marked as such:** iterations of a stage that the time limit cut off, loss after the warm-up, single iterations.
- **Score map.** The runs saved one score per choice, from one search, and no map. I work out the map afterwards from the saved fit with the
  same score. It must give the saved score at the chosen pair, or it is left out. The page says that the run never saw it, and it is in no clock.
- All 16 runs of each side can be opened in the player, star draw 4 first.

Shape loss at the steps before the last is worked out from the saved outlines. That is geometry only.

## Success criteria

- `build.py` stops at the first difference in: file hashes, clocks, counts, final shape loss, area error, contrast and saved scores.
- Every number in the page's text comes from the data or is checked against it.
- Clocks, outlines and tables agree with values worked out separately, for all 16 runs, stepping, seeking both ways and playing to the end.
- Page and full screen hold at 1280, 1920, 720, 390 and 844 px, light and dark, with no network.
- The hosted page is private to the user, with the same hash as the file here. Earlier pages keep their versions.

## Budget, outputs and commands

About a minute of computing for the maps, on cores away from CPU 6, where timed runs are going on. Code in `code/`, page in `page/`, figures in
`figures/`. `page/index.html` is one file and is also the offline version.

```bash
bash docs/iterations/present_joint_inversion/01_show_star_recovery/code/run.sh
```

**Chosen by the user:** a result to pitch at 2 pm. **By the coordinator:** star draw 4 if it fits, these two sides, the four draws, the
trade-offs, the private page and the offline file. **By me:** the shared clock, the map worked out afterwards, the three-way comparison with
“Fixed links added later”, and opening every run in the player.

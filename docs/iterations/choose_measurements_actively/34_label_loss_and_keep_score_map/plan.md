# Label the loss and keep the score of the new link in view

30 December 2026. The user wrote: “replace the misfit per value y axis to
loss. idk what misfit means. also use scre of the new link on top right
all the time with a brief mention of the grid senso table at the beginning”.

## Scope

All eight films and the three existing private pages of activities
[26](../26_start_with_crossed_pairs/results.md), [30](../30_film_active_against_mixed/results.md) and
[31](../31_film_fixed_against_mixed/results.md). No new fit, and no new score.

## Changes

- **Loss.** The y axis is labelled “Loss”. Films and pages say it is how far
  the predictions are from the readings, and that smaller is better. The
  numbers, their normalization, the limits and the log axis stay.
- **Beginning, 8 seconds.** The top right shows the sensor grid: one column
  for each transmitter, one row for each receiver, a filled cell for each link
  heard. Below it, who listens to whom.
- **From the start of the fit to the end.** The top right shows “Score of the
  new link”. Only saved maps are drawn:
  - before the first choice, an empty map that says no score exists yet
  - at a choice, the map of that choice
  - afterwards, the same map, named as the latest one and with its pair
  - on the side with six fixed pairs, an empty map that says this side
    never chooses
- The number of links heard moves from the grid to the ring, so it stays in view.

## Kept as it is

Film length and scenes, so the clocks need no change. The records, the tables,
full screen, both shapes, the note on the later star run on page 31, the
addresses, and who can see the pages.

## Checks

- `prepare` again checks the saved records and must give the same `data.js`.
- `show_runtime` must give the same `runtime.js`.
- The film must change on the same frame as each clock, in all eight films.
- Every map on screen against the saved scores of the pair it names.
- Playing, step buttons, full screen, a phone width, and no “misfit” left.
- Hashes of the published files against `page/`.

## Commands

The environment is that of [activity 30](../30_film_active_against_mixed/plan.md). `W26`, `W30` and `W31` are work folders.

```bash
a="python -m experiments.choose_next_pair.video_adaptive_pairs"
b="python -m experiments.choose_next_pair.video_against_crossed"
$a prepare --work W26 && $a render --work W26 --workers 20 --out <page of 26> && $a page --work W26 --out <page of 26>
$b prepare --film active --work W30 && $b render --film active --work W30 --workers 20 --out <page of 30> && $b page --film active --work W30 --out <page of 30>
$b prepare --film fixed --work W31 && $b render --film fixed --work W31 --workers 20 --out <page of 31> && $b page --film fixed --work W31 --out <page of 31>
python -m experiments.choose_next_pair.show_runtime
```

Results go in `results.md` here, figures in `figures/`.

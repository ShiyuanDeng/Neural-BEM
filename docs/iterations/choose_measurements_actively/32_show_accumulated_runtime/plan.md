# Show accumulated runtime on all three comparison pages

30 December 2026. The user wrote “i dont see accumulated runtime at each
iteration in all three visualisation docs.”

## Question and scope

How much compute time has each side spent at each visible update?
Use both shapes and all eight existing films in activities 26, 30 and 31.
Keep the same private pages, comparisons, recordings and controls.
This changes the pages only. No new fit, benchmark or film render.

## Measurements and checks

Use the original fit and choice records in results/active_sensing from
activities 24, 26 and 29. Check each input against its run manifest.
Show cumulative iterations, fitting time, time spent choosing pairs and
their sum. Include the warm-up. The original timers did not measure
individual inner updates. Show the saved stage endpoints and keep the
fixed side constant after the last frequency. Exclude measurement
simulation, independent checks, file handling and video playback.
Check every completed count against the whole fit clock, including setup.
Separate figures from different runs cannot establish a speed ranking.

## Budget, outputs and commands

Zero solver calls. Build the displays and test the local pages in Chrome.
Check playback, seeking in both directions, stage totals, shape and
comparison changes, fixed holds, full screen and a narrow screen.
Update only the three existing private pages after checking versions.
Check that published file hashes match the local copies.

Run `python -m experiments.choose_next_pair.show_runtime` from the root.
Keep the HTML under each activity's existing `page/` folder. Record the
checks, links, versions and limits here in `results.md`.

## Adjusted by the visualiser

- Each `page/` folder also gets `runtime.js` and `runtime.css`, written by
  the command above. The environment is that of
  [activity 30](../30_film_active_against_mixed/plan.md).
- The clock moves on the frame where the film shows a step as done.
- Full screen now enlarges the film with its clocks and the page's own
  controls, because a video alone would leave the clocks behind.
- Asked for during the work, for page 31 only: a short note, apart from
  the film, that the fixed star passes with the schedule of
  [activity 33](../33_delay_shape_modes_on_fixed_pairs/results.md).

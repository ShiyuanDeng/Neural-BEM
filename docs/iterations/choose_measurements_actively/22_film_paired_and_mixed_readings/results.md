# Two films: same-location against mixed readings, star and C shape

30 December 2026 · [Plan](plan.md) · [Page](page/index.html) · [Script](../../../../experiments/choose_next_pair/video_paired_and_mixed.py) · [Activity 21, the filmed fits](../21_continue_one_fit_to_six_pairs/results.md)

**Both films are done, and every number in them recomputes from the saved outlines.** No fit, reading or sensor
placement was made. Nothing comes from activity 20.

![Three links against nine, from the C shape film](figures/c_shape_links.png)

## Where they are

- [page/index.html](page/index.html): open it from a checkout. The two MP4s are in [page/video/](page/video/).
- https://claude.ai/artifact/6DiAXcZUgN6BJHspjznhMq, private to its owner, with the same files.
- The [reference page](https://claude.ai/artifact/PpspWdGXBVa8wzovGSS6MP) was only read. Its `index.html` and `data.js`
  matched the local activity 10 copies by hash. It stays at version `1798568925-ed49`.

Each film is 72.4 s long, 2560 by 1600 pixels, 24 frames a second, H.264, 5.8 MB.

## What they show, first noise draw

Left is setup A of activity 21, right is setup B. Both use the same sites.

| Area error, data check | Links | Star, same location | Star, mixed | C, same location | C, mixed |
|---|---:|---:|---:|---:|---:|
| 3 pairs | 3 / 9 | 19.8%, fails | 2.2%, passes | 6.6%, passes | 2.5%, passes |
| 4 pairs | 4 / 16 | 15.7%, fails | 2.3%, passes | 3.1%, passes | 1.6%, passes |
| 5 pairs | 5 / 25 | 15.8%, fails | 2.3%, passes | 3.4%, passes | 1.6%, passes |
| 6 pairs | 6 / 36 | 15.8%, fails | 1.8%, passes | 2.6%, passes | 1.7%, passes |

- **Star is marked as unranked** in the film and on the page. The left search got stuck in the third frequency stage,
  at 6.49 misfit per value with 16 numbers free. A fit from the true outline passes on the same readings.
- **Mixed also has more readings.** The page says that activity 21's repeated same-location readings (36 links, not
  filmed) ended closer than mixed on the C shape at six pairs: 0.9% and 1.8% against 1.7% and 2.0% in the two draws.

![The left star after its third frequency stage](figures/star_stage_3.png)

## Checks

| Check | Result |
|---|---|
| Source files against the hashes recorded by the run | All 16 match |
| Same sites on both sides; each pair at one spot | Yes, gaps below 0.00001° |
| Links on the diagonal only (left), all ordered links (right) | Yes at every pair count |
| One circle at the start; each stage begins at the end of the last, exactly | Yes |
| Misfit at the start, the end and the finer end check, 32 stages | All recompute (relative tolerance 10⁻⁸) |
| Limit, pass or fail, and area error at 16 pair counts | All recompute |
| Both MP4s decoded in full | No errors, 1,738 frames each |
| Play pressed in headless Chrome, 5 s: 1280 light, 720 dark, 390 phone width, and opened from disk | Plays at full size, no dropped frames, no page errors |
| All seven step buttons, both shapes, stop after each step | Land where they should |
| Sideways scrolling, clipped buttons, small touch targets | None |
| Files of the private page against this folder | Same hashes, all six |

The private page itself was not opened in a browser. Its files are the ones tested here.

## A flaw found in a saved outline

**The left star outline has a neck pinched shut at four, five and six pairs.** Its two sides overlap by about 0.005 mm
over 0.3 to 0.4 mm (at most 0.002 mm²). Activity 21 tests outlines at 512 points, which is too coarse to see it.

- It is drawn as saved and is too small to see. The page names it. Those three states fail the data check anyway.
- I looked for the same thing in all 180 states of activity 21. It also appears on **circle, second draw, ordinary
  readings, six pairs, which passes**. The second star draw on repeated readings has a 0.01 mm loop at every count.
- No result of activity 21 was changed. Whether to test outlines with more points is for the coordinator.

## Differences from the plan

- The film lasts 72.4 s, not about 70 s.
- `prepare` accepts an outline that crosses itself only if the overlap is below 0.01 mm², and prints it.

## Rebuild

Use the plan's commands. `prepare` and `page` take seconds. The full `render` took 2 min 17 s with four workers.
The page's own text holds a few typed statements. Its tables and most numbers come from `data.js`.

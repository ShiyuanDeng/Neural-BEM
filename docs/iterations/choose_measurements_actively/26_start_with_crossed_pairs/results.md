# A start from three crossed readings, and shorter films

30 December 2026 · [Plan](plan.md) · [Page](page/index.html) · [Runner](../../../../experiments/choose_next_pair/crossed_start.py) · [Film script](../../../../experiments/choose_next_pair/video_adaptive_pairs.py) · [Activity 24, the paired and mixed fits](../24_choose_pairs_during_each_fit/results.md)

**Later:** the page now also shows accumulated runtime and iterations ([activity 32](../32_show_accumulated_runtime/results.md)), at version `1798603431-101b`. The films were the same then.
**Since [activity 34](../34_label_loss_and_keep_score_map/results.md)** the films say “loss” for misfit per value and keep the score of the new link in view, at version `1798635371-ca19`. No number changed.

**From three crossed readings, both shapes pass the data check at every count, the star included.** The paired star fit, with
as many readings at the same three sites, fails at every count. This is one noise draw and one start, so it shows a search that got
stuck from one set of three readings and not from the other. It does not show that crossed readings are better in general.

![Three readings on each side, from the star film](figures/three_links_each_star.png)

## Was it run before?

Not with this method. [Activity 19](../19_start_with_separated_sensors/results.md) started from three separated pairs, but at six
sites and with the older ten-number fit, begun again at every count. On draw 2 it failed the data check on both shapes. So two new
fits were run here, in 5 s, with activity 24's fit and rule called unchanged. No other fit was run.

## Result, draw index 2

All start from the same circle and the same sites, 0°, 120° and 240°. Crossed means 1→2, 2→3 and 3→1. Its later pairs are ordinary:
one transmitter heard by its own receiver, at two free angles.

| Area error, data check | Links | Star, paired | Star, crossed | C, paired | C, crossed |
|---|---:|---:|---:|---:|---:|
| 3 pairs | 3 | 19.8%, fails | 5.9%, passes | 6.6%, passes | 5.6%, passes |
| 4 pairs | 4 | 17.6%, fails | 3.9%, passes | 3.6%, passes | 3.9%, passes |
| 5 pairs | 5 | 17.6%, fails | 3.8%, passes | 2.5%, passes | 2.9%, passes |
| 6 pairs | 6 | 17.6%, fails | 3.8%, passes | 2.6%, passes | 2.4%, passes |

| Chosen by the crossed fit | Star | C shape |
|---|---:|---:|
| Pair 4 | 40°, one spot | 209°, one spot |
| Pair 5 | 326°, one spot | 184°, one spot |
| Pair 6 | 274°, one spot | 279°, one spot |

The saved mixed fits, with 9 to 36 links, end at 1.6% on the star and 2.1% on the C shape.

## The films

https://claude.ai/artifact/6DiAXcZUgN6BJHspjznhMq, private to its owner, version `1798597956-999c`, renamed "Paired, mixed or crossed
readings". Two rows of buttons choose the shape and the comparison: paired against mixed, or paired against crossed. The page holds ten
files: the page, its data, four films and four posters. The slower films are gone from it and stay in
[activity 25](../25_film_adaptive_placement/results.md), whose link to the private page now shows the new ones. [page/index.html](page/index.html) is the
same ten files.

Each film is 2560 by 1600 pixels, 24 frames a second, H.264, 5.3 to 6.0 MB.

| Part | Before | Now |
|---|---:|---:|
| How the sensors listen | 17 s | 8 s |
| Circle and warm-up | 5.4 s | 4.1 s |
| Five frequency stages | 21.6 s | 16.2 s |
| Each added pair | 13.2 s | 10 s in the mixed film, 8.6 s in the crossed film |
| Whole film | 88 s | 61.9 s mixed, 57.7 s crossed |

Nothing was cut. The crossed film is shorter because no older transmitter sends again.

## Limitations

- **One start, two shapes, one noise draw.** Star stays unranked, because the paired search got stuck.
- **Only the first three links are crossed.** The rule then put both sensors at one spot all six times, as in the paired fits.
- **Paired and crossed also differ in their later pairs,** since each fit chooses its own. Only the three-pair row compares the
  listening alone. The mixed film differs in the number of readings too.
- **The trial shapes behind the score rarely match the readings.** At 16 of the 18 choices filmed, neither passes the data check.
- The crossed star fit passes the data check at four, five and six pairs but is not marked settled there: the saved check asks for
  almost no further predicted drop at both resolutions. At four and six pairs the search ended because no trial step was better.
- The paired star outline has a neck pinched shut at four to six pairs, by 0.001 mm², drawn as saved.
- In the crossed C film the first stage ends below the misfit chart. An arrow at the lower edge marks it.

## Checks

| Check | Result |
|---|---|
| Hashes recorded by both runs | All match |
| The three crossed readings against the saved mixed ones | Three of the nine, noise included (10⁻¹²) |
| Each choice saved before its reading; pair measured is the pair chosen; earlier readings unchanged | Yes |
| 48 stages, 18 choices, and area error and pass or fail at 24 pair counts | All recompute |
| All four MP4s decoded in full | No errors, 1,486 frames each (mixed) and 1,385 (crossed) |
| Play in headless Chrome: 1280 light, 720 dark, 390 phone width, and opened from disk | Full size, no dropped frames, no page errors except a missing tab icon on the test server |
| Seven step buttons, stop after each step, sideways scrolling, clipped buttons, small touch targets | All as they should be |
| Files of the private page against `page/` here | Same hashes, all ten, and no others |

Each film was played for 2.5 s or more, not end to end. The private page itself was not opened in a browser.

## Rebuild

Use the plan's commands. The page's own text holds typed statements, such as the 16 of 18 above. Its tables and most numbers come
from `data.js`. The films of activity 25 need the script as it was in commit `eac9e094b`.

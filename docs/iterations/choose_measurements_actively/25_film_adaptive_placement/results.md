# Two films in which each fit chooses its own pairs, star and C shape

30 December 2026 · [Plan](plan.md) · [Page](page/index.html) · [Script](../../../../experiments/choose_next_pair/video_adaptive_pairs.py) · [Activity 24, the filmed fits](../24_choose_pairs_during_each_fit/results.md)

**Both films are done and have replaced those of activity 22 on the same private page.** No fit, reading or choice was
made for them. No position comes from activity 21, 22 or any earlier run.

![Each side scores and picks its own pair 5, from the C shape film](figures/choose_pair_5_c_shape.png)

## Where they are

- https://claude.ai/artifact/6DiAXcZUgN6BJHspjznhMq, private to its owner, version `1798597201-69d1`, renamed "Paired or
  mixed readings". It holds six files: the page, its data, two films and two posters. The two old films are gone from it.
- [page/index.html](page/index.html): the same six files. Open it from a checkout.
- [Activity 22](../22_film_paired_and_mixed_readings/results.md) is unchanged and keeps the old page and films. Its link to
  the private page now shows the new ones.

Each film is 88 s long, 2560 by 1600 pixels, 24 frames a second, H.264, 7.4 MB.

## What they show, draw index 2

Left is arm A of activity 24, right is arm C. Both start with the same three pairs and circle.

| | Star, paired | Star, mixed | C, paired | C, mixed |
|---|---:|---:|---:|---:|
| Pair 4, transmitter → receiver | 282°, one spot | 328° → 279° | 199°, one spot | 198° → 205° |
| Pair 5 | 39°, one spot | 280° → 206° | 217°, one spot | 288° → 184° |
| Pair 6 | 335°, one spot | 203° → 335° | 178°, one spot | 186° → 281° |
| Area error, 3 pairs | 19.8%, fails | 2.2%, passes | 6.6%, passes | 2.5%, passes |
| 4 pairs | 17.6%, fails | 1.4%, passes | 3.6%, passes | 1.7%, passes |
| 5 pairs | 17.6%, fails | 1.8%, passes | 2.5%, passes | 1.6%, passes |
| 6 pairs | 17.6%, fails | 1.6%, passes | 2.6%, passes | 2.1%, passes |

The left side is called "paired", not "same location". Its two sensors were free to separate. All six choices put them at
one spot anyway, and all six mixed choices put them apart.

## Limitations

- **The trial shapes behind the score rarely match the readings.** The rule averages its score over the fit and two shapes
  stepped either way from it. At 11 of the 12 choices, neither passes the data check on the readings held at the time.
  One reaches 37 mm from the fit (C shape, mixed, pair 4), with 127 misfit per value against a limit of 1.26. The films draw
  them in purple and call them trial shapes, not nearby shapes. Whether shorter steps would choose other pairs was not tested.
- **The left star's choices rest on a stuck fit.** It fails at three pairs, and at pairs 5 and 6 it accepts no step. For
  those two choices both trial shapes cross themselves. Activity 24's own check, at 512 points, flags one of the two each
  time. The film says so in red. Star is unranked.
- **Its outline has a neck pinched shut** at four, five and six pairs, by 0.001 mm². It is drawn as saved.
- **The two sides differ in three ways:** who listens, how many readings there are, and the later positions. The films
  cannot separate these. One start, two shapes, one noise draw.
- The score maps show the saved 10° grid. The pick is refined off it, so it can lie between cells. Each map has its own scale.

## Checks

| Check | Result |
|---|---|
| Every file recorded by the run against its hash | All match |
| Same three pairs, circle and first readings on both sides | Yes |
| Each choice starts from the last saved outline of its own fit | Yes, all 12, exactly |
| Score of the 1,296 grid pairs and of the pick, 12 choices | All recompute (relative tolerance 10⁻⁷), and no grid pair beats the pick |
| Pair measured is the pair chosen; earlier readings unchanged | Yes, exactly |
| Each stage starts where the last ended; misfit and limit of 32 stages; area error and pass or fail at 16 pair counts | All recompute (10⁻⁸) |
| Both MP4s decoded in full | No errors, 2,112 frames each |
| Play in headless Chrome, 5 s: 1280 light, 720 dark, 390 phone width, and opened from disk | Full size, no dropped frames, no page errors |
| All seven step buttons, both shapes, stop after each step | Land where they should |
| Sideways scrolling, clipped buttons, small touch targets | None |
| Files of the private page against `page/` here | Same hashes, all six, and no others |
| Grid and free reference page | Still at version `1798568925-ed49` |

The private page itself was not opened in a browser. Its files are the ones tested here.

## Differences from the plan

- The films last 88 s, not about 87 s.
- They were rendered twice. The first version called the trial shapes "nearby" and said that one of the star's two crossed
  itself. That version never went on the private page.
- Transmitters stand just outside the ring line and receivers just inside where the two are apart. Sensors of different
  pairs came within 2° of each other and hid one another on the line itself. The angles are exact.

## Rebuild

Use the plan's commands. `prepare` and `page` take seconds. The full `render` took 1 min 26 s with twelve workers.
The page's own text holds typed statements, such as the 11 of 12 above. Its tables and most numbers come from `data.js`.

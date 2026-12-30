# The film of the measured rod shows a failed test, not a comparison

30 December 2026 · [Plan](plan.md) · [Activity 38, the fits](../38_choose_fresnel_pairs/results.md) · [Film script](../../../../experiments/choose_next_pair/video_measured_rod.py) · [Clock code](../../../../experiments/choose_next_pair/runtime_view/runtime.js)

**The page is made, in the standard format, but our rule never chose a link.** The shared three-link fit shrank to a tiny, dense shape whose
outline crosses itself. The film shows that shape, the failed choice, and the preset side going on for diagnosis only. I ran no fit.

![The first choice fails. The red ring marks where the outline crosses itself](figures/the_first_choice_fails.png)

## Where it is

| Page | Address | Version |
|---|---|---|
| 39, Failed measured rod test | https://claude.ai/artifact/J4UVvVPr1icMiWwffBmiAL | `1798663549-95d4` |

It is new and private to the user. Pages 26, 30 and 31 were not touched: `1798635371-ca19`, `1798636048-8fa9` and `1798636052-d72e`.

## What a viewer sees

| | Published rod | Shared fit, 3 links | Preset, 6 links |
|---|---:|---:|---:|
| Radius | 15 mm | 2.0 mm | 2.1 mm |
| Permittivity | 3 ± 0.3 | 55.7 | 53.9 |
| Area error | | 98.1% | 98.0% |
| Error on 144 withheld links | | 64.6% | 61.0% |
| Outline crosses itself | | **yes, from 3 GHz on** | no, but it came from one that does |
| Accumulated runtime, iterations | | 3.34 s, 217 | 4.11 s, 297 |

- **No score map exists.** Both maps stay empty, and each says why. On the right: “The choice of pair 4 failed, so no link was ever scored”.
- **No six against six.** The right half stays at three links. Title, corner label and closing line say that there is no comparison.
- **Pairs 4 and 5 change nothing** on the left. Pair 6 moves the outline.
- **The first attempt is a note on the page,** with its missed crossing at step 26. So is the discarded second attempt, which had already been
  compared with the withheld links. It ended at the same outline, to within a millionth of a millimetre.

![The last scene, with unequal links](figures/no_result_for_six_links.png)

## What differs from the simulated films

- The withheld error stands where the data check stood. There is no limit line and no pass or fail, because the noise is not known.
- The dashed outline is called “published rod”. Its place is approximate: a circle fitted earlier to all readings lies about 4 mm away.
- A fit below 5 mm fills the close-up as a whole. In the ring it would be a speck.
- Transmitters and receivers stand on two rings, 72 and 76 cm, in true proportion. The rod is drawn 10 times larger.
- The script also draws a score map with its blanks, for a run in which our rule does choose. That part was only tried on made-up records.

## Limits

- The clock leaves out the failed choice, at most 0.35 s, because its exact time was not saved. It also leaves out the lost attempts.
- The uploaded page itself was not opened in a browser. It holds the tested files. Only Chrome was tested.
- One rod, one start and one set of first links. The test says nothing about how well our rule chooses.

## Checks

| Check | Result |
|---|---|
| Hash of `film.json` as investigator-fresnel gave it, and the 24 hashes of its run | All match |
| Links, stages that join, totals, area errors from the outlines, withheld errors from the saved values at six links | Worked out again, all match |
| Crossings, with 65,536 points on two shifted grids | Agree with every saved flag |
| Film decoded in full | 1,385 frames, as planned |
| The film on each frame where the clock moves | It changes there. The two later preset places fade in from that frame |
| Colour in the two score maps, 14 scenes each | None |
| Clocks and tables against values worked out separately, seeking both ways and playing to the end at four times the speed | 126 checks, none failed |
| Page, full screen and fallback at 1280, 1920, 720, 390 and 844 px, and from disk | Nothing cut off, no jumps, no sideways scrolling |
| Page 31 with the changed clock code, at all 26 steps | The same clocks and tables |
| Served files against `page/` | Same hashes, all 6 |

**About the missed crossing.** On an archived copy, exact arithmetic confirmed it. The neck is so thin that a grid of points can step over it:
with 512, 1,024 or 4,096 points, shifting the grid by half a step changes the answer. A guard on one fixed grid is therefore not enough.

## Rebuild

Use the plan's commands. Rendering takes about half a minute with 18 workers. The clock code now also takes other frequencies, a preset side and
a stopped side. The published pages 26, 30 and 31 keep their own older copy of it.

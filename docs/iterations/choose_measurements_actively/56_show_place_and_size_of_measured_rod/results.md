# The page now shows why the same outline is 35% off in one place and under 5% in another

31 December 2026 · [Plan](plan.md) · [Activity 55, the results shown](../55_count_shared_error_once/results.md) · [Film script](../../../../experiments/choose_next_pair/video_matched_rod.py) · [Clock code](../../../../experiments/choose_next_pair/runtime_view/runtime.js)

**The 5% goal at the published place was missed on both sides, 35.42% and 34.93%.** With the rod centred on the fit, the same outlines are
4.17% and 4.71% off. Nearly all of the error is place, and which place is right is not settled. Neither way to pick links is ahead.
I ran no fit.

![The same final outline against the rod at three places](figures/same_outline_three_places.png)

## Where it is

| Page | Address | Version |
|---|---|---|
| 56, Measured rod, place and size | https://claude.ai/artifact/J4UVvVPr1icMiWwffBmiAL | `1798713947-48e8` |

Same address as activities 39 and 43, private to the user. The version before stays in
[`43_update_measured_rod_film/page/`](../43_update_measured_rod_film/page/). Pages 26, 30 and 31 were not touched: `1798635371-ca19`,
`1798636048-8fa9` and `1798636052-d72e`.

## What a viewer sees

| Six links each | Fixed pairs, left | Our rule, right |
|---|---:|---:|
| **Area error, published place (main measure)** | **35.42%** | **34.93%** |
| Area error, estimated centre | 4.17% | 4.71% |
| Area error, centred on the fit | 4.17% | 4.71% |
| Error on 144 withheld links | 17.75% | 17.85% |
| The same without the field factor | 24.30% | 24.64% |
| Radius, published 15 mm | 14.68 mm | 14.64 mm |
| Permittivity, published 3 ± 0.3 | 3.61 | 3.64 |
| Fitting + choosing | 0.431 + 0 s | 0.431 + 0.022 s |
| Iterations | 20 | 20 |

- **Why 35%:** the fitted centres lie 4.22 and 4.17 mm from the published one. Two perfect disks that far apart already differ by 35.7% and 35.3%.
- **Why under 5%:** in the other two places the outline lies inside the rod. Only a slightly smaller radius is left.
- **Three links already gave this result:** 35.4% and 4.6%. Pairs 4 to 6 hardly changed either number.
- **Most scores are exactly zero.** Only links with the 120° angle of the starting links can score above zero. The fixed links span 120° too,
  so both sides hold the same kind of link. That may be why they agree. This was not tested.

![Three kinds of cell: above zero, exactly zero and not scored](figures/most_links_score_zero.png)

## Which place is right

![Centre of the rod by six sources](figures/centres_of_the_rod.png)

A shift of 0.589 mm uses up the whole 5%. Two papers on the same file put the rod 2 mm apart. The starting phases, all readings and both fits
point about 4 mm away from the published place, but they share one set-up and can share one error. Only an independent survey of the
mounting could tell.

## Changes from the plan

- The page also lists the centres in a small map, and the last film's scores beside the versions of the night.
- The scores of the versions have two decimals, because two of them are 5.02% and 5.04% and would read as 5.0%.
- The page has a new title. The step table says “preset” where the film says “fixed”. That word is in the shared clock code, which I left.

## Limits

- One rod, one start, one set of first links. No ranking and no speed comparison.
- **5% did not hold in all repeats:** 4.71%, 4.58% and 5.35%. Leaving out one link changed the outline by up to 3.63%.
- Not a blind test. The same 144 links were scored after every version, and the estimated centre used them.
- Withheld errors exist at six links only, so the film cannot say whether pairs 4 to 6 helped there.
- The uploaded page itself was not opened in a browser. It holds the tested files. Only Chrome was tested.

## Checks

| Check | Result |
|---|---|
| `prepare`: hashes, links, joined stages, falling loss, clocks, picks, three area errors, withheld errors | All match, run before the film was made |
| Film decoded in full | 1,500 frames, 62.5 s, no error |
| The film on the 8 frames where the clocks move | It changes there, and not one frame before |
| Score maps against the saved scores at 39 moments | All match. At worst 98.8% of the clear cells of a kind are told right. The left map stays empty |
| Clocks and tables against values worked out from the raw records, seeking both ways and playing to the end | 92 checks, none failed |
| Page, full screen and fallback at 1280, 1920, 720, 390 and 844 px, and from disk | Nothing cut off, no jumps, no sideways scrolling |
| Text and tables inside their margins at 360, 390, 720, 1280 and 1920 px, all 8 steps | None past the margin |
| Activity 43's page with the changed clock code | Its 132 checks still pass |
| Served files against `page/` | Same hashes, all 6 |

The first look at the page found a versions table 13 px past its margin on the phone, and a sentence that gave a 0.55 point difference as 0.5.
Both were corrected before the update.

## Rebuild

Use the plan's three commands. Rendering takes about 20 seconds with 18 workers. `index.html` is written by hand on top of `data.js`.

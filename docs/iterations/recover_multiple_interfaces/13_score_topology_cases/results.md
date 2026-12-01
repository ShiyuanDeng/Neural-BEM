# Topology cases: separate objects and cavities

Run on 1 December 2026 by `investigator-claude` (scoring, inputs, report) and W7 (the eight method packages). [Plan](plan.md), pushed at `5231918c1` before any input was built. The method is the locked finalist of [activity 12](../12_run_final_single_view_comparison/results.md), unchanged.

## Answer

**Several cylinders.** The 24 scored scenes hold 14 with one object and 10 with two. None has three or more. On the two-object scenes the finalist drew the right number of objects in 7 of 10 clean and 8 of 10 at 5% noise, and found 18 of the 20 objects. Its mean contrast error there is 0.316 clean and 0.319 noisy, against 0.190 and 0.215 on one-object scenes. It is better than either of its parts on the two-object scenes.

**Cavities.** The scored scenes hold no cavity, and the whole test archive holds none larger than one pixel, so I tested two made-up ones. The finalist did not recover an enclosed air cavity in either, clean or noisy. It drew the host and filled most of the cavity: the map averages 1.19 to 1.25 where the truth is 1.00. It invented no hole in the two solid controls.

These are four made-up scenes, one run each. They show what the locked method does there. They are not a rate.

## Part A: the 24 scored cases

No solve. Frozen maps and saved scores of activity 12, and the truth of these 24 cases only. The 23 reserve cases were not opened. [Script](../../../../experiments/score_topology_cases/break_down_final_cases.py) · [Per case](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/breakdown/per_case.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/breakdown/summary.json)

### What the truth maps hold

| Property | Cases of 24 |
|---|---|
| One object, by actual material support | 14 |
| Two objects | 10 |
| Three or more | 0 |
| Enclosed background, a true cavity | 0 |
| Filled core, material inside material | 1: c0872, a two-pixel patch of 1.23 inside 1.13 |
| More material values than objects: cylinders that touch or overlap | 9 |
| Hole made by the half-peak cut | 0 |
| Object dropped by the half-peak cut | 2: c0999 (an object at 1.01) and c0950 |

So the half-peak rule sees 16 one-object and 8 two-object scenes. The two rules differ only through faint objects.

### By actual material support

This reading is a scoring-only diagnostic. A map pixel counts as material at half the weakest true contrast of that scene. That level comes from the truth.

| Objects | Condition | Map | n | Right count | All matched, none false | Objects found | False objects | Overlap | Contrast error |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| One | Clean | Finalist | 14 | 14 | 14 | 14/14 | 0 | 0.94 | 0.190 |
| | | Boundary fit | 14 | 14 | 14 | 14/14 | 0 | 0.94 | 0.196 |
| | | April | 14 | 13 | 13 | 14/14 | 1 | 0.87 | 0.308 |
| One | 5% noise | Finalist | 14 | 14 | 14 | 14/14 | 0 | 0.93 | 0.215 |
| | | Boundary fit | 14 | 14 | 14 | 14/14 | 0 | 0.94 | 0.222 |
| | | April | 14 | 13 | 13 | 14/14 | 1 | 0.87 | 0.314 |
| Two | Clean | Finalist | 10 | 7 | 7 | 18/20 | 1 | 0.77 | 0.316 |
| | | Boundary fit | 10 | 5 | 5 | 13/20 | 1 | 0.53 | 0.496 |
| | | April | 10 | 5 | 5 | 19/20 | 9 | 0.71 | 0.369 |
| Two | 5% noise | Finalist | 10 | 8 | 8 | 18/20 | 0 | 0.78 | 0.319 |
| | | Boundary fit | 10 | 6 | 6 | 14/20 | 0 | 0.59 | 0.470 |
| | | April | 10 | 5 | 5 | 19/20 | 10 | 0.70 | 0.376 |

"April" is clipped April, the finalist's own part. April as released has the same supports and the same group errors to three decimals. Overlap is intersection over union of the two supports.

**Where the finalist miscounts two objects.**

- c0507, both conditions: two neighbouring objects come back as one. The finalist kept April there.
- c0999, both conditions: the object at 1.01 is not drawn. Its contrast is 0.01.
- c0290, clean: the boundary fit adds a third object.

**Why the finalist beats both parts on two objects.** The boundary fit alone returned an empty map in three of these scenes clean and two noisy. The finalist kept April there. April alone draws most objects but adds faint extra blobs, 9 and 10 of them at this level. The finalist kept the boundary fit in 7 of the 10 scenes and April in 3, in each condition.

**Holes.** The truth has none. Clean c0687 is the one false hole in a finalist map: the boundary fit drew a 22-pixel region at 1.004 inside its object, where the truth is material at 1.16. One clean April map, c0950, also closes around 8 pixels.

### By the published half-peak rule

A pixel counts above half of each image's own peak contrast. I recomputed the counts and overlaps; all 144 match the saved scores of activity 12.

| Objects | Condition | Map | n | Right count | Objects found | False objects | Overlap | Contrast error |
|---|---|---|---:|---:|---:|---:|---:|---:|
| One | Clean | Finalist | 16 | 15 | 16/16 | 1 | 0.92 | 0.202 |
| | | Boundary fit | 16 | 16 | 16/16 | 0 | 0.94 | 0.206 |
| | | April | 16 | 15 | 16/16 | 1 | 0.85 | 0.306 |
| One | 5% noise | Finalist | 16 | 16 | 16/16 | 0 | 0.92 | 0.222 |
| | | Boundary fit | 16 | 16 | 16/16 | 0 | 0.94 | 0.228 |
| | | April | 16 | 16 | 16/16 | 0 | 0.85 | 0.310 |
| Two | Clean | Finalist | 8 | 7 | 16/16 | 1 | 0.83 | 0.325 |
| | | Boundary fit | 8 | 4 | 10/16 | 1 | 0.56 | 0.550 |
| | | April | 8 | 6 | 16/16 | 8 | 0.66 | 0.389 |
| Two | 5% noise | Finalist | 8 | 6 | 15/16 | 2 | 0.77 | 0.331 |
| | | Boundary fit | 8 | 4 | 10/16 | 0 | 0.58 | 0.520 |
| | | April | 8 | 5 | 16/16 | 4 | 0.67 | 0.400 |

Under this rule the finalist's maps also show a few small holes of 1 to 4 pixels, all in maps it kept from April: c0872 in both conditions, c0507 and c0290 with noise. The c0687 hole appears here too.

Both readings agree on the main point. Two-object scenes are harder, and the finalist is ahead of both parts on them. The groups are small, so no interval is claimed.

### Three or more objects

The 24 scored scenes have none. One earlier example exists, and it is **not held-out evidence**: development case c0003, opened in activity 01, has three separate objects. In the frozen development scores of activity 09 the selector drew 3 of 3 by the half-peak rule, with overlap 0.85 clean and 0.94 noisy. [Activity 09 scores](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/per_case.csv)

## Part B: four made-up scenes

### What was run

| Step | Record |
|---|---|
| Scenes and rules fixed | [Plan](plan.md) at `5231918c1` |
| Eight neutral inputs released, random case names | `90af330b2`, [manifest](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/release_manifest.json), SHA-256 `1114b6e2…4397dfe` |
| W7 ran the locked package once per input: 32 maps, zero failures | `73817b6b1`, [receipts](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/method_receipts.json) |
| I checked all 32 maps against W7's hashes and froze them | `3914bc958`, [freeze](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/freeze.json), SHA-256 `b56bfd0b…ab1281e` |
| Source file with the scene order copied in, hash checked, maps scored | [Source](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/manufactured_source.json), SHA-256 `3e4182ea…b22e94` · [Scores](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/scores/summary.json) |

Until the freeze was pushed the source file sat outside the checkout. W7 states it opened no plan, scene code, truth or scene order before its freeze. The method lock hash in W7's receipts is the locked one.

**The data.** Each field comes from the release's pixel forward model. A dense solve agrees to 9e-8 or better on all four. The exact series for smooth circles differs by 1.7% to 2.4% on the given row; that is the staircase of the pixel scene. A cavity changes the given row by about 32% of the solid control's row, far above the 5% noise. [Builder](../../../../experiments/score_topology_cases/manufactured_scenes.py)

### What came back

![Truth and the maps of the finalist's two parts for the four made-up scenes, clean and with 5% noise](figures/topology_cases.png)

*The finalist's map is always one of its two parts; the blue frame marks which. Counts read a map at contrast 0.15. One colour scale.*

**Objects and holes, at contrast 0.15** (scoring-only level, half the true contrast):

| Scene | Condition | Finalist kept | Finalist | Boundary fit alone | April |
|---|---|---|---|---|---|
| Solid control | Clean | Boundary fit | 1 of 1, no hole | 1 of 1, no hole | 1 of 1, no hole |
| | 5% noise | Boundary fit | 1 of 1, no hole | 1 of 1, no hole | 1 of 1, no hole |
| Two cylinders | Clean | April | 2 of 2, no hole | Empty map: 2 missed | 2 of 2, no hole |
| | 5% noise | April | 2 of 2, no hole | Empty map: 2 missed | 2 of 2, no hole |
| Centred cavity | Clean | April | Host found. Cavity missed. 2 false holes | Empty map: all missed | As the finalist |
| | 5% noise | April | Host found. Cavity missed. 2 false holes | Empty map: all missed | As the finalist |
| Offset cavity | Clean | April | Host found, 1 false object. Cavity missed | Host found, poor shape. Cavity missed | As the finalist |
| | 5% noise | April | Host found. Cavity missed | Host found as a filled disc. Cavity missed | As the finalist |

**Totals for the finalist.** True cavities seen: 0 of 4 runs. False holes in the controls: 0 of 4 runs. Objects found: every true object in all 8 runs, with one false object. The boundary fit alone and April alone also saw 0 of 4 cavities and drew no hole in a control.

The half-peak reading gives the same verdicts: no enclosed hole in any map, both cylinders found, and two false objects in each April map of the offset cavity.

**Recovered permittivity in the cavity scenes.** Truth is 1.00 in the cavity and 1.30 in the wall. The dip is 1 for a perfect map and about 0 for a filled one.

| Scene | Condition | Map | Mean in cavity | Mean in wall | Dip | Dip of the same map's solid control, same pixels |
|---|---|---|---:|---:|---:|---:|
| Centred | Clean | Finalist (April) | 1.24 | 1.27 | 0.11 | −0.07 |
| Centred | 5% noise | Finalist (April) | 1.25 | 1.26 | 0.06 | −0.07 |
| Offset | Clean | Finalist (April) | 1.21 | 1.22 | 0.03 | −0.02 |
| Offset | 5% noise | Finalist (April) | 1.19 | 1.21 | 0.09 | −0.04 |
| Offset | Clean | Boundary fit | 1.10 | 1.22 | 0.57 | 0.00 |
| Offset | 5% noise | Boundary fit | 1.24 | 1.23 | −0.04 | 0.00 |

### Reading it

- **Centred cavity, a near miss that is still a miss.** April's map has a dark spot at the right place. At the 0.15 level it is an enclosed hole of 31 pixels clean and 27 noisy, all inside the true cavity of 125 pixels. That is 24.8% and 21.6% of the cavity. The rule fixed beforehand needs 25%, so both runs count as missed, the clean one by a single pixel. The second false hole is 4 pixels clean and 1 noisy.
- **Even that spot is not recovered air.** The map averages 1.24 over the cavity. The spot is small and the wall beside it overshoots to the cap of 1.5.
- **Offset cavity.** April shows an open dent, not a hole, and its cavity mean barely differs from the wall's. The clean boundary fit puts little material in the cavity (1.10) only because its one region sits to the side; its overlap with the host is 0.40 and its contrast error is 1.04, worse than an empty map. The finalist did not keep it.
- **The boundary fit drew no inner region here.** On the two cylinders and the centred cavity its first update failed its own check on held-back receivers, and it returned the empty map. On the offset cavity it stopped after one region. It can draw an inner near-air region: it did, wrongly, in scored case c0687.
- **The data do flag the cavity scenes.** The finalist's replayed field misses the given row by 1% clean and 5% noisy on the solid control, 10% and 13% on the two cylinders, and 18% to 23% on the four cavity runs. The method has no step that acts on this.
- **Contrast error of the finalist:** 0.09 and 0.08 on the solid control, 0.32 and 0.36 on the two cylinders, 0.73 and 0.78 on the centred cavity, 0.68 and 0.63 on the offset cavity. Each package took 2 to 9 s on one CPU thread.

## Failures and departures

- No package failed and no map was invalid. Four boundary-fit maps are empty; those are completed runs with a high error, not execution failures.
- My first scoring run wrote the score files and then stopped on a print-format error for an empty map. I fixed the print line and reran. Both score files have the same hashes before and after.
- An early note of mine counted 13 one-object scenes. The script gives 14 and 10; the tables use the script.

## Limits

- Four made-up scenes, one material value, one host size, one noise draw each. A different size, contrast or position could give another outcome.
- The scenes use the release's pixel forward model, as the release does. A smooth physical cylinder differs by about 2% in the field.
- The 0.15 level and the half-weakest-material level are scoring-only: they use the truth.
- Which scenes trained the April network was not available to me. Its published generator draws cylinders in the background. The known corpus holds no air cavity larger than one pixel: the [activity 01 inventory](../01_design_pipeline_extensions/dataset.md) of the 1,200-scene test archive found three enclosed background regions of one pixel each, in cases 353, 543 and 1008, and none larger under its connectivity rule. The 24 scored maps have none at all. A cavity of the size tested here is outside that known corpus.
- Part A groups hold 8 to 16 cases. The numbers describe these cases; no interval is claimed. There is no held-out scene with three or more objects.
- Nothing here changes the method, its settings or the activity 12 result.

## Evidence

- Code: [topology rules](../../../../experiments/score_topology_cases/topology.py) with [six tests](../../../../experiments/score_topology_cases/test_topology.py), [freeze and scoring](../../../../experiments/score_topology_cases/score_diagnostic.py), [figure](../../../../experiments/score_topology_cases/plot_topology.py).
- Per-map scores: [per_map.csv](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/scores/per_map.csv). Method packages with replay misfits and stop reasons: `results/multiple_interfaces/2026-12-01_score_topology_cases/cases/`.

# Why the released ring lost its hole

Run on 1 December 2026 by `investigator-claude` (control, release, freeze, scoring, report) and W7 (the four fits). [Plan](plan.md), pushed at `25e55b8f9` before the control was built. W7's side: [method plan](plan_method.md) and [method report](results_method.md).

This is a diagnostic on an open scene, MNIST test scene 3. It is not blind evidence and not a rate. The blind result of [activity 14](../14_reconstruct_a_released_ring/results.md) stands as reported.

## Answer

The hole was lost at the model choice, not in the data and not in the fit.

1. **The data carry it, for this fill.** Filling the hole changes transmitter 0's clean row by 64%.
2. **The fit finds it when told to look.** Given an outer boundary plus one free nested interface, from a plain centred start, the fit put the hole in the right place with the right value: 288 of 315 hole pixels shared, air at 1.00, wall at 2.18 against a true 2.14.
3. **On the filled copy it drew no hole.** The same nested model kept its inner region dense, at 1.99.
4. **What activity 14 lacked** is a step that proposes an inner region. Its solver only ever proposed another object outside.

One caution: held-back receivers also favoured the nested model on the filled copy, by a small margin. A better held-back fit alone does not say there is a hole. The fitted inner value did.

![The ring and its filled copy, each with the outer-only fit and the nested fit](figures/ring_diagnostic.png)

*One colour scale. Dashes: the ring's air region. Dots: its wall at half peak.*

## The filled control

| Fact | Value |
|---|---|
| Filled region | The hole enclosed by the wall at half the peak contrast: 315 pixels, the 162 air pixels and the graded inner skirt |
| Fill value | 2.138, the mean permittivity of the 763 true wall pixels |
| Rest of the scene | Unchanged pixel for pixel. The inner edge of the wall, a little below the fill, is kept |
| Topology | One object, no hole in the material, none at half the peak |
| True scene replayed against the released fields | 2.0e-6, limit 1e-4 |
| Control's field against a dense solve | 6.6e-7, limit 1e-5 |

**How much the fields change when the hole is filled.** Norm of the difference over the norm of the ring's field.

| Receivers | Change |
|---|---:|
| Transmitter 0, all 32 | 0.64 |
| Transmitter 0, the 24 fit receivers | 0.62 |
| Transmitter 0, the 8 held-back receivers | 0.72 |
| The other 15 transmitters | 0.59 |

For scale, the release's noise option is 5%. These are two fixed objects. The numbers show sensitivity to this one fill. They do not show that no other object gives the ring's row.

## What was run

| Step | Record |
|---|---|
| Plan and decision threshold fixed | `25e55b8f9` |
| Two neutral inputs released: `r1401`, the released row, and `f1501`, the control's row | `cd587a1e3`, [manifest](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/release_manifest.json), SHA-256 `e96ce433…4c4e5e` |
| W7 pinned its caller and settings, then ran four fits, one each | `e9138ee12`, `40da9e7b5`, endpoints frozen at `1787118db`, [receipts](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/method_receipts.json) at `5c621a1c0`, SHA-256 `1aaa2e7a…b11e88` |
| I checked the four maps against W7's hashes and froze them | `8f52efb39`, [freeze](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/freeze.json), SHA-256 `bc218446…f23a81` |
| The control's source was copied in and every map replayed | [Control](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/filled_control.json) · [Scores](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/scores/summary.json) |

**The fits, as W7 pinned them.** Nodal Kress boundary solver, 64 nodes per curve, slider updates, native bounds 1 to 2.5, one CPU thread, at most 160 fit units. Start: a circle of radius 0.50 m at the box centre, and for the nested model a concentric inner circle of radius 0.25 m. Only the 24 fit receivers entered the fit and its stopping. No fit saw a truth map, a mask or a label. Each took 2 to 5 s and finished within its caps.

The inputs were openly labelled, because their provenance is truthful, and W7 knew the scene from activity 14.

## Held-back receivers

Misfit of each frozen map, replayed with the release's pixel forward model. W7's own numbers, from its boundary solver, are beside mine.

| Input | Model | Held back, 8 | Fit rows, 24 | All 32 | Other 15 transmitters | W7's held back |
|---|---|---:|---:|---:|---:|---:|
| Ring | Outer only | 0.668 | 0.491 | 0.530 | 0.642 | 0.666 |
| Ring | Outer + nested | 0.171 | 0.118 | 0.130 | 0.292 | 0.165 |
| Filled copy | Outer only | 0.245 | 0.179 | 0.194 | 0.248 | 0.248 |
| Filled copy | Outer + nested | 0.186 | 0.200 | 0.197 | 0.299 | 0.182 |

**Signed difference, outer-only minus nested.** Positive means the nested model fits better.

| Input | Held back | Fit rows | All 32 | Other 15 transmitters | Passes the threshold |
|---|---:|---:|---:|---:|---|
| Ring | +0.497 | +0.373 | +0.400 | +0.350 | Yes |
| Filled copy | +0.059 | −0.021 | −0.003 | −0.051 | Yes, narrowly |

The diagnostic decision threshold was a held-back gain above 0.02 and above a tenth of the outer-only value. Both inputs pass it. On the ring the gain is eight times larger and every group agrees. On the filled copy only the held-back group improves; the fit rows and the other 15 transmitters get slightly worse.

## The maps

**The ring.** Truth: air 1.00, wall mean 2.14, hole at the wall level 315 pixels.

| | Outer only | Outer + nested |
|---|---:|---:|
| Hole seen, both readings | No | Yes |
| Map hole | 0 pixels | 318 pixels |
| Shared with the true hole | 0 | 288, overlap 0.83 |
| Air pixels inside the map hole, of 162 | 0 | 162 |
| False holes | 0 | 0 |
| Mean permittivity over the air | 1.88 | 1.00 |
| Mean permittivity over the wall | 1.56 | 2.18 |
| Overlap of the wall supports | 0.42 | 0.79 |
| Contrast error | 0.787 | 0.482 |

W7's fitted inner interface sits at (0.026, −0.061) m with equivalent radius 0.320 m. The true hole at the wall level sits at (0.025, −0.067) m with 0.318 m. The fitted core value is 1.000, which is the lower bound; the host is 2.34.

**The filled copy.** Truth: 2.14 in the filled region, wall mean 2.14.

| | Outer only | Outer + nested |
|---|---:|---:|
| False holes, both readings | 0 | 0 |
| Mean permittivity over the filled region | 2.15 | 2.02 |
| Mean permittivity over the wall | 2.08 | 2.15 |
| Overlap of the wall supports | 0.89 | 0.88 |
| Contrast error | 0.314 | 0.362 |

The nested fit of the copy has a core at 1.99 inside a host at 2.33. That is material inside material, not a hole. The outer-only map is the better one here.

## A two-level stand-in, scoring only

The true wall mask filled with 2.138, background elsewhere, replayed with no fit. It was fixed in the plan at the coordinator's request.

| | Two-level stand-in at the true geometry | Nested fit of the ring |
|---|---:|---:|
| Held back, 8 | 0.184 | 0.171 |
| All 32 | 0.176 | 0.130 |
| Other 15 transmitters | 0.196 | 0.292 |
| Contrast error | 0.262 | 0.482 |

A uniform ring at the known geometry still misses the released row by about 18%. That is one cost of treating this graded digit as two levels. The nested fit's misfit on transmitter 0 is at that level. It is not a bound on any fit.

## Reading it

- **Pattern in the plan's table:** "the row changes, the nested fit is preferred on the ring, and it places the hole". The missing step is proposing an inner region.
- **The last row applies in part.** The nested model was also preferred on the filled copy by the held-back threshold. It drew no hole there. So a held-back gain is not enough to accept a cavity; the fitted inner value separates the two cases here, 1.00 against 1.99.
- **Why activity 14 missed it.** Its multi-interface solver accepted one body and then proposed a second object outside it. An inner region was never tried.
- **The start was friendly.** The digit is centred, and the generic start, 0.50 m outside and 0.25 m inside, is close to the true sizes, about 0.6 m and 0.32 m. An off-centre ring is not tested.

## Next decision

**Recommended: a small blind replication, then the solver step.**

1. Run this same four-fit design, blind, on the next five zeros that pass the activity 14 rule in archive order, each with its filled copy, clean and at 5% noise. About 40 fits of a few seconds. Fix beforehand that a cavity is accepted from the fitted inner value, not from the held-back gain alone.
2. If the ring holes come back and the copies stay solid, build the missing step into the multi-interface solver: after a body is accepted, propose one inner region and keep it only under that rule. That is a change to the maintained solver and needs the coordinator's approval.

The alternative is to build the proposal step now on the strength of one open scene. I advise against it: one scene, one friendly start and one fill do not yet fix the acceptance rule.

## Failures and departures

- No fit failed. All four maps are valid and finished within their caps.
- I ran my freeze once before W7's receipts file was on the remote, did not commit it, and ran it again after the push. The freeze hash is the same.
- The fitted core value on the ring is at the lower bound, 1.0.

## Limits

- One open scene, one fill value, one start per model, clean rows, one run each.
- The scene's truth was known to both agents. No truth reached the fits, but this is not a blind result.
- The decision threshold is a diagnostic choice. The staircase gap from activity 13 gave its scale only and does not bound a boundary model's error on a graded digit.
- Nothing here shows what one view can recover in general. It shows that this ring's row differs from its filled copy's, and that a supplied nested model fits each as described.
- No reserve case, no other scene and no tuning. Activities 12 and 14 are unchanged.

## Evidence

- Code: [control, freeze and scoring](../../../../experiments/diagnose_ring_recovery/ring_diagnostic.py) with [four tests](../../../../experiments/diagnose_ring_recovery/test_ring_diagnostic.py), [figure](../../../../experiments/diagnose_ring_recovery/plot_diagnostic.py).
- Fitted scenes, held-back replays and endpoint checks: `results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/`.

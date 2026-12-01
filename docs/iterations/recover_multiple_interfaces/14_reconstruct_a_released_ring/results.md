# A released ring from one transmitter

Run on 1 December 2026 by `investigator-claude` (specimen, release, freeze, scoring, report) and W7 (the two reconstructions). [Plan](plan.md), pushed at `caeec9ad8` before any MNIST truth map was read case by case.

## Answer

There is a released ring, and neither Fourier-boundary solver shows its hole from one transmitter.

- **The ring.** Scene 3 of the SingleTX-EISP MNIST test set, a zero. It is the first zero in the archive and it passed every test. Its air region has 162 pixels, about 0.5 m across.
- **Fourier-boundary multi-interface solver, native bounds.** One filled region over the digit at permittivity 1.70. No hole and no inner interface. Contrast error 0.73.
- **Modal Müller + slider.** One small strong region on the transmitter side, beside the digit. No hole. Contrast error 1.10, worse than an empty map. It stopped at its 120 s cap.
- **The frozen hybrid** refused the native material range before any inference, so it has no map here.

One scene, one clean row, one run each. It is not a rate.

![Truth, the Fourier-boundary result and the modal Müller + slider result for the released ring](figures/released_ring.png)

*One colour scale. Dashes mark the true air region; dots mark the true wall at half its peak.*

## The specimen

| Fact | Value |
|---|---|
| Release | SingleTX-EISP MNIST test archive, SHA-256 `b9ce188b…fbfca8`. Read-only local copy; its sibling CYLINDER file has the verified release digest. Not checked against the public zip itself |
| Rule | First scene in archive order with label 0, one object, one enclosed region of exact background with at least 50 pixels and room for a 3-pixel disc, and a wall that still closes at half its peak |
| Chosen | Index 3, label 0. No zero comes before it, so no scene was passed over |
| Air region | 162 pixels at exactly 1.00. A 5-pixel disc fits. It spans about 0.5 m each way; the wavelength is 0.75 m |
| Wall | 763 pixels at or above half the peak contrast, mean permittivity 2.14. Peak 2.30. All material: 1,274 pixels |
| Hole at the wall level | 315 pixels: the air and the graded inner skirt |
| Data check | The pixel forward model reproduces the scene's released 32 × 16 fields to 2.0e-6 |

**Against the CYLINDER-frozen assumptions.** The acquisition is the same; the nine acquisition arrays are bit-identical in the two archives. The material is not: this scene peaks at 2.30, and the finalist of activity 12 was locked to a cap of 1.5. The native range, 1.0 to 2.5, was used for both maps.

## What was run

| Step | Record |
|---|---|
| Plan, selection rule and ring scores fixed | `caeec9ad8` |
| One neutral input released: the released clean row of transmitter 0, unchanged, case name `r1401`, no label | `3aa1a1cd4`, [manifest](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/release_manifest.json), SHA-256 `017986d7…a6d59d` |
| W7 pinned the modal caller, then ran each agreed call once | `37518b5b2`, `d63d8eb59`, [receipts](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/method_receipts.json), SHA-256 `7ea2e255…ed59600` |
| I checked both maps against W7's hashes and froze them | `7f3376c4c`, [freeze](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/freeze.json), SHA-256 `df8a3459…f46a29` |
| The sealed specimen record was copied in and the truth read | [Specimen](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/specimen.json), SHA-256 `3678981a…80bc2b` · [Scores](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/scores/summary.json) |

The index stayed outside the checkout until the freeze was pushed. W7 was given the file, its hash and the output folder only.

**The calls**, fixed by W7 with the coordinator before the release:

| Map | Call | Settings that matter |
|---|---|---|
| Fourier-boundary multi-interface solver | `experiments.reconstruct_single_view.run --arm bounded_raw --budget-endpoint last_accepted` | The unchanged algorithm of activity 12's boundary fit. Bounds 1 to 2.5 from the file. Its settings differ from CYLINDER in the bounds only |
| Modal Müller + slider | `experiments.reconstruct_single_view.run_modal_reference` | One enclosing boundary with a uniform interior. One centred 0.065 m circle to start, recovered contrast, band-1 warm-up, no localization, all 32 samples. Benchmark caps: 13,412 work units and 120 s |
| Frozen hybrid | Its own input check only | It requires the range 1 to 1.5 and stopped before computing any candidate. [Refusal receipt](../../../../results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/cases/r1401/hybrid_compatibility.json) |

## Scores

Truth values: air 1.00, wall mean 2.14. Both readings of a map give the same hole verdict, so one row covers both.

| | Fourier-boundary solver | Modal Müller + slider |
|---|---:|---:|
| Hole seen | No | No |
| Map hole area | 0 pixels | 0 pixels |
| Overlap with the true hole at the wall level, 315 pixels | 0 | 0 |
| Air pixels inside a map hole, of 162 | 0 | 0 |
| False holes | 0 | 0 |
| Interfaces returned | 1 outer, no inner | 1 outer, no inner |
| Region drawn | 1,266 pixels at 1.70 | 312 pixels at 2.38 |
| Overlap of that region with the true material | 0.57 | 0.13 |
| Overlap of the wall supports, truth level | 0.45 | 0.11 |
| Mean permittivity over the air pixels | 1.70 | 1.01 |
| Mean permittivity over the true wall | 1.57 | 1.19 |
| Dip | −0.22 | 0.95 |
| Contrast error | 0.733 | 1.099 |
| Time, one CPU thread | 7.2 s | 120.7 s |
| Stop | One update accepted, the next refused | Time cap; last accepted endpoint kept |

Overlap is intersection over union. An empty map has contrast error 1.

## Reading it

- **The object count is right and the ring is not.** Each map has one object where the truth has one. That says nothing about the hole. Neither map has an enclosed hole, and neither solver returned an inner interface.
- **The Fourier-boundary solver filled the ring.** Its single region covers all 162 air pixels. Its one material value, 1.70, sits between the air and the wall, close to the mean over all true material, 1.78. The digit's top and right edge are cut off and the left side is overdrawn.
- **It did not try an inner region.** Its second proposal was another object outside the first, near (0.46, 0) m, and its own check refused it. After the fit its field still misses the held-back receivers by 0.87 and 0.42.
- **The modal solver's dip of 0.95 is not a recovered hole.** Its region lies beside the hole, so the air pixels are simply empty. The wall is almost empty too, at 1.19 against 2.14.
- **The modal run is a budget stop.** It reached the 120 s cap in the sixth stage of its ladder and kept the last accepted endpoint, from the fifth. W7 fixed the caps before the call. A longer run was not tried.
- **This scene is harder than the made-up cavities of activity 13.** Its contrast peaks at 1.30, against 0.30 there, and its material is graded while both solvers draw one uniform region.

## Failures and departures

- No call failed. Both maps are valid. The modal map is a budget-stopped endpoint and is labelled so.
- The hybrid did not run. Its refusal is recorded; nothing was swapped or retrained to make it run.
- Before the plan was pushed I changed the hole rule to compare a map's hole with the truth's hole at the same level. Without that a perfect map of a graded digit could fail. No reconstruction existed then.
- I froze the maps from W7's pushed receipts a moment before its message arrived. The hashes in the message are the ones I froze.

## Limits

- One scene and one clean row. Another zero, a noisy row, or more transmitters could give another outcome.
- The archive was taken as the release from its folder layout and its sibling's verified digest, not from the public zip.
- The rule picks the first qualifying zero. It says nothing about how typical this one is; 100 of the 1,200 scenes are zeros.
- The modal result is one start under one time cap.
- The levels used to read a map come from the truth. They are scoring-only.
- Nothing here changes the method or the activity 12 result. The CYLINDER reserve was not touched.

## Evidence

- Code: [selection, freeze and scoring](../../../../experiments/reconstruct_a_released_ring/released_ring.py) with [five tests](../../../../experiments/reconstruct_a_released_ring/test_released_ring.py), [figure](../../../../experiments/reconstruct_a_released_ring/plot_ring.py). Hole and object rules: [topology](../../../../experiments/score_topology_cases/topology.py).
- Interface records and solver logs: `results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring/cases/r1401/`.

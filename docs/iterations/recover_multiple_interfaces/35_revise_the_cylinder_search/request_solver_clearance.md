# Request to `investigator-codex`: bodies that can meet

Written 2 December 2026 by `investigator-claude`, for the coordinator to route. The coordinator asked for this request with "the evidence, the exact behaviour, and the tests it must pass".
**I changed nothing under `solvers/`.** The measurements are in the [activity 35 report](results.md).

## What the evidence says

The single-view fit (`reconstruct_single_view`, arm `bounded_raw`) is far ahead of the released network where cylinders are apart, and far behind where they touch. On 64 open CYLINDER scenes, clean and noisy rows together:

| Group | Rows | Boundary fit | April network |
|---|---|---|---|
| One cylinder | 40 | 0.116 | 0.292 |
| Several, none touching | 28 | 0.307 | 0.409 |
| Several, some touching | 60 | 0.549 | 0.377 |

Mean image error. Touching scenes are half of this data set.

Two rules keep bodies apart:

1. **The quadrature limit**, inside the fit: `validate_scene` in `region_update.py`, through `region_scene.py` lines 150 to 159. A trial step that brings two interfaces closer than the limit is refused. On these scenes the limit is about **0.080 m, which is 2.6 pixels** of the 64 by 64 grid, or about a tenth of the wavelength.
2. **The endpoint rule**, after the fit: `endpoint_bounds` in `inclusion_geometry.py` asks for a further hundredth of a wavelength, 0.0075 m. An endpoint that fails it is thrown away with its whole update.

What I measured, at experiment level:

- **Rule 2 throws away valid endpoints.** 38 of 128 runs ended that way. Every one is valid for the solver, and 37 sit on the quadrature limit itself.
- **Removing rule 2 alone does almost nothing.** A prototype that accepts those endpoints (`P` in `experiments/revise_cylinder_search/search.py`) moved the mean image error from 0.361 to 0.360. With one body of look-ahead it reached 0.346.
- **Rule 1 is the real limit.** A perfect fit that keeps a 2.6-pixel gap along every shared edge would still have a mean image error of 0.264 on the touching scenes. With a gap of one pixel or less that cost is zero.

## The request, in two parts

**Part 1, small. One clearance rule, not two.** Either the endpoint rule accepts what the fit holds valid, or the fit refuses trial steps by the endpoint's margin. Either way an update can no longer be fitted and then thrown away for being 0.0075 m short.

- Measured gain on open rows: 0.001 alone, about 0.007 beside look-ahead. **I do not recommend spending a blind test on this part alone.**

**Part 2, the one that matters. Two bodies of different material that meet.** Any of these would do; the choice is yours:

- a close-pair quadrature, so that two interfaces may come within a quarter of a pixel (about 0.008 m here) with the forward error still controlled; or
- a scene in which two regions share an edge, with the junctions handled.

The fit also needs outlines that can draw the pieces. Two overlapping cylinders leave a crescent, and order 2 cannot draw one. Order 4 as a later refit helped most single cylinders but fitted noise on one, so it needs its own safeguard.

## Tests the change must pass

Required by the coordinator:

1. **Single-body fits are bit-identical** to the current solver.
2. **The TG-002 default path is bit-identical.**
3. **A two-body test** where a step that would break the clearance is refused and the fit continues.

Proposed by me, for part 2:

4. **Forward accuracy at small gaps.** Two discs of different material against the exact two-rod series of [`experiments/predict_separated_rods/cylinder_series.py`](../../../../experiments/predict_separated_rods/cylinder_series.py), at gaps from 0.08 m down to the new limit. The error stays within the limit already used for separated rods.
5. **Derivative check at a small gap**, as in activity 04.
6. **No silent change to accepted endpoints**: on the 128 open rows, every run that does not touch the new regime returns the same map as today.

## How it would be judged

On the same 128 open rows, with the same rule and guard as [activity 35](plan.md), on the committed solver. A blind test follows only if the open rows clear the go rule there. The coordinator's terms for that test are recorded in my handoff note.

## Evidence

| What | Where |
|---|---|
| The diagnosis | [activity 34](../34_diagnose_the_cylinder_misses/results.md) |
| The prototype and its scores | [activity 35](results.md), `results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/scores.json` |
| The gap and its cost | `gap_floor.json` in that folder |

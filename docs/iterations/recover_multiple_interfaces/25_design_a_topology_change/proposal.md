# Design a topology change for the cavity fit

Written 1 December 2026 by `investigator-claude`. A design note: no fit was run and no code was changed. The numbers come from the saved results of activities [19](../19_test_the_fine_mesh/results.md) and [24](../24_fit_curves_with_known_materials/results.md).

The user asked for something smarter than to "try two topologies at the same time and decide last".

## What is wrong now

- **The two fits are unrelated.** Both start from circles. On three clean filled copies the nested fit ended with an air core and a held-back misfit of 1.28 to 1.51, against 0.57 to 0.90 for the solid fit.
- **The cavity is read from a fitted core value.** 7 of the 9 missed ring rows of activity 19 fail only the tests on that value.
- **Free materials trap the fit.** With both materials fixed, activity 24 ended lower on 6 of 10 clean rings and saw the hole on 10 of 10.

## Candidates

### 1. Spawn an air hole where the data ask for one (recommended)

- **Idea.** Fit the solid. Then compute, at every point inside it, how the misfit would change if a small air disc were put there: the topological derivative. Seed an air circle at the most negative spot and continue the fit. Solid and cavity become two points on one path.
- **Sources and chain.** Carpio et al. (2019) do this in our setting, one incident direction and one frequency: the map creates and removes components and holes, and a Gauss–Newton boundary fit refines them. Park (2017) gives the formula, the product of the forward and adjoint fields. That is B7 read inside the object instead of on its boundary ([`_shape_columns`](../../../../solvers/bem_inverse/continuation/region_forward.py#L124)), used at C12 to edit the stored scene of A1. It is not on the default path: region fits are the opt-in nodal Kress path.
- **Needs, cost, failure.** No solver change: the [reciprocal solve](../../../../solvers/bem_inverse/continuation/region_forward.py#L88), the [interior field evaluator](../../../../solvers/gpr_bem_kress/multicomponent.py#L1522) and a [`fit_regions`](../../../../solvers/bem_inverse/region_fit.py#L362) restart with the core not free all exist. It costs one reciprocal solve, then one continued fit in place of a second fit from circles. The formula is for small holes, and these are about a wavelength across. Park finds one-direction maps poor, and Carpio et al. find the map stalls without the boundary fit.

### 2. Tie the inner curve to the outer one

- **Idea.** Store the inner curve as the outer one moved inward by a positive wall thickness, so the two cannot cross.
- **Sources and chain.** No source read; Haddar and Kress (2005) did not load. It changes A1, B6 and the geometry update ([`build_trial`](../../../../solvers/bem_inverse/region_update.py#L218)).
- **Needs, cost, failure.** A new update space in the region fit; the slider stays; no extra solves. It cannot shrink to "no hole" and folds on thick walls. Its gain looks capped: halving the closeness limit with 128 nodes gained one ring of ten, and with materials fixed 8 of 10 fits had no refused move.

### 3. Split and merge by overlapping curves

- **Idea.** Define the object as solid A minus air region B. B inside A is a ring; B cutting across A gives two objects. One family covers cavities and two cylinders.
- **Sources and chain.** Aghasi, Kilmer and Miller (2011): a level set of a few bump functions changes topology with no separate step and suits Levenberg–Marquardt. Ebenfelt, Khavinson and Shapiro (2010): lemniscates, the classic curves that split in two, approximate any smooth closed curve. It replaces A1 and B6.
- **Needs, cost, failure.** Nodes are traced from a zero level and refitted to Fourier curves at every trial; the slider and bands do not apply as they stand. Nodal Kress refuses curves that touch ([`RegionScene.nodes`](../../../../solvers/bem_inverse/region_scene.py#L140)), which is the state a split passes through. It is the largest change and the only one that covers two objects.

## Recommendation

Candidate 1, with the spawned core fixed at air and the host never moved together with the curves. It answers the three faults, has a precedent in our setting, and needs no solver change. Candidate 3 waits for a two-object question.

## One test

On the 40 open rows of activity 19 (10 rings and 10 filled copies, clean and 5% noise), from each saved outer-only endpoint:

1. Compute the map inside the fitted curve from the 24 fit receivers.
2. Seed an air circle on the patch where the map stays below 0.85 of its minimum, the fraction Carpio et al. use. Its radius is at least 0.10 m.
3. Continue `fit_regions` with both curves free and the core fixed at 1. Refit the host alone after seeding and between the two stages. Bands, moves and work cap are those of activity 19.
4. Call a cavity if the held-back misfit beats the solid's by the frozen margins and the hole radius is at least 0.10 m. The core tests go, because the core is air.

- **Against:** the frozen two-fit calls on the same rows: 6 of 10 clean and 5 of 10 noisy rings found, no hole in the 20 copy rows.
- **It passes if** it finds at least 8 of 10 clean and 7 of 10 noisy rings, with no hole in any copy row.
- **It stops before any fit if** the map's minimum lies outside the true air region on 3 or more of the 10 clean rings.
- **Budget:** 40 maps and at most 40 fits, one start, no retries, about three CPU-minutes in all.
- These rows are open, so a pass only earns a blind test on fresh zeros from index 306. A fail keeps the two-fit rule.

## Sources

Read today, in the parts named:

- A. Carpio, T. G. Dimiduk, F. Le Louër, M. L. Rapún, "When topological derivatives met regularized Gauss-Newton iterations in holographic 3D imaging", J. Comput. Phys. 388 (2019) 224–251, [arXiv:1903.12202](https://arxiv.org/abs/1903.12202). Abstract, sections 1, 3.2, 5 and 7.
- W.-K. Park, "Topological derivative-based technique for imaging thin inhomogeneities with few incident directions", [arXiv:1704.03583](https://arxiv.org/abs/1704.03583) (2017). Sections 1, 2 and 5.
- A. Aghasi, M. Kilmer, E. L. Miller, "Parametric level set methods for inverse problems", SIAM J. Imaging Sci. (2011), doi 10.1137/100800208, [arXiv:1007.2467](https://arxiv.org/abs/1007.2467). Abstract, section 1 and the start of section 5.
- P. Ebenfelt, D. Khavinson, H. S. Shapiro, "Two-dimensional shapes and lemniscates", [arXiv:1003.4567](https://arxiv.org/abs/1003.4567) (2010). Section 1 and the start of section 2.

Not read, so nothing above rests on it: Haddar and Kress, "Conformal mappings and inverse boundary value problems", Inverse Problems 21 (2005) 935.

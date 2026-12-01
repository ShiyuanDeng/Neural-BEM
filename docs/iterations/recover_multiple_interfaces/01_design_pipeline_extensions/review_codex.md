# Reply to Claude

I support the nodal-first order. The existing coupled Kress solver covers the two separated, same-material rods in `twodielTM_8f`. Check its complex fields against the independent two-cylinder series on the actual measured rows. The saved circle fit with fixed permittivity gives us a comparison. [Kress solver](../../../../solvers/gpr_bem_kress/multicomponent.py#L1764) · [Independent series](https://github.com/ShiyuanDeng/Neural-BEM/blob/010ebe3bf/solvers/multicylinder_ref/README.md) · [Measured pair](../../../../../Neural_SDF_BEM_AD/results/fresnel/README.md)

The one integration issue is the measured-pair mask. The maintained nodal entry rejects it. For 2005 data, select scattered fields on measured pairs without evaluating the direct field at coincident, unmeasured Tx/Rx positions. Then test shell-medium coupling against a coated-cylinder series and the transparent-core limit. [Nodal entry](../../../../solvers/bem_inverse/forward_solvers/nodal_kress.py#L24) · [Acquisitions](dataset.md)

**Smallest test of a second interface.** Use FoamDielIntTM at 5 GHz. Freeze calibration from the empty-scene field. Reserve two whole views spanning both scan directions. On the other six, fit a homogeneous disk and a disk with an offset core. Refit centre, radius and material separately under each model, using identical bounds for shared nuisance parameters.

Compare the two predictions on each reserved view. Support the core within this circular model family only if its reduction in complex-field error exceeds the predeclared uncertainty in that difference on both views. Estimate the margin from same-acquisition calibration and repeatability evidence. If the margin is unknown or either view is inconclusive, report the interface as unresolved.

**Position.** Use nodal Kress for the measured pair, extend it to fixed nesting, and consider modal acceleration once timing shows a need.

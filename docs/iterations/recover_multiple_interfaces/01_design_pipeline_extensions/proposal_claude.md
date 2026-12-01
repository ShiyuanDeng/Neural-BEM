# Proposal (Claude): fit a fixed scene of curves first, and test it on the Fresnel rods

Written 30 November 2026 by `investigator-claude`, independently of the other proposal.
Zero fits were run. No production file was edited. Evidence came from four read-only subagents
(code path, legacy work, dataset provenance, theory) and my own spot checks of the files linked below.

## 1. Recommendation

1. **Add a scene.** A scene is a fixed list of closed Fourier curves, a nesting tree, and one
   permittivity per region. The same A1–C12 chain fits it. Count and nesting are given.
2. **Build the physics on the nodal path first.** `gpr_bem_kress/multicomponent.py` already solves
   several separate curves in one system. It needs nesting and one material per region.
3. **Before any solver edit, check the measured files against exact circle scenes.** This costs no
   shape fit and tells us whether the measured nested case can test anything.
4. **Do not rebuild an automatic topology controller now.** Compare a short declared list of
   topologies instead. The September controller never passed more than 8 of 12 scenes.
5. **SingleTx is a learning benchmark, not a measurement.** Its only measured part is three
   Institut Fresnel 2005 targets at 5 GHz. Use the original Fresnel files, which have nine frequencies.

What the measured data can show: the count, nesting, size and permittivity of circular rods.
What they cannot show: cavities, non-circular nested shapes, touching bodies, or position to
better than about 5 mm.

## 2. SingleTx traced to its source

| Item | Finding | Source |
|---|---|---|
| What it is | Code for “Electromagnetic Inverse Scattering from a Single Transmitter”, arXiv:2506.21349. A learned method. The repository has no licence and ships no data. | [arXiv](https://arxiv.org/abs/2506.21349), [repository](https://github.com/gomenei/SingleTX-EISP) |
| Synthetic 2D sets | “Circular” and “MNIST”: one frequency (400 MHz), 16 transmitters and 32 receivers on a 3 m circle, 2 m region, method-of-moments data, 64×64 pixel truth. | arXiv text; local pickle `/home/drdeng/Gau-Gal/data/singletx/cylinder/cylinder_test.pkl` |
| Measured set (“IF”) | Fresnel 2005 `FoamDielExt`, `FoamDielInt`, `FoamTwinDiel`, **5 GHz only**, 8, 8 and 18 views, 241 receivers, rasterised nominal truth. | arXiv text; local `/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/IF/` |
| “Single transmitter” | Transmitter index 0 of the same data. For the Fresnel sets, one view of a rotated target. | arXiv text and repository configs |
| “Case 8” | Our own label: Circular test sample 8, one homogeneous object. Not a SingleTx term. | [GGB-002 record](../../../../../Neural_SDF_BEM_AD/results/validation/cleaned_interfaces/GGB-002/README.md) |
| Our use so far | `2D-MOM-ESI` reproduces the official fields to about 2e-6. Scoring borrows its metric. No multi-object SingleTx case has been fitted with BEM. | [2D-MOM-ESI README](../../../../2D-MOM-ESI/README.md), [scoring.py](../../../../experiments/comparison/scoring.py) |

### Geometry classes that really exist

| Data | Class | Measured? | Truth |
|---|---|---|---|
| Fresnel 2001 `dielTM_dec8f` | One rod, radius 15 mm, ε 3 ± 0.3 | Yes | Nominal, “about 30 mm” off centre |
| Fresnel 2001 `twodielTM_8f` | **Two separate equal rods**, centres 90 mm apart, 60 mm gap | Yes | Nominal |
| Fresnel 2005 `FoamDielInt` | **Rod nested in a foam host.** Foam ⌀80 mm, ε 1.45 ± 0.15. Rod ⌀31 mm, ε 3 ± 0.3, 5 mm off centre | Yes | Nominal, placed to “better than 5 mm” |
| Fresnel 2005 `FoamDielExt` | Rod **touching** the foam from outside | Yes | Nominal |
| Fresnel 2005 `FoamTwinDiel` | One nested rod plus one touching rod | Yes | Nominal |
| Fresnel 2005 `FoamMetExt`, 2001 `rectTM`, `uTM` | Metal | Yes | Nominal |
| SingleTx Circular test (1200) | 388 single, 563 with 2–4 separate parts, 441 with adjoining regions, 8 nested, 3 with a background pocket (classes overlap; counted from the truth maps) | No | Pixels |
| SingleTx MNIST test (1200) | Graded permittivity, not piecewise constant. 427 enclose a background pocket | No | Pixels |

- **No measured target is a cavity.** `FoamDielInt` is a denser rod in a lighter host, not a void.
- **The only measured separate pair is `twodielTM_8f`.** Every 2005 “external” object touches the foam.
- All measured dielectric targets are circles. They cannot test recovery of shape detail.

Fresnel acquisition, from the papers shipped with the local files
([2001](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_first_opus/pdf1.pdf),
[2005](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_second_opus/pdf2II.pdf)):

| | 2001 | 2005 |
|---|---|---|
| Frequencies | 1–8 GHz, step 1 (dielectric files) | 2–10 GHz, step 1 |
| Views | 36, every 10° | 8 (`Int`, `Ext`) or 18 (`Twin`) |
| Receivers per view | 49, every 5°, none within 60° of the source | 241, every 1°, none within 60° of the source |
| Radii | source 720 ± 3 mm, receiver 760 ± 3 mm | 1.67 m for both |
| Files | total and incident field per row, exp(+iωt) | same seven columns; exp(+iωt) by a phase check on the data |
| Incident field | measured on the receiver arc only | one measured view, repeated for every source |

All files are on this machine under `/home/drdeng/neural_bem_external/CC-CSI/FresnelData/`. I checked the
2005 `FoamDielIntTM` header: “9 (2 --> 10 GHz, step 1 GHz)”, “Number of views : 8”, “241 per view”.
The row count matches 8 × 241 × 9.

## 3. Where “one curve, two media” lives now

The default path is `modal_muller` + `slider` + `RealOnlyPolicy`. Every link assumes one curve.

| Chain link | What assumes one curve | Code |
|---|---|---|
| A1 | One coefficient array. The same curve sits on both kernel axes. | [geometry.py:57](../../../../solvers/bem_inverse/continuation/geometry.py), [a1_geometry.py:284](../../../../solvers/bem_inverse/a1_geometry.py) |
| A2 | Only outside-minus-inside kernel differences are built. No block between two curves. | [a2_muller.py:166](../../../../solvers/bem_inverse/a2_muller.py) |
| A3 | Wave series need every source and receiver outside the curve's coefficient circle. They cannot reach a nested or near curve. | [checks.py:126](../../../../solvers/bem_inverse/checks.py), [a3_waves.py:109](../../../../solvers/bem_inverse/a3_waves.py) |
| A4 | The exterior is the known background. | [modal_muller.py:136](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py) |
| B7 | One jump factor, inside k² minus outside k². Only Dirichlet traces enter. | [b7_data_jacobian.py:24](../../../../solvers/bem_inverse/b7_data_jacobian.py), [forward.py:299](../../../../solvers/bem_inverse/continuation/forward.py) |
| B8, C9 | One real contrast, fitted as the **last** coordinate by a finite difference. | [material.py:3](../../../../solvers/bem_inverse/material.py), [fit_stage.py:164, 311](../../../../solvers/bem_inverse/fit_stage.py) |
| Geometry update | Slider checks area, speed and self-intersection of one curve. No curve-to-curve check. | [slider.py:202](../../../../solvers/bem_inverse/geometry_update_methods/slider.py), [checks.py:211](../../../../solvers/bem_inverse/checks.py) |
| C11 | A physics error on a trial curve **stops the stage**. It is not a rejected step. | [fit_stage.py:398](../../../../solvers/bem_inverse/fit_stage.py) |
| C12, policy | One update band, storage band and resolution per stage. The band reads frequency only, not curve size. | [stage_types.py:18](../../../../solvers/bem_inverse/stage_types.py), [real_only_policy.py:65](../../../../solvers/bem_inverse/real_only_policy.py) |
| Start | One 65 mm circle. Disk localization returns one disk. | [scenes.py:173](../../../../experiments/benchmark/scenes.py), [localization.py:95](../../../../solvers/bem_inverse/localization.py) |

Three things already point the right way:

- A2's `muller_matrix(geometry, ko, ki, cutoff)` takes **both** wavenumbers. A nested curve's
  self block is today's block with the host's wavenumber outside.
- `runner.fit(..., geometry_adapter=...)` already swaps resize, cleanup, record and update
  ([runner.py:72](../../../../solvers/bem_inverse/runner.py)). No adapter uses it yet.
- A void in a denser background is already a single-curve case with contrast below one.
  TG-002 runs contrast 0.5. Only a hole **inside** an object needs new code.

### Measured data already fed to the maintained solver

| Run | Result | Record |
|---|---|---|
| 18 November 2026, default fit of the measured 2001 rod | Radius 19.0 mm, ε 2.19, residual 33–50%. The outline pinched. | [results](../../adapt_bem_to_baseline_data/03_adapt_bem_to_csi_data/results.md) |
| 19 November 2026, same rod, band 1 kept while frequencies are added | Radius 15.28 mm, ε 3.05. Same loss as the best exact circle. | [results](../../adapt_bem_to_baseline_data/11_test_measured_cylinder_schedule/results.md) |
| Same record: residual that remains | 53% at 1 GHz, 17–26% at 2–8 GHz, even for the best circle. | same |

Two lessons carry over. Measured data need a **low shape band held across the ladder**. And the
measured floor is high: no claim below about 17% residual is possible on the 2001 set with a
line-source model. The reader is fixed to the 2001 layout
([csi_data.py:31](../../../../experiments/bem_on_baseline_data/csi_data.py)).

## 4. Earlier work: what to reuse and what it taught

| Piece | State | Evidence |
|---|---|---|
| [`gpr_bem_kress/multicomponent.py`](../../../../solvers/gpr_bem_kress/multicomponent.py): several separate curves, one shared interior material, one linear system, CPU and CUDA | Maintained. The nodal forward already dispatches to it ([forward.py:26](../../../../solvers/bem_inverse/continuation/forward.py)). | Matched an exact multi-cylinder series at 2e-11 (legacy test) |
| Its limits | “disjoint, non-nested components”, “the same homogeneous interior material”, a clearance guard of two node weights, no close evaluation | Docstring lines 10–13; nested pairs raise at line 370 |
| [Coupled shape derivative](../../../../../Neural_SDF_BEM_AD/solvers/gpr_bem_kress/coupled_shape_derivative.py) and [two-curve state](../../../../../Neural_SDF_BEM_AD/experiments/shape_continuation/multi_object.py) | Legacy, working, not in this branch | 27 September 2026 coupled run: derivative error below 3.4e-8, 12 of 12 fixed-count endpoints pass ([results](../../../../../Neural_SDF_BEM_AD/docs/iterations/shape_frequency_continuation/iteration_27/01_results.md)) |
| [Exact multi-cylinder series](../../../../../Neural_SDF_BEM_AD/solvers/multicylinder_ref/) | Legacy, working. Removed here by commit `2cc2e6cd3`. One shared material, no nesting. | Used as the oracle above |
| [Fresnel 2001 two-rod pilot](../../../../../Neural_SDF_BEM_AD/results/fresnel/README.md), 2 October 2026 | Legacy. Count given, circles only, ε fixed at 3. | Radii 16.26 and 15.81 mm, residual 18–36% |
| [Incident-field multipole model](../../../../../Neural_SDF_BEM_AD/experiments/fresnel/SOURCE_MODEL.md) | Legacy. Qualified to 4 GHz only. | Fitted residual 20–25% → 13–16% at 2–4 GHz |
| `2D-MOM-ESI` pixel forward | Maintained. Takes any permittivity image, so it covers nested scenes. | Agrees with BEM to 0.48% at contrast 0.5, 4.6% at contrast 4. A coarse check only. |
| Nested-pair detection in [`ordered_boundary/validation.py`](../../../../solvers/ordered_boundary/validation.py) (lines 39, 464) | Maintained | — |

What the topology work of September 2026 taught:

- **Count given: works as local refinement.** 12 of 12 endpoints on the coupled run, from starts
  that were moved copies of the truth. The record says “not shape discovery from circles”.
- **Count unknown: never qualified.** The twelve-scene controller passed 5, then 7, then 8 of 12.
  Both scorecards say `production_promotion: false`. The failures were “wrong component count”.
- **Seeds are good, decisions are not.** Topological-derivative seeds gave the right count in
  10 of 12 scenes with zero boundary solves. The controller still passed 5 of 12.
- **One frequency cannot pin a shape.** Two stars: 0.0017 mm with four frequencies, 11.79 mm with one.
- **Close pairs break the forward.** Near-touching births hit the cross-quadrature gap, and 73% of
  split candidates could not be evaluated.
- **No nested solver or nested truth scene exists anywhere** in either workspace.

The neural level-set inverse was paused by the user on 11 September 2026. It handled one component.

## 5. Four ways to represent or discover interfaces

| | A. Scene of curves, fixed tree | B. Level set with contour extraction | C. Pixel image, then curves | D. Births, splits, merges on a scene |
|---|---|---|---|---|
| Topology | Given | Free | Free, read off an image | Free, by discrete moves |
| Material regions | One permittivity per region | One level set per material bit (Litman 2005) | Free per pixel | One per region |
| Cavity | A curve whose inside is fixed at background | Needs the material coding | Natural | A birth inside a host |
| Multiple scattering | Exact, one block system | Exact after contouring | Exact in the pixel solver | Exact |
| Boundary accuracy | Spectral, as now | Limited by the contour step | Limited by the pixel | Spectral |
| Refinement | Frequency ladder, band per curve | Grid and network | Grid | Simple scene first, richer later |
| Identifiability | Few numbers; local | Many unknowns; needs priors | Blurred at half a wavelength | Count is a discrete guess |
| Cost | About 3–6× a one-curve fit for two curves (estimate) | Higher: re-contour and re-gauge each step | A second solver | Many trial fits |
| Local evidence | 12 of 12 with count given | Paused; one component only | CSI and GauGal baselines exist; a Born image seeded the Fresnel pair | 5–8 of 12; not promoted |

**Choice.** A is the core. C supplies start positions only. D is cut down to a declared list of
whole-scene hypotheses (section 9, step 4). B is not resumed.

Reasons:

- A keeps what the method is for: a sharp, spectrally accurate interface and few unknowns.
- A is the only option with passing local evidence, and D needs A as its inner fit anyway.
- A changing topology must pass through touching or pinched curves. That is exactly where the
  boundary system breaks down and where the September work lost its candidates.
- The measured targets have known count and nesting. A is enough to test on them.

## 6. Design of the scene

**Indexing.** Region *j* is the material just inside curve *j*. Region 0 is the background.
Curve *j* has an outside region (its parent's, or 0) and an inside region *j*. Curves never touch.

| Case | Tree | Free numbers besides shapes |
|---|---|---|
| Two separate objects | both parents are 0 | two permittivities |
| Inclusion in a host | curve 2 inside curve 1 | host and inclusion permittivity |
| Cavity (hollow object) | curve 2 inside curve 1, region 2 fixed at background | host permittivity only |

**Forward system.** One linear system for all curves.

- *Diagonal block of curve j:* today's single-curve Müller block, built with the outside and
  inside wavenumbers of that curve. No new singular quadrature.
- *Off-diagonal block:* non-zero only for two curves that bound a common region: a parent and
  its child, or two siblings. It is a smooth layer-potential block at that one region's
  wavenumber. The trapezoid rule is spectrally accurate for it. `multicomponent.py` lines
  762–811 already build these blocks for the background region.
- *Sources and receivers:* touch only curves whose outside region is the background.

Today's global rule in `multicomponent.py` is “exterior operator minus block-diagonal interior
operator” (line 920). The new rule is a signed sum over regions. For separate same-material
bodies the two rules are identical, which gives an exact regression check.

This is the published construction for layered media with inclusions (Lai, Kobayashi and
Barnett 2015): layers at each interface's two adjacent wavenumbers, compact apart from the
identities. A two-curve Levenberg–Marquardt fit with fixed nesting has also been published, for
an impenetrable obstacle inside one interface (Zhang and Zhang 2013). A penetrable inclusion in a
penetrable host with both curves unknown was not found in the literature.

**How each chain link changes**

| Link | Change | Size |
|---|---|---|
| A1 | None per curve. The scene holds a tuple of `FourierCurve`. | None |
| A2 | Region-aware cross blocks; per-curve wavenumber pair. | New module beside `multicomponent.py` |
| A3, A4 | Source and receiver rows for root curves only. One LU of the joint system. | Small |
| B5 | None. | None |
| B6 | Slider prepared per curve. Coordinates are joined. | Adapter |
| B7 | Per-interface jump factor and that curve's slice of the joint traces. The reciprocal solve reuses the joint LU. | A few lines in `shape_jacobian` |
| B8 | One material column per **free** region. Index ranges replace “last entry”. | `fit_stage.py` slicing |
| C9 | None. The damping metric is already per coordinate. | None |
| Geometry update | Per-curve slider step, then a **pair check**: clearance above the forward's guard, tree unchanged. A failure is `UpdateRefused`, raised before physics. | New check; the pair test exists in `multicomponent.py:311` |
| C11 | None. | None |
| C12, policy | Same band for every curve first. Then a band per curve from its own size. | Policy |
| Receipts | Through the adapter's `record` hook. | Adapter |

**Why the nodal path first.** The default physics is modal. I still recommend nodal for the scene:

- The separate-curve system, its guards, off-curve evaluation and CUDA assembly already exist there.
- The modal path has no curve-to-curve code, and its series limits refuse a nested or near curve.
- Cross blocks are smooth. Sampling at nodes is the right tool for them in either basis.
- The slider, the LM loop and the policy do not depend on the physics slot. The nodal arm already
  runs with `slider` ([bem.py:8](../../../../experiments/comparison/bem.py)). Nothing is built twice.
- The 2005 layout is easier: nodal evaluates receivers directly. Modal needs a Graf order near 351
  at 10 GHz and 1.67 m.

The default single-curve modal path stays untouched and bit-identical. Modal diagonal blocks with
sampled cross blocks are a later speed step, taken only if the nodal scene fit is too slow.

**Starts.** Declared, never searched. Root curves start from given centres or from the peaks of
one linear image (as the 2 October 2026 two-rod pilot did). A child starts as a circle inside its
fitted parent. If its material is unknown it starts at the host's permittivity: then only its
material column is alive, and its shape columns switch on once the material moves.

**Bands.** Hold band 1 for every curve while frequencies are added, then release. This is the
19 November 2026 schedule that recovered the measured rod. The current band rule reads frequency
only and overshoots for a small curve (measured frontiers 2, 3, 4, 5 against default bands 3, 6, 9, 12).

**Not in this design:** touching curves, metal, TE, loss, dispersion, automatic births.

## 7. What the data can resolve

### Known topology

The fit has a fixed, small set of numbers. The question is only whether each one changes the data
by more than the floor. I computed this with an exact two-layer cylinder series (appendix; forward
only, no fit). The rod is taken as concentric. Numbers are the relative change of the full
scattered pattern.

| Change to a `FoamDielInt`-like scene | 2 GHz | 5 GHz | 8 GHz | 10 GHz |
|---|---:|---:|---:|---:|
| Remove the inner rod | 47% | 63% | 91% | 97% |
| Remove the foam host | 47% | 74% | 114% | 132% |
| Rod radius +1 mm | 4.8% | 7.1% | 18% | 24% |
| Foam radius +1 mm | 3.5% | 4.7% | 9.2% | 13% |
| Rod ε 3.0 → 3.3 | 9.3% | 12% | 24% | 31% |
| Foam ε 1.45 → 1.60 | 19% | 25% | 44% | 57% |

Measured floors to compare with:

- 2005 authors, `FoamDielExt` at 8 GHz: squared misfit 0.050 at nominal, 0.008 after moving the
  target (2, 1) mm and setting rod ε to 3.3. That is about **22%** and **9%** residual.
- 2001 rod with our line-source adapter: **17–26%** at 2–8 GHz for the best circle.

Reading:

- **Both interfaces of `FoamDielInt` are far above the floor at every frequency.** A one-curve
  model cannot explain these data. The measured nested case is a real test.
- A 1 mm change of rod radius moves the data by 15–24% at 6–10 GHz. That clears a 9% floor and
  only matches a 22% floor. So the rod radius is resolved to about 0.5–1 mm at best.
- Rod permittivity is resolved to about 10%. The nominal value is itself only known to 10%.
- Position cannot be scored to better than the 5 mm placement tolerance.
- At 2 GHz the foam is half a wavelength wide. Size and material trade off there, as they did
  for the single rod at 1 GHz (radius 19.5 mm with ε 2 against 3.3 mm with ε 31, nearly equal loss).

The floors are mostly model error, not random noise, so more data points do not average them away.

Theory agrees with fixing the topology. With full data at one frequency a bounded 2D
permittivity map is unique (Bukhgeim 2008; Blåsten, Imanuvilov and Yamamoto 2015), but stability
is only logarithmic in general (Mandache 2001). On a known partition it becomes Lipschitz
(Beretta, de Hoop and Qiu 2013). A fixed scene is the curve version of a known partition.

A cavity is harder when it is small. Same series, plastic host of ε 3 and radius 40 mm:

| Air hole | 2 GHz | 4 GHz | 5 GHz | 8 GHz | 10 GHz |
|---|---:|---:|---:|---:|---:|
| Radius 15.5 mm, removed | 19% | 48% | 56% | 114% | 64% |
| Radius 5 mm, removed | 2.6% | 5.6% | 25% | 18% | 30% |

A 5 mm hole is below any measured floor up to 4 GHz. It shows only when it is a fair fraction of
the wavelength in the host. No measured file can confirm this; it is a synthetic claim.

A counting rule of thumb: the exterior data hold about 2ka + 1 angular numbers per view, with
*a* the enclosing radius. For `FoamDielInt` that is 4 at 2 GHz and 18 at 10 GHz. Eight views fall
short of it above about 4 GHz. All interfaces share this one budget. Inner curves do not add data.

### Unknown topology

- The count is a discrete choice, and the data are band-limited. Two bodies closer than about
  half a wavelength look like one. The 2001 rod pair has a 60 mm gap: resolved from about 2.5 GHz.
- A nested interface is visible only if it changes the data by more than the floor (tables above).
- Sampling images recover the support of the whole scatterer (Colton and Kirsch 1996; Kirsch
  1999). That suits counting separate bodies. That they would miss a rod inside a host is my
  inference; no test on `FoamDielInt` was found.
- Our own record: seeds were right in 10 of 12 scenes, automatic decisions in 5 to 8 of 12.
- So topology should be chosen at frequencies that resolve the feature, by comparing whole
  fitted scenes against the floor. It should not be chosen by a gradient.

### Single transmitter

- One view gives one row of the table. `FoamDielInt` at 10 GHz needs about 18 angular numbers per
  view and has 8 views; one view is far short for free shapes.
- Our record says one frequency cannot pin a shape. SingleTx data are one frequency **and** can be one view.
- Uniqueness from one incident wave is proved only for special classes such as convex polygons
  (Hu, Salo and Vesalainen 2016). For smooth penetrable shapes it is open.
- A physics-only fit from one view is therefore credible only for a few numbers: circle centres,
  radii and permittivities, over several frequencies. SingleTx's own results rest on a learned prior.

## 8. Limits of any claim, and what needs other measurements

| Claim | Can the available measured data support it? |
|---|---|
| Two separate rods recovered with the count given | Yes: `twodielTM_8f` |
| A nested rod and its host recovered with nesting given | Yes: `FoamDielInt`, for sizes and materials, not millimetre position |
| Nesting or count **found** from data | Weakly: three or four targets, all circles |
| A cavity recovered | No measured target. Synthetic only, or a new measurement of a hollow dielectric tube |
| Non-circular nested shapes | No. Synthetic only |
| Touching bodies (`FoamDielExt`, `FoamTwinDiel`) | Not with this design. The clearance guard refuses contact. The 2005 authors left a 0.2 mm gap in their own contour-integral forward |
| Metal with dielectric (`FoamMetExt`) | No. Needs an impenetrable-curve block |
| Lossy or dispersive media, TE, 3D | No. Other data and other physics |
| Graded objects (SingleTx MNIST) | No. Outside a sharp-interface model |

## 9. Build order, checks and stopping rules

### Step 1. Check the measured files against exact circle scenes

No solver edit and no shape fit. All new code sits under `experiments/`.

- **First code change:** make the Fresnel reader's layout a parameter. Today
  `NTX, RING = 36, 72` and the radii are constants
  ([csi_data.py:31](../../../../experiments/bem_on_baseline_data/csi_data.py)). The 2005 layout is
  8 or 18 views, a 360-slot ring, 1.67 m, receiver label *n* at (*n* − 1)°, one calibration
  factor per frequency.
- Restore the exact multi-cylinder series from the legacy workspace. Add one permittivity per
  cylinder and one nested level (rod in a host, by the addition theorem).
- Compute, per frequency, the residual of the **nominal** scene for `dielTM_dec8f`,
  `twodielTM_8f` and `FoamDielInt`. Then repeat with the rod removed, with the host removed, with
  one view only, and at 5 GHz only.
- Optional and cheap: the best exact circles for each file, as was done for the single rod.

Checks on the series: unitary per order, transparent-layer limits, reciprocity, agreement with
the appendix series, and the pixel solver at low contrast (coarse).

*Stop:* the single rod must reproduce the saved 23–48% nominal residuals first. If the nominal
`FoamDielInt` residual is not well below the “rod removed” residual at 4–10 GHz, the measured
nested case cannot test the method. Then stay synthetic and say so.

### Step 2. Region-aware forward on the nodal path

- New opt-in module beside `multicomponent.py`. Input: ordered components, a parent per
  component, a permittivity per region. `multicomponent.py` and the modal path are not edited.
- Guards: the existing clearance guard for every pair that shares a region; the declared tree
  checked with the existing nested-pair detection.

Checks, in order:

1. One component equals the single-curve system exactly.
2. Separate same-material bodies equal `multicomponent.py` to rounding.
3. Exact series: two rods of different permittivity; a concentric and an off-centre nested rod;
   a hollow cylinder. Target 1e-9 at 128 to 256 nodes per curve.
4. **Transparent-interface tests on non-circular shapes.** A child with its host's permittivity
   must give the host's single-curve data. A host with the background's permittivity must give
   the child's single-curve data. These need no oracle and test every sign and wavenumber.
5. Reciprocity of the full table, and node doubling on one non-circular nested pair.
6. The pixel solver on a nested scene at contrast 0.5 or less, at the 0.5% level.

*Stop:* no inverse work until check 3 passes at the clearance guard's own minimum gap.

**Steps 1 and 2 together are the first buildable increment.** They need no fit.

### Step 3. Fit a fixed scene

- A scene adapter through `geometry_adapter`, ported from the legacy two-curve state. Per-curve
  slider. The pair check. Per-interface jump in B7. Index ranges for materials in B8.
- Let the nodal forward accept a measured-pair mask (compute the table, then select).

Checks:

- Derivative against finite differences for each interface and each material, at 1e-6.
- A one-curve scene makes the same accepted steps as the single-curve nodal fit.
- TG-002 regression: the default path is not edited, so its pinned tests suffice. If a shared
  file changes, refit `circle__c4` and `kite__c4` and compare receipts.

New scope, each needing the user's approval because it leaves TG-002:

- A small synthetic set: an off-centre inclusion in a kite, the same with the inclusion fixed at
  background (a cavity), and the legacy ellipse-and-C pair. Data from the step 2 forward at double
  resolution, with noise at the measured floor. Declared starts.
- Measured `twodielTM_8f` with two curves given, and `FoamDielInt` with nesting given.

Success on measured data means: the fitted loss reaches the best-circles loss of step 1, radii
within 1.5 mm, permittivities within the stated ±10%, and the rod-to-foam offset within 5 mm.
It does not mean position against the nominal frame.

*Stop:* if the synthetic nested case fails with truth-near starts, the problem is conditioning,
not starts. Then fix band and material handling before any measured fit.

### Step 4. Compare a declared list of topologies

- Fit the same data under each scene in a short list: one curve, two separate, one nested.
- Take the simplest scene whose residual reaches the floor of step 1.
- Include decoys whose truth is one curve. The richer scene must not win there.
- Linear-image peaks give start centres only.

### Later, only on evidence

- Automatic births and removals. The published pattern is: seed by the topological derivative,
  refine shapes by Gauss–Newton, and add or remove a component only when the cost stalls (Carpio,
  Dimiduk, Le Louër and Rapún 2019). With continuous flux the indicator needs only the forward
  and adjoint fields, which B7 already solves for. Its sign rule is justified only for weak and
  moderate scatterers (Bellis, Bonnet and Cakoni 2013).
- Touching bodies. Junctions need a different representation (Greengard, Ho and Lee 2014).
- Metal, and modal cross blocks.

### Evidence that justifies each next step

| To start | Needed evidence |
|---|---|
| Step 2 | Step 1 shows the series reproduces the saved single-rod residuals |
| Step 3, synthetic | Step 2 checks 1–5 pass |
| Step 3, measured | Synthetic nested and separate cases recover at the measured noise level, **and** step 1 shows the nominal scene beats the one-interface scenes |
| Step 4 | Step 3 recovers both measured targets with topology given |
| Automatic topology moves | Step 4 separates the hypotheses on decoys and on both measured targets |

## 10. Cost

- One curve, default path: median 26 s per TG-002 fit, 258 or 514 unknowns. Measured-rod fits
  took 1403 s (default) and 6445 work units (band-1 ladder).
- Two curves double the unknowns. LU grows about 8× and becomes the largest term. Rough guess:
  3–6× a one-curve fit. This is an estimate, not a measurement.
- Each free material adds one forward solve per frequency per linearisation (finite difference).
- Step 1 costs seconds: it is a series, not a boundary solve.

## 11. Open points for the peer review

1. **Nodal first or modal first.** I chose nodal because most of it exists. The workspace default
   is modal. This choice changes the build order and needs the coordinator's decision.
2. **The 2005 floor under a line-source model is unknown.** The 2001 floor is 17–26%. The 2005
   target sits further from the antenna, which should help, but only step 1 can show it.
3. **Child start.** Host permittivity (transparent) or a given material. I propose both, chosen by the caller.
4. **Where the restored series lives.** I propose `experiments/`, so the solver does not gain a reference it must not import.
5. **Touching targets.** Two of the three SingleTx measured targets touch. A fixed small gap is
   possible but needs close-evaluation quadrature that does not exist. I left it out.
6. **Solvability of the region system for every tree.** The construction is published for
   layered media with inclusions. I have not checked that its analysis covers every nesting
   tree; checks 3 and 4 of step 2 are the practical guard.
7. **Novelty and risk.** No published boundary-curve fit of a penetrable inclusion in a
   penetrable host with both curves free was found. The synthetic nested case in step 3 is
   therefore a real test, not a formality.
8. **The section 7 tables assume a concentric rod, a plane wave and a full aperture.** Step 1
   replaces them with the real layout.
9. **Theory citations** are listed in section 12 with what was actually read.

## 12. Sources

Local evidence is linked in place above. Dataset sources:

- SingleTX-EISP: [arXiv:2506.21349](https://arxiv.org/abs/2506.21349), [repository](https://github.com/gomenei/SingleTX-EISP).
- Belkebir and Saillard, *Inverse Problems* 17 (2001) 1565–1571, [DOI](https://doi.org/10.1088/0266-5611/17/6/301). Local copy beside the 2001 files.
- Geffrin, Sabouroux and Eyraud, *Inverse Problems* 21 (2005) S117–S130, DOI 10.1088/0266-5611/21/6/S09. Local copy beside the 2005 files. The misfit numbers are its equation (1) and section 5.1.
- Litman, “Reconstruction by level sets of n-ary scattering obstacles”, *Inverse Problems* 21 (2005) S131, DOI 10.1088/0266-5611/21/6/S10 (abstract read).

Theory, checked on the web by a subagent on 30 November 2026. “Full text” means the passage was
read; “abstract” means only the abstract or publisher page was read.

| Used for | Source | Checked |
|---|---|---|
| Block second-kind system: each interface carries layers at its two adjacent wavenumbers; “all terms (after subtractions) are compact apart from the identities” | Lai, Kobayashi, Barnett, *J. Comput. Phys.* 298 (2015) 194–208, arXiv:1412.7466 | Full text |
| One-interface transmission system that the diagonal block reuses | Kress, Roach, *J. Math. Phys.* 19 (1978) 1433–1437 | Abstract |
| Touching interfaces: a per-region representation “fails to converge in the presence of multi-material junctions” | Greengard, Ho, Lee, *J. Comput. Phys.* 258 (2014) 738–751, arXiv:1307.7496 | Full text |
| Two curves fitted at once by Levenberg–Marquardt with a Nyström system, nesting fixed (an impenetrable obstacle inside one interface) | H. Zhang, B. Zhang, *Inverse Problems* 29 (2013) 045009, arXiv:1211.5454 | Full text |
| Exact reference for an off-centre nested cylinder | Kishk, Parrikar, Elsherbeni, *IEEE Trans. Antennas Propag.* 40 (1992) 295–303 | Abstract |
| Exact reference for several parallel cylinders | Elsherbeni, Kishk, *IEEE Trans. Antennas Propag.* 40 (1992) 96–99 | Abstract |
| Shape derivative as a boundary integral of jump × normal velocity × forward field × adjoint field | Santosa, *ESAIM COCV* 1 (1996) 17–33, eq. (8); Hettlich, *Inverse Problems* 11 (1995) 371–382 | Full text; abstract |
| 2D uniqueness for bounded potentials from full data at one frequency, with logarithmic stability | Bukhgeim, *J. Inverse Ill-Posed Probl.* 16 (2008) 19–33; Blåsten, Imanuvilov, Yamamoto, *Inverse Probl. Imaging* 9 (2015) 709–723 | Abstracts |
| Logarithmic stability is the best possible in general | Mandache, *Inverse Problems* 17 (2001) 1435–1444 | Abstract |
| Lipschitz stability for a piecewise-constant potential on a known partition | Beretta, de Hoop, Qiu, *SIAM J. Math. Anal.* 45 (2013) 679–699 | Abstract |
| One incident wave: uniqueness known only for special classes | Hu, Salo, Vesalainen, *SIAM J. Math. Anal.* 48 (2016) 152–165 | Abstract |
| Sampling methods recover the **support** of the scatterer | Colton, Kirsch, *Inverse Problems* 12 (1996) 383–393; Kirsch, *Inverse Problems* 15 (1999) 413–429 | Abstracts |
| Topological derivative for a transmission problem; with continuous flux it is Re[(k_in² − k_out²) · forward · adjoint] | Carpio, Rapún, *J. Math. Imaging Vis.* 49 (2014) 273–288, Theorem 3 | Full text |
| Seeds from the topological derivative, Gauss–Newton shape steps, components added or removed when the cost stalls | Carpio, Dimiduk, Le Louër, Rapún, *J. Comput. Phys.* 388 (2019) 224–251, arXiv:1903.12202 | Full text |
| Limits of the topological-derivative sign rule (Born and moderate scatterers) | Bellis, Bonnet, Cakoni, *Inverse Problems* 29 (2013) 075012 | Abstract |
| 2005 special section: only Litman's paper is shape-based; the rest are pixel methods | Belkebir, Saillard, *Inverse Problems* 21 (2005) S1 | Full text |

Not found: a boundary-integral Newton reconstruction of a penetrable inclusion in a penetrable
host with both curves unknown, and any boundary-curve reconstruction of `FoamDielInt` or
`FoamTwinDiel`. The search was not exhaustive.

## Appendix. The forward-only estimate of section 7

Exact series for a concentric two-layer cylinder, TM, plane wave, exp(−iωt). Checks: each
angular order is unitary to 1e-15, and both transparent-layer limits match the single-cylinder
formula to 1e-15. Run on 30 November 2026 from a scratch folder; nothing was saved in the repository.

```python
import numpy as np
from scipy.special import jv, yv, hankel1, jvp, yvp, h1vp
C = 299792458.0

def coeffs(f, a, e1, b, e2, nmax):
    """Scattered coefficients; outer radius a (eps e1), inner radius b (eps e2)."""
    k0 = 2*np.pi*f/C; k1 = k0*np.sqrt(e1); k2 = k0*np.sqrt(e2)
    n = np.arange(-nmax, nmax+1); out = np.zeros(len(n), complex)
    for i, m in enumerate(n):
        A = np.array([
            [hankel1(m, k0*a), -jv(m, k1*a), -yv(m, k1*a), 0],
            [k0*h1vp(m, k0*a), -k1*jvp(m, k1*a), -k1*yvp(m, k1*a), 0],
            [0, jv(m, k1*b), yv(m, k1*b), -jv(m, k2*b)],
            [0, k1*jvp(m, k1*b), k1*yvp(m, k1*b), -k2*jvp(m, k2*b)]], complex)
        rhs = np.array([-(1j**m)*jv(m, k0*a), -(1j**m)*k0*jvp(m, k0*a), 0, 0], complex)
        s = np.abs(A).max(axis=0); s[s == 0] = 1          # column scaling
        out[i] = (np.linalg.solve(A/s, rhs)/s)[0]
    return n, out

def change(f, base, alt):
    """Relative l2 change of the scattered pattern; base and alt are (a, e1, b, e2)."""
    nmax = int(np.ceil(2*np.pi*f/C*base[0]*3 + 12))
    x = coeffs(f, *base, nmax)[1]; y = coeffs(f, *alt, nmax)[1]
    return np.linalg.norm(x - y)/np.linalg.norm(x)

# Example: remove the inner rod at 10 GHz -> 0.966
print(change(10e9, (.04, 1.45, .0155, 3.0), (.04, 1.45, .0155, 1.45)))
```

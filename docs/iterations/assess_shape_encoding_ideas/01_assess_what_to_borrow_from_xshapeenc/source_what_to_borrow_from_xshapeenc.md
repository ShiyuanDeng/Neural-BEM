<!-- Source document pasted by the user to the coordinator on 19 December 2026 ("What to borrow
from XShapeEnc.md", from the user's Mac Downloads). Kept verbatim below this comment. Its
Neural-BEM facts come from project notes dated 1 November 2026 and are not checked here. -->

# What to borrow from XShapeEnc

Dec 19, 2026 · @Shiyuan Deng

## Bottom line

XShapeEnc is a fixed, training-free code for a 2-D shape: the Zernike moments of its filled mask, plus a separate code for its pose. It is not an inverse method, and it does not replace the boundary Fourier coefficients in Neural-BEM for a single smooth object. Its value here is as a second, parametrisation-free description of the same shape, used for error analysis, for the sensitivity atlas, and as a regression target for a network.

Six experiments are listed below. Three of them need no new solver runs, and one of them (the oracle start test) decides in a day whether a shape library can fix the aphex failures.

Basis of this brief: the full arXiv text (version 2), Sections 1 to 6 including the appendix, read in the browser. Statements about Neural-BEM are inference and are marked as such.

## What XShapeEnc literally does

Everything in this section is read from the paper.

- **Input (Sec. 3.1).** A planar region given as a binary mask. It is split into a geometry mask f scaled into the unit disk, and a pose: a 2×2 matrix A and a translation b, so that the shape is A·geometry + b. Holes and several pieces are allowed, because only a mask is needed.
- **Geometry code (Eq. 5 and 6).** The mask is projected onto complex Zernike polynomials. These are polynomials on the unit disk, indexed by a radial order n and an angular order m. The projection coefficients are the code.
- **Two stated properties (Sec. 3.3, proofs in Sec. 6.1 and 6.2).** The code is linear in the mask. A rotation of the shape by an angle φ multiplies the coefficient of angular order m by a phase, so the magnitudes are rotation-invariant.
- **FreqProp (Eq. 7, Sec. 6.3 and 6.5).** Each coefficient gets λ times its neighbour two orders below, with λ = 0.6. The appendix shows this is a plain linear, invertible mixing. Its purpose is to make the code less sparse for simple shapes when it is fed to a network.
- **Pose code (Eq. 8 to 11).** The pose numbers, normalised to unit length, weight orthonormal radial windows times a cosine in angle. That field is projected onto Zernike polynomials of one angular order. The pose is recovered by inverting a small matrix.
- **Joint code (Eq. 15 and 16).** Each geometry coefficient is rotated in phase by the matching pose coefficient. A parameter β between 0 and 2 shifts the weight between geometry and pose. The joint code alone cannot be inverted.
- **Output (Sec. 3.7).** A real vector of chosen length, for example 512 numbers. Nothing is trained.

The geometry coefficient, as defined in the paper’s Eq. 5:

```latex
z_n^m \;=\; \frac{n+1}{\pi}\iint_{\text{unit disk}} f(r,\theta)\,\overline{V_n^m(r,\theta)}\;r\,dr\,d\theta ,
\qquad V_n^m(r,\theta)=R_n^{|m|}(r)\,e^{im\theta}
```

Here V is the Zernike polynomial, R its radial part, and the bar is the complex conjugate. Low n describes the overall outline, high n the fine detail.

## What the paper’s experiments show

| Test (paper section) | Setup | Result |
| --- | --- | --- |
| Reconstruction (4.3) | 1,000 generated shapes, masks at resolution 300, code length 64 to 4,096 | Error falls with length and rises with shape complexity. The decoded mask is soft and is thresholded at 0.2. Pose is recovered exactly. |
| Shape retrieval (4.6.1, Table 4) | Cosine similarity of 512-number codes | Magnitudes only: 0.91 on Mendeley (best) and 0.59 on MPEG-7 (CLIP is best at 0.64). With FreqProp: 0.88 and 0.58. |
| Relation between two polygons (4.6.2, Table 5) | Joint code with β = 0.2, then a two-layer network | 0.760 on Singapore (best) and 0.768 on New York (CLIP 0.779, Poly2Vec 0.684) |
| Audio from a chosen region (4.6.3, Table 6) | The region’s code conditions a sound-separation network | Signal-to-distortion ratio 17.62, next best 15.37 |

Points that limit what can be borrowed. The first three are read from the paper, the last two are my reading.

- The paper has no limitations section, no noise test and no 3-D version. Every task is a forward use of the code: a known shape goes in.
- FreqProp lowers retrieval accuracy in the paper’s own table. It is only useful as input conditioning for a network.
- The direction of β is stated one way in Sec. 3.6 and the opposite way in Sec. 4.5.3.
- Elliptical Fourier descriptors, the closest relative of the Neural-BEM boundary coefficients, appear only in a clustering figure and in no results table. The paper therefore gives no evidence that Zernike codes beat boundary Fourier codes.
- Linearity holds for sums of masks. The union of two overlapping shapes is not a sum, so codes of overlapping parts do not simply add.

## Ideas to borrow, ranked

Ranked from directly usable to problem-changing. The second column is read from the paper. The other columns are inference.

| # | Taken from the paper | Use in Neural-BEM | Why it could work | Main risk |
| --- | --- | --- | --- | --- |
| 1 | Geometry code and orthogonality (Eq. 4 to 6) | Split the area between the recovered and the true shape into a contribution per radial order | The split is exact, and it does not depend on how either curve is parametrised | Area-based, so thin features such as a hook tip weigh little |
| 2 | The order-by-order basis (Sec. 3.2) | A Zernike axis for the shape-frequency sensitivity atlas | Under weak scattering, each frequency sees Zernike orders up to a predictable limit | The prediction assumes weak scattering and should fail at contrast 13.3 |
| 3 | Shape generator (Sec. 4.1): 8 primitives, 3 one-shape and 5 two-shape operations, depth 1 to 10 | A library of non-convex starting shapes for the failed cases | The failures are local minima reached from a circle start | The library may hold nothing close to aphex |
| 4 | Separate invertible geometry and pose codes (Sec. 3.3 and 3.5) | Output target of a network that maps measured data to a starting shape | A mask code is unique for a shape. Boundary Fourier coefficients change with the start point of the parametrisation, which makes them an ambiguous target. | Needs simulated training data; gap to field data |
| 5 | A region code that conditions a network (Sec. 4.6.3) | Region-queried detection: the network gets the radar data and a region code, and answers whether an object lies in that region | It is the paper’s strongest result, and sound sources in a region are the acoustic analogue of scatterers in a region | A new problem; the full version needs scenes with several objects |
| 6 | Linear mask code that allows holes and several pieces (Sec. 3.1 and 3.3) | Zernike coefficients of the mask as the unknown, for several objects or a change of topology | The unknown is a fixed-length vector whatever the topology | The paper’s own reconstructions are soft; the node-free forward model no longer applies |

Not worth borrowing: FreqProp and the joint phase code with β. Both are input conditioning for networks and carry no physical meaning in an inversion.

## Experiments

Symbols used below: z is a Zernike coefficient with radial order n and angular order m, k is the wavenumber in the background, a is the radius of the disk that the shape is scaled into, and K is the Neural-BEM Fourier bandlimit. All of this section is my proposal, not the paper’s.

| # | Experiment | Tests idea | New solver runs | Outcome it decides |
| --- | --- | --- | --- | --- |
| E0 | Zernike code of a Fourier curve | all | none | Prerequisite |
| E1 | Error-by-order split on the 30 results | 1 | none | Whether the 4 failures are wrong at coarse or at fine scale |
| E2 | Sensitivity atlas on a Zernike axis | 2 | none (Jacobians exist) | Whether a closed-form rule predicts which orders each frequency sees |
| E3 | Library starts for the failed cases | 3 | about 48,000 | Whether a better start recovers aphex |
| E4 | Network from data to shape code | 4 | about 95,000 | Whether a learned start beats the circle start |
| E5 | Region-queried detection | 5 | reuses E4 | Whether the region code helps a detection network |
| E6 | Mask code as the unknown, representation only | 6 | none | Whether idea 6 is viable for one object |

### E0. Zernike code of a Fourier curve

- **Route A.** Rasterise the curve at resolution 300 and run the author’s public code.
- **Route B, node-free.** A Zernike polynomial is a polynomial in x and y. Green’s theorem turns its area integral into a boundary integral. For a Fourier curve that integrand is a trigonometric polynomial, so the integral is its constant coefficient times 2π.
- **Check.** For a centred disk of radius ρ the exact values are z(0,0) = ρ² and z(2,0) = 3ρ²(ρ² − 1). With ρ = 0.5 these are 0.25 and −0.5625. Both routes must return them.

### E1. Error-by-order split

For a recovered shape A and the true shape B, orthogonality of the basis (paper Eq. 4) gives an exact split of the mismatch area:

```latex
\operatorname{area}(A\,\triangle\,B)\;=\;\sum_{n\ge 0}E_n ,\qquad
E_n=\frac{\pi}{n+1}\sum_{m}\bigl|z_n^m(A)-z_n^m(B)\bigr|^2
```

The left side is the area covered by exactly one of the two shapes. Each term on the right is the part of that area carried by radial order n.

- **Numeric check.** Two centred disks of radius 0.5 and 0.6 differ by a ring of area 0.346. Order 0 carries π · 0.11² = 0.038, which is 11%. Order 2 carries 0.017, which is 5%. The rest sits in higher orders, as expected for a thin ring.
- **Setup.** Compute the split for all 30 benchmark results against the truth, and along the iterations of the 4 failed cases. Do it twice: in a fixed scene disk (position error included), and with each shape centred and scaled to equal area (shape error only).
- **Decision.** If more than about half of the shape-only error of a failed case sits at orders up to 4, the run is in a wrong basin and E3 is justified. If the error sits only at high orders, the problem is the bandlimit schedule and a library will not help.

### E2. Sensitivity atlas on a Zernike axis

The prediction to test, which I call the visibility limit:

```latex
\text{order } n \text{ is visible at wavenumber } k \quad\text{when}\quad 2\,k\,a \;\gtrsim\; n+1
```

- **Reason.** The Fourier transform of a Zernike polynomial of order n is small below spatial frequency n+1 in unit-disk units (taken as given, Noll 1976). Weakly scattered data at wavenumber k cover spatial frequencies up to 2k (taken as given, the Born approximation).
- **Numbers.** With a = 65 mm in free space, 2·k·a is 0.68 at 0.25 GHz, 2.7 at 1 GHz and 6.8 at 2.5 GHz. The limit is then order 0, about order 1 to 2, and about order 5 to 6.
- **Setup.** A boundary move by a normal displacement changes each Zernike coefficient by a boundary integral of the conjugate polynomial times that displacement (the Hadamard shape-derivative formula, taken as given). This gives a matrix from normal harmonics to Zernike coefficients. For each frequency, map the leading singular vectors of the existing Jacobian through it and record the energy per order.
- **Measure.** The mean visible order per frequency, for contrast 0.5, 4 and 13.3, on the circle and on one non-convex target.
- **Decision.** If the mean order follows the visibility limit at contrast 0.5, the atlas gets a closed-form rule and the bandlimit schedule can be set from it. The gap at contrast 13.3 measures what strong scattering adds.

### E3. Library starts for the failed cases

- **Library.** 1,000 shapes from the paper’s generator. Keep only shapes in one piece without holes, and fit each to a Fourier curve at bandlimit K.
- **Step 1, oracle test.** For each failed case, pick the library shape nearest to the true shape by the E1 distance, place it at the true centroid, and run Gauss-Newton from it. This uses the truth, so it is an upper bound on what any retrieval can do.
- **Step 2, blind test.** Run the existing low-frequency stage from the circle to get centroid and area. Place every library shape there at 16 rotations, simulate the 3 lowest frequencies, and rank by data residual. Run Gauss-Newton from the best 5, and from 5 random library shapes as a control.
- **Measure.** How many of the 4 failed cases pass the existing recovery rule (RMS up to 1 mm, Hausdorff up to 2 mm).
- **Decision.** If the oracle test fails, stop: no library of this kind can help. If the best 5 do no better than the random 5, the gain is from multi-start alone and the code adds nothing.
- **Cost.** 1,000 × 16 × 3 = 48,000 forward solves. At the recorded 48 ms per solve this is about 40 minutes on the GPU, assuming one solve per frequency.

### E4. Network from data to shape code

- **Data.** 5,000 generated shapes with random position and size, at the three contrasts, simulated on the existing ring at 19 frequencies. This is 95,000 solves, about 76 minutes at 48 ms each. The benchmark shapes are kept out of training.
- **Two targets to compare.** Target 1 is the Zernike geometry code up to order 10, which is 66 real numbers, plus centroid and size. Target 2 is the boundary Fourier coefficients directly.
- **Model.** A small fully connected network on the stacked real and imaginary data.
- **Measure.** Overlap (intersection over union) of the decoded shape on 500 held-out scenes. Then the number of benchmark cases recovered when Gauss-Newton starts from the network output, against 26 of 30 from the circle.
- **Decision.** Target 1 beating target 2 confirms that the mask code is the better regression target. Recovering at least one of the 4 failed cases justifies moving to the half-space geometry with one-sided data.

### E5. Region-queried detection

- **Data.** The E4 simulations, reused. For each scene draw a random query region: a disk, a sector, a rectangle or a generated non-convex shape.
- **Two region encodings to compare.** The XShapeEnc joint code of the region (512 numbers), and the raw region parameters.
- **Model.** A network that takes the data and the region encoding, and returns the fraction of the object’s area inside the region.
- **Decision.** If the code beats raw parameters on non-convex regions, extend to scenes with two objects, where the question becomes which part of the data comes from the queried region. That step needs a forward solver for several objects, which Neural-BEM does not have yet.
- **Expectation.** For disks and rectangles the raw parameters will likely do as well. The paper’s gain was on region shapes that parameters cannot describe.

### E6. Mask code as the unknown, representation only

- **Setup.** Encode the true hook and aphex masks with 64 to 4,096 numbers as in the paper’s Sec. 4.3, decode, threshold at 0.5 and extract the contour.
- **Measure.** Contour RMS and Hausdorff error against the number of real parameters, next to a boundary Fourier fit with the same number.
- **Decision.** Idea 6 needs RMS up to 1 mm with a few hundred numbers. If it does not reach that, drop it for single objects and keep it only as an option for several objects.
- **Expectation.** It will likely not reach it. A mask has a jump at the boundary, and a smooth polynomial basis converges slowly at a jump.

## Sources and open points

- Paper, read in full: https://arxiv.org/html/2604.07522
- Author’s code: https://github.com/yuhanghe01/XShapeEnc
- Conference page: https://neurips.cc/virtual/2026/poster/150307

Not verified:

- None of the experiments above has been run, and the author’s code has not been executed.
- The paper’s figures were read through their captions and the surrounding text, not inspected closely.
- The numbers for the visibility limit assume a = 65 mm and a free-space background. They must be redone with the benchmark’s actual background and disk radius.
- Neural-BEM facts (26 of 30 recovered, the 4 failed cases, 48 ms per solve) come from the project notes dated 1 November 2026.

## Recommended order

1. E0, then E1 and E2 together. They need no new solver runs, and E1 tells whether the failed cases are a coarse-scale or a fine-scale problem.
2. The oracle test of E3. It is one Gauss-Newton run per failed case and decides whether the library idea is worth the blind test.
3. E4 only if E3 shows that a better start recovers a failed case. E5 reuses its data.
4. E6 at any time as a side check. It is expected to close idea 6 for single objects.

In one line: XShapeEnc gives Neural-BEM a parametrisation-free way to measure and predict what the data can see of a shape, and a unique target for a learned start. It does not give a better unknown for the inversion itself.

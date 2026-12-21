# Scattering measurements over time

Primary texts checked 20 December 2026. These experiments answer different
questions about motion.

## Pose from a known or initially reconstructed contour

Lee, Lim and Kang, [*Bayesian optimization approach for tracking the location
and orientation of a moving target using far-field data*](https://arxiv.org/pdf/2411.17233),
pp. 5 and 13–15. “Our objective is to identify the translation vector”
(p. 5, before (3.1), which also includes rotation).

The initial obstacle moves rigidly. Section 5.2 optionally reconstructs it
once with a trained network. Step 1 prepares a library of rotated far fields.
For each new scan, the authors search for angle near the last estimate with
nine Bayesian optimisation steps and minimise over translation, (5.2)–(5.3).
The translation formula (3.3) and stored responses are central to the cost.
This is a single incident field and multiple receiver directions. There is
no estimated deformation rate or updated material. Sampling must keep
the solution in the neighbourhood. Remark 2 explains rotational ambiguity.
Our paired point-source data do not come with that far-field shift formula.

## Position and velocity from successive inversions

Gabriele Incorvaia, [*Non-linear aspects of through-wall radar imaging and
object characterization and tracking*](https://pure.manchester.ac.uk/ws/portalfiles/portal/213182568/FULL_TEXT.PDF#page=157),
University of Manchester PhD thesis, 2021, §§5.3–5.4, pp. 157–158.
“A simple linear regression based on these estimated positions yields an
approximation of the constant velocity of the motion.”

Three initial level-set reconstructions supply centres. Later, a few
sparsity-regularised pixel iterations supply candidate positions. The nearest
to the previous posterior mean drives a Kalman filter with acceleration
noise. See Algorithm 12 and Figs. 5.1–5.3. One position per update still
requires a scattering inversion upstream. This simulated tracker could
miss rotation about a fixed centre. Its velocity belongs to the centre.

## Detecting movement without fitting the boundary

Son, Lee and Park, [*Real-time tracking of moving objects from scattering
matrix in real-world microwave imaging*](https://www.aimspress.com/aimspress-data/math/2024/6/PDF/math-09-06-662.pdf),
AIMS Mathematics 9 (2024), p. 13575, (3.7), “the diagonal elements are
missing”. The imaging function contracts a measured scattering matrix
with test fields over candidate locations. Section 4 uses 16 antennas
at 925 MHz. Example 4.4 and §5 limit the interpretation to small objects
and show how a weak object can be obscured. The reported approximately
15 seconds is per experiment. It cannot serve as single-frame latency.
The complete off-diagonal array differs from 24 paired channels.

## Imaging a difference

Tobon Vasquez et al., [*A Prototype Microwave System for 3D Brain Stroke
Imaging*](https://iris.cnr.it/retrieve/b0b01312-e585-4156-ab3d-2a5721133c62/Tobon_sensors2020.pdf),
Sensors 20 (2020), Introduction, p. 2, “data gathered at two different
acquisition times”. See pp. 3–4, (1)–(2) for the method. They use background fields, a localized change,
a distorted Born approximation and a truncated singular inverse. The
result is a spatial change in complex permittivity. No contour, rate
or tracking recursion is estimated.

The experiment before Fig. 11 differences two 24 by 24 matrices, with
and without a sphere. Measurements took under four minutes per location,
the acquisitions were about ten minutes apart, and processing took under
a second. I checked those times in the paper text before Fig. 11. The [second
check](../review_opus_diagnostic.md#new-sources) confirmed all three in
§3.2. Acquisition dominates processing here.
Here we would have to build a different operator for the paired channels.

# What changes between observations?

lit-sonnet · 21 December 2026 · [earlier search](scattering.md).
Investigator-codex checked the passages below and added the original
abstract for ray tomography. Page numbers follow the linked preprints.

The additional wave-scattering search found rigid pose tracking. It did
not identify a deforming outline estimated from successive microwave
scans. The strongest example of normal deformation below uses straight
rays. This is a limit of the search.

## Rigid motion in 3D wave scattering

Lee, Kang and Lim, [*Bayesian optimization approach for tracking a moving
target from far-field data in three dimensions*](https://arxiv.org/pdf/2607.21135),
§4, p. 20, “the previous orientation estimate” and §5.3, p. 25,
“Each tracking step requires approximately 30–50 seconds.”

- The sound-soft target keeps its shape. If unknown, a trained network
  estimates it once. The method builds a dictionary of rotated far fields.
  Each frame uses a single incident field. The simulated paths use
  Brownian motion for translation and rotation (§§5.1.3–5.2, pp. 23–25).
- The search uses ten objective evaluations. It starts with the previous
  orientation and three candidates from (3.12). Translation is optimised
  for the selected orientation, (4.5). These are six pose coordinates.
  The simulated motion law does not supply the next orientation.
- This is a precedent for trying several starts on a new scan. The
  candidates here come from far-field data. Our proposed starts come
  from repeating a measured motion. The published seconds price the 3D
  search with its own dictionary and geometry, not our 2D correction.

## A pose filter in a conductivity problem

Ammari, Boulier, Garnier, Kang and Wang, [*Tracking of a Mobile Target
Using Generalized Polarization Tensors*](https://arxiv.org/pdf/1212.3544),
§3.3, p. 10. With the smaller target, “tracking of position remains correct”
while orientation “fails when the noise level is high”.

- Equations (12)–(13), p. 6, describe a rigid inclusion observed through
  a matrix of changes in potential. Equations (23)–(27), pp. 8–9, carry
  two velocity components, two position components and one angle.
  Velocity and angle follow independent Brownian motions. Position
  integrates velocity. There is no angular-rate state.
- Given the target's fixed tensor coefficients, an extended Kalman
  update uses one matrix per frame and differentiates the analytical
  response in position and angle only, (28)–(29). The model neglects
  truncation error against independent white measurement noise.
  It needs no fresh wave solve. We have no such tensor map for our data.
- The simulation uses the first two tensor orders, 20 sources/receivers,
  a 10 s path sampled at 0.01 s and 10% or 20% noise. Figure 2 compares
  diameters 10 and 1. A good centre track can hide a lost angle.

## A deforming boundary in straight-ray tomography

Naik, Beatson and Eriksson, [*Radial-basis-function level-set-based
regularized Gauss–Newton-filter reconstruction scheme for dynamic shape
tomography*](https://pubmed.ncbi.nlm.nih.gov/25322395/), Applied Optics 53
(2014), p. 6872, abstract. “affine in addition to pointwise-normal scaling
motions”.

The authors represent the boundary as the zero set of an interpolated
function. Their regularised Gauss–Newton filter targets shape and
electromagnetic parameters. They compute shape derivatives without forming
the pixel ray-path matrix. This supports modelling normal change alongside
overall motion. Only the abstract was checked. It gives no transferable
per-frame solve count or paired-wave accuracy.

## Two ways to process a sequence for a single fixed object

- Furuya and Potthast, [*Inverse medium scattering problems with Kalman
  filter techniques*](https://arxiv.org/pdf/2207.05398), p. 3, “sequentially
  updates the state and the weight of the norm”. The index on p. 2 counts
  incident directions at one wavenumber for the same medium. For linear
  operators the final state equals the full-data Tikhonov solution under
  the initialisation of Lemma 2.6, p. 7. No shape dynamics are inferred.
- Griesmaier, Knöller and Kummer, [*Domain derivative and shape
  reconstruction for an inverse backscattering problem for the wave
  equation*](https://www.waves.kit.edu/downloads/CRC1173_Preprint_2026-44.pdf),
  abstract, printed p. 1, “dynamic backscattering far field data”.
  Time describes the incident and scattered waves. The derivative for
  Gauss–Newton describes how those waves change with the shape of a fixed
  obstacle. This supplies no inter-frame velocity.

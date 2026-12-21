# Prediction, correction and cost

Primary texts checked 20 December 2026. Page numbers for preprints are PDF
pages. The translations to field data are proposals for this solver.

## Prediction from the time derivative of the gradient

Simonetto et al., [*A Class of Prediction-Correction Methods for Time-Varying
Convex Optimization*](https://arxiv.org/pdf/1509.05196), pp. 2–4,
(3), (7)–(11), in particular “a first-order backward finite difference”
after (10). The approximate predictor compares two gradients **at the same
current point** using two successive sets of data. It applies inverse curvature
and advances by the sampling interval. The new objective then supplies
gradient or Newton corrections. The strong convexity used in their analysis
has no counterpart guaranteed for our boundary inversion.

For fixed acquisition, scaling, weights and boundary, changing observations
alone changes the least-squares gradient by the negative transposed Jacobian
applied to their weighted difference. This follows by subtracting the two
[B5 residuals](../../../../../solvers/bem_inverse/b5_residual.py#L8) before
[B8](../../../../../solvers/bem_inverse/b8_gauss_newton.py#L17).
Replacing exact curvature by damped Gauss–Newton curvature is our approximation.
When scales change, that shortcut omits a term. Either freeze a common scale
for this comparison or form both gradients explicitly at the same curve.

Allgower and Georg's [*Numerical Continuation Methods*](https://link.springer.com/book/10.1007/978-3-642-61257-2)
places “Newton’s Method as Corrector” on pp. 17–27. This is a useful
description of following a solution branch. A stream of noisy measurements
does not supply a known continuous branch. Opus could not independently open
the Springer chapter listing. The sampled version above gives the concrete
derivative and update.

## Bounded work and a moving window

Kühl et al., [*A real-time algorithm for moving horizon state and parameter
estimation*](https://ftp.esat.kuleuven.be/pub/stadius/ida/reports/11-25.pdf),
Computers & Chemical Engineering 35 (2011), p. 71, “one iteration per
measurement sample”. See §§3.3–3.4, problems (10)–(11) and Table 1.
They shift a finite horizon, update an arrival cost, prepare sensitivities,
then finish the generalized Gauss–Newton step when the measurement arrives.
Remark 4 requires bounded inner work for a timing bound. A single-frame
step cap borrows the budget idea alone. Their short estimation phase excludes
preparation and their dynamics do not model scattering.

## Which state needs propagating?

- Terzopoulos and Szeliski, [*Tracking with Kalman Snakes*](https://web.cs.ucla.edu/~dt/papers/mitp92a/mitp92a.pdf),
  pp. 15–17, (1.29), (1.35), “explicit state variables along with the
  positions”. Nodal velocities augment positions in the second-order model.
  The continuous filter balances predicted dynamics and a measurement
  residual, using noise and state uncertainty. The measurements concern
  image features. Porting the idea requires our nonlinear field operator.
- Wan and van der Merwe, [*The Unscented Kalman Filter*](https://fenix.tecnico.ulisboa.pt/downloadFile/1970943312404357/UnscentedKF.pdf),
  §7.3, (7.30)–(7.33), “a weighted sample mean and covariance”.
  Indices zero through twice the dimension in (7.31) give 2d+1 function
  evaluations for this transform. Here d is the dimension actually sampled.
  Augmenting with noises changes d. Applying it to a marginal distribution
  of observed coordinates could reduce the count. This is a generic rule,
  independent of which variant a particular EIT implementation used.
- Isard and Blake, [*CONDENSATION—Conditional Density Propagation for Visual
  Tracking*](https://www.cs.cmu.edu/~efros/courses/LBMV07/Papers/isard-blake-98.pdf),
  IJCV 29 (1998), p. 5, “simultaneous alternative hypotheses”. See Figs. 3
  and 5 and (10). Propagate a weighted sample population with second-order
  stochastic dynamics, then evaluate observation likelihoods. Multiple
  alternatives help in clutter. A field likelihood on every particle would
  require a forward prediction for each distinct proposed geometry.

## How to compare two shapes

- Liu and Ahuja, [*A Model for Dynamic Shape and Its Applications*](https://vision.ai.illinois.edu/html-files-to-import/publications/cvpr04_dyn.pdf),
  CVPR 2004, pp. 2 and 5, (1), (3), §6. “we estimate our AR model locally
  using a small number of previous image frames.” The complex image contour
  is Fourier transformed. A fitted first-order autoregression predicts the
  initial contour, including position. Fig. 3 compares with translation alone.
  Neither forecast handles the sudden fin appearance. This is a precedent
  for forecasting Fourier descriptors, distinct from a two-frame secant.
- Deng et al., [*Dynamic Shape Modeling to Analyze Modes of Migration During
  Cell Motility*](https://arxiv.org/pdf/2106.05617), pp. 3–5, §II and (2).
  The shape class contains “all possible rotations and re-parameterizations”
  of a curve in its square-root velocity representation. They transport
  shape changes, reduce dimension and fit time-series models. Removing pose
  is useful for morphology. A movement tracker must retain pose separately.
  Our equal-arc and cyclic matching check is much simpler than this method.

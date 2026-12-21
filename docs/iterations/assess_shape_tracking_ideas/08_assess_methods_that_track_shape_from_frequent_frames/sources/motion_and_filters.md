# Motion models, shape coordinates and online estimation

Primary sources checked after the [Opus review](../review_opus_diagnostic.md).
The costs and proposed adaptations in the [assessment](../assessment.md)
are our estimates. Quotes refer to the linked versions. Where only an
abstract was available, the page is the first page of the article.

The [follow-up review](../review_opus_diagnostic.md#new-sources) could
not independently check the quoted wording in Blom and Bar-Shalom,
Zavala et al. or the 1994 Evensen abstract. It confirmed the other
motion and filter sources below.

## Constant turns and switching motion

- Oreshkin, Liu and Coates, [*Efficient delay-tolerant particle
  filtering*](https://arxiv.org/pdf/1009.4409#page=18), PDF p. 18, §VII,
  “unknown constant turn rate and cartesian velocity”. Their nearly
  coordinated-turn model advances position and rotates velocity, with
  process noise. Our equal-interval rigid repeat uses the same constant
  turn idea for an entire outline. The contour can spin while its centre
  stays still, which a centre trajectory alone cannot identify.
- Blom and Bar-Shalom, [*The interacting multiple model algorithm for systems
  with Markovian switching coefficients*](https://doi.org/10.1109/9.1299),
  IEEE TAC 33 (1988), p. 780, publisher abstract, “the timing of hypotheses
  merging”. For the actual recursion see Oxtoby et al., [*Tracking shocked
  dust*](https://arxiv.org/pdf/1112.5316#page=9), Appendix (A7)–(A10),
  “The mixing probabilities are used to calculate the mixed initial
  condition”. They mix previous states and covariances under a transition
  law, run mode-specific filters and update mode probabilities by likelihood.
  Their three modes describe a shock experiment. Using hold, steady turn
  and faster turn here would be our choice. Selecting the lowest-loss
  candidate once carries no mode probability or covariance.

## What counts as a shape variable?

- Blake, Curwen and Zisserman, [*A framework for spatiotemporal control in
  the tracking of visual contours*](https://doi.org/10.1007/BF01469225),
  IJCV 11 (1993), p. 127, [Oxford abstract](https://ora.ox.ac.uk/objects/uuid%3Adb1120a6-d508-4161-9f7e-4013cf4666f2),
  “incorporating a shape template into a contour tracker via an affine
  invariant coupling”. See also Isard and Blake,
  [*CONDENSATION*](https://www.cs.cmu.edu/~efros/courses/LBMV07/Papers/isard-blake-98.pdf),
  journal p. 11, (9), “a space of rigid and non-rigid deformations”.
  Their matrix maps a low-dimensional state into spline control coordinates.
  They describe analytic construction, key frames and principal components.
  Equation (10) gives second-order dynamics. Our four-variable rigid case
  uses a known outline, exact angle and two shifts, plus log contrast.
  A short shape vector cannot describe an arbitrary deformation.
- Zahn and Roskies, [*Fourier Descriptors for Plane Closed Curves*](https://www.slac.stanford.edu/pubs/slacpubs/0750/slac-pub-0850.pdf),
  SLAC preprint, (9), “the same curve with different starting points”.
  Relabelling shifts the phase in proportion to harmonic order in their
  accumulated-angle description.
- Persoon and Fu, [*Shape Discrimination Using Fourier Descriptors*](https://www.math.ucdavis.edu/~saito/data/morphometrics/persoon-fu_fourier-descr-shape-discr.pdf),
  IEEE SMC (1977), p. 173, (11)–(14), “adjust the starting point”.
  Their Cartesian matching objective distinguishes a common rotation
  from an order-dependent phase and also allows scale. Our rigid comparison
  fixes scale, uses area centroids and keeps the estimated motion.
- Kuhl and Giardina, [*Elliptic Fourier features of a closed contour*](https://www.sci.utah.edu/~gerig/CS7960-S2010/handouts/Kuhl-Giardina-CGIP1982.pdf),
  p. 236, “the starting point on the contour”, §§5.1–5.2. They separately
  normalise phase and spatial orientation using the first ellipse's major
  axis. There are two ends to that axis and a circular first harmonic needs
  a separate rule. For tracking, use continuity to resolve ties when possible
  and retain the removed rotation as pose. None of these phase fixes alone
  removes uneven sampling speed along a curve.

## Ensemble updates and advance preparation

- Evensen, [*Sequential data assimilation with a nonlinear quasi-geostrophic
  model using Monte Carlo methods to forecast error statistics*](https://twister.caps.ou.edu/OBAN2019/EvensonJGR1994.pdf),
  JGR 99 (1994), p. 10143, “forecasting the error statistics using Monte
  Carlo methods”. In his [EnKF formulation](https://stage.ecmwf.int/sites/default/files/elibrary/2003/74424-ensemble-kalman-filter-theoretical-formulation-and-practical-implementation_0.pdf),
  (13)–(14), (20)–(21), “With a finite ensemble size, this equation will
  be an approximation.” Members supply the covariance and receive an
  observation update. A tracking version would propagate multiple shapes
  with a motion and noise model and predict the field of each.
- Iglesias, Law and Stuart, [*Ensemble Kalman methods for inverse
  problems*](https://arxiv.org/pdf/1209.2736), (9)–(11) and Theorem 2.1,
  “spanned by the initial ensemble” (p. 1). Their inverse iteration uses
  artificial time. Its subspace result concerns that construction. A
  sequential tracker with injected process noise need not stay in the same
  subspace. Finite samples still limit the directions a single update sees.
- Zavala, Laird and Biegler, [*A fast moving horizon estimation algorithm
  based on nonlinear programming sensitivity*](https://doi.org/10.1016/j.jprocont.2008.06.003),
  J. Process Control 18 (2008), p. 876, publisher abstract, “a predicted
  future measurement”. Optimise a nominal window between samples and
  apply a sensitivity correction when the true reading arrives. A large
  prediction error can invalidate a local correction. Preparation still
  has to finish between scans. Compare [Kühl et al.](prediction.md), who
  shift the window and budget one generalised Gauss–Newton iteration.

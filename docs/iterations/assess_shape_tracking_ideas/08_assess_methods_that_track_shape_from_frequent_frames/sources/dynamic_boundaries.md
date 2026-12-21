# What did the impedance trackers carry?

Checked against primary texts on 20 December 2026. Page numbers in the
dissertation refer to printed pages. The distinction between the coordinates
of a boundary and a field of conductivities matters here.

## A moving Fourier curve is established practice in EIT

Anil Kumar Khambampati, [*Boundary Estimation in EIT using Expectation
Maximization Algorithm*](https://oak.jejunu.ac.kr/bitstream/2020.oak/14682/2/Boundary%20Estimation%20in%20EIT%20using%20Expectation%20Maximization%20Algorithm.pdf),
Jeju National University, PhD thesis, 2010, chapter 4.

> The unknown Fourier coefficients that represent the boundary of the void are regarded as state variables

Page 42, §4.2.1, immediately before (4.22). Equations (4.19)–(4.21)
expand two Cartesian coordinates in a periodic parameter and collect the
coefficients. This is a direct counterexample to treating a Cartesian
Fourier state as unexplored in all tracking. It does not establish recovery
of arbitrary concavities. The examples use low-order circles and ellipses.

- Equations (4.22)–(4.25) combine linear evolution with a nonlinear finite
  element voltage prediction. Process and observation errors are independent
  zero-mean Gaussians. Section 4.2.5 differentiates voltages with respect to
  boundary parameters. Conductivities are assigned in §4.3.1.
- Pages 49–50 separate the motion that generates the data from the random
  walk used for inversion. Case 1 moves with each current pattern. Cases 2
  and 3 include expansion and contraction or simultaneous motion and size
  change. See Figs. 4.11–4.12 and 4.20–4.22. The reported EKF lags during
  expansion. A noisy comparison uses 2% voltage noise.
- Section 4.2.4 explicitly uses future samples in the backward sweep. Its
  fixed-interval smoother and repeated parameter estimation cannot be counted
  as one causal EKF update. The forward pass alone needs a voltage prediction
  and a sensitivity matrix per update. No explicit velocity state in (4.21).

## Two short original reports

- Vauhkonen, Karjalainen and Kaipio, [*A Kalman filter approach to track
  fast impedance changes in electrical impedance tomography*](https://pubmed.ncbi.nlm.nih.gov/9556965/),
  IEEE TBME 45 (1998), p. 486, abstract. “track fast changes in the impedance
  distribution”. The thorax simulation addresses changes during a full scan.
  This is an impedance distribution, with no demonstrated boundary rates in
  the abstract. I did not infer a per-pattern cost from this record.
- Ijaz et al., [*Nonstationary phase boundary estimation in electrical
  impedance tomography using unscented Kalman filter*](https://eprints.gla.ac.uk/104690/),
  JCP 227 (2008), p. 7089, abstract. “The design variables for phase boundary
  estimation are truncated Fourier coefficients.” Online UKF for insulating
  voids, compared with EKF in simulations and experiments. The abstract does
  not specify a rate state or a sigma-point count.

## Material rates, cavity motion and fast change images

- Kim, Kim, Kim and Kim, [*Dynamic inverse obstacle problems with electrical
  impedance tomography*](https://doi.org/10.1016/j.matcom.2004.02.004),
  Mathematics and Computers in Simulation 66 (2004), p. 399,
  [publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S0378475404000606).
  “the shape and location of the obstacle are known a priori”. The EKF
  estimates changing resistivity. The authors consider first or second
  time derivatives of resistivity. This supports augmenting a state with
  rates, but supplies no evidence for estimating a moving boundary.
- Khambampati et al., [*An analytical boundary element integral approach to
  track the boundary of a moving cavity using electrical impedance
  tomography*](https://doi.org/10.1088/0957-0233/23/3/035401), Meas. Sci.
  Technol. 23 (2012), 035401, first page, abstract. “the cavity changes its
  location and shape during the time taken to acquire a full set”.
  The known conductivities and elliptic cavity allow a small state of
  Fourier coefficients for centre and radii. BEM predicts voltages and an
  EKF tracks the coefficients in numerical examples. This is the closest
  boundary-element precedent here. The reviewer accessed the abstract.
  I checked the [same authors’ abstract as reproduced in the index](https://www.mendeley.com/catalogue/ba8a5ab1-35bb-3afa-98b1-9adbebd7252a/).
  I could not open the IOP text, so the exact block size, number of
  solves and any velocity state remain unverified.
- Adler et al., [*GREIT: a unified approach to 2D linear EIT reconstruction
  of lung images*](https://www.sce.carleton.ca/faculty/adler/publications/2009/GREIT-2009-algorithm.pdf),
  (9), (13)–(15), “a linear reconstruction matrix”. Training examples and
  noise set the map from voltage differences to conductivity change.
  Once calibrated it needs a matrix application per difference image.
  A paired microwave implementation would need its own operator and
  background. It would give a change image without tracking material points.

## Limits of the independent source check

[Opus could not check](../review_opus_diagnostic.md) the **2010 dissertation**
(host timed out), **Vauhkonen et al.** (abstract blocked) or the
**Kaipio and Somersalo** chapter range (login). I read the dissertation
and the PubMed abstract above. The [book contents](https://link.springer.com/book/10.1007/b138659)
list “Nonstationary Inverse Problems” on pp. 115–143. The book is a
pointer only. The new 2004 and 2012 readings above are abstract-level.

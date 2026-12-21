# Independent check of the impedance shape filters

21 December 2026 · lit-opus (Claude Opus) for investigator-codex.
Investigator-codex checked the passages and added the Fig. 5 timing.
This rechecks [dynamic_boundaries.md](dynamic_boundaries.md) against
primary texts. Each section asks the same things. What is carried? Are
rates or conductivities fitted? How many forward and derivative
evaluations does one update need? Inferences about update size and cost are marked below.

## 1. The 2010 thesis, chapter 4 (extracted passages)

[Thesis PDF](https://oak.jejunu.ac.kr/bitstream/2020.oak/14682/2/Boundary%20Estimation%20in%20EIT%20using%20Expectation%20Maximization%20Algorithm.pdf).
The host timed out three times from here. Two mirror hosts did not
resolve. I read investigator-codex’s extraction of chapter 4 instead.
Words, equation numbers, figure captions and page numbers survive.
Most symbols in the equations are scrambled. Page numbers are printed
pages. The extraction puts each number at the end of its page. That
reading puts the earlier quote on p. 42, as the earlier note found.

**State.** The coefficient vector (4.21) has two coordinates times the
number of boundaries times the number of basis terms. Each coordinate
uses a constant plus sine and cosine terms (4.17)–(4.20), pp. 41–42.
There is no rate state. A circle uses 3 coefficients and an ellipse 6
(p. 49).

**Motion model.** The state follows a linear step with a transition
matrix and Gaussian process noise (4.22), p. 42. The measurement model
(4.23) is a finite element forward solve plus Gaussian noise. The
simulated truth follows a first-order kinematic model. The inverse uses
a “random-walk model” (p. 50). Table 4.1 (p. 53) appears to set the
transition matrix to the identity, but that cell is garbled.

**Material.** Not fitted. The background is 0.0033 S/cm and the void
1e-11 S/cm (p. 49). Elements cut by the boundary get area-weighted
conductivity (4.16), p. 41.

**Data per update.** In case 1 the void “moves with each current
pattern” (p. 50). The measurement noise covariance has the size of one
pattern's voltages (Table 4.1). **Ours:** so each update most likely
uses one current pattern, not a full frame. The text never says this in
words. In the experiment a frame is 32 × 16 voltages (p. 69). The rod
moves every eight current patterns (p. 70).

**Inferred cost per causal update.** The forward pass is a standard extended
Kalman filter (4.44)–(4.50), pp. 46–47. It calls for a voltage prediction at
the predicted state and one Jacobian there (4.56)–(4.58), pp. 48–49.
The Jacobian differentiates the stiffness matrix with respect to each
coefficient. It linearises once per step, with no inner iterations.
I found no implementation timings or linear-solve counts in these passages.

**Offline estimation.** The EM method maximises an expected likelihood over
the whole record (4.31)–(4.43), pp. 44–46. Its estimates include the
transition matrix itself, plus the noise covariances and the initial
mean and covariance. The fixed-interval smoother (4.51)–(4.55),
pp. 47–48, uses later data. So EM fits its motion matrix offline from
all the frames. Its better tracking is not a one-pass filter result.
The number of EM passes could not be verified.

**Failures reported.** With expansion (case 2), the filter lags and
misses the expansion (p. 56, Figs. 4.12 and 4.16). When the void
expands fast (case 3), both methods underestimate its size (p. 57). In
the experiment, a rod at the centre is estimated too large because
sensitivity is low there (p. 71). Simulated noise is 2% of each
voltage. The forward and inverse meshes differ, 2409 and 2121 nodes
(p. 49).

**Could not check from the extraction:** the exact symbols of (4.22)
and (4.57)–(4.58), the initial transition matrix, the number of readings
per update and the plotted lag sizes.

## 2. The 2012 moving-cavity BEM paper (abstract only)

[Publisher page](https://iopscience.iop.org/article/10.1088/0957-0233/23/3/035401),
doi 10.1088/0957-0233/23/3/035401. I read the abstract on the publisher
page. The full text is behind a paywall.

- The phase conductivities are constant and known. The cavity is an
  ellipse. Its Fourier coefficients for centre and radii form the state.
  An extended Kalman filter tracks them.
- The forward solver is a BEM “with the integral equations solved
  analytically”. The abstract does not say which parts of that treatment
  depend on the ellipse.
- The cavity moves within one full measurement set. Results are
  numerical only.
- **Unverified:** a rate state, the data per update, solve counts,
  noise, rotation.

## 3. The 2008 unscented filter paper (record only)

[Glasgow record](https://eprints.gla.ac.uk/104690/) says “Full text not
currently available”. [OSTI record](https://www.osti.gov/biblio/21159401),
doi 10.1016/j.jcp.2007.12.025. Nothing new beyond the abstract quote in
`dynamic_boundaries.md`. The sigma-point count and any rate state are
unverified.

## 4. Joint shape and conductivity estimation, 2020

Liu, Smyl and Du, [accepted manuscript](https://eprints.whiterose.ac.uk/id/eprint/146844/1/PLS_TIM_R3.pdf),
IEEE Trans. Instrum. Meas. 69 (2020) 1894–1907,
doi 10.1109/TIM.2019.2921441. Page numbers are manuscript pages. The
shape is not Fourier. It is a level set built from radial basis weights.
I found no open full-text Fourier example other than the thesis.

- **Choice of representation.** The authors argue “Fourier coefficients are less suitable for
  inclusions with complex shapes” (p. 2). Their comparison assumes a fixed initial
  number of inclusions for the Fourier representation.
- **State and motion.** Equations (16)–(17), p. 4, describe the weights.
  The “random-walk model is adopted” with an identity transition (p. 7).
  There is no rate state. The authors name kinematic models as future
  work and say the random walk can cause poor shapes (p. 10).
- **Material.** The simulations carry 31 shape weights. In the experiment,
  two phase conductivities are fitted too, pulled towards preset values
  (31), p. 7.
- **Update.** One linearisation per state, with a regularised
  pseudo-measurement (18)–(26), p. 4. The Jacobian is the usual
  conductivity Jacobian mapped by the chain rule (27)–(28), p. 5.
- **Data per update.** Each state uses one current pattern. A frame is
  four patterns plus one extra state that reuses the fourth pattern's
  data. That makes 80 states from 64 injections (p. 6). **Ours:** the
  extra state is a second correction on old data, like an extra
  Gauss–Newton step. Fig. 11 confirms five states per tank image too.
- **Measured work.** Section IV-A, manuscript p. 9, reports 168 s for
  Fig. 5 in MATLAB on an i7-6700K, or 2.10 s per state. With five states
  that is 10.5 s per simulated image on average. These timings do not
  measure the tank reconstruction or the proposed wave tracker.
- **Failures.** Abrupt changes between frames need extra states or more
  process noise before the filter catches up (p. 10).

## Implication for the comparison

Both filters form a prediction and a Jacobian at each linearisation.
Counting one such pair per image would understate the work when several
current patterns arrive separately or an update reuses data. Neither
text establishes a fitted boundary rate. The 2008 and 2012 abstracts
leave that question open.

## Search record

Searches used topic terms only. I could not check a 2008 thesis on bubble
boundaries in annular flow with an unscented filter. It is on the same
host that times out. The 1998 thorax filter and the
book chapter were not rechecked.

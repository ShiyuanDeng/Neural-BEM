# Review: activity 08, methods that track shape from frequent frames

Written 20 December 2026 by `opus-diagnostic` (Opus 5.5), at the coordinator's request.
It reviews [plan.md](plan.md), [assessment.md](assessment.md), the three [source notes](sources/)
and [checks.py](checks.py) at `11a9dbf04`, written by investigator-codex. Its two Claude readers have not run, so this review covers only what is written so far.
**No fit, no forward solve and no GPU use.** I read primary texts on the web and ran one CPU geometry
check: [script](review_opus_diagnostic_checks.py), [output](review_opus_diagnostic_checks_output.txt).

## Verdict: fix, then usable

The reading is accurate. Every quote I could open says what the note claims, at the place it claims.
`checks.py` reproduces its saved output byte for byte. My own recount agrees with every number. The
solver claims match the code. Four items need fixing before the ranking guides a test. None needs a fit.

## Must fix

**1. The turn forecast builds in the generator's pivot.** The forecast turns the latest outline about
its own area centroid and adds no translation. Activities 03 and 07 generate every frame by turning the
truth about its area centroid ([`frame_data`](../../../../experiments/comparison/track_turning_target.py#L34),
[07 plan](../07_test_tracking_a_turning_target_at_permittivity_4/plan.md), "turns counterclockwise about the
area centroid ... does not translate"). So the 0.004–0.111% result assumes the true pivot. It does not
estimate it. "Do not supply step sizes or pivot" (test 1) holds only by name.

I turned the frame-1 truth outlines about pivots away from the centroid. This uses geometry only: no data
and no fit. Then I applied the forecast to the third frame:

| Pivot offset (equal-area radii) | 5° then 5° | 15° then 15° |
|---|---:|---:|
| 0 | 0.000% | 0.000% |
| 0.25 | 3.3–4.8% | 9.8–14.7% |
| 0.5 | 6.5–9.7% | 19.5–29.4% |
| 1.0 | 13.1–19.3% | 38.6–58.4% |

At one radius off-centre, the 15° forecast is worse than carrying the last answer (22.6–23.3% in 03).
**Fix:** repeat the whole rigid map, not just the turn. The map that takes the older outline to the
latest is a turn plus a shift. Apply it again: add the older-to-latest centroid shift, turned by the
same angle, to the current forecast. This is a one-line change. On 03's saved endpoints it gives the
same errors to 1e-4. The fitted centroids moved by at most 3e-6 radii. It is exact at every pivot above.
Say in the assessment and in test 1 that 03 and 07 cannot test pivot estimation, because their pivot
is the centroid.

**2. Rank 3 above rank 4 has no support, and test 2 leaves out the free alternative.** The assessment's
"After a scan" paragraph shows this. When the last fit matches its data, the damped step from the
field difference is the ordinary first correction step. By the same algebra, the field forecast taken
"before the next scan" (rank 3) roughly redoes the last accepted shape change in normal coordinates.
That is rank 4, which costs no wave solves. Rank 3 costs up to F + J more, and the field check shows the
field path already curving at 15° (ratio 1.40–1.50). Rank 3 does gain two things. It needs no label
matching, and it can see past an error in the older fit. Neither is measured.
**Fix:** in test 2, compare the field forecast with the registered shape forecast (rank 4), or add
rank 4 as a third arm, each feeding its own endpoints forward. Otherwise, rank 4 above rank 3 until a
test separates them.

**3. The sampling-filter costs leave out the shape-space that the cited paper itself uses.** Row 7
prices an unscented transform on 47 states (95 forward predictions). CONDENSATION restricts each contour
to a low-dimensional "shape-space" X, with matrix W "of rank N_X considerably lower than the 2N_B
degrees of freedom" ([Isard and Blake, eq. (9), journal p. 11](https://courses.cs.duke.edu/spring06/cps296.1/handouts/Isard%20Blake%201998.pdf)).
For 07's rigid turns, the state is a turn, a two-part shift and the log contrast: 4 states, so
2·4+1 = 9 F. At the assessment's own mixed-call proxy (about 0.15 s per F), that is about 1.3 s. It
matches two accepted corrections. The same holds for rank 5. B7 can take the rigid motions as its directions, and one reciprocal batch
serves every direction, so a rigid-subspace J costs no more than the usual J.
**Fix:** add a rigid-subspace line to rows 5 and 7 with these counts, and say that the 47-state figure
applies to free deformation. A related cheap option belongs on the list: score a few candidate starts
(carry, repeat the turn, triple the turn) at one F each and keep the lowest misfit. This targets the
45° jumps, where every single forecast failed (38.8% and 43.2%).

**4. Test 1's rule needs exact wording.** Four points:

- "Fewer total work units per sequence": say whether every one of the four sequences must use fewer,
  or only their total.
- "A baseline pass at 5%": define it as a final unaligned area error of 5% or less with a usable state,
  as 07 does.
- Work also depends on the schedule. A carried fit still runs every stage from band 11 up. A latency
  claim should use the trace that 07 already records, "first time within 5%" and "time to stay within
  5%", and add the cost of the forecast.
- Keep total work units as a second number.

## Checks of the numbers

- **Rerun.** `checks.py` under the EMNerf environment, with no CUDA device visible, reproduced
  `checks_output.txt` byte for byte.
- **Recount.** Independent code with direct Fourier evaluation in place of FFT padding, and Procrustes
  turn estimation:
  - sequence: 10 fits, median 33.17 s, mean 48.34 s, range 20.92–120.03 s;
  - moved starts: 63, median 29.22 s, mean 44.87 s, range 5.53–140.68 s;
  - cold fits at contrast 4: 10, median 19.17 s, range 6.56–55.80 s;
  - all eight carry and turn errors to 1e-4.
  The tables in the assessment match the output to rounding.
- **Assessment tables.** All 32 forecast cells, the field ratio ranges (0.62–0.71, 0.92–0.95,
  1.40–1.50), the kite gap (51.39655% to 0.02130%) and the cost table match. The cost table works out:
  57, 114 and 171 charged calls at 0.147 s per 19 calls give 0.44, 0.88 and 1.32 s. Test 2's budget
  (about 25 s, or 30 s with extra trials) also works out.
- **What the script reads.** The carry column is asserted against each record's saved
  `start_area_error`. `work_units` counts forward and reciprocal calls equally
  ([`work.py`](../../../../solvers/bem_inverse/work.py#L32)), so "seconds per 19 charged calls" means
  what it says.

## Claims about our solver

All of these match the code at `11a9dbf04`. No file under `solvers/` has changed since then.

- **Carried start.** Carried frames enter `one_fit('full', …)` (`frequency_schedule='simultaneous'`)
  from the previous answer ([`prediction`](../../../../experiments/comparison/track_turning_target.py#L90)).
  They start at band 11 and storage 192 ([policy](../../../../solvers/bem_inverse/policy.py#L86)).
  This path skips the warm-up and ladder. It is not the default cold path.
- **B5 and B8.** B5 scales prediction minus observation by each frequency's observed norm and the
  square root of its weight. B8 applies the same map. So field differencing needs a frozen common
  scale, as the note says.
- **B7.** B7 uses normal velocities, and one reciprocal batch serves every direction.
- **Contrast column.** The contrast column costs one extra forward solve per frequency, as a one-sided
  step in log contrast ([`fit_stage.py`](../../../../solvers/bem_inverse/fit_stage.py#L164)). So J = 19
  reciprocal + 19 forward is right.
- **Slider.** It maps 23 normal moves at band 11 into 385 stored coefficients and keeps the existing
  uneven speed. It checks area, speed and self-crossing.
- **C11 and C12.** C11 accepts only a lower loss. C12 rebuilds J after every accepted step under the
  default `avoid_terminal_linearization=False`.
- **Material and noisy fits.** The level penalty refuses fitted material. Noisy fits crop at band 64.
- **Line anchors.** All are within a few lines of the code they name.
- **Not 08's issue.** B6 and "Geometry update" in the
  [chain](../../../reference/inverse_information_chain.md) still describe the spectral update as the
  one selected. The experiments' default is `slider`
  ([bem.py](../../../../experiments/comparison/bem.py#L43)). The coordinator may want the chain updated.

## Quotes and locations

Checked against the primary text. PDF pages are given where they differ from printed ones.

| Source | Result |
|---|---|
| Simonetto et al. | Holds. "first-order backward finite difference" follows (10), PDF p. 4. The two gradients are taken at the same x_k. Strong convexity is assumed |
| Kühl et al. | Holds. "one iteration per measurement sample" is in the abstract, p. 71. §§3.3–3.4, Table 1 and Remark 4 (finite operations if adaptive parts are capped) are on p. 75–76. **Wording:** the paper's phases are "preparation" and "**estimation**", not "feedback" |
| Terzopoulos and Szeliski | Holds. "nodal velocities ... as explicit state variables along with the positions", p. 16, before (1.35) |
| Wan and van der Merwe | Holds, read from page images because the PDF uses Type 3 fonts. "a weighted sample mean and covariance" is between (7.31) and (7.32). There are 2L+1 sigma vectors (7.30). The augmented state is in "Unscented Kalman Filter", p. 7 |
| Isard and Blake | Holds. "simultaneous alternative hypotheses" is in the abstract, journal p. 5. Second-order dynamics are eq. (10). See must-fix 3 for eq. (9) |
| Liu and Ahuja | Holds. The quote is in §6, PDF p. 5. Fig. 3 compares with "predicted translation". Neither method predicts the fin. Also note that their eq. (1) normalises arc length, which is a precedent for equal-arc sampling (question 4) |
| Deng et al. | Holds. The quote is in §II, PDF p. 3. Parallel transport is on p. 4 |
| Lee, Lim and Kang | Holds. The objective names translation and rotation, p. 5. Remark 2 is on p. 5. Step 0 runs only "when the shape of Ω0 is unknown". "a total of 9 steps", p. 14. One incident field |
| Son, Lee and Park | Holds. (3.7) is on journal p. 13575. 925 MHz. N = 16 antennas. "each of the experiments took approximately 15 seconds" |
| Incorvaia | Holds. The quote is on p. 158 (PDF and printed agree), §5.4. Three level-set frames give centres, then a sparsity reconstruction stopped after 15 sweeps, nearest-neighbour selection, then Algorithm 12. Simulated. Target permittivity assumed known |
| Ijaz et al. | Holds (abstract). "estimated online with the aid of unscented Kalman filter", compared with the EKF in simulation and experiment. The abstract does not say whether conductivity is known |
| Tobon Vasquez et al. | Phrase holds, but it is in the **Introduction** (PMC full text), not next to (1)–(2). The DBA, TSVD and 24×24 differencing hold. The timing sentences (<4 min, ~10 min, <1 s) I saw only through a fetch summary |
| Khambampati thesis | **Not checked.** The host timed out four times. The thesis details rest on the author's note alone: random walk, fixed conductivities, lag during expansion, 2% noise, the §4.2.4 smoother |
| Vauhkonen 1998 | Exact phrase not checked (cookie wall and empty IEEE page). Secondary listings confirm a Kalman filter tracking a simulated thorax, pp. 486–493 |
| Allgower–Georg, Kaipio–Somersalo | Chapter page ranges not checked (Springer login) |

The claim that a Fourier boundary state is established practice in EIT does not hang on the thesis
alone. Ijaz et al. (2008) say it in their abstract. So does the 2012 moving-cavity paper, which the note
lists as unopened. Its abstract is public:
"[an] extended Kalman filter (EKF) is used as an inverse algorithm to estimate the time varying Fourier
coefficients", with a BEM forward solve, and "the cavity changes its location and shape during the time
taken to acquire a full set" ([IOP](https://doi.org/10.1088/0957-0233/23/3/035401)). It is the closest
precedent to our solver, a BEM forward model with a Fourier boundary, and should be cited from its abstract.

## Notes

- **Test 2 cannot run yet.** No activity 09 exists. Its frames, interval and noise must be fixed first.
  They must stay on TG-002 scenes. Test 2's step cap is a shared non-default setting, which the
  assessment admits. A pass therefore says nothing about the default schedule.
- **The 03 design favours the forecast twice.** The repeated steps are exact copies (5, 5, 15, 15),
  and the pivot is the centroid. The assessment already flags changing turn speed. Must-fix 1 covers
  the pivot.
- **Within-scan motion.** Activity 08 treats this correctly as a model violation. Vauhkonen (1998) and the 2012
  BEM paper both update within one scan. That is the conventional answer if the sweep takes longer
  than the motion allows.

## Conventional methods the reading missed

These are leads, not quote-checked in this review except where marked.

- **Coordinated-turn models and interacting multiple models** (Blom and Bar-Shalom, IEEE TAC 1988;
  Bar-Shalom, Li and Kirubarajan, 2001). "Repeat the estimated turn" is the standard constant-turn-rate
  model. Interacting multiple models are the standard way to handle a switch in turn rate: 5° to 15°
  to 45° in 03 and 07. Must-fix 3's candidate-start scoring is a cheap version of this.
- **Shape-space contour tracking** (Blake, Curwen and Zisserman, IJCV 1993; Blake and Isard, *Active
  Contours*, 1998). This is the main conventional line behind CONDENSATION. It fits affine or
  Euclidean subspaces with learned second-order dynamics. Its use is confirmed through Isard and Blake's
  eq. (9).
- **Ensemble Kalman methods** (Evensen 1994; Iglesias, Law and Stuart, *Inverse Problems* 2013). These
  are derivative-free and need a few tens of forward runs. They are standard for expensive PDE models,
  including level-set boundaries in reservoir history matching. Of the sampling methods, the table
  covers only unscented and particle filters.
- **Sensitivity-based ("advanced-step") moving horizon estimation** (Zavala, Laird and Biegler, *J.
  Process Control* 18, 876–884, 2008; bibliographic details confirmed). Solve for the predicted
  measurement before it arrives, then apply one sensitivity correction. This is exactly the "prepare
  before the scan" idea. Kühl et al. (2011) cover the real-time-iteration form of it.
- **Fourier-descriptor normalisation of start point and rotation** (Zahn and Roskies 1972; Persoon and
  Fu 1977; Kuhl and Giardina 1982). This is the conventional answer to question 4, relabelling versus
  motion. The equal-arc, cyclic-shift and cross-correlation check re-derives it.
- **The earliest EIT obstacle tracker.** Kim, Kim, Kim and Kim, "Dynamic inverse obstacle problems with
  electrical impedance tomography", *Math. Comput. Simul.* 66 (2004) 399–408, uses an EKF (title and
  keywords confirmed). It predates the thesis and Ijaz et al.
- **Real-time linear difference EIT** (GREIT, Adler et al., *Physiol. Meas.* 2009). This is the
  conventional instance of row 8's fixed difference map.

## Reproduce

From this folder, run `CUDA_VISIBLE_DEVICES="" /home/drdeng/miniconda3/envs/EMNerf/bin/python review_opus_diagnostic_checks.py`.
It reads the 03 records and frame truths, and the 19 November cold records. It writes nothing.

## Fixes checked

Checked 21 December 2026 against `a740cd97d`. I checked only the four must-fix items and the newly
added sources. No fit and no GPU use. `checks.py` reruns byte for byte against the new
`checks_output.txt`.

### Verdict: done

**1. Pivot: done.** The forecast now applies the whole old-to-latest map, the latest outline turned
about the older centroid and then moved to the latest centroid ([checks.py](checks.py#L128)). This is
the map I asked for. Its scores match my independent ones to 1e-4 (38.8069%, 0.0168%). The headline,
the table and test 1 now say that neither 03 nor 07 can test pivot estimation.

**2. Ranks 3 and 4: done.** Registration is now rank 3 and the field change rank 4, with the reason
given. Test 2 has three arms: carry, registration and field change. The field change is preferred
only if it beats registration on start error at no extra median time. The budget works out: 24
two-step corrections plus 8 preparations come to about 35 s, or 42 s with extra trials.

**3. Shape-space costs: done.** Rows 5 and 7 price the rigid state (4 variables, 9F, 171 forward
solves, about 1.32 s) separately from free deformation (47 variables, 95F). Ensembles are added at
N F each. The candidate-start scoring (3F, about 0.44 s) is described honestly. The factor three
was chosen after seeing the jumps, so it is kept out of test 1.

**4. Test 1 rule: done.** The rule now:

- holds in each of the four sequences;
- defines a baseline pass;
- takes both trace times from 07's rule, plus the forecast's own time;
- counts missing times as slower than any finite time;
- requires the GPU alone before seconds are compared;
- requires fewer work units in every sequence.

A win needs all of these.

### New sources

Checked against the primary text unless marked:

- **Oreshkin et al.:** holds. "unknown constant turn rate and cartesian velocity", PDF p. 18.
- **Oxtoby et al.:** holds. The mixing sentence is in the appendix around (A7), PDF p. 9.
- **Blake, Curwen and Zisserman:** holds. The abstract quote is on the Oxford record, pp. 127–145.
- **Zahn and Roskies:** holds. The OCR text interleaves the two columns, but the passage on "the same
  curve with different starting points" is on PDF p. 12.
- **Persoon and Fu:** holds. "adjust the starting point" is on journal p. 173.
- **Kuhl and Giardina:** holds. "the starting point on the contour" is on p. 236. The text is
  scanned, so I read the page image.
- **Evensen (2003 EnKF paper):** holds. The finite-ensemble sentence follows (20), PDF p. 10.
- **Iglesias, Law and Stuart:** holds. "spanned by the initial ensemble" is on p. 1.
- **2012 BEM cavity paper:** holds. The abstract confirms known conductivities, an elliptic cavity
  whose Fourier coefficients give centre and radii, and numerical experiments only.
- **Tobon Vasquez et al.:** holds. All three times are now confirmed word for word in PMC §3.2.
- **GREIT:** "a linear reconstruction matrix" appears only in a search snippet of the Carleton PDF.
  The PDF itself failed on a TLS error.
- **Kim et al. (2004):** a mirror of the abstract confirms the substance. Obstacle shape and location
  are known, and an EKF estimates fast-changing resistivity. The publisher page returned 403, and the
  time-derivative detail is unchecked.
  **My first review got this lead wrong:** I called it "the earliest EIT obstacle tracker". It does
  not track a boundary. The revision corrects this.
- **Not opened:**
  - Blom and Bar-Shalom: the exact phrase "the timing of hypotheses merging" (IEEE page empty;
    records confirm the subject).
  - Zavala et al.: the exact phrase "a predicted future measurement" (publisher stub; secondary
    sources describe the same predicted-measurement step).
  - Evensen (1994): the abstract phrase (PDF over 10 MB).

None of these carries a ranking or a test.

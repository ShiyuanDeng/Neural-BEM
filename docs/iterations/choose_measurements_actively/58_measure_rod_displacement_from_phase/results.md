# 58 · Rotation phase puts the rod about 26.4 mm from the axis in the eight-frequency file

31 December 2026 · investigator-policy · [Plan](plan.md) · [Literature](literature.md)
· [Code][code] · [Frequency summaries][summary] · [Every gap][gaps] · [Checks][checks]

**The measured phase argues against treating 30 mm as exact for
`dielTM_dec8f`.** At 2–6 GHz the five displacement estimates have a
median of **26.30 mm** with the file labels and **26.34 mm** with the
transmitter correction. The unused 7 and 8 GHz bands agree. The 1 GHz
estimate is an exception. Displacement here means distance from the
rotation axis to the rod centre. It is separate from the rod's radius.

**The four-frequency file tells a different story.** At both shared
frequencies its displacement is about 32 mm. The files differ in the
fields themselves and in their angular phase variation. Do not pool them
as repeated evidence for a single position.

This measures an apparent phase centre under the assumptions below. It
cannot establish that the mount moved, supply surveyed coordinates or
justify changing [47's fixed nominal score][47]. No reconstruction,
estimated centre or published displacement entered the calculation.

## What the measurements say

Each entry is a displacement in mm from raw total minus incident.
The two main columns use identical phase increments. The corrected
column subtracts 2.5° from the transmitter bearing. The interquartile
range and both signed medians use corrected angles. The sign is the
nominal receiver bearing minus transmitter bearing, wrapped to ±180°.

| File | GHz | Labels | Corrected | Middle half of gaps | Negative | Positive |
|---|---:|---:|---:|---:|---:|---:|
| 8f | 1 | 30.41 | 30.80 | 28.93–32.70 | 31.44 | 30.16 |
| 8f | 2 | 26.23 | 26.34 | 26.13–26.41 | 26.12 | 26.41 |
| 8f | 3 | 26.53 | 26.84 | 26.62–27.06 | 26.81 | 26.99 |
| 8f | 4 | 26.28 | 26.17 | 25.97–26.30 | 25.96 | 26.26 |
| 8f | 5 | 26.30 | 26.17 | 25.95–26.41 | 25.95 | 26.36 |
| 8f | 6 | 26.75 | 26.67 | 26.47–27.20 | 26.44 | 26.98 |
| 8f | 7 | 26.53 | 26.43 | 26.28–26.83 | 26.24 | 26.49 |
| 8f | 8 | 26.78 | 26.73 | 26.61–26.84 | 26.64 | 26.81 |
| 4f | 4 | 32.24 | 32.01 | 31.59–32.10 | 31.57 | 32.02 |
| 4f | 8 | 32.35 | 32.41 | 32.18–32.56 | 32.17 | 32.52 |
| 4f | 12 | 32.08 | 32.00 | 31.76–32.63 | 31.90 | 32.54 |
| 4f | 16 | 31.57 | 31.48 | 30.82–32.07 | 31.44 | 32.08 |

At 2–8 GHz the 8f medians lie below both published descriptions,
including +28 mm. The negative and positive groups each give the
same conclusion. The correction reduces the disagreement between gap
signs in these bands. An unknown common rotation changes the direction
of the inferred centre but cannot change the length of its vector.

The [shared-frequency comparison][checks] matches by transmitter,
receiver and frequency. It covers only unreserved rows. Differences
below are the norm of 4f minus 8f divided by the 8f norm.

| GHz | Identical rows | Incident | Total | Scattered | Corrected 8f → 4f distance |
|---|---:|---:|---:|---:|---:|
| 4 | 0 of 1,620 | 1.66% | 11.85% | 27.23% | 26.17 → 32.01 mm |
| 8 | 0 of 1,620 | 3.19% | 20.24% | 40.57% | 26.73 → 32.41 mm |

At 4 GHz the medians of the corrected x and y components are
(+1.88, +26.10) mm in 8f and (−1.65, +31.97) mm in 4f. At 8 GHz
they are (+1.99, +26.66) and (−1.64, +32.37) mm. The distance
column uses the median of individual lengths. The component medians
are reported separately. Different files do not prove independent
acquisitions or explain the difference.

## How to read distance directly from phase

1. **Rotate a fixed pair.** The source stays fixed in the room and the
   target turns. In target coordinates both outward antenna bearings
   advance 10° per view. For example, nominal +120° starts at file
   keys (1,25), (2,27), (3,29). Continue for all 36 views.
2. **Remove the constant response.** Use the published positive time
   convention. [Subtract incident from total][raw]. For each adjacent
   pair of views take the principal phase of the next scattered field
   times the complex conjugate of the current one. Include the last
   to first step. A constant complex multiplier cancels.
3. **Measure the once-per-turn variation.** For a circular scatterer
   in the far field, the intrinsic response is constant at a fixed gap.
   Displacement shortens the two paths by the projection of the centre
   on the sum of the outward antenna unit vectors. Its phase therefore
   varies sinusoidally as the pair rotates. The adjacent difference
   has the same harmonic, with a known midpoint direction.
4. **Convert to mm.** [Project the increments][project] onto minus sine
   and cosine of the midpoint transmitter label. For the masks here,
   each coefficient is twice the mean product. Take the length of the
   two coefficients and divide by the product of the air wavenumber
   in radians per mm, the 10° chord length on a unit circle, and the
   length of the antenna vector sum. This last factor is where the two
   angular conventions differ. No unwrapping or position search.
5. **Summarize by frequency.** [Take the median][groups] over the
   14 complete gaps ±60°, ±70°, …, ±120°. Each contributes 36
   increments. The 12 intervening gaps have 30 retained views and
   24 adjacent increments each. Keep them separate. Never bridge a
   missing view. Larger absolute gaps lose translation sensitivity.
   Exactly opposite label directions cancel, so no label estimate
   exists at 180°.

**Worked check.** For 8f at 4 GHz and +120°, the two measured
coefficients are 0.32978 and 0.16905 radians. Their length is
0.37059 radians. Corrected geometry gives 0.014058 radians per mm,
hence 26.36 mm. At 30 mm the length would be 0.42173 radians.
The same gap in 4f has length 0.45012 radians, giving 32.02 mm.
This one gap illustrates the arithmetic. The table uses all 14.

## How stable is that conclusion?

- **Calibration.** Dividing each view by its own nominal-opposite
  incident field changes the median distance by at most 0.0013 mm
  across all files, frequencies and conventions. The model's
  opposite-link propagation factor is constant across rotations.
  This tests a common complex gain. Changes specific to each receiver
  could still matter.
- **Missing angles and signal strength.** For 8f at 2–8 GHz the
  corrected medians from the partial gaps range from 26.13 to 26.91 mm.
  Splitting the complete gaps into weaker and stronger halves by their
  median scattered magnitude gives medians from 25.99 to 27.23 mm.
  Omitting each 60° sector of increment midpoints in turn gives
  25.95–27.11 mm. These are sensitivity checks on related measurements.
  They supply no statistical confidence interval.
- **1 GHz.** The weaker and stronger halves give 32.85 and 28.87 mm.
  At +120° the harmonic amplitude is only 0.124 radians with 0.043
  radians residual RMS. The analogous 4 GHz values are 0.371 and
  0.009. The low frequency gives little phase change per mm. This
  band alone does not argue against 30 mm.
- **5 GHz.** On 8f the two ±70° gaps each accumulate a net −1 turn
  in principal increments, inconsistent with a simple sinusoidal
  translation phase. Their minimum scattered magnitudes are 0.00168
  and 0.00120 in file units. They return 24.53 and 15.84 mm.
  Both remain in the median. No scattered sample is exactly zero.
- **16 GHz.** In 4f the ±60° increments approach π and accumulate
  nonzero turns. At −60° even a pure translation of 30.65 mm can
  reach π in one step. At +90° the residual RMS is 1.46 radians
  despite zero net turns. The 16 GHz median is vulnerable to wrapping
  and weak returns. The 4, 8 and 12 GHz results already show the
  discrepancy without relying on 16 GHz.

The method assumes stable antenna response, circular symmetry and a
first-order path-length approximation. Finite range, mount scattering,
angle-dependent calibration, deviations from circularity and drift can
produce angular phase variation. Any component with one cycle per turn
can mimic displacement, even with a small residual. Resolving the
actual mechanical centre still requires independent registration.

## Records and boundaries

The [reader][read] verifies the [public file hashes][files] and checks
the saved mask against the [original rule][mask]. It skips all 144
reserved keys per frequency before decoding fields. It retained 12,960
rows in 8f and 6,480 in 4f and skipped 1,152 and 576 respectively.
No withheld prediction was scored. No reconstruction was read or run.

The [arithmetic check][test] recovered a known phase displacement to
within 7 × 10⁻¹⁴ mm across signs, masks and angle mappings where the
projection exists. This checks the calculation only.

From the checkout root in gf5, with the pinned CC-CSI tables installed,
run

```sh
python experiments/choose_next_pair/rod_phase_displacement.py
```

[Checks][checks] include the exact hashes and overlap counts.
[Gap rows][gaps] retain both angle conversions, phase coefficients,
wrap limits, signal strengths, residuals and sector omissions.
[Summaries][summary] include all 48 frequency, angle and calibration
combinations. No changes to solvers, defaults or pages.

[47]: ../47_check_fresnel_rod_reference/results.md
[code]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py
[read]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py#L36-L60
[raw]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py#L75-L93
[project]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py#L96-L145
[groups]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py#L148-L181
[test]: ../../../../experiments/choose_next_pair/rod_phase_displacement.py#L184-L205
[files]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/supplements.json
[mask]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L44-L47
[summary]: ../../../../results/active_sensing/2026-12-31_measure_rod_displacement_from_phase/summary.csv
[gaps]: ../../../../results/active_sensing/2026-12-31_measure_rod_displacement_from_phase/gaps.csv
[checks]: ../../../../results/active_sensing/2026-12-31_measure_rod_displacement_from_phase/checks.json

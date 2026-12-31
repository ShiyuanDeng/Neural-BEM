# 58 · Measure rod displacement from phase as the target turns

31 December 2026 · investigator-policy · Follow-up to [47][47]

The coordinator asked for evidence against the nominal 30 mm displacement
directly from the public files, independent of our reconstruction. The
coordinator owns the literature search. No new fit, inverse or forward run,
parameter tuning, reference-based selection, page or default change.

## Question and rules before reading the fields

Does the first angular harmonic of scattered phase increments imply
a displacement consistently different from 30 mm? Compare the two angular
conventions, both signs of the gap, frequencies, scan files, signal strength
and the effects of calibration and incomplete rotation coverage.

Use the [same pinned files][files] as 47 in the first CC-CSI opus. Verify
both hashes. Before decoding any fields, exclude every [reserved key][mask]
at **all** frequencies in **both** files. Check indices against the saved
mask and keep counts. Compare only retained rows at 4 and 8 GHz, by key,
for equality of incident, total and scattered fields. Do not assume the
two files are independent. Do not read any fitted returns.

Use 1–8 GHz in the eight-frequency file and 4, 8, 12, 16 GHz in the
other. Separate 2–6 GHz used by the six-link experiments from unused
frequencies. These public data have other historical uses. This is a
diagnostic, with no new claim of withheld validation.

## Measurement and comparisons

Assume a far-field circular, rotationally invariant response at fixed
signed gap. With the published positive time convention, total minus
incident has translation phase equal to wavenumber times the projection
of position on the sum of the two outward antenna unit vectors. Adjacent
rotation differences cancel an unknown constant complex response.

- Keep every signed nominal receiver-minus-transmitter gap, separately
  by file and frequency. Take principal phase differences of adjacent
  10° rotations including wraparound. Never bridge an excluded row.
  Project increments on the sine and cosine of rotation midpoint.
  Account for the exact 10° chord and convert to mm with the speed of
  light 299792458 m/s. No phase unwrapping or shift search.
- Compare file labels and a −2.5° transmitter correction using the
  same observed increments. Use raw scattered phase first, then divide
  by the measured incident field at the nominal opposite receiver per
  view and frequency to check sensitivity to a shared complex factor.
- Primary per-frequency summary is the median inferred radius of
  displacement over the complete 36-view gaps ±60°, ±70°, …, ±120°.
  These give strong translation sensitivity and equal sign coverage.
  Give spread and signed summaries. Compare incomplete 5° offsets in
  the same range and show results nearer opposition separately. Do not
  infer position at a zero projection. Do not drop a poor frequency.
- Report weak signals, vanishing values, proximity to phase wrapping,
  cycle sums and departures from the first harmonic. Compare the weaker
  and stronger halves by median scattered magnitude within each primary
  frequency group. Do not select a threshold from position agreement.
  Report the wrap limit from geometry. Summarize the effect of leaving
  out each group of six consecutive rotation increments if useful.

Evidence against nominal means a consistent shortfall across frequencies,
gap signs and both conventions larger than the variation between these
checks. Report exceptions and limits. A phase centre is not a survey.
Do not interpret spread across related rows as a confidence interval.

## Budget and evidence

One CPU-only table calculation plus arithmetic and mask checks, no solver.
Use the gf5 environment. From the repository root run

```sh
python experiments/choose_next_pair/rod_phase_displacement.py
```

Store summaries, per-gap measurements, input hashes, shared-frequency
checks and failures under
`results/active_sensing/2026-12-31_measure_rod_displacement_from_phase/`.
Write the interpretation and reproduction links in [results](results.md).

[47]: ../47_check_fresnel_rod_reference/results.md
[files]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/supplements.json
[mask]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L44-L47

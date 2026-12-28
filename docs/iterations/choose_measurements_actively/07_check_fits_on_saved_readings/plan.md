# Check fits on saved readings

28 December 2026. Written before the replay by uncertainty-astra.

The user asked for independent Tx and Rx positions, chose a small local
comparison without workers, discussed the fixes with Claude Opus 5.6 at
xhigh and said “go”. I chose the settings and limits below. This activity
holds the pairs fixed. The next one will check how to choose them.

## Questions

- Can a fit improve while respecting the limit on how much points on the
  outline can bunch up? All seven stalled, failing fits before a free
  choice in [the previous comparison](../06_choose_tx_and_rx_continuously/results.md)
  reached that limit. A predicted drop might point outside the allowed set.
- After that check, can a small amount of shared shape detail predict a
  reading that the fit has yet to see? Can it reduce area error?

## One replay

Reuse all 80 [saved states and prefixes](../../../../results/active_sensing/2026-12-28_free_ring_angles/steps.jsonl)
of TG-002 circle, kite, peanut and star at contrast 4, two noise draws.
At three pairs the state is shared. At four through six pairs use each
of grid, rotation and free. Keep the exact observed data, including
noise. Use the same five frequencies, noise per real component 0.0004445,
one centred start, modal Müller and slider warm-up on the lowest real
frequency, recovered contrast and no localisation. Reuse those fits.
No second start. No new angles, signals or noise draws.

1. Keep each saved ten-number fit as a reference.
2. Continue a nonstationary fit in those same ten numbers. Keep the
   original speed floor at 10% of the mean on 128 points, the material
   bounds and the other shape checks. Use a damped least-squares step
   with linearised speed constraints, then check the actual trial and
   require a decrease. Report the predicted drop with the constraints.
   Check stationarity at 48 and 96 nodes with the study's 0.000001
   tolerance. Keep the original 95% misfit limit at both resolutions.
   A stalled fit can still fail. Keep that record.
3. From each continued state, also fit three more complex coefficients
   starting at zero. Orders −3, −4, −5 add the next three normal
   harmonics on a circle. One set is shared across every pair and
   frequency. Penalise the squared size of each real component with
   standard deviations of 5 mm, 2.8125 mm and 1.8 mm. These fall as
   the inverse square of the absolute order, starting at one tenth of
   the existing 50 mm shape scale. Keep the noise and the data check
   unchanged. The penalty is separate from the measured misfit.
4. Test the proposed rule of using the extra detail only after a failing
   ten-number data check. Keep the ten-number state if the extra fit is
   invalid, fails to settle or increases the measured misfit. Also show
   the outcome of fitting extra detail everywhere as a diagnostic.

## Measures and decisions

Predict each next saved pair from just its prefix using the chosen
positions and all five frequencies. Then compare with the actual noisy
reading. Average squared real and imaginary errors in the original
noise units over ten components per pair and over three transitions,
three paths and both draws equally per shape. Score the 72 forecasts
per method before fitting the added reading. Check prefix equality.
The positions were picked earlier using the old fits. This tests the
fit on those paths only. The readings are already open to the study.

Report raw misfit, passes, stalls, elapsed time, missing plus excess
area divided by true area at four through six pairs and at six alone.
Use the previous cap of 2, also the cost of an invalid fit. Keep every
failure. Truth enters only for scoring. Stop on corrupt input or
missing predictions. This is outside the default inverse path.

Keep the conditional extra detail for the next comparison only if
both peanut and star improve in mean forecast error and six-pair
area error against the continued ten-number fit. For circle and
kite separately allow at most 10% relative increase in forecast error
and 0.5 percentage points in six-pair area error. The conditional
rule must also lower the four-shape mean area error over pairs 4–6.
The same limits apply to the diagnostic, which cannot replace the
conditional rule. Report what changes on converged fits separately.
Treat the replay as a check of a proposal, with no population claim.

## Limits and commands

One serial CPU process and one numerical thread. Allow at most 80
continuations and 80 wider fits, each limited to 120 accepted steps,
300 trial evaluations and the same maximum damping as the ring study.
Allow 30 minutes. Preserve progress and any failure. No workers.

From the repository root in EMNerf run

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_checked_fit.py experiments/choose_next_pair/test_continuous.py
python -m experiments.choose_next_pair.replay_fits --out results/active_sensing/2026-12-28_replay_ring_fits
```

Save settings, hashes, fits, forecasts and the summary in
[the replay folder](../../../../results/active_sensing/2026-12-28_replay_ring_fits/).
Write the findings here in `results.md`.

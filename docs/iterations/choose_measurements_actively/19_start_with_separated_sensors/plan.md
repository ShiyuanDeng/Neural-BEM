# Do later transmitters and receivers still land together after a wide start?

30 December 2026. The user asked “but when the first three sensors arent paired, does later sensor placement still end up having the same TxRx location”.
The coordinator specified this follow-up, the two starts, paired and joint
rules, counts and timing. Only the prescribed three links or all nine links
are observed initially. These are still three transmitters and three receivers.

## Fixed comparison

Keep six equally spaced sites on the 0.30 m ring. In degrees, (Tx,Rx) starts are

- 60° — (0,60), (120,180), (240,300)
- 180° — (0,180), (120,300), (240,60)

Keep the roles even when the receiver angle is smaller. With one link per
pair (A), choose both later angles freely as in activity 15. With every
receiver hearing every transmitter (C), choose them jointly by the gain
of all new ordered links. Each ordered slot keeps its own noise. At three
pairs C has the same nine physical links for either starting gap, with
noise assigned by slot, so the noise on a given link can differ.

Use activity 15’s six TG-002 shapes, draws 2 and 3, contrast 4 recovered,
five real frequencies from 0.4 to 1.2 GHz, 0.2 GHz apart, and scattered
fields with noise 0.0004445 per real component. One centred start per fit,
modal Müller and slider with lowest-frequency band-1 warm-up, no localisation,
then the same ten numbers, continuation, three-state score and free search.
Pass the starting stations explicitly. Keep the default 0° and all shared
code unchanged. No 28-number fit. No refitting or rescoring prior activities.

Read saved picks and errors only from activities 11 (10° old_free), 12
(10° joint), 14 (0° paired and joint) and 15 (0° joint). Show the older
joint rule separately because it merged reciprocal links within 0.001°.
Activity 15 verified its paired arm identical to 14.

## What will count

- Record the shorter Tx–Rx arc at picks 4, 5 and 6 by arm, start, shape
  and draw. Count gaps at most 0.01°, below 5°, above 30° and above 90°.
  Call the first group together. Report the counts out of 36 and by pick
  out of 12. A majority means more than half. One exception rules out
  “always”. Prefixes within a draw share readings.
- Compare the chosen score in nats with the best equal-angle score found.
  On the new histories refine each local peak of the 10° equal-angle
  samples along the circle, retaining grid and original equal candidates.
  Report signed differences, including any missed improvement, without
  changing the actual pick. Treat absolute differences through 0.000001
  nat as numerical ties for reporting. Old A stores a refined equal choice.
  Old C stores the best equal grid seed only. Its difference bounds the
  advantage over a refined equal choice from above.
- To separate past angles from the fit, freeze each new ten-number fit
  and its misfit at each pick, swap the earlier stations with the other
  new start at the same shape, draw, arm and count, and repeat only the
  placement calculation. Recompute the neighbouring states as the rule
  does. Compare changes in the together decision on changing the stations
  alone and on changing the fit alone, in both directions. At pick 4 also
  substitute a hypothetical coincident initial layout with the new fits
  held fixed. This uses no saved 0° observations or fits. Direct effects of
  the layout include the prior links and in C the new links to old stations.
  The fitted state includes material and misfit, so do not attribute every
  change to outline alone. No diagnostic choice acquires readings.
- Secondary measure is mean missing plus excess area relative to truth
  (capped at 200%, invalid charged 200%). Report by count, keeping circle
  and kite separate from the four shapes outside this family. Check the
  field against finer and independent predictions, prefix consistency,
  valid fits, data passes and any warnings or fallbacks. Retain failures.

## Budget and commands

Time circle draw 2 at 60° first, both arms, eight fits. Keep it as part
of the 192 fits (two starts, six shapes, two draws, two arms, four counts).
Finish the remaining 184 with up to four one-thread CPU workers. Expect a
few minutes. Keep inputs, time, fits, choices, checks, diagnostics and
per-pick tables in the dated directory. Write results here in `results.md`.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
out=results/active_sensing/2026-12-30_start_with_separated_sensors
python -m experiments.choose_next_pair.separated_starts --out "$out" --timing-only
python -m experiments.choose_next_pair.separated_starts --out "$out" --finish
```

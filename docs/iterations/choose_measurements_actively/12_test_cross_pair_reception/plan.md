# Test cross-pair reception on the ring

29 December 2026, investigator-placement. Written before the run.

The user confirmed the earlier three-way comparison as a first test of mixing measurements.
Keep the three starting pairs, reuse the 29 December paired run and allow at most 84 new fits.
The noise, duplicate rule, placement search and count comparison below are my choices.
The separate test of why paired sensors meet is on hold.

## Questions and comparisons

- A uses the original free rule, one reading per pair and frequency. Reuse the shared starts and
  old_free histories in [activity 11](../11_rerun_without_the_material_limit/results.md).
- B keeps A's positions at every step and listens to every transmitter at every receiver.
  Does this improve shape and contrast recovery? Are three cross-connected pairs as good as six paired ones?
- C also listens across pairs. Choose pairs four to six for joint information gain given all earlier links.
  Does adapting placement improve on B? Where do the sensors go? Does the pair still close its gap?

Keep the first six [TG-002](../../../../experiments/benchmark/README.md) shapes, contrast 4,
noise draws 2 and 3, angles (0°,10°), (120°,130°), (240°,250°) on the 0.30 m ring.
Keep one centred 65 mm start per history. Use the same lowest real frequency band-1 modal Müller
and slider warm-up with recovered contrast starting at 2, no localisation. Then use activity 11's
ten-parameter ring fit and continuation where stalled, no upper material limit. Use the committed
5bafd63d6 code. Keep five real frequencies at 0.4 to 1.2 GHz by 0.2. Check scattered fields at
cutoff 64 against 96 and 512-node Kress to relative tolerance 1e-8.

## What counts as a measurement

Fire one Tx at a time. Old transmitters can fire again when a new receiver arrives.
Keep earlier data unchanged. A stored its angles in ascending order. Use the first as Tx for B.
Preserve Tx and Rx roles throughout C. Only sort a link for the reciprocal forward calculation.
The three starting Tx and three Rx sites are distinct, giving nine different links.
Adding a fourth pair normally adds seven. With k co-located pairs at distinct sites and no other overlaps,
drop one link per two such pairs. Six pairs with the last three co-located give 33 different links out of 36.

Treat angles within 0.001° on the ring as one site for identifying repeats (the earlier free run
left gaps up to 0.00038° at apparent coincidence). Keep actual coordinates of the first link, with
the new pair's own link first at each step, then earlier Tx to new Rx, then new Tx to earlier Rx.
Report the exact count too. A reciprocal twin reuses the first reading and its noise. It contributes
once to selection, the fit and the data check. This conservative model gives no extra precision for repeats.
Draw independent normal noise of standard deviation 0.0004445 per real and imaginary component.
Keep the original diagonal draws. Match cross-link noise by shape, draw, Tx and Rx indices in B and C.
Check that B keeps A's actual readings.

## Placement and the count comparison

Use the original fit and both nearby shapes. For each, score the new links together after conditioning on
all old links and the same weak prior. Average the three log determinant gains. No truth or pending data
enter placement. Test both role assignments on the original 36 angular sites including coincidence,
then refine both angles freely from the best grid, close and coincident candidates.
Keep the best evaluated choice, with no minimum gap. This search is local. For an invalid fit take the
first unused fixed fallback as before.

At each saved A fit compare local information in A, B and C at this common state. Use the same noise
and prior. To estimate the part of B's gain due to count alone, give every paired link the weight it would
have if A's readings were repeated independently and evenly up to B's distinct count. Allow fractional
weights. Compare this gain with B minus A in nats. The difference estimates the effect of changing views.
This is a prediction about uncertainty, not an attribution of actual area error. No extra fits.

## Measures and limits

Report mean missing plus excess area divided by true area at three through six pairs. Cap at 200%
and charge 200% for invalid fits. Give every shape and draw equal weight. Report contrast error,
numbers passing the original 95% data check at both resolutions, failures, time, counts and angles.
Call a gain promising if mean area error falls and at least four of six shape means improve, over
counts 3–6 for B vs A, 4–6 for C vs B, and separately for three cross-connected vs six ordinary pairs.
Report six-pair endpoints too. This small test cannot establish general superiority or hardware feasibility.

One detached CPU process, one numerical thread, no workers. Twelve shared initial fits and up to
72 later fits. Stop after this comparison or 30 minutes. Save progress, readings, fits, choices,
checks and scores under the output directory below. Keep figures here in figures/ and report in results.md.

## Commands

From the repository root with the EMNerf environment active, run the comparison detached with a log in /tmp.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_cross_pair.py
python -m experiments.choose_next_pair.cross_pair --out results/active_sensing/2026-12-29_cross_pair_reception
python -m experiments.choose_next_pair.report_cross_pair results/active_sensing/2026-12-29_cross_pair_reception
```

## Recovery after the first launch

The first launch stopped at the exact comparison of earlier readings before C's fourth fit.
C regenerated the three paired readings that B had copied from A. They differed by at most
1.17e-17 from modal batching. After checking the difference, carry every earlier value forward exactly.
The first shared fit is saved. The next B fit (circle, draw 2, four pairs) had finished but had
not been written when C stopped. Do not repeat either fit. Mark that cell missing. Use the 82
remaining fits, retaining all matched cells and reporting the effect of the omission. B's positions
come from A, so the later B fits do not depend on the missing answer. Save each fit immediately.
Use the same command with suffix _continued on the output folder and --resume-from pointing to the
original folder. No design, budget or decision rule changes.

# Compare both reception rules and fixed pairs with the nodal fit

30 December 2026. The user wrote “for now lets use nodal. do this for all runs in the later two docs. in this way i expect to see all runtimes in those docs to be around a few seconds”.

## Questions and scope

How long do fitting and choosing take on [page 30](../30_film_active_against_mixed/results.md)
and [page 31](../31_film_fixed_against_mixed/results.md) with [page 26's method](../26_start_with_crossed_pairs/results.md)?
Which paths pass, and does [the delayed release](../33_delay_shape_modes_on_fixed_pairs/plan.md)
still fix the star? Report every total, including any above a few seconds.
Activity 36 owns the pages. Do not edit any page, earlier run or shared default.

## Settings and budget

The assignment fixes TG-002 star and C shape, draw 2. Use one centred 65 mm
circle at contrast 2, recover contrast (truth 4), no localisation. Keep
the original simulated readings and noise by ordered slot (0.0004445 per
real component). For a changed choice, measure that link with the same
simulator and slot noise only after saving the decision. Keep page 26's
band-1 modal Müller and slider warm-up on 0.4 GHz. Fit and score with the
frozen nodal model at 48 nodes, check at 96. Use one CPU thread.

Keep cumulative real frequencies 0.4, 0.6, 0.8, 1 and 1.2 GHz, freeing
6, 12, 16, 22 and 28 numbers. Keep the original prior, speed floor,
noise stops, 120 accepted updates or 300 trials per stage. Carry all
28 numbers and five frequencies through each link addition.

- Crossed X uses the three links 0° to 120°, 120° to 240° and 240° to
  0°, then three information gain choices. Reuse both complete, timed
  nodal paths from 26 once for both pages. Express slots as in [29](../29_compare_adaptive_and_fixed_reception/results.md).
- Active EM R shares the three-link fits with X. Use activity 29's seed,
  12 signed directions in both senses, up to three attempts per sample,
  direct compatibility checks, largest eligible area difference and
  compensated score. Use nodal fields and derivatives throughout. Keep
  the 36 by 36 ordered grid and continuous refinement. Six choices,
  144 samples and six new fit stages at most. Stop if no sample qualifies.
- Fixed F uses all six uniform same-site links from the start. Reuse
  the identical warm-ups and readings in 29. Run five nodal stages per
  shape. Also keep six numbers free at 0.6 GHz as in 33, reusing F's
  warm-up and first stage, then four new stages per shape. Keep both
  trajectories regardless of outcome.

I chose to run the 24 new stages at most once each, in sequence. No
extra starts or timing repeats. Preserve any stopped or failed paths.

## Timing and checks

Use measured elapsed seconds for warm-up, each stage and each whole
decision including sampling, grid and refinement. Record real elapsed
times within new stages and choices where possible. No interpolation
for old records. Charge shared work to each path. Report fit, choice,
sum and accepted updates separately from acquisition, file I/O and
after-fit checks. The expected speed is a question, not a cutoff.

Check source hashes, starts, slot noise, carry, held entries, timings,
sample selection, grids and chosen scores. Recompute the data checks
at both resolutions against the same 95% limit. Report settlement,
fine outline crossings, area error and contrast separately. Use truth
only for the simulator and after-fit scoring. Success means every
requested path is accounted for, including any failed data checks.

## Command and outputs

From the repository root run

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.compare_nodal_reception
```

Write [raw records](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/)
in activity 29's layout, with the held paths under
`later/{shape}/hold/` as in 33. Record the findings here in `results.md`.

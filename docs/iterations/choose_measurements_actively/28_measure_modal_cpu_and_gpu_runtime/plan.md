# Measure modal CPU and GPU runtime

30 December 2026. The user asked to “break this difference down and
investigate if we fully utilise gpu would runtime improve while preserving
results.” The coordinator specified the 0.667 versus 13.614 seconds, the
RTX 5090 and the same saved mixed TG-002 C-shape draw 2 through pairs
three and four. Use independent drivers only. No shared solver or placement
edits, new measurements, location search or films.

## Timing and controls

Read [activity 24](../24_choose_pairs_during_each_fit/results.md) and
[activity 27](../27_use_modal_slider_for_placement/results.md) records.
Account for the saved difference with warm-up, stages, steps, trials and
seconds per trial. Keep warm-up, both counts and endpoint checks inside
each timing. Exclude reading, writing, placement and independent replay.
Use only the recorded nine then sixteen ordered links, unchanged prefix,
one centred 65 mm start per repetition, contrast 2 estimated, no localisation,
band-1 lowest real frequency warm-up and the same cumulative five stages.
Keep every hold, penalty, noise and acceptance rule. No truth.

My choices for a focused comparison

- One host thread. Reproduce the original frozen nodal CPU fit, the
  modal CPU fit and the supported explicit CUDA modal and slider path.
  Keep float64 and complex128, trace cutoffs 24/48, windows 48/96 and
  both shifted material fields. Require actual CUDA work without fallback.
- Exclude initialisation by running a warm-up before three measured
  repetitions per method. Rotate method order. Synchronise CUDA before
  and after timing. Record all times, median, range and device details.
  Profile one separate warm-up per method, including field, shape and
  material derivatives, slider, checks and remainder. Show which steps
  stay on the CPU. Report any queueing or data movement limits.
- If useful, try a separate GPU batch of active frequencies and material
  shifts per state using existing modal building blocks, keeping arrays
  resident through the solves where practical. Compare against unbatched
  fields and derivatives first. Include a focused CPU or hybrid control
  if needed to separate GPU speed from reuse. No precision changes.
- Limit to five methods, one profile and three timed fits each, plus
  small component checks. Allow two extra fits for failures or timing
  anomalies. Stop within 15 minutes of cumulative timing runs. Preserve
  failed checks and traces. No change to the default path.

## Result checks

Compare each method to its saved CPU reference and the fresh CPU replay.
Require exact prefix, holds, carry, decisions, stage stops, validity,
pass and stationarity flags, steps and trial counts. Compare both misfits
and starting misfit with the placement replay tolerances (relative 1e-8,
absolute 1e-9) and penalised costs with activity 27's relative 1e-6 and
absolute 1e-12. Check accepted trial indices and saved moves where available.
Report numerical shifts separately in the 28 numbers, recovered contrast
and physical outline. Compare the score of just the saved fourth location
outside timings (relative 1e-8, absolute 1e-7) and neighbour halvings.
No claim that a search would choose the same location.

Call a method faster when its warmed median improves and report whether
the ranges overlap. Require preserved decisions and replay tolerances
for a recommendation. Keep raw times, checks and failures in the run
folder and write results.md here.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=0
out=results/active_sensing/2026-12-30_modal_cpu_and_gpu_runtime
python -m experiments.choose_next_pair.time_modal_placement --out "$out"
```

For the component check, run the same driver with `--probe` first.
Compare the saved three-pair endpoint's full five-frequency linearisation
at both resolutions, without fitting. Require relative norm errors below
1e-8 for fields and shape and 1e-6 for the differenced material column.
Save the check and any failed attempts separately.

The fifth method reuses exterior waves on CPU across the three material
values. The GPU batch uses the maintained coefficient routines, batched
assembly, device LU, reciprocal traces and shape contraction. The standard
warm-up uses the selected device. Poll board use only during profiling and
collect a separate kernel trace on a full five-frequency component.

Use the saved timing output for the summary and a separate CPU cost replay
of the recorded GPU endpoints, outside the timers. Include the stricter
historical neighbour-state comparison (relative 1e-8, absolute 1e-12)
as a separate flag, regardless of score agreement.

```bash
python -m experiments.choose_next_pair.report_modal_runtime --out "$out"
```

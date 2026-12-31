# Separate link timing from band release

31 December 2026 · Activity 44 · investigator-policy

After [42][previous] left both changes mixed, the user said “well thats
your job. keep it going”. The coordinator requested this matched replay
with the same starts, readings, checks and budget. No changes to shared
defaults or pages.

## Question and design

Does moving link four back to the end of the frequency ladder rescue
the star? Does restoring the scheduled bands alone do it? Does the
answer depend on the other change or on which links were recorded?

Use **42's combined sequence** for each shape, in order and at full
precision, including both Tx and Rx. Start at 0°→120°, 120°→240°,
240°→0°. Replay the exact saved noisy values for all four cells.
Use [star][star] and [C][c] separately. These links were chosen on
one of these paths. This retrospective comparison cannot estimate the
performance of a new online choice rule.

| When link four arrives | Scheduled release | Measured release |
|---|---|---|
| Before fitting 0.6 GHz | Restore release alone | Reuse combined |
| After fitting 1.2 GHz on three links | Restore both | Restore timing alone |

I will also complete the same table for 42's fixed 60°, 180°, 300°
same-site additions. Reuse both saved corners (early measured and late
scheduled). This checks whether the interaction depends on the link
sequence. Keep these results separate from the primary table.

- Early paths count the saved three-link 0.6 GHz entry with zero moves
  as a stage. Arrival is imposed. No three-link fit there. Late measured
  paths keep the measured band rule but cannot request an early link.
  They fit with the held bands when the test fails.
- Always fit four links through 1.2 GHz before adding five. Fit all
  five through 1.2 GHz before adding six. Thirty complex readings per
  path. No new rankings or observations. Give the stage only acquired
  links and released frequencies. Carry the last accepted state.
- Reuse [42's][manifest] warm-ups, 0.4 GHz starts, scheduled three-link
  trajectories and complete matching cells. Share the new late measured
  three-link prefix between sequences. At early 0.6 GHz, reuse an
  accepted first release at the scheduled ceiling only if the scheduled
  first move and stopping tests agree and all remaining trials use
  those bands. A refused release needs a separate fit.

## Settings and limits

TG-002 star and C, true contrast 4 recovered from 2. One centred
65 mm circle, no localisation or grid search. Draw 40 with noise
scale 0.0004445 per real component. Use the real 0.4 GHz band-1 modal
Müller and slider warm-up, then the [42 nodal slider][stage] on one
CPU thread at 48 nodes with 96-node checks.

Keep [42's settings][settings], including penalty, speed, validity,
damping and stopping. The scheduled free counts are 6, 12, 16, 22, 28
and normal orders 2, 5, 7, 10, 13 through 0.4, 0.6, 0.8, 1.0 and
1.2 GHz. Measured release uses those ceilings, two spare real rows,
one noise unit outside the current columns, extra predicted decrease
and a valid decreasing trial. No forced opening or restart.

One batch of 16 paths including six whole saved paths. At most 50 new
stages, fewer if the first moves match. Eight stages after warm-up per
path with 120 accepts and 300 trials each, including release trials.
300 s per path including shared work and checks. Preserve all refusals,
limit exits and failures. Keep the last safe state on a failed path.

## Checks and interpretation

Check the saved hashes, exact link order and noisy prefixes, masks,
carry, trial limits, decreasing cost, sampled simplicity and both raw
misfits. Use the prior replay for unchanged work. Freeze returns before
truth scoring. Record area and misfit along the paths to locate the
first split. Compare common three-link rows when link counts differ.

Full rescue follows 42. Require all six links, a simple valid shape,
28 free with normal order 13, raw misfits at most 79.081945 rounded
and predicted drops at most 1e-6 at both resolutions. Separately
report recovery of the data check and reduction of missing plus excess
area relative to true area. Report contrast, steps, trials and fit
time including warm-up and reused stage clocks. Keep original placement
times separate. This replay spends zero time choosing.

For each shape and sequence, report late minus early at each release
and scheduled minus measured at each timing. The interaction is the
timing effect under scheduled release minus that under measured
release. Give area changes in percentage points. Show failures before
claiming recovery. One draw cannot establish a general policy ranking.

## Commands and outputs

From the repository root run

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m unittest experiments.choose_next_pair.test_replay_link_timing
python -m experiments.choose_next_pair.replay_link_timing
```

[Driver](../../../../experiments/choose_next_pair/replay_link_timing.py) · [Raw paths and manifest](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/)
· [Report](results.md)

[previous]: ../42_test_band_release_on_crossed_pairs/results.md
[settings]: ../42_test_band_release_on_crossed_pairs/plan.md
[stage]: ../../../../experiments/choose_next_pair/crossed_release.py#L254
[manifest]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/state.json
[star]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/
[c]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/

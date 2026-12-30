# What changed the placement runtime

30 December 2026. [Plan](plan.md) · [Raw records](../../../../results/active_sensing/2026-12-30_modal_cpu_and_gpu_runtime/state.json) · [Summary and CPU checks](../../../../results/active_sensing/2026-12-30_modal_cpu_and_gpu_runtime/summary.json)

**Batching on the 5090 cut median modal fit time from 14.004 s to
6.212 s.** This is 2.25 times faster and still takes 9.29 times as long
as the original nodal fit. The GPU kept the fit decisions and passed the
cost and score checks. Neither GPU path reproduced every coefficient
within the historical placement replay tolerance. For exact reproduction
on this case, CPU wave reuse took 12.758 s and matched the modal CPU
results exactly. All variants are local to this experiment.

## Warmed timings

| Method | 3 pairs s | Add fourth s | Total median s | Total range s | Speed vs modal CPU |
|---|---:|---:|---:|---:|---:|
| Original nodal CPU | 0.477 | 0.192 | 0.669 | 0.665–0.688 | 20.94× |
| Modal CPU | 7.551 | 6.453 | 14.004 | 13.896–14.088 | 1.00× |
| Modal CPU, reuse waves | 6.966 | 5.817 | 12.758 | 12.754–12.926 | 1.10× |
| Supported CUDA | 5.077 | 4.539 | 9.619 | 9.543–9.655 | 1.46× |
| Batched CUDA | 3.433 | 2.779 | 6.212 | 6.144–6.241 | 2.25× |

Each column uses its own median. The ranges do not overlap. The
[driver](../../../../experiments/choose_next_pair/time_modal_placement.py)
primed the libraries, ran a separate profiling fit per method and
rotated the order for three complete timed fits per method. The GPU
was synchronised before and after each timing. This includes the
algorithm's own warm-up on every repetition. The check took about
183 s for all five profiles, 15 timed fits and supporting work.

One host thread on an Intel Core Ultra 9 285K, GeForce RTX 5090,
driver 570.211.01, PyTorch 2.10.0+cu128, Python 3.12.13. Double
precision throughout. Same TG-002 mixed C-shape draw 2, with the
saved 9 then 16 ordered links and unchanged prefix. One centred 65 mm
start per repetition, contrast 2 estimated, no localisation, same
lowest real frequency warm-up and releases up to 1.2 GHz. Modal trace
cutoffs 24 and 48, coefficient windows 48 and 96. No new acquisition,
truth scoring or site search.

## Where the saved 12.947 seconds went

The [old fit](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/fits/c_shape_2_4_C.json)
took 0.6674 s. The [modal fit](../../../../results/active_sensing/2026-12-30_modal_slider_placement/fits/c_shape_2_4_C.json)
took 13.6144 s, or 20.40 times as long. Both figures cover the fit
from the centred start through the fourth pair. Neither includes placing
the pair, generating measurements, writing files or independently
replaying costs.

| Saved stage | Old accepted / tried | Modal accepted / tried | Old s | Modal s | Extra s |
|---|---:|---:|---:|---:|---:|
| Warm-up | 9 accepted | 9 accepted | 0.1463 | 0.1691 | 0.0228 |
| 3 pairs, 6 free | 6 / 6 | 5 / 5 | 0.0171 | 0.2261 | 0.2090 |
| 3 pairs, 12 free | 13 / 19 | 10 / 13 | 0.0552 | 0.9879 | 0.9327 |
| 3 pairs, 16 free | 3 / 4 | 4 / 4 | 0.0200 | 0.5465 | 0.5266 |
| 3 pairs, 22 free | 0 / 0 | 1 / 1 | 0.0110 | 0.4180 | 0.4070 |
| 3 pairs, 28 free | 45 / 54 | 47 / 48 | 0.2135 | 5.0394 | 4.8259 |
| 4 pairs, 28 free | 41 / 42 | 60 / 60 | 0.1888 | 6.2273 | 6.0385 |
| Outside stage clocks | | | 0.0156 | 0.0001 | −0.0154 |

Both reached three pairs in 76 accepted steps, taking 0.4745 and
7.3871 s. The fourth pair added 0.1929 and 6.2273 s. The last two stages
alone explain 10.8644 s of the gap. The older clock excludes a repeated
entry evaluation from each stage's reported duration.

After warm-up, trials rose from 125 to 131, just 4.8%. Time per trial,
including stage starts and final checks, rose from 4.17 to 102.64 ms.
That ratio includes the differing frequency mixes and fixed costs.
It does not measure an isolated trial.

## Profile of the continuing fit

The profiles below are separate runs on the same saved inputs. Each
column sums to its own wall time, subject to rounding. Warm-up includes
all its work. Subsequent rows cover the six later stages. The batched
solve computes fields and derivatives together, so no arbitrary share
of that time is assigned to the material column.

| Seconds | Old CPU | Modal CPU | CUDA | Batched CUDA |
|---|---:|---:|---:|---:|
| Band-1 warm-up | 0.164 | 0.152 | 0.205 | 0.142 |
| Field solves at current contrast | 0.293 | 6.966 | 5.050 | joint |
| Material derivative | 0.111 | 6.376 | 3.913 | joint |
| Shape derivative | 0.011 | 0.107 | 0.118 | joint |
| Joint fields and derivatives | | | | 5.592 |
| Slider preparation and trial construction | 0 | 0.165 | 0.325 | 0.317 |
| Slider validity and ring checks | 0.069 | 0.160 | 0.152 | 0.143 |
| Step proposal | 0.032 | 0.039 | 0.037 | 0.037 |
| Other | 0.018 | 0.036 | 0.039 | 0.010 |
| **Total** | **0.698** | **14.000** | **9.840** | **6.241** |

The [old nodal model](../../../../experiments/choose_next_pair/model.py)
batches frequencies and derives the material column with the existing
factors. Its shape and material columns share field work. The
[modal placement fit](../../../../experiments/choose_next_pair/modal_fit.py)
uses the default A1–A4 modal service, B6 slider and B7 reciprocal shape
derivatives. Its experimental material column needs two shifted solves
for each of 627 frequency evaluations. That makes **1,881 modal solves**
after warm-up. Their 13.34 s include 3.17 s for geometry, 7.77 s for
matrix assembly, 1.94 s for source and receiver waves, and 0.38 s for
factorisation and prediction. The six fine endpoint evaluations overlap
those rows and took 1.35 s on modal CPU, 0.40 s on CUDA and 0.28 s
batched. The old fine checks took 0.055 s.

The [profiling hooks](../../../../experiments/choose_next_pair/profile_modal_placement.py)
separate the old fused derivative blocks with Python line events. They
time explicit calls on the new path. The checks row includes the ring
validity tests and slider area, speed and intersection tests. The old
field time includes its linear-system residual check. Other time covers
residual handling, record keeping and remaining loop work.

## What ran on the 5090

The [supported CUDA path](../../../../solvers/bem_inverse/modal_cuda.py)
prepares modal geometry and assembles matrices on the device. The
[slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py)
runs its dense preparation and eigensolve there. All 1,881 post-warm-up
solves reported CUDA and none fell back. The host still builds scalar
radial coefficients, waves and slider samples. Each matrix returns for
CPU LU, prediction, reciprocal solves and B7. Of 3.82 s of assembly,
CUDA events measured 1.88 s for device assembly and host timers measured
0.073 s for matrix returns. Slider time grew by 0.16 s for these small
problems.

The [experimental batch](../../../../experiments/choose_next_pair/batch_modal_placement.py)
groups up to 15 frequency and contrast systems at each state. It pads
the scalar coefficient arrays with zeros to a common length and uses
the same modal multipliers. It builds the exterior waves once per
frequency. It keeps matrices, LU factors and forward and reciprocal
traces on the GPU through the B7 contraction and material difference.
It returns the predictions and derivatives together for the host fit.
The initial band-1 warm-up stays on the supported CUDA path.

The batch still uses CPU scalar radial coefficients, Graf waves,
normal-velocity weights, proposals, geometry checks and stopping.
Geometry preparation alone took 2.54 s including its serial recurrence
and synchronisation. The next trial depends on the current result.
Independent scenes could increase throughput, but would answer a
different question from latency for this fit.

Board-wide sampling every 200 ms during the two profiles gave mean
busy readings of 36% for CUDA and 46% for the batch, with peaks of 52%
and 66%. These include display activity and measure time busy, not
occupancy or peak arithmetic throughput. This test did not saturate
the GPU. A separate PyTorch trace of the three-pair full-band
linearisation recorded 5,436 versus 4,112 device events, including
126 versus 61 copies. FFT kernels led both traces. The profiler's
single-cycle warning is in the [log](../../../../results/active_sensing/2026-12-30_modal_cpu_and_gpu_runtime/timings.log).
Each trace used one cycle.

CPU wave reuse alone cut the profiled wave time from 1.94 to 0.78 s.
The batch combines this reuse with GPU work, so the whole speedup
cannot be assigned to hardware. The [component check](../../../../results/active_sensing/2026-12-30_modal_cpu_and_gpu_runtime/components.json)
measured the three-pair five-frequency linearisation at the same saved
state. At trace cutoff 24, CPU, CUDA and batch medians were 99.8, 67.6
and 42.7 ms. At cutoff 48 they were 303.2, 88.6 and 57.0 ms.
All field, shape and material derivative checks passed.

## What stayed the same and what shifted

Both CPU baselines exactly reproduced their own saved stage states.
The nodal and modal fits follow different intermediate paths. Every
GPU comparison below uses the modal CPU baseline. The three repeats
and profile of each method gave identical stage endpoints within that
method. No timing run failed.

All six stages kept the same decisions, accepted trial indices, trial
counts, noise stops, validity, pass and stationarity flags as their CPU
reference. Holds and carry were exact within each trajectory. The
six-number fit still failed the data check. Both five-frequency endpoints
passed, at misfits 71.3608 and 126.1773 and contrasts 4.0065 and 4.0231.
The [independent CPU replay](../../../../experiments/choose_next_pair/report_modal_runtime.py)
recomputed both resolutions for every recorded GPU stage endpoint.

| Largest change from modal CPU | Supported CUDA | Batched CUDA |
|---|---:|---:|
| Relative misfit, including stage entry | 1.27e-9 | 1.13e-9 |
| Relative penalised cost | 2.53e-10 | 1.13e-9 |
| Relative misfit on CPU at the same GPU endpoint | 6.15e-14 | 9.01e-14 |
| Stage endpoint outline at 16,384 matching labels, mm | 2.35e-7 | 7.31e-7 |
| Recovered contrast | 1.53e-10 | 1.40e-10 |
| Absolute score change at the saved fourth location | 5.36e-9 | 5.03e-9 |

The table rounds the maxima up. Misfits met relative 1e-8 and absolute
1e-9, costs met relative 1e-6 and absolute 1e-12, and the saved fourth
pair's gain of 11.662300 met relative 1e-8 and absolute 1e-7. Neither
neighbour required halving. This checks a single score, not whether a
new search would select the same pair.

**Strict historical replay failed for both GPU methods.** At the
[historical comparison](../../../../experiments/choose_next_pair/video_adaptive_pairs.py)
tolerances of relative 1e-8 and absolute 1e-12, the three-state arrays
at the fourth-pair choice failed even though the score passed.
Applying those same tolerances to the fitted numbers, 5 of 28 entries
differed at three pairs and 10 at four for CUDA. For the batch the
counts were 7 and 18. The largest stage-end Cartesian coefficient
differences were 4.96e-11 and 1.26e-10 m.

Internal steps also differed. The largest absolute changes in any
accepted normal or log-material coordinate were 0.00584 and 0.00569.
These coordinates use different units. They are not physical outline
distances. No CPU record was replaced, no tolerance was loosened, and
no shared solver or placement code changed.

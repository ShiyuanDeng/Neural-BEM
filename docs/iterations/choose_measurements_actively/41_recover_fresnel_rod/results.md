# 41 · Fixed pairs predicted the withheld rod readings better

30 December 2026 · [Plan and amendments](plan.md) · [Run records][run] · [Film data][film]

**Fixed pairs gave 29.36% error on 144 withheld links. Adaptive pairs gave
31.11%.** Both reached six measured links with simple outlines. The original
collapse was avoided, but neither fit converged. The active side stayed
too small and dense. This comparison covers one rod and one start.

## What changed the answer

| Return at six links | Fixed | Adaptive |
|---|---:|---:|
| First attempt, fixed path crossed itself | 32.11% | 23.82% |
| Corrected geometry, both stalled | 36.76% | 35.59% |
| Same decisions, constrained final steps | **29.36%** | **31.11%** |
| Final error at 48 nodes | 29.36% | 31.11% |
| Final missing plus excess area | 36.36% | 55.80% |
| Area-equivalent radius | 14.37 mm | 10.83 mm |
| Centre in mm | (1.89, 26.11) | (2.05, 27.07) |
| Relative permittivity | 3.87 | 5.07 |

The [earlier returns][diagnostics] show why a claim about which angles
are best would be premature. The lead changed after the final fit moved.
The first attempt is invalid. The published radius is 15 mm, nominal
centre (0, 30) mm and permittivity 3 ± 0.3. Placement is approximate.
Area is relative to the nominal disk without alignment.

The primary score uses 96 nodes. It is the root mean square of five
relative complex field errors. Lower is better. The working 20% scale
is a stopping choice. The measurement noise is unknown.

| Withheld error | 2 GHz | 3 GHz | 4 GHz | 5 GHz | 6 GHz |
|---|---:|---:|---:|---:|---:|
| Fixed | 28.90% | 22.70% | 30.62% | 25.23% | 37.24% |
| Adaptive | 19.54% | 22.25% | 24.02% | 34.03% | 47.20% |

## Why the fit shrank

[Calibration and trace][trace] check all 180 incident factors against saved
independent calibration. The largest relative difference was 2.85e−14.
The physical modal and scaled nodal fields agreed within 1.5e−14 at
the start and the old warm return in their respective checks.

The [reader and checks][reader] reproduced the 15 starting readings.
The centred 26 mm circle, contrast 2 and air units were correct. The
2 GHz phase spread fell from 0.761 to 0.010 radians in three steps.
The location had largely settled before the collapse.

At step three, the [B8 sensitivity check][driver] gave a cosine of
0.9978 between log radius and log material columns at 2 GHz, versus
0.9308 at 2–3 GHz. All three links have the same angular separation.
Shrinking the radius and raising permittivity had nearly cancelling effects.

From steps 3 to 44, loss at 2 GHz fell from 0.0368 to 0.0193 but mean
loss over all five acquired frequencies rose from 0.1624 to 0.3492.
Radius fell from 13.44 to 1.97 mm and permittivity rose from 3.55 to
66.55. This is consistent with fitting a weakly determined direction.

## Corrections and failures

The [A1–C12 chain][chain] gives the terms below. The experiment used
the default [modal Müller and slider warm-up][warm] with a changed C12
exit. The nodal stages and corrections are outside the default path.
No maintained inverse code changed.

1. [Stop at the first 20% relative error][stop] on the lowest frequency.
   The first three accepted steps matched 38. [Early stopping alone][early]
   failed again at 2–4 GHz with radius 5.84 mm and permittivity 13.08.
2. [Extend the B8 penalty][penalty] to the low shape orders, then use
   the acquisition rule's log material width about the initial 2. The
   [shape-only change][smooth] crossed at 6 GHz. A [receipt check][receipt]
   also failed before any choice because JSON pairs needed conversion to tuples.
3. [The first full paths][sampled] passed two shifted 65,536-point grids.
   [Finer checks][guard] caught a crossing at fixed four on both shifted
   131,072-point grids. Fixed six collapsed to 5.13 mm and 17.41, with
   3.25% disagreement between resolutions. We retained the failed path.
4. Extend the scale exit to all stages and require a positive [continuous
   chord bound][chord] before acceptance. This conservative floating-point
   check can reject a good curve. The 48-point bound stalled the shared
   fit. The auxiliary shapes needed the 96-point bound to permit choices.
5. Both sides stalled at six. Active also took no moves at four or five.
   Of its first 45 added-link trials, 44 failed the bound. [C9 constrained
   proposals][proposal] let both sides move at six with the same links.
   [C11][accept] still required a valid outline and lower penalised cost.

The last continuation was added after seeing stalls. It kept the used
trials and times. Fixed used 77 more steps, reaching 120 in 200 trials.
Active used 76 more, then stalled after 146 trials total at six.
The local quadratic solve hit its own iteration limit on 4 of the 77
fixed and 48 of the 76 active accepted changes. Feasibility and descent
were checked independently. These are approximate steps.

## Links, clocks and checks

[One shared start][start] used nominal 0°→120°, 120°→240°, 240°→0°.
The 2001 TM table, incident-only calibration, 2–6 GHz, 48/96 nodes,
one CPU thread, no localisation and the 144 withheld keys match 38.
One band-1 warm-up and five cumulative stages used 4 then 6, 12, 16,
22 and 28 free numbers. Each new link kept all 28.

| Path | Nominal added link | Gain in nats | Withheld | Steps | Fit s | Choice s |
|---|---|---:|---:|---:|---:|---:|
| Shared 3 | — | — | 35.59% | 42 | 0.922 | 0 |
| Fixed 4 | 60°→180° | — | 36.09% | 94 | 1.444 | 0 |
| Fixed 5 | 180°→300° | — | 36.20% | 136 | 1.875 | 0 |
| Fixed 6 | 300°→60° | — | 29.36% | 256 | 3.928 | 0 |
| Adaptive 4 | 180°→120° | 3.363 | 35.59% | 42 | 0.952 | 0.126 |
| Adaptive 5 | 10°→310° | 1.997 | 35.59% | 42 | 0.984 | 0.237 |
| Adaptive 6 | 290°→230° | 1.507 | 31.11% | 118 | 6.618 | 0.347 |

[Saved clocks][summary] are cumulative and charge the shared work to
both. They cover the fitting loops, including trial checks and unsuccessful
trials, and ranking. They exclude setup outside those loops, independent
checks, discarded runs, file access, scoring and rendering.

The [three score grids][picks] covered 1,617, 1,616 and 1,615 available
unused keys. Independent gains agreed within 7.0e−14 nats. Each maximum
was saved before [revealing][reveals] that link. Fixed choices had no score.
[Checks][review] covered 344 saved frames, both grids, carried states,
timing, masks and raw readings. The chord derivative check differed by
5.4e−10 relatively. All 97 hashes in [state.json][state] matched.

## What was known

This was a development replay. The investigator had seen the published
rod and aggregate withheld errors in [38](../38_choose_fresnel_pairs/results.md).
The first failed comparison also exposed earlier choices. Corrections
used the starting trace, numerical failures and stalls. No nominal
dimension or withheld score chose a setting.

The [decision record][before] preceded the corrected acquisitions.
All final predictions were [locked][closed] at 22:39:15 UTC, pushed in
`1d8fd812f`, then scored from disk. Activity 41 [read the withheld
fields][scoring] once at 22:40:07 UTC for all frozen returns.
No fits followed scoring. The [film][film] goes to activity 43, fixed left.

## Reproduction notes

Use the [plan's environment](plan.md) and the [driver][driver]. The
diagnostic, control and smoothing commits are `184877815`, `ab0fb33d6`
and `f33b43e24`. The material fit and first comparison are `797ff049c`
and `58931544a`. Their outputs moved together under `failed_sampled/`
in `5350d50f1`. Shared picks and observations stayed available at the root.

The corrected commands were `guard`, `correct`, `check`, `compare`,
`finish` and `score`. See `f2cda95a7`, `33e38c50c` and `1d8fd812f`.
The [stalled archive][stalled] contains changed files only. Resolve
unchanged paths in its manifest against the run root. The regression
command below fails on 38 and passes on the corrected warm-up.

```bash
python -m experiments.choose_next_pair.recover_fresnel_rod check results/active_sensing/2026-12-30_choose_fresnel_pairs/fits/shared_3.json
python -m experiments.choose_next_pair.recover_fresnel_rod check
```

[chain]: ../../../reference/inverse_information_chain.md
[driver]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L50
[reader]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L475
[warm]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L171
[stop]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L100
[penalty]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L108
[chord]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L242
[proposal]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L537
[accept]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L574
[run]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/
[film]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/film.json
[diagnostics]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/diagnostic_scores.json
[trace]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/diagnosis.json
[early]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/control/fits/shared_3.json
[smooth]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/failed_smoothing/fits/shared_3.json
[receipt]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/failed_receipt.json
[sampled]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/failed_sampled/closed.json
[guard]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/guard.json
[start]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/observations/shared_3.json
[summary]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/summary.json
[picks]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/picks/
[reveals]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/reveals.json
[review]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/review.json
[state]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/state.json
[before]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/before_choice.json
[closed]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/closed.json
[scoring]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/scoring.json
[stalled]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/stalled/closed.json

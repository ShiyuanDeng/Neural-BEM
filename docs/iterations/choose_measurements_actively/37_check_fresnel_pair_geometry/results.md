# 37 · Fresnel supports choosing one measured pair at a time

30 December 2026 · investigator-fresnel · [Plan](plan.md) · No fits

**Use the 2001 single dielectric rod for discrete replay.** All three
[crossed links](../26_start_with_crossed_pairs/plan.md) exist by nominal
angle. That leaves 1,761 ordered pairs. Free angles and same-site
readings are unavailable.

## Verified acquisition

The [2001 setup](https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf)
(Fig. 3, §§5–6) and [2005 setup](https://iopscience.iop.org/article/10.1088/0266-5611/21/6/S09/pdf)
(Fig. 1, §§2–5) kept Tx fixed. Turning the target shifts both bearings
together in target coordinates. The Rx arm changes their separation.
The arch limits its sweep in 2005.

I checked all 140 frequency blocks in 16 headerless 2D tables under
`~/neural_bem_external/CC-CSI/FresnelData/The_*_opus/`
([checkout](../../../../external/sources.json), [files](https://github.com/TUDsun/CC-CSI/tree/73a64e163da34e63fa33f8abe196b9004f45d342/FresnelData)).
Both labels start at 1 for 0°. Subtract one and multiply by the step
below. For each Tx, every Rx offset **60°–300° inclusive** occurs once
per frequency, wrapping at 360°.

| Target | Tx count / step | Rx per Tx / step | Links per frequency | GHz |
|---|---|---|---:|---|
| 2001 one or two rods, TM | 36 / 10° | 49 / 5° | 1,764 | 8f 1–8 by 1, 4f 4–16 by 4 |
| 2001 metal rectangle and U | 36 / 10° | 49 / 5° | 1,764 | rectTM_cent 4–16 by 4, rectTM_dece, rectTE_8f and uTM_shaped 2–16 by 2 |
| 2005 FoamDielInt and FoamDielExt, TM and TE | 8 / 45° | 241 / 1° | 1,928 | 2–10 by 1 |
| 2005 FoamTwinDiel and FoamMetExt, TM and TE | 18 / 20° | 241 / 1° | 4,338 | Twin 2–10, Met 2–18 by 1 |

[2009](https://doi.org/10.1088/0266-5611/25/2/024001) is a separate
3D experiment with a finite 80 × 80 mm cylinder, turning target,
arch-mounted plane-wave sources and equatorial Rx. Local `Cylinder_PP`
and `Cylinder_TP` have Tx polar 30–150° by 15°, azimuth 0–320° by
40° ([published](https://www.fresnel.fr/3Ddatabase/parameters.php)
20–340°), Rx offsets 50–310° by 10°, 3–8 GHz by 0.25. The processed
field has 712 saturation zeros in PP and none in TP.

## Verified links

**0°→120°, 120°→240°, 240°→0°** occurs on both the 10° and 20° Tx grids.
Int and Ext have only the first link. [Activity 01](../01_choose_views_on_the_measured_nested_target/results.md)
chose whole Int views of 241 receivers at 5 GHz. Its first-view test
doesn’t establish pair performance.

| File | One-based (Tx,Rx) at every frequency | Lines at 5 GHz |
|---|---|---|
| `dielTM_dec8f.txt` or `twodielTM_8f.txt` | (1,25), (13,49), (25,1) | 101, 4805, 9509 |
| `FoamTwinDielTM.txt` | (1,121), (7,241), (13,1) | 544, 14107, 26032 |
| `FoamDielIntTM.txt` alternative 0°→135°→225°→0° | (1,136), (4,226), (6,1) | 679, 7465, 10849 |

- [Fixed same-site](../29_compare_adaptive_and_fixed_reception/results.md)
  gives 0/6. On the 10° and 20° Tx grids, [mixed reception](../24_choose_pairs_during_each_fit/results.md)
  gives 6/9 at three uniform sites and 30/36 at six. All nine exist
  sequentially with Tx at 0°, 120°, 240° and Rx at 60°, 180°, 300°.
- Of [activity 35's 12 later X and R choices](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/picks/),
  11 have gaps below 0.004°. Star R's sixth, 33.492°→273.548°, is
  off-grid. None replay exactly. Interpolation or reciprocity cannot
  supply missing observations.

## Verified calibration

For axial electric field (TM), both readers conjugate total minus incident
once from positive to negative time convention, then divide by a complex
measured-to-model incident ratio. The 2001 paper states the sign.
[Incident checks](../../recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md)
support it for rod and foam. Model angles differ from file labels.

- [Rod](../../../../experiments/bem_on_baseline_data/csi_data.py) uses
  0.72 m Tx, 0.76 m Rx, Tx −2.5° (122.5° starting gaps), calibration
  opposite each nominal Tx per frequency.
- [Foam](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py)
  uses the sample opposite Tx 1 per table and frequency.
  [Saved 5 GHz rows](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/inputs/manifest.json)
  use 1.81407 m, Tx +0.5°, Rx +1° versus published 1.67 m.
  Alternating total scans and a clockwise empty scan introduce
  [direction-dependent error](https://iopscience.iop.org/article/10.1088/0266-5611/21/6/S09/pdf#page=11).

## Suggested next step

Choose the single rod for one homogeneous body. Twin and Ext contain
touching cylinders. Int is nested. Metal and TE need different physics.
Try 2–6 GHz on the rod.
[Prior full-data residuals](../../adapt_bem_to_baseline_data/11_test_measured_cylinder_schedule/results.md)
were 53% at 1 GHz and 17–26% at 2–8 GHz. Sparse recovery remains untested.

Freeze incident-only calibration. Replace the [TG-002 assumptions](../../../../experiments/choose_next_pair/scene.py)
(0.30 m ring, background 4, 0.4–1.2 GHz) with ordered rod coordinates,
air and measured frequencies. Rank unused keys only. Save each choice
before exposing its five complex samples.

Compare with preset additions 60°→180°, 180°→300°, 300°→60° from the
same start. Check prediction on common withheld links. Neither simulated
noise limits nor acquisition time savings follow from replay.

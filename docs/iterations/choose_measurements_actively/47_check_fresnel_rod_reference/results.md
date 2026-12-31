# 47 · Two published positions for the same rod differ by 16.96% in area

31 December 2026 · investigator-policy · [Plan](plan.md) · [Sources][sources]
· [Calculations][check] · [Code][code]

**Keep (0,+30) mm as the fixed primary comparison.** Marklein et al.
give (0,+28) mm for the same file. These are alternative nominal
descriptions of one rod. Neither source establishes its mounted centre
to the **0.589 mm** that would use up the entire 5% allowance on position alone.

**Neither fresh general outline reaches 5% under any of the four checks.**
I found no specific calibration or registration error to correct.
All comparisons use frozen returns. No fits, selection or tuning ran.

## Six measured links, one fixed radius of 15 mm

Area error counts missing plus excess area as a percentage of the reference
disk's area. Lower is better. Only the reference centre differs across the
four score columns. The first two rows use fresh choices in 45 and 46.

| Saved outline | Area centroid (x, y) mm | Equivalent radius mm | Primary +30 | Published +28 | All-data centre | Centroid aligned |
|---|---:|---:|---:|---:|---:|---:|
| [45 fresh slider][fresh45] | (2.096, 26.062) | 16.088 | 43.30% | 32.84% | 26.27% | 26.06% |
| [46 fresh radial][fresh46] | (2.588, 24.994) | 14.975 | 45.60% | 32.90% | 13.58% | 10.04% |
| [41 fixed][fixed41] | (1.885, 26.113) | 14.368 | 36.36% | 23.11% | 8.29% | 8.27% |
| [41 adaptive][active41] | (2.053, 27.072) | 10.828 | 55.80% | 52.36% | 48.39% | 49.23% |
| [45 fixed replay, late scheduled][fixed45] | (1.785, 26.532) | 11.021 | 62.70% | 60.38% | 58.99% | 58.94% |
| [45 adaptive replay, late scheduled][active45] | (2.094, 25.934) | 16.024 | 42.05% | 30.74% | 22.59% | 22.33% |

[All 12 records][check] include the other six replays in 45, offsets,
missing and excess areas, and settlement. [45's fresh fit][45] hit its
step limit. [46's fresh radial fit][46] settled. No circle-only returns
from 46 are included.

The fresh 45 outline has **15.03% too much area**. Even perfect placement
cannot take it to 5%. In 46 the net size error is just 0.33%, yet at
matching centroids 5.18% is missing and 4.85% is extra. Their unrounded
sum is 10.04%. Placement alone does not explain the misses.

## What each score can establish

- **Primary +30 mm.** Agreement in size, shape and position with the
  predeclared nominal disk. [Belkebir and Saillard, §4.2, Figs. 6–7][setup]
  give radius 15 mm, approximate displacement 30 mm and relative
  permittivity 3 ± 0.3. The ±3 mm in §5 applies to the two antenna
  distances. No radius or mounting tolerance is stated.
- **Published +28 mm.** An independent check against a second published
  description. [Marklein et al., Table 1, §2.1 p. 1602][mark] and
  [Fig. 1(a) p. 1604][fig] identify `dielTM_dec8f.exp`, diameter 30 mm
  and the centre on the positive y axis at 28 mm. This is their stated
  target, separate from panels (b)–(e) showing their reconstructions.
  There is no documented submillimetre placement check.
- **All-data centre.** Agreement with a model-based estimate at
  (1.939292, 26.191173) mm. The [18 November circle estimate][estimate]
  used all 14,112 rows at 1–8 GHz, including the withheld links.
  As in [43][43], take only its centre. Its fitted radius of 15.266 mm
  and permittivity of 3.053 do not replace the published values. This
  cannot independently validate location or six-link prediction.
- **Centroid aligned.** Agreement in outline and size after removing
  translation. Each disk is placed at the recovered area's centroid.
  There is no position test, rescaling or search for maximum overlap.
  It need not give the smallest error, as 41 adaptive illustrates.

These percentages measure geometric disagreement. They cannot certify
visibility or physical accuracy to 5%. An independent measurement of the
mount and size with stated errors would be needed for that accuracy claim.

## How much can position alone change the result?

For two equal disks, subtract their intersection from each disk, add
the two uncovered parts and divide by one disk's area. The [calculation][lens]
uses the exact circular segments. These numbers describe perfect 15 mm
disks. They are neither additive corrections nor lower limits for
arbitrarily distorted shapes.

| Centre pair | Distance mm | Error from translation alone |
|---|---:|---:|
| At the 5% limit | 0.589086 | 5.00% |
| One millimetre apart | 1.000 | 8.49% |
| +30 and +28 | 2.000 | 16.96% |
| +30 and all-data estimate | 4.274 | 36.16% |
| +28 and all-data estimate | 2.652 | 22.48% |
| +30 and 41 fixed centroid | 4.320 | 36.54% |
| +30 and 41 adaptive centroid | 3.576 | 30.28% |
| +30 and 45 fresh centroid | 4.461 | 37.72% |
| +30 and 46 fresh centroid | 5.636 | 47.55% |

**No one outline can be within 5% of both published disks.** Every
point on which the disks disagree must count against at least one
comparison. The two scores must sum to at least 16.96%. This does
not impose a floor on either score considered on its own.

At a 30 mm displacement, a pure rotation of 1.125° gives the same
5% error. The all-data centre lies only 26.263 mm from the origin.
Even a free change of angular zero would leave at least 3.737 mm
to +30 or 1.737 mm to +28. A rotation cannot reconcile them.

For a concentric circle, 5% permits radii from 14.620 to 15.370 mm.
For a general outline the same range for the area-equivalent radius
is necessary but insufficient. Size and translation each use the full
allowance in these separate examples.

## Acquisition and registration

**Source identity.** Both [original IOP files][iop] have ten header
lines dated 16 September 1999. Neither includes survey coordinates or
size. After removing the headers, one extra final newline accounts for
the entire difference from each [local copy][bytes]. Only the 1–8 GHz
file fed these activities, using 2–6 GHz. No 4–16 GHz file was substituted.

The [earlier laboratory description][early] also gives +28 mm, but
without the file ID and with a different receiver radius. Marklein
supplies the missing link to the actual file. The [2001 companion][bt]
centred a search window at +28 mm using the 1 GHz image. That window
does not independently measure the mount.

The [later setup paper][later] confirms a 30 mm diameter for the first
single rod. Its 31 mm cylinder, improved support and position corrections
concern later targets. I could not retrieve the former Sabouroux and
Pezin distribution site or its archived copy. [Source notes][sources]
record those limits, other sign conventions and copies examined.

**Frame.** The origin is the rotation axis. The [file layout][layout]
numbers transmitter and receiver bearings from 1 at 0°, in steps of
10° and 5°. The transmitter stays fixed in the room. Turning the target
moves both bearings in its frame. Relative receiver labels span 60°
through 300° at 49 positions including endpoints.

The [reader][reader] puts zero on positive x and increasing bearings
toward positive y. The setup's unlabelled sketch alone cannot fix the
sign. [Marklein's axes][fig] and the [prior frame check][frame] support
positive y. [Fatone et al., Table 1][fatone] give negative y without a
mapping to our reader. Source bearing and propagation direction differ
by 180°. A sign from another plot cannot justify flipping these scores.

**Relative angle.** The [CC-CSI driver][driver] subtracts 2.5° from
transmitters only. This is a modelling convention beyond the file labels.
The [saved positions][cal] match 720 mm Tx, 760 mm Rx and this correction.
A nominal 120° starting gap becomes 122.5°. Nominal opposition is receiver
25 in each view's ordered block, at a model separation of 182.5°.
There is no extra 2.5° rotation of the disk.

For a direct check I compared [blank-scene phases][check] for nominal
receiver pairs symmetric around 177.5° or 180° relative to the labelled
transmitter. Values are median absolute phase differences over 36 views.
Smaller means more nearly equal phases.

| Relative labels | 2 GHz | 3 GHz | 4 GHz | 5 GHz | 6 GHz |
|---|---:|---:|---:|---:|---:|
| 175° and 180° | 0.32° | 0.04° | 0.97° | 0.79° | 2.20° |
| 175° and 185° | 6.99° | 10.93° | 14.64° | 19.06° | 21.73° |

The first pair has a smaller median at every frequency. The separations differ
and the horns are directional. This local check supports the sense of
the relative correction. It cannot assign the offset to one antenna or
recover a common angular zero. The [whole-arc incident check][incident]
favoured corrected angles at only three of eight frequencies.

**Fields and scaling.** [The acquisition paper][layout] specifies TM
axial electric field, positive time convention and total followed by
incident. The [replay reader][replay] conjugates their difference once
and divides by a frozen complex incident factor per transmitter and
frequency at nominal opposition. [Bloemenkamp et al.][horn] describe
this calibration and the limitations of the line-source approximation.

I reproduced all 55 distinct purchased complex values across the two
41 sequences and the fresh 45 sequence exactly from the file and saved
factors. All 45 replays reference those same observation hashes.
[41's independent check][diagnosis] found at most 2.85 × 10⁻¹⁴ relative
difference over 180 factors. Neither check establishes a perfect
physical horn model.

[41](../41_recover_fresnel_rod/results.md) uses the [same scorer as 38][score41].
Both it and [45][score45] compare in millimetres after converting
one internal length unit to 400 mm. Both use the same disk and area
centroid. The constant Fourier term differs from the area centroid by
up to 0.567 mm here. Using it instead would matter at this tolerance.
The data cannot separate mount error, instrument effects, model error
and error in the returned shape.

## Reproduction and limits

I checked the frozen hashes from [41 on 30 December][seal41] and
[45][seal45] and [46][seal46] on 31 December. [The separate calculation][measure]
evaluates each stored outline directly and also checks the radial form
for 46. All polygons were simple and counterclockwise.

The primary scores agreed with the saved values to within 10⁻⁸
percentage points at matching resolution. The largest change from
16,384 to 65,536 boundary points across the four scores was below
0.000004 points. The tables use 65,536. The [records][check] give
the hashes and unrounded results.

From the repository root in the gf5 environment, the command below
repeats the geometry and local acquisition check. To repeat the optional
publisher comparison, append the directory containing both original
`.exp` files from [IOP][iop] as its sole argument.

```sh
python experiments/choose_next_pair/check_fresnel_rod_reference.py
```

No held-out prediction was rescored. No target information was sent
to the fitting agent. No solver, page or other activity was changed.

[43]: ../43_update_measured_rod_film/results.md
[45]: ../45_test_slider_release_on_measured_rod/results.md
[46]: ../46_recover_coarse_rod/results.md
[frame]: ../../csi_adaptation/03_prepare_simulated_tg002_cases/frame.md
[setup]: https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf#page=4
[layout]: https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf#page=5
[mark]: https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=6
[fig]: https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=8
[iop]: https://iopscience.iop.org/article/10.1088/0266-5611/17/6/301/data
[early]: https://www.fresnel.fr/perso/belkebir/Articles/Belkebir_JEMWA_00.pdf#page=17
[bt]: https://www.fresnel.fr/perso/belkebir/Articles/Ip01_Belkebir.pdf#page=15
[later]: https://doi.org/10.1088/0266-5611/21/6/S09
[fatone]: https://doi.org/10.1088/0266-5611/17/6/311
[horn]: https://doi.org/10.1088/0266-5611/17/6/305
[driver]: https://github.com/TUDsun/CC-CSI/blob/73a64e163da34e63fa33f8abe196b9004f45d342/Inv_Fresnel_I.m#L18-L27
[estimate]: ../../../../results/bem/baseline_data/csi_adapter/2026-11-18/cylinder_info/cylinder_info.json#L145-L168
[reader]: ../../../../experiments/bem_on_baseline_data/csi_data.py#L42-L54
[replay]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L73-L119
[score41]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L556-L608
[score45]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L530-L550
[incident]: ../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/incident/summary.json
[code]: ../../../../experiments/choose_next_pair/check_fresnel_rod_reference.py
[lens]: ../../../../experiments/choose_next_pair/check_fresnel_rod_reference.py#L109-L131
[measure]: ../../../../experiments/choose_next_pair/check_fresnel_rod_reference.py#L162-L191
[sources]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/sources.md
[check]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/check.json
[bytes]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/supplements.json
[cal]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/calibration.json
[diagnosis]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/diagnosis.json
[seal41]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/closed.json
[fixed41]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/fits/preset_6.json
[active41]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/fits/active_6.json
[seal45]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/closed.json
[fixed45]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_scheduled/return.json
[active45]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/late_scheduled/return.json
[fresh45]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/return.json
[seal46]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/closed.json
[fresh46]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_online/return.json

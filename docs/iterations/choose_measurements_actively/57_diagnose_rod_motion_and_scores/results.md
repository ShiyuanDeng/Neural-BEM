# 57 · The outline kept moving. The choice rule gave most links zero.

31 December 2026 · [Plan](plan.md) · [Film 56][film] · [50 fixed][fixed] · [51 full][full]

**Both sides accepted 11 more steps after three links.** Across all
of them the boundary stayed within 0.174 mm of the three-link outline
on fixed and 0.248 mm on adaptive. The coordinator measured less than
one pixel at the 95th percentile of nearest orange-pixel distances on
the adaptive close-up at each later endpoint, at 720 px film width.

## How much the boundary moved

Motion is the largest distance between corresponding boundary points
at stage entry and exit, comparing [65,536 equal angles][outline] in
millimetres without alignment. The first two rows are shared.

| Stage | Fixed steps | Motion mm | Adaptive steps | Motion mm |
|---|---:|---:|---:|---:|
| [2 GHz warm-up][warm] | 3 | 39.559 | 3 | 39.559 |
| [Three links, 2–6 GHz][three] | 6 | 2.608 | 6 | 2.608 |
| Four | 3 | 0.091 | 4 | 0.202 |
| Five | 4 | 0.145 | 3 | 0.135 |
| Six | 4 | 0.172 | 4 | 0.125 |

The transfer took zero steps. Each side totalled 20. All subsequent
[trials][fit] lowered penalised cost. Every stage after transfer settled
with predicted decrease below 1e−9 at both resolutions. No stall.

The equivalent radius was already 14.648 mm at three, ending at 14.684
and 14.642 mm. The [smoothing width][width] for eight shape coefficients
fell from 0.363 of its base to 0.193 and 0.190. Smaller widths penalise
departures more. The largest radial departure fell from 0.139 mm to
0.081 and 0.095 mm. Both paths added bearings at the same separation.
This supports smoothing and repeated information as explanations, without
separating their effects. Small motion does not establish an easy recovery.

## Why the map looks empty

The coordinator compared [50][before] and [51][after] before link four.
The fitted state, used links and candidates were identical. Positive
scores went from **1,617 across 49 signed separations to 33 at one**.

[51's rule][rule] allows an unknown common complex response per frequency
and separation during choice. With just one reading in a new group that
response can absorb the entire change. The code gives those candidates
exactly zero. Only receiver minus transmitter **+120° modulo 360°** by
label matches. The reverse separation does not.

| Addition | Positive | Exactly zero | Already used | Unmeasured | Reserved |
|---|---:|---:|---:|---:|---:|
| 4 | 33 | 1,584 | 3 | 828 | 144 |
| 5 | 32 | 1,584 | 4 | 828 | 144 |
| 6 | 31 | 1,584 | 5 | 828 | 144 |

The last three columns have [no score][mask]. Fixed never ranks links.
[51][risk] maximises the reduction in worst predicted radial boundary
variance in mm², omitting each old link in turn while keeping the proposed
one. It includes position, size and shape. The winning scores were
201.77, 4.11 and 4.29 mm². These predict uncertainty reduction, not motion.

## Why there are no candidate curves

[41][earlier] averaged information gain in nats over the current outline
and two opposite perturbations along an uncertain direction. Each
[saved pick][trials] supplied two outlines to the [violet overlay][draw].
Another [earlier comparison][sample] sampled 24 shapes. [51][rule] uses
derivatives at one current fit. Its candidates are links. It produced
no alternative outlines to display.

In the [inverse chain][chain] the default modal Müller and slider warm-up
precedes an experimental [B6 radial map][map], [B8 smoothing][width] and
[C9–C12 fit][fit]. Selection runs between fits. No new fit, ranking,
page change or default change.

[film]: ../56_show_place_and_size_of_measured_rod/results.md
[fixed]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/fixed/return.json
[full]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/return.json
[three]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/online/fit_3.json
[before]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/online/choice_4.json
[after]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/choice_4.json
[trials]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/picks/
[outline]: ../../../../experiments/choose_next_pair/video_matched_rod.py#L80
[warm]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L257
[fit]: ../../../../experiments/choose_next_pair/coarse_rod.py#L136
[width]: ../../../../experiments/choose_next_pair/rod_phase_position.py#L68
[rule]: ../../../../experiments/choose_next_pair/matched_rod.py#L60
[risk]: ../../../../experiments/choose_next_pair/matched_rod.py#L22
[mask]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L44
[earlier]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L341
[draw]: ../../../../experiments/choose_next_pair/video_measured_rod.py#L432
[sample]: ../../../../experiments/choose_next_pair/video_against_crossed.py#L93
[map]: ../../../../experiments/choose_next_pair/coarse_rod.py#L18
[chain]: ../../../reference/inverse_information_chain.md

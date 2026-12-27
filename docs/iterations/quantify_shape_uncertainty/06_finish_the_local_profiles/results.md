# Local profile results

**Keep both A widths on MIDDLE 163 as local estimates. Withhold both
widths on FEW 124 A and MIDDLE 163 D.** Each of the latter has only
one usable crossing per quantity. [Combined summary][summary]

| Case and family | Log area | Log permittivity |
|---|---|---|
| FEW 124 A | Upper crossing at 18.6096–18.6293 cm². Lower side improves on the centre. | Lower crossing at 12.467–12.474. Upper side improves on the centre. |
| MIDDLE 163 A | Full log width 0.07416–0.07476. Quadratic width 0.07447. | Full log width 0.03566–0.03595. Quadratic width 0.03579. |
| MIDDLE 163 D | Upper crossing at 18.6357–18.6643 cm². Lower side has edges and timeouts. | Lower crossing at 9.0096–9.0180. Upper side has edges and a timeout. |

The crossing brackets in the table agree across both resolutions and round outward. Each uses the first contiguous rise through 3.841 from its own centre. This is a one-parameter likelihood reference under the local Gaussian model. Coverage and global optimality remain open.

![Local area and permittivity profiles by family and resolution](figures/profile_comparison.png)

Grid offsets use each row's saved working-resolution standard deviation. Lines stop at the first gap on each side. D uses a compressed vertical scale. Its timeout counts appear below the panels. [Plot script][plot]

## Why the family matters

Both centres on MIDDLE 163 pass the data check. Adding order −3 in D
moves area from 18.581 to 16.212 cm² and permittivity from 9.0365 to
9.7090. Both changes put the D centre outside the [A ranges][a-ranges].
D has two extra parameters. Its 5.93 lower score at each resolution
does not settle which family generated the data.

Even on the two sides with crossings, D's quadratic approximation
overstates the distance to the crossing. At 1.96 standard deviations,
the predicted rise is 3.84. The [larger area][d-area] produces a rise
of 14.53 and the [lower permittivity][d-perm] a rise of 32.59.
Both resolutions agree to the precision shown.

## Feasibility and earlier targets

- **FEW 124 A.** At 1.96 SD, lower area and higher permittivity reduce the score by 0.101 and 0.069 at both resolutions. At the exact E2 rival targets, the separate area and permittivity solves met the constrained stationarity check and improved the centre by 2.190 and 2.184. The fixed 9.66 cm² edge passes both E2 data limits with scores 17.400 and 17.412. All eight neighbouring edge probes reached near cusps. [Rival receipt][few-rival] · [Combined summary][summary]
- **MIDDLE 163 A and D.** Activity 04's A profile points and width brackets replayed exactly. Its off-grid rival-area targets indicated possible branch jumps at both resolutions, and the rival-permittivity targets reached near cusps. D's saved centre passed both data checks at scores 34.042416 and 34.042419. Its earlier quadratic area width of 0.38420 remains a sensitivity result with failed local checks. [Activity 04](../04_profile_area_and_permittivity/results.md) · [Earlier D check][prior-d] · [Combined summary][summary]

Stationarity here means the reduced solve met the predicted-drop and rank checks. The E2 pass for a fixed state requires the absolute data limit at both resolutions. A score at a near cusp supplies feasibility evidence at its evaluated resolution when the geometry and data checks pass. The bracket rules exclude those scores.

## Work and checks

27 December 2026, 20:40:43–21:07:56 UTC. Frozen wrapper `fa0d7a1cf` launched two one-thread CPU workers at nice 10. It read all 156 historical receipts in place and made 92 new attempts out of 132 allowed. Combined use was 248 of 288. No attempt was retried. [Manifest][manifest] · [Historical manifest][old-manifest]

| Scope and resolution | Factorisations | Forward RHS | Reciprocal solves | Reciprocal RHS |
|---|---:|---:|---:|---:|
| New, working 24 / 48 | 15,605 | 60,720 | 3,480 | 13,540 |
| New, fine 48 / 96 | 20,420 | 70,310 | 4,780 | 16,330 |
| Combined, working 24 / 48 | 30,545 | 102,630 | 7,160 | 23,900 |
| Combined, fine 48 / 96 | 29,030 | 97,790 | 6,965 | 23,370 |

New receipts comprise 63 convergence records including two centre checks, 23 near-cusp edges, one step limit and five 120 s soft timeouts. The timeouts were D's fine area down at 0.5, 1.96, 2.5 and 3 SD and fine permittivity up at 1.5 SD. They left five forward calls unfinished. No hard timeout or solver exception was recorded. The worker refused 735 invalid trials before solving. [New receipts][new-tasks] · [Example timeout][timeout]

The historical attempt hashes still match. The [schedule](plan.md)
replayed from receipts with the same targets and warm starts. Work
totals match the byte journals. Reconstructing area and permittivity
from the saved coefficients confirmed the constraints to within 1e−9
in log units on all 85 scored new targets. [Combined summary][summary]

[a-ranges]: ../04_profile_area_and_permittivity/results.md#L17
[d-area]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/middle163-D-fit-area-up-grid4/attempt-1/receipt.json
[d-perm]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/middle163-D-fit-permittivity-down-grid4/attempt-1/receipt.json

[summary]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/summary.json
[manifest]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/manifest.json
[old-manifest]: ../../../../results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/manifest.json
[new-tasks]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/
[timeout]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/middle163-D-fine-area-down-grid1/attempt-1/receipt.json
[few-rival]: ../../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/few124-A-fine-permittivity-rival/attempt-1/receipt.json
[prior-d]: ../01_weigh_answers_and_measure_local_spread/results.md#L195
[plot]: ../../../../experiments/finish_the_local_profiles/plot_profiles.py

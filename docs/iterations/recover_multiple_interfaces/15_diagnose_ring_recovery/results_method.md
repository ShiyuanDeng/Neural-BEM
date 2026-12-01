# Fit the released ring and its filled control with two supplied topologies

Adding a free inner interface reduced the boundary solver’s held-back receiver residual on both inputs. On the ring the fitted core reached background permittivity, 1.000. On the filled control the inner material stayed dense at 1.994. A better held-back prediction alone did not distinguish the ring from its filled copy in these fits. [Method receipts and map hashes](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/method_receipts.json)

## Receiver residuals and fit work

Each residual uses the norm of the complex error divided by the norm of that group’s own measurements. Fit work and seconds come from the solver ledger. Each row also had one 24-receiver training replay and one eight-receiver held-back replay, charged separately in the receipts.

| Input | Supplied topology | Train, 24 | Held back, 8 | Fit work / 160 | Fit seconds |
|---|---|---:|---:|---:|---:|
| Released ring | Outer only | 0.49055 | 0.66588 | 135 | 2.02 |
| Released ring | Outer + inner | 0.11463 | 0.16493 | 96 | 2.89 |
| Filled control | Outer only | 0.18903 | 0.24778 | 108 | 1.52 |
| Filled control | Outer + inner | 0.19500 | 0.18208 | 156 | 5.29 |

On the ring, the held-back reduction was 0.50095 (75.2% of outer only). On the control it was 0.06570 (26.5%), while the training residual increased by 0.00597. Both held-back reductions exceed the two numerical margins on the boundary replay. W6 makes the primary decision from independent pixel-model replay and scores the holes against truth. [Scoring plan](plan.md)

The four fits ran once each on 1 December 2026 from 15:02:16 to 15:02:22 UTC, with 64 nodes per interface, one CPU thread per fit, the pinned centred starts and native material bounds. The outer boundary and host were free in every fit. Each fit accepted 11 moves in each band and returned its last accepted scene. All four finished at the planned move limits, below the 160-unit work cap. No fit or replay failed. [Pinned settings](plan_method.md) · [Launch and exit receipts](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/dispatch)

## Fitted geometry and materials

Centres are the zero Fourier mode in metres. Size is the radius of a circle with the same enclosed area as the fitted curve. The linked results store the exact real and imaginary coefficients for modes −3 through +3. Exterior permittivity was 1 throughout.

| Input and fitted model | Outer centre (x, y), m | Outer radius, m | Host permittivity | Inner centre (x, y), m | Inner radius, m | Core permittivity |
|---|---|---:|---:|---|---:|---:|
| [Ring, outer](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/r1401/outer_only/result.json) | (0.074, 0.107) | 0.526 | 1.889 | — | — | — |
| [Ring, nested](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/r1401/outer_plus_nested/result.json) | (0.029, −0.077) | 0.591 | 2.339 | (0.026, −0.061) | 0.320 | 1.000 |
| [Control, outer](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/f1501/outer_only/result.json) | (0.020, −0.076) | 0.598 | 2.150 | — | — | — |
| [Control, nested](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/f1501/outer_plus_nested/result.json) | (0.009, −0.071) | 0.583 | 2.329 | (−0.024, −0.009) | 0.358 | 1.994 |

The nested model imposed a separated inner curve. Its free material could equal or cross the host. The ring fit produced an air-valued cavity. The control fit produced a lower-permittivity core that remained well above air. The outer-only fits had a single uniform interior.

At 64 nodes the ring’s fitted interfaces were 0.23826 m apart against a required 0.11761 m, leaving 0.12066 m. On the control the distance was 0.14102 m against 0.11560 m, leaving 0.02542 m. Pair clearance applies only to the nested fits. [Ring check](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/r1401/outer_plus_nested/endpoint_checks.json) · [Control check](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/f1501/outer_plus_nested/endpoint_checks.json)

## Trial history and checks

| Input | Model | Recorded trials | Accepted | Evaluated without lower loss | Geometry refusals | Free-material bound hits, attempted / accepted |
|---|---|---:|---:|---:|---:|---:|
| Ring | Outer | 89 | 22 | 67 | 0 | 0 / 0 |
| Ring | Nested | 28 | 22 | 6 | 0 | 3 / 3 |
| Control | Outer | 62 | 22 | 40 | 0 | 0 / 0 |
| Control | Nested | 88 | 22 | 66 | 0 | 0 / 0 |

The ring core reached 1.0 from 1.0006709122 at full-stage iteration 9 and stayed there in iterations 10 and 11. All three were accepted. Every rejected trial had an evaluated, nondecreasing loss. No trial was interrupted. The saved trials record materials after bounds and backtracking. Raw unconstrained proposals and flags for active constraints are unavailable. [Ring trajectory](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases/r1401/outer_plus_nested/trajectory/result.json)

The four settings hashes matched their pre-run values for each family. The map files and exact scenes were frozen at `1787118db` before the held-back replay. Rebuilding each 64 × 64 array from its Fourier scene reproduced every pixel exactly. The eight native row indices, measured and predicted complex values, and replay costs are in each case’s `held_back.json`. [Endpoint freeze](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/method_endpoint_freeze.json) · [Replay code](../../../../experiments/diagnose_ring_recovery/replay_frozen_endpoints.py)

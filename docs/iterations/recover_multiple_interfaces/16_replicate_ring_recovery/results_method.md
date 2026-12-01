# Freeze cavity decisions on 20 anonymous inputs

The fixed rule selected a cavity on **2 of 10 clean inputs** and **2 of 10 noisy inputs**. These are signed method decisions before identity release. W6 holds the pairing and assesses localization and false holes by source scene.

## Fits and checks

The batch ran on 1 December 2026 from 15:28:28 to 15:29:06 UTC. All 20 released digests and their public noise metadata matched. W7 used the anonymous rows directly without archive matching, accessing the sealed cohort, or looking for pairings. [Release manifest](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/release_manifest.json)

All 40 fits ran once. Thirty-eight completed and two nested fits stopped at the work limit. Both returned usable last accepted scenes: q1603 after 19 moves (160 units) and q1608 after 21 moves (158 units). Each used the Activity 15 centred start, one thread, 24 training receivers, up to 11 moves in each band and at most 160 fit work units. The two family settings hashes matched their pins for every fitted map. Total fit work was 4,219 units, ranging from 44 to 160 per fit. [Settings and decision rule](plan_method.md) · [Fit work and dispatch receipts](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/method_receipts.json)

The [endpoint freeze](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/method_endpoint_freeze.json) bound all 40 maps and their exact Fourier scenes before the eight-receiver forwards. Rebuilding from those scenes reproduced 40 maps exactly. The native held-back replays and eligibility checks yielded 40 usable endpoints. Both fit work and replay cost are recorded by path.

## Signed calls before labels

YES selects the nested map. NO selects outer only when available. Radius is the inner equal-area radius in metres. Slack is the measured separation minus the required 64-node clearance, also in metres. Residuals use the eight held-back native receivers. Gain is outer minus nested.

| Anonymous ID | Noise | Call | Core | Host | Radius | Slack | Outer residual | Nested residual | Gain |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| q1601 | 5% | **NO** | 1.024 | 1.463 | 0.323 | 6.92e-06 | 0.790 | 0.772 | 0.017 |
| q1602 | 0% | **NO** | 1.247 | 2.500 | 0.356 | 0.00234 | 0.945 | 0.581 | 0.364 |
| q1603 | 5% | **NO** | 1.728 | 1.932 | 0.282 | 0.0766 | 0.111 | 0.165 | -0.054 |
| q1604 | 5% | **NO** | 1.753 | 2.149 | 0.281 | 0.00297 | 0.331 | 0.264 | 0.067 |
| q1605 | 0% | **NO** | 1.811 | 1.949 | 0.304 | 0.039 | 0.105 | 0.102 | 0.003 |
| q1606 | 5% | **NO** | 1.818 | 2.049 | 0.325 | 0.0344 | 0.278 | 0.194 | 0.084 |
| q1607 | 5% | **YES** | 1.000 | 1.970 | 0.350 | 4.13e-07 | 0.675 | 0.565 | 0.109 |
| q1608 | 0% | **NO** | 1.582 | 2.101 | 0.244 | 0.0719 | 0.325 | 0.300 | 0.025 |
| q1609 | 5% | **NO** | 1.163 | 2.500 | 0.340 | 0.0279 | 0.920 | 0.533 | 0.387 |
| q1610 | 5% | **YES** | 1.000 | 2.069 | 0.360 | 0.0595 | 0.823 | 0.334 | 0.489 |
| q1611 | 5% | **NO** | 1.000 | 2.500 | 0.307 | 1.17e-12 | 0.558 | 1.472 | -0.914 |
| q1612 | 0% | **NO** | 1.825 | 2.050 | 0.325 | 0.0351 | 0.290 | 0.192 | 0.098 |
| q1613 | 0% | **NO** | 1.466 | 1.807 | 0.209 | 0.164 | 0.150 | 0.108 | 0.042 |
| q1614 | 5% | **NO** | 1.887 | 1.780 | 0.284 | 0.171 | 0.149 | 0.157 | -0.009 |
| q1615 | 0% | **NO** | 1.002 | 1.447 | 0.311 | 1.47e-05 | 0.810 | 0.805 | 0.005 |
| q1616 | 0% | **NO** | 1.362 | 1.463 | 0.287 | 2.54e-12 | 0.673 | 0.721 | -0.049 |
| q1617 | 0% | **NO** | 1.000 | 2.500 | 0.306 | 7.68e-13 | 0.590 | 1.496 | -0.906 |
| q1618 | 5% | **NO** | 1.308 | 1.555 | 0.310 | 4.04e-05 | 0.643 | 0.669 | -0.027 |
| q1619 | 0% | **YES** | 1.001 | 1.886 | 0.346 | 1.61e-08 | 0.654 | 0.545 | 0.109 |
| q1620 | 0% | **YES** | 1.000 | 2.032 | 0.348 | 0.0528 | 0.837 | 0.300 | 0.537 |

The [signed call file](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/cavity_calls.json) gives each full-precision decision, failed criteria, core-to-host contrast ratio, all signed margins and the selected map path and SHA-256. W6 independently freezes these calls and replays the maps using the pixel model. [Scoring plan](plan.md)

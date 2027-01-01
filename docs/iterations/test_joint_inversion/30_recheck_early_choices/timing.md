# What changed when all five pairs entered warm-up?

[All outcomes](tables.md) · [Joint failure paths](checks.md). The early rule changes both when and how the fifth pair is chosen. Differences below cannot isolate timing from the score or the resulting observations.

| Shape family | Method | Loss | Fail / draws | Mean material error | Warm loss | Mean s |
|---|---:|---:|---:|---:|---:|---:|
| concave_star | stop_111 | 0.10924 | 7 / 80 | 0.0492 | 0.3065 | 0.4667 |
| concave_star | before_111 | 0.08685 | 5 / 80 | 0.0137 | 0.3005 | 0.4642 |
| concave_star | directstop_five | 0.08519 | 7 / 80 | 0.0144 | 0.3033 | 0.4404 |
| concave_star | before_001 | 0.07758 | 5 / 80 | 0.0099 | 0.3033 | 0.4523 |
| fine_lobes | stop_111 | 0.1129 | 5 / 80 | 0.1023 | 0.242 | 0.422 |
| fine_lobes | before_111 | 0.08133 | 1 / 80 | 0.0211 | 0.2436 | 0.402 |
| fine_lobes | directstop_five | 0.08203 | 1 / 80 | 0.0234 | 0.2521 | 0.3605 |
| fine_lobes | before_001 | 0.07708 | 1 / 80 | 0.0106 | 0.2521 | 0.3765 |
| narrow_notch | stop_111 | 0.0394 | 3 / 80 | 0.0187 | 0.2567 | 0.4336 |
| narrow_notch | before_111 | 0.02725 | 1 / 80 | 0.0145 | 0.2593 | 0.4077 |
| narrow_notch | directstop_five | 0.02552 | 1 / 80 | 0.0151 | 0.2526 | 0.3834 |
| narrow_notch | before_001 | 0.01876 | 0 / 80 | 0.0035 | 0.2526 | 0.3946 |
| smooth | stop_111 | 0.02405 | 2 / 80 | 0.0093 | 0.2251 | 0.3626 |
| smooth | before_111 | 0.01655 | 0 / 80 | 0.004 | 0.2345 | 0.3365 |
| smooth | directstop_five | 0.01525 | 0 / 80 | 0.0034 | 0.2304 | 0.3082 |
| smooth | before_001 | 0.01459 | 0 / 80 | 0.0032 | 0.2304 | 0.3178 |

## Failures on the same draws

Recovered means the first method failed and the second passed. New failures are the opposite. Each row covers all 320 cases.

| Reference | Candidate | Both pass | Recovered | Both fail | New failures | Fewer than 25 readings for candidate |
|---|---:|---:|---:|---:|---:|---:|
| stop_111 | before_111 | 300 | 13 | 4 | 3 | 0 |
| directstop_five | independent_110 | 288 | 6 | 3 | 23 | 0 |
| directstop_five | stop_111 | 296 | 7 | 2 | 15 | 0 |
| directstop_five | before_001 | 311 | 3 | 6 | 0 | 0 |
| directstop_five | before_101 | 307 | 6 | 3 | 4 | 0 |
| directstop_five | before_frozen | 303 | 7 | 2 | 8 | 0 |
| directstop_five | before_111 | 307 | 6 | 3 | 4 | 0 |

## Stage costs

Times are means in milliseconds over entered stages, excluding decisions and acquisition. Trials include rejected moves. A tail rejection is a proposal after the last accepted step in that stage. Such a proposal can still be useful in detecting that no better move was available. The plateau count records a stop after a small accepted drop. It is not a count of saved trials.

| Method | Stage | Entered | Mean ms | Accepted / tried | Tiny accepts | No accept with trials | Tail rejects | Plateau stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| stop_111 | warm | 320 | 124.32 | 1920 / — | — | — | — | — |
| stop_111 | 1 | 320 | 22.86 | 928 / 1051 | 72 | 0 | 0 | 0 |
| stop_111 | 2 | 320 | 31.77 | 894 / 1323 | 5 | 0 | 0 | 0 |
| stop_111 | 3 | 320 | 42.78 | 936 / 1385 | 0 | 0 | 8 | 0 |
| stop_111 | 4 | 320 | 47.75 | 807 / 1253 | 7 | 0 | 13 | 0 |
| stop_111 | 5 | 315 | 96.17 | 1638 / 2494 | 126 | 2 | 42 | 104 |
| before_111 | warm | 320 | 116.54 | 1920 / — | — | — | — | — |
| before_111 | 1 | 320 | 23.8 | 1022 / 1106 | 92 | 0 | 0 | 0 |
| before_111 | 2 | 320 | 31.66 | 866 / 1259 | 2 | 0 | 0 | 0 |
| before_111 | 3 | 320 | 39.99 | 830 / 1195 | 0 | 0 | 0 | 0 |
| before_111 | 4 | 320 | 46.53 | 763 / 1128 | 10 | 0 | 12 | 0 |
| before_111 | 5 | 319 | 96.03 | 1670 / 2472 | 122 | 0 | 14 | 102 |
| directstop_five | warm | 320 | 116.6 | 1920 / — | — | — | — | — |
| directstop_five | 1 | 320 | 23.36 | 997 / 1072 | 90 | 0 | 0 | 0 |
| directstop_five | 2 | 320 | 34.13 | 829 / 1139 | 13 | 0 | 0 | 0 |
| directstop_five | 3 | 320 | 42.27 | 742 / 1067 | 1 | 0 | 1 | 0 |
| directstop_five | 4 | 320 | 49.59 | 692 / 1001 | 5 | 0 | 11 | 0 |
| directstop_five | 5 | 320 | 97.48 | 1701 / 2495 | 124 | 0 | 5 | 100 |
| before_001 | warm | 320 | 116.83 | 1920 / — | — | — | — | — |
| before_001 | 1 | 320 | 23.35 | 997 / 1072 | 90 | 0 | 0 | 0 |
| before_001 | 2 | 320 | 33.83 | 829 / 1139 | 13 | 0 | 0 | 0 |
| before_001 | 3 | 320 | 42.53 | 746 / 1068 | 2 | 0 | 1 | 0 |
| before_001 | 4 | 320 | 49.65 | 690 / 974 | 2 | 0 | 8 | 0 |
| before_001 | 5 | 320 | 97.22 | 1674 / 2444 | 136 | 0 | 11 | 112 |

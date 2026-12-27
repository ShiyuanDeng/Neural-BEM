# One material fallback after a failed search

## Within A

| Arm | Recovered | Wrong | Abstained | CPU s | Completed LU |
|---|---:|---:|---:|---:|---:|
| default | 53 | 0 | 47 | 375.87 | 16499 |
| hybrid | 68 | 0 | 32 | 388.49 | 17939 |
| material_fallback | 69 | 0 | 31 | 880.24 | 41511 |

Material fallback triggered on 29 of 100 subjects.
It added 1 recoveries and 0 wrong returns among 29 triggered subjects and 1 new returns.

| Denominator | New recoveries | New wrong returns |
|---|---:|---:|
| all subjects | 1.0% | 0.0% |
| triggered | 3.4% | 0.0% |
| new returns | 100.0% | 0.0% |

| Paired comparison | Recovery difference and 98.75% interval | Wrong difference and 98.75% interval | Mean CPU difference s |
|---|---|---|---:|
| hybrid vs default | +15.0% [+1.2%, +27.1%] (15 gains, 0 losses) | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +0.13 |
| material_fallback vs default | +16.0% [+1.9%, +28.3%] (16 gains, 0 losses) | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +5.04 |
| material_fallback vs hybrid | +1.0% [-5.6%, +7.7%] (1 gains, 0 losses) | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +4.92 |

The fallback did not meet the practical gain rule against the activity 05 hybrid.

Triggered dispositions

- 22 fails the check / no decreasing step
- 3 fails the check / predicted drop below 1e-8
- 2 invalid A start / crosses itself
- 1 invalid A start / too near the antenna line
- 1 returned

## Outside A

| Arm | Recovered | Wrong | Abstained | CPU s | Completed LU |
|---|---:|---:|---:|---:|---:|
| default | 27 | 23 | 50 | 748.26 | 21083 |
| hybrid | 29 | 25 | 46 | 770.08 | 23173 |
| material_fallback | 29 | 25 | 46 | 1391.16 | 40624 |

Material fallback triggered on 26 of 100 subjects.
It added 0 recoveries and 0 wrong returns among 26 triggered subjects and 0 new returns.

| Denominator | New recoveries | New wrong returns |
|---|---:|---:|
| all subjects | 0.0% | 0.0% |
| triggered | 0.0% | 0.0% |
| new returns | — | — |

| Paired comparison | Recovery difference and 98.75% interval | Wrong difference and 98.75% interval | Mean CPU difference s |
|---|---|---|---:|
| hybrid vs default | +2.0% [-5.5%, +9.5%] (2 gains, 0 losses) | +2.0% [-5.5%, +9.5%] (2 gains, 0 losses) | +0.22 |
| material_fallback vs default | +2.0% [-5.5%, +9.5%] (2 gains, 0 losses) | +2.0% [-5.5%, +9.5%] (2 gains, 0 losses) | +6.43 |
| material_fallback vs hybrid | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +6.21 |

The fallback did not meet the practical gain rule against the activity 05 hybrid.

Triggered dispositions

- 21 fails the check / no decreasing step
- 2 fails the check / predicted drop below 1e-8
- 1 invalid A start / crosses itself
- 1 invalid A start / too near the antenna line
- 1 timeout

[Scores](scores.json) contains each subject, all counts by reason and paired work differences.

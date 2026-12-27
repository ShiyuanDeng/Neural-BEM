# One refit after a failed search

## Within A

Data statuses — {'done': 100}

| Arm | Recovered | Wrong | Abstained | Timeouts | Out-of-range A start permittivity | Observed CPU s |
|---|---:|---:|---:|---:|---:|---:|
| default | 58 | 3 | 39 | 0 | 0 | 1020.07 |
| cold | 5 | 0 | 95 | 2 | 32 | 2034.24 |
| hybrid | 68 | 3 | 29 | 0 | 15 | 1079.92 |

| Pair | Recovery gain and interval | Wrong-return increase and interval | Mean CPU difference s |
|---|---|---|---:|
| cold vs default | -53.0% [-68.4%, -31.5%] (2 gains, 55 losses) | -3.0% [-11.1%, +5.3%] (0 gains, 3 losses) | +10.14 (100 pairs) |
| hybrid vs default | +10.0% [-2.0%, +20.9%] (10 gains, 0 losses) | +0.0% [-5.6%, +5.6%] (0 gains, 0 losses) | +0.60 (100 pairs) |
| hybrid vs cold | +63.0% [+42.2%, +76.6%] (64 gains, 1 losses) | +3.0% [-5.3%, +11.1%] (3 gains, 0 losses) | -9.54 (100 pairs) |

The comparison supports no claim of hybrid gain over both comparators.

## Outside A

Data statuses — {'done': 100}

| Arm | Recovered | Wrong | Abstained | Timeouts | Out-of-range A start permittivity | Observed CPU s |
|---|---:|---:|---:|---:|---:|---:|
| default | 22 | 16 | 62 | 0 | 0 | 826.81 |
| cold | 1 | 1 | 98 | 5 | 43 | 2056.12 |
| hybrid | 35 | 22 | 43 | 0 | 25 | 868.54 |

| Pair | Recovery gain and interval | Wrong-return increase and interval | Mean CPU difference s |
|---|---|---|---:|
| cold vs default | -21.0% [-35.1%, -4.2%] (1 gains, 22 losses) | -15.0% [-28.2%, +0.2%] (1 gains, 16 losses) | +12.29 (100 pairs) |
| hybrid vs default | +13.0% [-0.2%, +24.6%] (13 gains, 0 losses) | +6.0% [-4.2%, +15.5%] (6 gains, 0 losses) | +0.42 (100 pairs) |
| hybrid vs cold | +34.0% [+16.1%, +48.0%] (34 gains, 0 losses) | +21.0% [+4.2%, +35.1%] (22 gains, 1 losses) | -11.88 (100 pairs) |

The comparison supports no claim of hybrid gain over both comparators.

The paired intervals are 98.75%. Interrupted work is counted up to the last logged call.
Full transition and work counts are in scores.json.

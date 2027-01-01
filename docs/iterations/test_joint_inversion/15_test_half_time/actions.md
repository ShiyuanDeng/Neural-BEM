# Executed decisions

Means include all draws on each object. Fallback uses fewer links or bands than paid for. Sweeps count requested blocks of frequencies at one ordered pair. Decision time includes each attempted position, order or frequency choice.

| Method | C shape loss | Hook loss | Cross loss | Star loss | Fallbacks | Mean sweeps | Choice ms median / p90 | Mean SNR dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.20588 | 0.50394 | 0.09214 | 0.19226 | 5 | 3.12 | — | 28.05 |
| fixed | 0.03464 | 0.05194 | 0.05096 | 0.21371 | 2 | 5.00 | — | 28.60 |
| fixed_hold | 0.10895 | 0.04985 | 0.05096 | 0.18090 | 5 | 5.00 | — | 28.60 |
| adaptive | 0.25331 | 0.10488 | 0.09293 | 0.15376 | 3 | 3.00 | 59.46 / 76.38 | 32.85 |
| 001 | 0.20588 | 0.50470 | 0.09214 | 0.20725 | 5 | 6.00 | 6.55 / 6.91 | 28.45 |
| 111 | 0.22093 | 0.53193 | 0.18530 | 0.26137 | 6 | 6.00 | 3.20 / 6.81 | 28.45 |
| fixed_quarter_freq | 0.03191 | 0.03540 | 0.05956 | 0.13952 | 2 | 10.00 | 6.11 / 7.21 | 28.67 |
| fixed_quarter | 0.03659 | 0.03527 | 0.05956 | 0.13952 | 2 | 5.00 | — | 28.25 |

## Choice checks

- 001 changed the standard set 2/8 times.
- 111 changed the standard set 2/8 times. Deferred 13/13 releases.
- fixed_quarter_freq changed the standard set 3/8 times.

## Offline costs

Total simulator 0.00 s and scoring 5.83 s.

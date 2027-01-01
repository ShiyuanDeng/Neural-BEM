# Executed decisions

Means include all draws on each object. Fallback uses fewer links or bands than paid for. Sweeps count requested blocks of frequencies at one ordered pair. Decision time includes each attempted position, order or frequency choice.

| Method | C shape loss | Hook loss | Cross loss | Star loss | Fallbacks | Mean sweeps | Choice ms median / p90 | Mean SNR dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.03499 | 0.05194 | 0.05096 | 0.04505 | 0 | 5.00 | — | 28.60 |
| fixed | 0.03499 | 0.05194 | 0.05096 | 0.16674 | 2 | 5.00 | — | 28.60 |
| fixed_hold | 0.03499 | 0.05194 | 0.05096 | 0.18090 | 2 | 5.00 | — | 28.60 |
| adaptive | 0.03331 | 0.07579 | 0.06967 | 0.14611 | 1 | 5.00 | 101.63 / 279.99 | 31.37 |
| 001 | 0.03499 | 0.05194 | 0.05096 | 0.05038 | 0 | 8.00 | 4.48 / 5.27 | 28.83 |
| 111 | 0.17175 | 0.26825 | 0.05096 | 0.16768 | 3 | 8.00 | 3.75 / 8.48 | 28.85 |
| fixed_quarter_freq | 0.03192 | 0.03533 | 0.05956 | 0.08078 | 1 | 10.00 | 4.72 / 6.09 | 28.67 |
| fixed_quarter | 0.03659 | 0.03533 | 0.05956 | 0.08512 | 1 | 5.00 | — | 28.25 |

## Choice checks

- 001 changed the standard set 2/8 times.
- 111 changed the standard set 2/8 times. Deferred 24/24 releases. Moved 8/16 choices. Median Tx/Rx separation 0.64°, 8 coincident.
- fixed_quarter_freq changed the standard set 3/8 times.

## Offline costs

Total simulator 4.43 s and scoring 5.77 s.

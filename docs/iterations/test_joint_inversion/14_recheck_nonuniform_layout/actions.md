# Executed decisions

Means include all draws on each object. Fallback uses fewer links or bands than paid for. Sweeps count requested blocks of frequencies at one ordered pair. Decision time includes each attempted position, order or frequency choice.

| Method | C shape loss | Hook loss | Cross loss | Star loss | Fallbacks | Mean sweeps | Choice ms median / p90 | Mean SNR dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.02945 | 0.06422 | 0.06181 | 0.06953 | 0 | 4.44 | — | 28.50 |
| fixed | 0.02742 | 0.05507 | 0.06046 | 0.17004 | 4 | 5.00 | — | 28.61 |
| fixed_hold | 0.02742 | 0.05507 | 0.06045 | 0.18633 | 4 | 5.00 | — | 28.61 |
| adaptive | 0.04113 | 0.10085 | 0.08779 | 0.08511 | 1 | 4.38 | 97.69 / 249.61 | 31.54 |
| 001 | 0.02946 | 0.06421 | 0.06186 | 0.07593 | 0 | 7.50 | 4.53 / 4.94 | 28.58 |
| 111 | 0.12398 | 0.32436 | 0.05830 | 0.16926 | 3 | 7.12 | 3.14 / 8.58 | 28.43 |
| fixed_quarter_freq | 0.03230 | 0.04403 | 0.06005 | 0.05440 | 1 | 10.00 | 4.79 / 5.33 | 28.79 |
| fixed_quarter | 0.03463 | 0.04403 | 0.06005 | 0.05335 | 1 | 5.00 | — | 28.53 |

## Choice checks

- 001 changed the standard set 4/16 times.
- 111 changed the standard set 4/16 times. Deferred 46/47 releases. Moved 6/18 choices. Median Tx/Rx separation 0.00°, 12 coincident.
- fixed_quarter_freq changed the standard set 5/16 times.

## Offline costs

Total simulator 69.06 s and scoring 11.72 s.

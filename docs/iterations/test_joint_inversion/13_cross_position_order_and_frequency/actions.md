# Executed decisions

Means include all draws on each object. Fallback uses fewer links or bands than paid for. Sweeps count requested blocks of frequencies at one ordered pair. Decision time includes each attempted position, order or frequency choice.

| Method | C shape loss | Hook loss | Cross loss | Star loss | Fallbacks | Mean sweeps | Choice ms median / p90 | Mean SNR dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.03195 | 0.05479 | 0.05368 | 0.22319 | 2 | 4.62 | — | 28.44 |
| 001 | 0.03203 | 0.05479 | 0.05381 | 0.13113 | 2 | 7.50 | 5.15 / 6.17 | 28.46 |
| 010 | 0.03190 | 0.23204 | 0.05290 | 0.34469 | 0 | 4.25 | 2.62 / 3.03 | 28.41 |
| 011 | 0.03220 | 0.23153 | 0.05290 | 0.37105 | 1 | 7.38 | 2.88 / 5.42 | 28.56 |
| 100 | 0.03195 | 0.05548 | 0.05377 | 0.15139 | 1 | 4.50 | 8.48 / 9.39 | 28.48 |
| 101 | 0.03204 | 0.05540 | 0.05359 | 0.13113 | 1 | 7.38 | 8.12 / 8.77 | 28.53 |
| 110 | 0.03220 | 0.23149 | 0.05291 | 0.31921 | 1 | 4.25 | 3.01 / 9.03 | 28.41 |
| 111 | 0.03190 | 0.23149 | 0.05291 | 0.37032 | 1 | 7.38 | 3.07 / 8.41 | 28.52 |
| fixed | 0.02587 | 0.04523 | 0.05290 | 0.27769 | 1 | 5.00 | — | 28.62 |
| fixed_hold | 0.03233 | 0.04523 | 0.05290 | 0.16282 | 2 | 5.00 | — | 28.62 |
| adaptive | 0.03727 | 0.08619 | 0.06087 | 0.04810 | 0 | 4.38 | 86.89 / 132.72 | 31.26 |
| fixed_quarter | 0.02363 | 0.04373 | 0.05823 | 0.07760 | 1 | 5.00 | — | 28.66 |
| frozen | 0.03371 | 0.23149 | 0.05265 | 0.37105 | 1 | 7.25 | 3.08 / 8.25 | 28.20 |

## Choice checks

- 001 changed the standard set 2/8 times.
- 010 Deferred 24/24 releases.
- 011 changed the standard set 2/8 times. Deferred 24/24 releases.
- 100 Moved 4/12 choices. Median Tx/Rx separation 0.00°, 8 coincident.
- 101 changed the standard set 2/8 times. Moved 2/11 choices. Median Tx/Rx separation 0.00°, 9 coincident.
- 110 Deferred 24/24 releases. Moved 2/10 choices. Median Tx/Rx separation 0.00°, 8 coincident.
- 111 changed the standard set 2/8 times. Deferred 24/24 releases. Moved 3/11 choices. Median Tx/Rx separation 0.00°, 8 coincident.
- frozen changed the standard set 2/8 times. Deferred 24/24 releases. Moved 5/10 choices. Median Tx/Rx separation 0.12°, 5 coincident.

Changing the state used by the position score changed link four in 5 of 6 cases with both links acquired.

## Offline costs

Total simulator 37.11 s and scoring 9.31 s.

## Interaction by object

Positive means that the two decisions together reduced loss more than their separate gains predict.

| Object | Position × order at fixed frequencies | At selected frequencies | Change |
|---|---:|---:|---:|
| c_shape | -0.00030 | 0.00030 | 0.00060 |
| hook | 0.00124 | 0.00065 | -0.00058 |
| cross | 0.00008 | -0.00023 | -0.00031 |
| star | -0.04632 | 0.00072 | 0.04705 |

Mean interaction change 0.01169 [-0.00045, 0.03521].

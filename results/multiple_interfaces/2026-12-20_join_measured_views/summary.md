## Run

{'replays': 8, 'replays_exact': 8, 'fits': {'one': {'ok': 8, 'failed': 0, 'not_run': 0}, 'two': {'ok': 8, 'failed': 0, 'not_run': 0}, 'four': {'ok': 8, 'failed': 0, 'not_run': 0}, 'eight': {'ok': 8, 'failed': 0, 'not_run': 0}, 'densest': {'ok': 8, 'failed': 0, 'not_run': 0}, 'rod_in_host': {'ok': 8, 'failed': 0, 'not_run': 0}}, 'seconds': 881.1083232108504}

## Verdict

{
 "range_rule": {
  "eight": {
   "within_3_mm": 1,
   "of": 8,
   "passes": false
  },
  "two": {
   "within_3_mm": 1,
   "of": 8,
   "passes": false
  },
  "reading": "no gain from joining"
 },
 "beats_joining_on_paper": false,
 "draws_foam_material_bodies": false,
 "eight_mean_image_error": 0.9328413865735976,
 "bars": {
  "maps_averaged": 0.566,
  "one_disc": 0.588,
  "rod_alone": 0.475
 },
 "densest": {
  "within_3_mm": 8,
  "of": 8,
  "passes": true,
  "reading": "joining fixes the range of a lone body"
 },
 "rod_in_host": {
  "diagnostic": true,
  "rod_inside_host": 8,
  "of": 8
 }
}

## Arms

| Arm | Rows | Start | Image error, mean [lowest, highest] | Rod centre off, mm | Within 3 mm | Rod area error | Whole-target area error | Misfit on the fitted rows | Returned: last / earlier / start |
|---|---|---|---|---|---|---|---|---|---|
| Activity 37, each view alone | 1 | centred box | 1.069 [0.979, 1.176] | 17.6 [13.3, 23.7] | 0 of 8 | 1.400 [1.269, 1.777] | 0.911 [0.778, 1.027] | – | – |
| `one` | 1 | saved | 1.067 [0.979, 1.176] | 17.4 [13.5, 23.7] | 0 of 8 | 1.398 [1.269, 1.777] | 0.910 [0.778, 1.030] | 0.12 [0.08, 0.25] | 7 / 0 / 1 |
| `two` | 2 | saved | 0.880 [0.792, 1.035] | 7.7 [0.2, 11.7] | 1 of 8 | 1.200 [0.685, 2.031] | 0.746 [0.552, 0.968] | 0.39 [0.29, 0.53] | 2 / 6 / 0 |
| `four` | 4 | saved | 0.870 [0.720, 1.047] | 7.9 [0.8, 12.4] | 1 of 8 | 1.101 [0.554, 2.031] | 0.711 [0.552, 1.025] | 0.47 [0.30, 0.61] | 1 / 7 / 0 |
| `eight` | 8 | saved | 0.933 [0.828, 1.012] | 10.9 [0.5, 18.8] | 1 of 8 | 1.258 [0.931, 2.038] | 0.776 [0.551, 1.031] | 0.51 [0.31, 0.63] | 1 / 6 / 1 |
| `densest` | 8 | densest | 0.793 [0.732, 0.829] | 0.5 [0.4, 0.5] | 8 of 8 | 1.482 [0.546, 2.046] | 0.633 [0.550, 0.772] | 0.38 [0.31, 0.51] | 8 / 0 / 0 |
| `rod_in_host` | 8 | rod_in_host | 0.323 [0.312, 0.326] | 1.9 [1.9, 1.9] | 8 of 8 | 0.136 [0.123, 0.138] | 0.080 [0.077, 0.082] | 0.09 [0.09, 0.09] | 8 / 0 / 0 |

## Misfit

| Arm | Misfit on the fitted rows: mean of the rows, pooled over fits [lowest, highest] | The `one` fits on their own rows | Misfit on rows not fitted |
|---|---|---|---|
| `one` | 0.12 [0.08, 0.25] | 0.12 [0.08, 0.25] | 0.69 [0.49, 0.86] |
| `two` | 0.38 [0.27, 0.65] | 0.12 [0.08, 0.25] | 0.47 [0.29, 0.76] |
| `four` | 0.46 [0.27, 0.79] | 0.12 [0.08, 0.25] | 0.45 [0.28, 0.68] |
| `eight` | 0.50 [0.08, 0.75] | 0.12 [0.08, 0.25] | – |
| `densest` | 0.38 [0.29, 0.53] | 0.12 [0.08, 0.25] | – |
| `rod_in_host` | 0.09 [0.08, 0.10] | 0.12 [0.08, 0.25] | – |

## Misfit row by row, against the `one` fit of that row

| Row | `one` on its own row | `two` | `four` | `eight` | `densest` | `rod_in_host` |
|---|---|---|---|---|---|---|
| 1 | 0.089 | 0.338 [0.294, 0.382] | 0.406 [0.318, 0.502] | 0.477 [0.320, 0.629] | 0.388 [0.314, 0.510] | 0.095 [0.095, 0.097] |
| 2 | 0.125 | 0.424 [0.355, 0.493] | 0.448 [0.317, 0.555] | 0.508 [0.307, 0.651] | 0.400 [0.320, 0.531] | 0.094 [0.094, 0.094] |
| 3 | 0.099 | 0.419 [0.315, 0.523] | 0.516 [0.323, 0.792] | 0.532 [0.329, 0.750] | 0.399 [0.324, 0.520] | 0.092 [0.092, 0.093] |
| 4 | 0.247 | 0.471 [0.288, 0.654] | 0.504 [0.294, 0.628] | 0.518 [0.291, 0.707] | 0.365 [0.291, 0.485] | 0.089 [0.088, 0.089] |
| 5 | 0.089 | 0.322 [0.317, 0.327] | 0.398 [0.300, 0.553] | 0.499 [0.282, 0.609] | 0.367 [0.293, 0.486] | 0.081 [0.081, 0.081] |
| 6 | 0.077 | 0.280 [0.274, 0.286] | 0.421 [0.289, 0.525] | 0.425 [0.077, 0.619] | 0.362 [0.287, 0.483] | 0.076 [0.076, 0.077] |
| 7 | 0.089 | 0.358 [0.285, 0.432] | 0.488 [0.274, 0.698] | 0.549 [0.326, 0.741] | 0.394 [0.321, 0.514] | 0.080 [0.080, 0.080] |
| 8 | 0.116 | 0.465 [0.406, 0.524] | 0.495 [0.311, 0.641] | 0.508 [0.271, 0.733] | 0.393 [0.313, 0.521] | 0.086 [0.085, 0.086] |
| **Fitted rows above their `one` misfit** | | **16 of 16** | **32 of 32** | **63 of 64** | **64 of 64** | **8 of 64** |

## After the warm-up on the first row alone

| Arm | Rod centre off after the warm-up on one row, mm (by first view) | Within 3 mm | Image error then, mean [lowest, highest] |
|---|---|---|---|
| `one` | 14.9, 17.0, 19.0, 23.7, 13.4, 19.3, 17.1, 16.4 | 0 of 8 | 1.064 [0.954, 1.176] |
| `two` | 14.9, 17.0, 19.0, 23.7, 13.4, 19.3, 17.1, 16.4 | 0 of 8 | 1.064 [0.954, 1.176] |
| `four` | 14.9, 17.0, 19.0, 23.7, 13.4, 19.3, 17.1, 16.4 | 0 of 8 | 1.064 [0.954, 1.176] |
| `eight` | 14.9, 17.0, 19.0, 23.7, 13.4, 19.3, 17.1, 16.4 | 0 of 8 | 1.064 [0.954, 1.176] |
| `densest` | 21.6, 23.1, 24.5, 23.7, 22.6, 23.1, 23.3, 22.2 | 0 of 8 | 1.185 [1.162, 1.213] |
| `rod_in_host` | 1.9, 2.1, 21.0, 27.7, 0.7, 1.4, 19.1, 2.3 | 5 of 8 | 0.586 [0.329, 1.048] |

## Comparators, pixel averages of saved single-view maps (not run jointly)

- April network (trained): each view alone 0.379, eight maps averaged 0.300 (registered 0.287)
- GauGal: each view alone 0.850, eight maps averaged 0.692 (registered 0.685)
- MR-CSI: each view alone 0.856, eight maps averaged 0.706 (registered 0.696)
- BIM: each view alone 0.953, eight maps averaged 0.863 (registered 0.849)

## Registered image error (best shift of the circles within 5 mm)

- `one`: 0.933 [0.867, 1.031]
- `two`: 0.763 [0.687, 0.905]
- `four`: 0.765 [0.621, 0.930]
- `eight`: 0.791 [0.675, 0.892]
- `densest`: 0.780 [0.711, 0.822]
- `rod_in_host`: 0.192 [0.180, 0.206]
- Activity 37, each view alone: 0.937 [0.867, 1.031]

## Every fit

| Arm | First view | Stop | Returned | Image error | Rod centre off, mm | Rod radius, mm | Rod permittivity | Bodies | Misfit on its fitted rows: start to returned | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| `one` | 1 | TRIAL_SOLVE_CAP; last stage gradient_tolerance | endpoint | 1.060 | 14.5 | 17.3 | 3.20 | 3 | 0.10 to 0.09 | 12 |
| `one` | 2 | TRIAL_SOLVE_CAP; last stage gradient_tolerance | endpoint | 1.091 | 16.8 | 17.1 | 3.20 | 2 | 0.13 to 0.12 | 8 |
| `one` | 3 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | 1.078 | 19.0 | 16.7 | 3.17 | 3 | 0.10 to 0.10 | 13 |
| `one` | 4 | TRIAL_SOLVE_CAP; last stage no_decreasing_step | endpoint | 1.176 | 23.7 | 16.9 | 3.20 | 1 | 0.25 to 0.25 | 4 |
| `one` | 5 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | 1.059 | 13.5 | 17.2 | 3.15 | 3 | 0.09 to 0.09 | 12 |
| `one` | 6 | completed; last stage maximum_iterations | start | 0.979 | 18.8 | 16.6 | 2.85 | 3 | 0.08 to 0.08 | 11 |
| `one` | 7 | TRIAL_SOLVE_CAP; last stage no_decreasing_step | endpoint | 1.040 | 17.1 | 16.5 | 3.20 | 3 | 0.09 to 0.09 | 13 |
| `one` | 8 | TRIAL_SOLVE_CAP; last stage gradient_tolerance | endpoint | 1.057 | 15.5 | 17.2 | 3.20 | 2 | 0.12 to 0.12 | 7 |
| `two` | 1 | completed; last stage no_decreasing_step | endpoint | 1.035 | 9.9 | 18.3 | 3.20 | 3 | 0.46 to 0.42 | 18 |
| `two` | 2 | completed; last stage maximum_iterations | earlier | 0.941 | 11.7 | 18.1 | 3.20 | 2 | 0.56 to 0.53 | 9 |
| `two` | 3 | TRIAL_SOLVE_CAP; last stage maximum_iterations | earlier | 0.792 | 7.4 | 17.5 | 3.20 | 3 | 0.49 to 0.32 | 24 |
| `two` | 4 | TRIAL_SOLVE_CAP; last stage no_decreasing_step | endpoint | 0.827 | 0.2 | 26.7 | 2.58 | 1 | 0.63 to 0.29 | 6 |
| `two` | 5 | completed; last stage no_decreasing_step | earlier | 0.841 | 5.4 | 19.0 | 3.20 | 3 | 0.50 to 0.38 | 13 |
| `two` | 6 | completed; last stage maximum_iterations | earlier | 0.866 | 10.3 | 18.0 | 3.01 | 3 | 0.52 to 0.42 | 16 |
| `two` | 7 | completed; last stage no_decreasing_step | earlier | 0.833 | 6.2 | 18.2 | 3.20 | 3 | 0.49 to 0.34 | 22 |
| `two` | 8 | completed; last stage no_decreasing_step | earlier | 0.903 | 10.1 | 19.5 | 3.20 | 2 | 0.54 to 0.45 | 5 |
| `four` | 1 | completed; last stage no_decreasing_step | earlier | 1.047 | 10.3 | 18.9 | 3.20 | 3 | 0.58 to 0.56 | 16 |
| `four` | 2 | completed; last stage no_decreasing_step | earlier | 0.915 | 11.1 | 18.9 | 3.20 | 2 | 0.64 to 0.52 | 9 |
| `four` | 3 | completed; last stage maximum_iterations | earlier | 0.720 | 4.5 | 18.2 | 3.20 | 3 | 0.60 to 0.30 | 34 |
| `four` | 4 | completed; last stage maximum_iterations | endpoint | 0.846 | 0.8 | 26.7 | 2.62 | 1 | 0.75 to 0.30 | 9 |
| `four` | 5 | completed; last stage maximum_iterations | earlier | 0.983 | 9.9 | 18.3 | 3.18 | 3 | 0.62 to 0.61 | 28 |
| `four` | 6 | completed; last stage no_decreasing_step | earlier | 0.849 | 12.4 | 20.3 | 2.69 | 3 | 0.61 to 0.57 | 12 |
| `four` | 7 | completed; last stage no_decreasing_step | earlier | 0.726 | 4.7 | 18.4 | 3.20 | 3 | 0.58 to 0.36 | 28 |
| `four` | 8 | completed; last stage no_decreasing_step | earlier | 0.879 | 9.1 | 19.5 | 3.20 | 2 | 0.63 to 0.49 | 8 |
| `eight` | 1 | completed; last stage no_decreasing_step | earlier | 1.012 | 10.2 | 19.1 | 3.20 | 3 | 0.62 to 0.55 | 21 |
| `eight` | 2 | completed; last stage no_decreasing_step | earlier | 0.922 | 11.3 | 18.2 | 3.20 | 2 | 0.66 to 0.50 | 11 |
| `eight` | 3 | completed; last stage no_decreasing_step | earlier | 0.956 | 13.6 | 19.3 | 3.18 | 3 | 0.65 to 0.52 | 20 |
| `eight` | 4 | completed; last stage maximum_iterations | endpoint | 0.828 | 0.5 | 26.7 | 2.58 | 1 | 0.76 to 0.31 | 9 |
| `eight` | 5 | completed; last stage maximum_iterations | earlier | 0.937 | 9.9 | 17.9 | 3.18 | 3 | 0.64 to 0.56 | 72 |
| `eight` | 6 | completed; last stage no_decreasing_step | start | 0.979 | 18.8 | 16.6 | 2.85 | 3 | 0.63 to 0.63 | 6 |
| `eight` | 7 | completed; last stage maximum_iterations | earlier | 0.942 | 12.4 | 19.6 | 3.19 | 3 | 0.63 to 0.54 | 55 |
| `eight` | 8 | completed; last stage no_decreasing_step | earlier | 0.887 | 10.6 | 17.9 | 3.20 | 2 | 0.65 to 0.49 | 31 |
| `densest` | 1 | completed; last stage maximum_iterations | endpoint | 0.735 | 0.4 | 19.1 | 3.20 | 1 | 0.68 to 0.51 | 7 |
| `densest` | 2 | completed; last stage maximum_iterations | endpoint | 0.732 | 0.4 | 19.1 | 3.20 | 1 | 0.70 to 0.51 | 6 |
| `densest` | 3 | completed; last stage maximum_iterations | endpoint | 0.828 | 0.5 | 26.7 | 2.58 | 1 | 0.73 to 0.31 | 7 |
| `densest` | 4 | completed; last stage maximum_iterations | endpoint | 0.828 | 0.5 | 26.7 | 2.58 | 1 | 0.76 to 0.31 | 9 |
| `densest` | 5 | completed; last stage maximum_iterations | endpoint | 0.829 | 0.5 | 26.7 | 2.58 | 1 | 0.67 to 0.31 | 7 |
| `densest` | 6 | completed; last stage maximum_iterations | endpoint | 0.829 | 0.5 | 26.7 | 2.58 | 1 | 0.76 to 0.31 | 7 |
| `densest` | 7 | completed; last stage maximum_iterations | endpoint | 0.827 | 0.5 | 26.7 | 2.58 | 1 | 0.71 to 0.31 | 7 |
| `densest` | 8 | completed; last stage maximum_iterations | endpoint | 0.735 | 0.5 | 19.1 | 3.20 | 1 | 0.70 to 0.51 | 7 |
| `rod_in_host` | 1 | completed; last stage maximum_iterations | endpoint | 0.312 | 1.9 | 15.8 | 3.20 | 2 | 0.57 to 0.09 | 22 |
| `rod_in_host` | 2 | completed; last stage maximum_iterations | endpoint | 0.325 | 1.9 | 15.8 | 3.20 | 2 | 0.62 to 0.09 | 22 |
| `rod_in_host` | 3 | completed; last stage maximum_iterations | endpoint | 0.326 | 1.9 | 15.8 | 3.20 | 2 | 0.66 to 0.09 | 30 |
| `rod_in_host` | 4 | completed; last stage maximum_iterations | endpoint | 0.326 | 1.9 | 15.8 | 3.20 | 2 | 0.78 to 0.09 | 19 |
| `rod_in_host` | 5 | completed; last stage maximum_iterations | endpoint | 0.325 | 1.9 | 15.8 | 3.20 | 2 | 0.54 to 0.09 | 25 |
| `rod_in_host` | 6 | completed; last stage maximum_iterations | endpoint | 0.325 | 1.9 | 15.8 | 3.20 | 2 | 0.68 to 0.09 | 29 |
| `rod_in_host` | 7 | completed; last stage maximum_iterations | endpoint | 0.326 | 1.9 | 15.8 | 3.20 | 2 | 0.64 to 0.09 | 23 |
| `rod_in_host` | 8 | completed; last stage maximum_iterations | endpoint | 0.319 | 1.9 | 15.8 | 3.20 | 2 | 0.62 to 0.09 | 21 |

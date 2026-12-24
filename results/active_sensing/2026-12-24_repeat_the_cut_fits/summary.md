# The fits that met the series budget, repeated with a larger one

Written by `repeat_cut_fits.py`. It changes no label, no pass-line case and no price.

- Cut fits 22, repeated 22, without a repeat: none.
- Ends of the repeats: 2 invalid end state, 20 fails the check. Passing: none.
- Cut again, still unknown: none.
- Not through the state of the first cut: none.
- Cases whose label differs: none; whose right answer differs: none.

| Fit | End | M | M, twice the resolution | Limit | M at the first cut | Area cm2 | Permittivity | Terms | Seconds | Seconds of the check at twice the resolution | Through the cut |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seed0103_many_0144 | fails the check | 1074.42 | 1074.42 | 101.88 | 11938.6 | 17.85 | 7.92 | 5,339,341 | 994 | 0 | yes |
| seed0103_many_0150 | fails the check | 29000.9 | 28590 | 101.88 | 29000.9 | 2.12 | 27.40 | 4,679,523 | 859 | 299 | yes |
| seed0114_middle_0162 | fails the check | 13139.9 | 13129.7 | 55.76 | 13169.3 | 48.23 | 7.54 | 4,128,441 | 730 | 11 | yes |
| seed0130_middle_0066 | fails the check | 476.083 | 479.108 | 55.76 | 476.084 | 5.26 | 10.85 | 4,279,488 | 743 | 104 | yes |
| seed0143_middle_0178 | fails the check | 8026.94 | 8026.94 | 55.76 | 14795.2 | 28.49 | 9.38 | 11,168,267 | 1877 | 0 | yes |
| seed0155_many_0138 | fails the check | 31979.2 | 31979.1 | 101.88 | 31979.3 | 4.82 | 6.56 | 6,227,318 | 1343 | 755 | yes |
| seed0158_middle_0100 | fails the check | 10077.2 | 10076.2 | 55.76 | 10170.9 | 18.05 | 11.64 | 6,109,621 | 1197 | 12 | yes |
| seed0178_middle_0130 | fails the check | 14935.3 | 14935.3 | 55.76 | 14936.9 | 0.53 | 18.98 | 6,122,353 | 1081 | 1 | yes |
| seed0187_many_0190 | fails the check | 999.181 | 996.346 | 101.88 | 1192.13 | 4.78 | 16.92 | 4,672,450 | 753 | 14 | yes |
| seed0215_many_0007 | fails the check | 20231.1 | 20094.9 | 101.88 | 20231.2 | 3.11 | 54.53 | 4,227,074 | 907 | 357 | yes |
| seed0215_many_0120 | fails the check | 20248.6 | 20112.3 | 101.88 | 20248.7 | 3.11 | 54.56 | 5,063,714 | 1061 | 415 | yes |
| seed0215_many_0176 | fails the check | 20231.9 | 20095.7 | 101.88 | 20231.9 | 3.11 | 54.53 | 4,906,980 | 953 | 412 | yes |
| seed0215_many_0178 | fails the check | 20242 | 20105.7 | 101.88 | 20242 | 3.11 | 54.55 | 5,173,530 | 1037 | 398 | yes |
| seed0231_many_0086 | fails the check | 32796.2 | 32793.9 | 101.88 | 33823.4 | 1.89 | 10.59 | 4,272,260 | 755 | 4 | yes |
| seed0276_many_0060 | invalid end state | 37821.4 |  | 101.88 | 38220 | 0.07 | 11352.84 | 4,330,909 | 819 |  | yes |
| seed0310_many_0081 | fails the check | 1125.34 | 1105.76 | 101.88 | 1124.83 | 7.27 | 10.38 | 6,252,090 | 1094 | 257 | yes |
| seed0310_many_0159 | fails the check | 1126.16 | 1106.54 | 101.88 | 1122.97 | 7.27 | 10.38 | 5,715,010 | 1032 | 168 | yes |
| seed0310_many_0183 | fails the check | 1125.08 | 1105.5 | 101.88 | 1124.7 | 7.27 | 10.38 | 6,356,448 | 1146 | 262 | yes |
| seed0368_many_0037 | fails the check | 30811.1 | 30811.1 | 101.88 | 31172.5 | 0.11 | 56.47 | 6,143,987 | 1051 | 2 | yes |
| seed0392_many_0194 | invalid end state | 31636.2 |  | 101.88 | 31685.3 | 0.02 | 437.73 | 9,178,929 | 1502 |  | yes |
| seed0425_many_0003 | fails the check | 3785.09 | 3762.19 | 101.88 | 3786.84 | 7.72 | 29.61 | 6,739,341 | 1171 | 172 | yes |
| seed0425_many_0120 | fails the check | 3783.41 | 3760.51 | 101.88 | 3785.48 | 7.73 | 29.61 | 8,062,101 | 1297 | 83 | yes |

| Case | Group | On the pass line | Repeats | Label in Part A | Passing | Label with the repeats | Passing | Right answer | Still unknown | The difference rests on a fit cut again |
|---|---|---|---|---|---|---|---|---|---|---|
| 103 many | missed | missed | 2 | missed | 2 | missed | 2 | compute more | none |  |
| 114 middle | middle | no | 1 | middle_and_unique | 60 | middle_and_unique | 60 | compute more | none |  |
| 130 middle | middle | no | 1 | middle_and_unique | 131 | middle_and_unique | 131 | compute more | none |  |
| 143 middle | middle | no | 1 | middle_and_unique | 157 | middle_and_unique | 157 | stop | none |  |
| 155 many | not_valid | no | 1 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |
| 158 middle | middle | no | 1 | middle_and_unique | 20 | middle_and_unique | 20 | stop | none |  |
| 178 middle | middle | no | 1 | middle_and_ambiguous | 117 | middle_and_ambiguous | 117 | measure more | none |  |
| 187 many | missed | missed | 1 | missed | 38 | missed | 38 | compute more | none |  |
| 215 many | missed | no | 4 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |
| 231 many | missed | no | 1 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |
| 276 many | missed | no | 1 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |
| 310 many | missed | missed | 3 | missed | 16 | missed | 16 | compute more | none |  |
| 368 many | missed | no | 1 | failed_with_agreeing_area | 6 | failed_with_agreeing_area | 6 | compute more | none |  |
| 392 many | missed | no | 1 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |
| 425 many | missed | no | 2 | stuck_everywhere | 0 | stuck_everywhere | 0 | compute more | none |  |

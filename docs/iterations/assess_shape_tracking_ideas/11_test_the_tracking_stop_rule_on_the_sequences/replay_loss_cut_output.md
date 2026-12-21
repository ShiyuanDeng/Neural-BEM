# Replay of the 10% loss cut on the saved 07 and 09 traces

Written by [replay_loss_cut.py](replay_loss_cut.py). Rule: from accepted step 4, end the stage when the step cut the loss by less than 0.1 of the previous step's cut; stages 1-3 only.

Tracking fits with a trace: 70; tracked (held or corrected): 52; missed: 12; no usable state: 6.

## Where the rule fires, stage by stage (tracked fits; each stage read from its saved trace)

| Stage | Fits entering | Rule fires | Fires before the last step | Steps in stage, median (max) | Steps saved, median (range) | Units saved, median (range) | Area error at cut %, median (range) | At stage end %, median (range) | Cut minus end, largest points |
|---|---|---|---|---|---|---|---|---|---|
| `full_1_M11` | 52 | 47 | 30 | 5 (16) | 2.5 (1–6) | 171 (57–665) | 2.15 (0.65–6.09) | 2.15 (0.65–6.09) | 0.02 |
| `full_2_M15` | 52 | 21 | 5 | 3 (6) | 1 (1–2) | 57 (57–114) | 1.61 (1.40–1.85) | 1.61 (1.40–1.85) | 0.00 |
| `full_3_M19` | 52 | 6 | 2 | 3 (22) | 5 (1–9) | 361 (209–513) | 5.70 (5.64–5.75) | 5.62 (5.49–5.75) | 0.15 |

Columns from "Steps saved" on count only cuts before the stage's last step. A cut at the last step saves no step. Stages 2 and 3 are read from the saved trace even where stage 1 was cut, so their counts are approximate for those fits; the "first cut" list below is exact.

## The first cut that saves a step, per fit (exact)

- **full_1_M11:** 30 fits.
- **full_2_M15:** 0 fits.
- **full_3_M19:** 1 fits.
- **none in stages 1-3:** 21 fits.

## Hand-over under the new policy (stages 1-3 with the cut) against stages 1-3 without it and the full schedule, tracked fits, medians (range)

Units and area error are exact for fits with no cut before stage 3, approximate otherwise (see the header). Seconds are not replayed.

| Group | Fits | Full schedule: units · area % | Stages 1-3, no cut: units · area % | Stages 1-3 with the cut: units · area % | Exact rows |
|---|---|---|---|---|---|
| clean 5° | 15 | 1826 (1370–2206) · 0.06 (0.00–0.45) | 684 (570–855) · 0.24 (0.06–0.53) | 684 (570–798) · 0.24 (0.06–0.53) | 12 of 15 |
| clean 15° | 16 | 2642 (1807–4734) · 0.25 (0.01–4.14) | 1054 (855–2508) · 0.76 (0.23–5.49) | 798 (741–1995) · 0.76 (0.23–5.64) | 1 of 16 |
| noisy 5° | 12 | 798 (570–1026) · 0.26 (0.08–1.89) | 684 (570–855) · 0.39 (0.08–1.07) | 684 (570–798) · 0.39 (0.08–1.07) | 9 of 12 |
| noisy 15° | 9 | 1197 (1083–4904) · 0.75 (0.47–3.00) | 969 (855–1520) · 1.03 (0.48–5.75) | 798 (741–1197) · 1.03 (0.48–5.75) | 0 of 9 |

Tracked fits whose replayed hand-over is above 5%: 2.
- 07 d0 c_shape frame 4 previous: full schedule 3.00%, replayed 5.75% after 912 units.
- 09 clean asymmetric frame 3 previous: full schedule 4.14%, replayed 5.64% after 1995 units.

## Every tracking fit, stage by stage

Per stage: steps taken / first cut step (– if none) / area error at the cut or the stage end, %. "Exact" says whether the row is exact (no earlier cut).

| Fit | Reading | Full: units · % | `full_1_M11` | `full_2_M15` | `full_3_M19` | New policy: units · % |
|---|---|---|---|---|---|---|
| 07 clean asymmetric 1 previous | corrected | 2149 · 0.02 | 4 / 4 / 0.80 | 4 / 4 / 0.48 | 3 / – / 0.30 | 798 · 0.30 |
| 07 clean asymmetric 2 previous | corrected | 2206 · 0.02 | 5 / 4 / 0.81 | 4 / 4 / 0.51 (approx.) | 3 / – / 0.30 (approx.) | 798 · 0.30 |
| 07 clean asymmetric 3 previous | corrected | 2529 · 0.11 | 9 / 4 / 2.18 | 5 / 4 / 1.40 (approx.) | 3 / – / 0.70 (approx.) | 798 · 0.70 |
| 07 clean asymmetric 4 previous | corrected | 3061 · 0.19 | 9 / 4 / 2.12 | 4 / 4 / 1.39 (approx.) | 3 / – / 0.79 (approx.) | 798 · 0.79 |
| 07 clean asymmetric 5 previous | no usable state | 3061 · nan | 14 / 14 / 46.68 | 5 / – / 46.67 | 0 / – / 46.67 | 1254 · 46.67 |
| 07 clean c_shape 1 previous | corrected | 1598 · 0.00 | 4 / 4 / 0.37 | 3 / – / 0.19 | 3 / – / 0.07 | 741 · 0.07 |
| 07 clean c_shape 2 previous | corrected | 1655 · 0.00 | 4 / 4 / 0.38 | 3 / – / 0.19 | 3 / – / 0.07 | 741 · 0.07 |
| 07 clean c_shape 3 previous | corrected | 1921 · 0.07 | 8 / 5 / 1.49 | 3 / – / 0.57 (approx.) | 2 / – / 0.27 (approx.) | 741 · 0.27 |
| 07 clean c_shape 4 previous | corrected | 3536 · 0.17 | 9 / 5 / 2.09 | 3 / – / 1.37 (approx.) | 3 / – / 1.25 (approx.) | 798 · 1.25 |
| 07 clean c_shape 5 previous | miss | 3592 · 19.97 | 22 / – / 37.84 | 22 / – / 24.16 | 4 / – / 24.14 | 2907 · 24.14 |
| 07 clean hook 1 previous | corrected | 1712 · 0.30 | 4 / 4 / 0.41 | 3 / – / 0.30 | 2 / – / 0.31 | 684 · 0.31 |
| 07 clean hook 2 previous | corrected | 1997 · 0.45 | 4 / 4 / 0.58 | 3 / – / 0.53 | 2 / – / 0.53 | 684 · 0.53 |
| 07 clean hook 3 previous | corrected | 4734 · 1.45 | 7 / 4 / 4.45 | 3 / – / 3.73 (approx.) | 2 / – / 3.72 (approx.) | 1235 · 3.72 |
| 07 clean hook 4 previous | corrected | 3062 · 2.02 | 7 / 4 / 3.12 | 3 / – / 2.97 (approx.) | 3 / – / 2.97 (approx.) | 741 · 2.97 |
| 07 clean hook 5 previous | miss | 1959 · 43.65 | 6 / – / 46.54 | 4 / – / 46.49 | 0 / – / 46.49 | 741 · 46.49 |
| 07 d0 asymmetric 1 previous | corrected | 798 · 0.25 | 4 / 4 / 0.80 | 3 / – / 0.51 | 2 / – / 0.33 | 684 · 0.33 |
| 07 d0 asymmetric 2 previous | corrected | 969 · 0.27 | 5 / 4 / 0.84 | 4 / 4 / 0.56 (approx.) | 3 / – / 0.41 (approx.) | 798 · 0.41 |
| 07 d0 asymmetric 3 previous | corrected | 1368 · 0.47 | 10 / 4 / 2.26 | 5 / 4 / 1.61 (approx.) | 4 / 4 / 1.03 (approx.) | 855 · 1.03 |
| 07 d0 asymmetric 4 previous | corrected | 1197 · 0.72 | 9 / 4 / 2.26 | 4 / 4 / 1.58 (approx.) | 3 / – / 0.91 (approx.) | 798 · 0.91 |
| 07 d0 asymmetric 5 previous | miss | 1711 · 47.72 | 16 / – / 47.62 | 3 / – / 47.84 | 4 / – / 47.82 | 1482 · 47.82 |
| 07 d0 c_shape 1 previous | corrected | 627 · 0.08 | 4 / 4 / 0.37 | 3 / – / 0.19 | 1 / – / 0.08 | 627 · 0.08 |
| 07 d0 c_shape 2 previous | corrected | 627 · 0.12 | 4 / 4 / 0.39 | 3 / – / 0.21 | 1 / – / 0.12 | 627 · 0.12 |
| 07 d0 c_shape 3 previous | corrected | 1197 · 0.75 | 8 / 5 / 1.59 | 3 / – / 0.72 (approx.) | 2 / – / 0.48 (approx.) | 741 · 0.48 |
| 07 d0 c_shape 4 previous | corrected | 4904 · 3.00 | 7 / 5 / 6.09 | 4 / 4 / 5.77 (approx.) | 5 / 4 / 5.75 (approx.) | 912 · 5.75 |
| 07 d0 c_shape 5 previous | no usable state | 2985 · nan | 22 / – / 35.25 | 11 / – / 31.40 | 4 / – / 31.06 | 2280 · 31.06 |
| 07 d0 hook 1 previous | corrected | 798 · 0.71 | 4 / 4 / 0.77 | 3 / – / 0.72 | 2 / – / 0.72 | 684 · 0.72 |
| 07 d0 hook 2 previous | corrected | 1026 · 1.89 | 4 / 4 / 1.09 | 3 / – / 1.07 | 2 / – / 1.07 | 684 · 1.07 |
| 07 d0 hook 3 previous | no usable state | 3213 · nan | 8 / 5 / 8.19 | 5 / 4 / 7.65 (approx.) | 9 / 4 / 7.69 (approx.) | 912 · 7.69 |
| 09 clean asymmetric 1 previous | corrected | 1807 · 0.06 | 6 / 4 / 0.66 | 3 / – / 0.25 (approx.) | 2 / – / 0.21 (approx.) | 684 · 0.21 |
| 09 clean asymmetric 2 forecast | held | 1826 · 0.19 | 4 / 4 / 0.67 | 3 / – / 0.34 | 3 / – / 0.26 | 741 · 0.26 |
| 09 clean asymmetric 2 previous | corrected | 2206 · 0.11 | 6 / 4 / 0.65 | 3 / – / 0.35 (approx.) | 3 / – / 0.25 (approx.) | 741 · 0.25 |
| 09 clean asymmetric 3 forecast | corrected | 2680 · 2.12 | 12 / 8 / 4.27 | 3 / – / 2.63 (approx.) | 4 / – / 2.44 (approx.) | 1786 · 2.44 |
| 09 clean asymmetric 3 previous | corrected | 2851 · 4.14 | 16 / 16 / 11.81 | 3 / – / 9.13 | 22 / 13 / 5.64 | 1995 · 5.64 |
| 09 clean asymmetric 4 forecast | miss | 58 · 23.37 | 0 / – / 23.37 | – | – | 58 · 23.37 |
| 09 clean asymmetric 4 previous | miss | 1712 · 23.38 | 3 / – / 23.34 | 0 / – / 23.34 | 0 / – / 23.34 | 342 · 23.34 |
| 09 clean asymmetric 5 forecast | miss | 58 · 65.74 | 0 / – / 65.74 | – | – | 58 · 65.74 |
| 09 clean asymmetric 5 previous | no usable state | 1085 · nan | 4 / – / 65.40 | 0 / – / 65.40 | 0 / – / 65.40 | 399 · 65.40 |
| 09 clean c_shape 1 previous | corrected | 1484 · 0.00 | 4 / 4 / 0.21 | 3 / – / 0.11 | 2 / – / 0.06 | 684 · 0.06 |
| 09 clean c_shape 2 forecast | held | 1370 · 0.00 | 2 / – / 0.27 | 3 / – / 0.10 | 2 / – / 0.06 | 570 · 0.06 |
| 09 clean c_shape 2 previous | corrected | 1484 · 0.00 | 4 / 4 / 0.28 | 3 / – / 0.10 | 2 / – / 0.06 | 684 · 0.06 |
| 09 clean c_shape 3 forecast | corrected | 1997 · 0.01 | 7 / 4 / 1.90 | 4 / 4 / 0.75 (approx.) | 3 / – / 0.23 (approx.) | 798 · 0.23 |
| 09 clean c_shape 3 previous | corrected | 2225 · 0.01 | 9 / 5 / 2.25 | 4 / 4 / 0.77 (approx.) | 3 / – / 0.23 (approx.) | 855 · 0.23 |
| 09 clean c_shape 4 forecast | held | 2434 · 0.01 | 6 / 4 / 2.46 | 6 / 4 / 1.59 (approx.) | 4 / 4 / 0.73 (approx.) | 855 · 0.73 |
| 09 clean c_shape 4 previous | corrected | 2605 · 0.05 | 8 / 5 / 2.74 | 6 / 4 / 1.65 (approx.) | 4 / 4 / 0.67 (approx.) | 912 · 0.67 |
| 09 clean c_shape 5 forecast | miss | 190 · 32.98 | 2 / – / 32.98 | – | – | 190 · 32.98 |
| 09 clean c_shape 5 previous | miss | 247 · 63.74 | 3 / – / 63.74 | – | – | 247 · 63.74 |
| 09 clean hook 1 previous | corrected | 1921 · 0.21 | 3 / – / 0.55 | 3 / – / 0.24 | 2 / – / 0.20 | 627 · 0.20 |
| 09 clean hook 2 forecast | held | 1921 · 0.20 | 3 / – / 0.57 | 3 / – / 0.27 | 2 / – / 0.24 | 627 · 0.24 |
| 09 clean hook 2 previous | corrected | 1978 · 0.20 | 4 / 4 / 0.57 | 3 / – / 0.27 | 2 / – / 0.24 | 684 · 0.24 |
| 09 clean hook 3 forecast | corrected | 1807 · 0.31 | 5 / 4 / 1.84 | 4 / 4 / 0.59 (approx.) | 3 / – / 0.44 (approx.) | 798 · 0.44 |
| 09 clean hook 3 previous | corrected | 1807 · 0.34 | 5 / 4 / 1.81 | 4 / 4 / 0.57 (approx.) | 3 / – / 0.45 (approx.) | 798 · 0.45 |
| 09 clean hook 4 forecast | held | 2738 · 0.56 | 5 / 4 / 2.39 | 4 / 4 / 1.14 (approx.) | 3 / – / 0.95 (approx.) | 798 · 0.95 |
| 09 clean hook 4 previous | corrected | 2719 · 0.52 | 6 / 4 / 2.65 | 4 / 4 / 1.20 (approx.) | 3 / – / 0.95 (approx.) | 798 · 0.95 |
| 09 clean hook 5 forecast | miss | 2432 · 9.99 | 22 / – / 16.47 | 7 / 4 / 9.99 | 0 / – / 9.99 (approx.) | 1672 · 9.99 |
| 09 clean hook 5 previous | miss | 2128 · 10.39 | 22 / – / 18.98 | 12 / 5 / 10.37 | 0 / – / 10.39 (approx.) | 1729 · 10.39 |
| 09 d0 asymmetric 1 previous | corrected | 969 · 0.18 | 6 / 4 / 0.69 | 3 / – / 0.34 (approx.) | 3 / – / 0.31 (approx.) | 741 · 0.31 |
| 09 d0 asymmetric 2 forecast | held | 855 · 0.25 | 4 / 4 / 0.73 | 3 / – / 0.44 | 3 / – / 0.38 | 741 · 0.38 |
| 09 d0 asymmetric 2 previous | corrected | 969 · 0.24 | 6 / 4 / 0.70 | 3 / – / 0.43 (approx.) | 3 / – / 0.35 (approx.) | 741 · 0.35 |
| 09 d0 asymmetric 3 forecast | corrected | 2280 · 1.48 | 14 / 10 / 2.76 | 5 / 4 / 1.85 (approx.) | 4 / 4 / 1.64 (approx.) | 1197 · 1.64 |
| 09 d0 asymmetric 3 previous | no usable state | 1541 · nan | 13 / – / 12.36 | 0 / – / 12.32 | 0 / – / 12.32 | 912 · 12.32 |
| 09 d0 asymmetric 4 forecast | no usable state | 1085 · nan | 5 / – / 20.26 | 0 / – / 20.24 | 0 / – / 20.24 | 456 · 20.24 |
| 09 d0 hook 1 previous | corrected | 570 · 0.51 | 3 / – / 0.76 | 3 / – / 0.53 | 1 / – / 0.51 | 570 · 0.51 |
| 09 d0 hook 2 forecast | held | 741 · 0.51 | 3 / – / 0.76 | 3 / – / 0.57 | 2 / – / 0.56 | 627 · 0.56 |
| 09 d0 hook 2 previous | corrected | 798 · 0.51 | 4 / 4 / 0.76 | 3 / – / 0.58 | 2 / – / 0.56 | 684 · 0.56 |
| 09 d0 hook 3 forecast | corrected | 1197 · 0.74 | 5 / 4 / 1.91 | 4 / 4 / 0.89 (approx.) | 3 / – / 0.75 (approx.) | 798 · 0.75 |
| 09 d0 hook 3 previous | corrected | 1197 · 0.74 | 5 / 4 / 1.89 | 4 / 4 / 0.90 (approx.) | 3 / – / 0.78 (approx.) | 798 · 0.78 |
| 09 d0 hook 4 forecast | held | 1197 · 0.95 | 5 / 4 / 2.65 | 4 / 4 / 1.54 (approx.) | 3 / – / 1.34 (approx.) | 798 · 1.34 |
| 09 d0 hook 4 previous | corrected | 1083 · 1.12 | 7 / 4 / 2.88 | 4 / 4 / 1.58 (approx.) | 3 / – / 1.32 (approx.) | 798 · 1.32 |
| 09 d0 hook 5 forecast | miss | 3078 · 6.73 | 22 / – / 17.20 | 8 / 7 / 10.06 | 8 / 4 / 8.07 (approx.) | 2052 · 8.07 |
| 09 d0 hook 5 previous | miss | 361 · 33.25 | 5 / – / 33.25 | – | – | 361 · 33.25 |

# Tables for activity 01 (setting B, 5% noise, six noise draws)

Printed by `python -m experiments.fit_space_time_shapes.tabulate --setting B --noise 0.05 --run-date 2026-12-21` from the saved records and `summary.json`. No new solves. Read with [results.md](results.md). Printed again after Codex's [results review](review_results_codex.md): the same numbers, with the time, the empty sides and the one fit without a finite misfit labelled as it asks.

draws [0, 1, 2, 3, 4, 5]; missing [[], [], [], [], [], []]; code errors [[], [], [], [], [], []]

### Boundary error (mean over frames; six-draw mean, lowest to highest draw)

| Method | Error (E1 score) | Without the sampling floor | Facing side | Far side | Misfit/noise | Setting (lam/nit, mu or terms) | Usable draws |
|---|---|---|---|---|---|---|---|
| Normal processing | 0.068 (0.065 to 0.073) | 0.068 (0.065 to 0.072) | 0.058 (0.058 to 0.060) | 0.076 (0.072 to 0.084) | 2.37 (2.25 to 2.53) |  | 6 of 6 |
| Each frame alone, best against the truth | 0.203 (0.202 to 0.204) | 0.203 (0.202 to 0.204) | 0.178 (0.175 to 0.181) | 0.225 (0.215 to 0.228) | 10.53 (1.84 to 53.64) | 1/4 ×5; 0.01/4 ×1 | 6 of 6 |
| Each frame alone, fixed | 0.203 (0.202 to 0.204) | 0.203 (0.202 to 0.204) | 0.177 (0.175 to 0.178) | 0.227 (0.226 to 0.228) | 1.88 (1.76 to 1.97) | 1/4 | 6 of 6 |
| Frame after frame, best against the truth | 0.050 (0.044 to 0.055) | 0.049 (0.044 to 0.055) | 0.037 (0.035 to 0.042) | 0.059 (0.051 to 0.071) | 0.31 (0.23 to 0.41) | 0.1/2 ×3; 0.1/4 ×3 | 6 of 6 |
| Frame after frame, fixed | 0.051 (0.046 to 0.056) | 0.051 (0.046 to 0.056) | 0.038 (0.035 to 0.044) | 0.062 (0.053 to 0.071) | 0.37 (0.32 to 0.42) | 0.1/2 | 6 of 6 |
| Change penalty, best against the truth | 0.028 (0.024 to 0.032) | 0.027 (0.024 to 0.031) | 0.022 (0.019 to 0.025) | 0.033 (0.026 to 0.041) | 0.47 (0.32 to 0.66) | 10000 ×3; 100000 ×3 | 6 of 6 |
| Change penalty, fixed | 0.030 (0.024 to 0.033) | 0.030 (0.024 to 0.033) | 0.024 (0.019 to 0.027) | 0.035 (0.026 to 0.041) | 0.32 (0.28 to 0.36) | 10000 | 6 of 6 |
| Joint table, Legendre | 0.019 (0.014 to 0.023) | 0.018 (0.013 to 0.022) | 0.007 (0.007 to 0.007) | 0.026 (0.019 to 0.032) | 0.87 (0.76 to 0.95) | 3 | 6 of 6 |
| Joint table, cosines | 0.031 (0.023 to 0.035) | 0.030 (0.022 to 0.035) | 0.015 (0.014 to 0.016) | 0.041 (0.029 to 0.048) | 0.98 (0.92 to 1.07) | 4 | 6 of 6 |

### Each draw (E1 score)

| Method | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| Normal processing | 0.0727 | 0.0699 | 0.0668 | 0.0680 | 0.0652 | 0.0656 |
| Each frame alone, best against the truth | 0.2031 (1/4) | 0.2027 (1/4) | 0.2038 (1/4) | 0.2025 (1/4) | 0.2031 (1/4) | 0.2016 (0.01/4) |
| Each frame alone, fixed | 0.2031 (1/4) | 0.2027 (1/4) | 0.2038 (1/4) | 0.2025 (1/4) | 0.2031 (1/4) | 0.2032 (1/4) |
| Frame after frame, best against the truth | 0.0551 (0.1/2) | 0.0508 (0.1/2) | 0.0551 (0.1/4) | 0.0460 (0.1/4) | 0.0444 (0.1/4) | 0.0468 (0.1/2) |
| Frame after frame, fixed | 0.0551 (0.1/2) | 0.0508 (0.1/2) | 0.0564 (0.1/2) | 0.0519 (0.1/2) | 0.0459 (0.1/2) | 0.0468 (0.1/2) |
| Change penalty, best against the truth | 0.0319 (10000) | 0.0276 (100000) | 0.0291 (100000) | 0.0302 (10000) | 0.0257 (100000) | 0.0243 (10000) |
| Change penalty, fixed | 0.0319 (10000) | 0.0295 (10000) | 0.0332 (10000) | 0.0302 (10000) | 0.0318 (10000) | 0.0243 (10000) |
| Joint table, Legendre | 0.0196 (3) | 0.0141 (3) | 0.0215 (3) | 0.0228 (3) | 0.0152 (3) | 0.0182 (3) |
| Joint table, cosines | 0.0353 (4) | 0.0335 (4) | 0.0296 (4) | 0.0350 (4) | 0.0229 (4) | 0.0287 (4) |

### The table: every term count tried (misfit/noise, error; the chosen count in bold)

**Legendre**

| Draw | 2 terms | 3 terms | 4 terms | 5 terms | Chosen | Start error | Rebuilt from its time fit |
|---|---|---|---|---|---|---|---|
| 0 | 4.84, 0.0626 | **0.86, 0.0196** | 0.83, 0.0221 | 0.78, 0.0338 | 3 | 0.0258 | 0.0195 |
| 1 | 4.10, 0.0667 | **0.76, 0.0141** | 0.72, 0.0219 | 0.67, 0.0375 | 3 | 0.0242 | 0.0140 |
| 2 | 3.14, 0.0374 | **0.95, 0.0215** | 0.82, 0.0261 | 0.78, 0.0294 | 3 | 0.0296 | 0.0214 |
| 3 | 3.19, 0.0589 | **0.90, 0.0228** | 0.82, 0.0310 | 0.77, 0.0430 | 3 | 0.0261 | 0.0228 |
| 4 | 5.72, 0.0751 | **0.94, 0.0152** | 0.84, 0.0208 | 0.78, 0.0380 | 3 | 0.0284 | 0.0151 |
| 5 | 2.85, 0.0325 | **0.84, 0.0182** | 0.78, 0.0200 | 0.72, 0.0335 | 3 | 0.0196 | 0.0182 |

**cosines**

| Draw | 2 terms | 3 terms | 4 terms | 5 terms | 6 terms | Chosen | Start error | Rebuilt from its time fit |
|---|---|---|---|---|---|---|---|---|
| 0 | 4.51, 0.0809 | 2.42, 0.0396 | **1.07, 0.0353** | 0.94, 0.0399 | 0.73, 0.0689 | 4 | 0.0304 | 0.0353 |
| 1 | 3.91, 0.0534 | 2.09, 0.0480 | **0.92, 0.0335** | 0.71, 0.0497 | 0.63, 0.0561 | 4 | 0.0266 | 0.0335 |
| 2 | 3.29, 0.0524 | 1.99, 0.0365 | **0.99, 0.0296** | 0.87, 0.0404 | 0.78, 0.0547 | 4 | 0.0315 | 0.0296 |
| 3 | 4.06, 0.0577 | 2.21, 0.0405 | **1.01, 0.0350** | 0.85, 0.0502 | 0.75, 0.0815 | 4 | 0.0287 | 0.0350 |
| 4 | 5.02, 0.0646 | 2.17, 0.0324 | **0.93, 0.0229** | 0.85, 0.0320 | 0.81, 0.0400 | 4 | 0.0301 | 0.0227 |
| 5 | 4.29, 0.0514 | 2.30, 0.0362 | **0.97, 0.0287** | 0.79, 0.0314 | 0.68, 0.0459 | 4 | 0.0228 | 0.0285 |

### Tuning grids (E1 score by draw; best against the truth in bold)

| alone | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| lam0.01_nit2 | 0.2117 | 0.2035 | 0.2038 | 0.2090 | 0.2074 | 0.2044 | 0.2066 |
| lam0.01_nit4 | 0.2087 | 0.2043 | 0.2096 (misfit not finite) | 0.2088 | 0.2056 | **0.2016** | 0.2058 (5 draws) |
| lam0.1_nit2 | 0.2184 | 0.2211 | 0.2226 | 0.2258 | 0.2211 | 0.2253 | 0.2224 |
| lam0.1_nit4 | 0.2069 | 0.2078 | 0.2080 | 0.2091 | 0.2131 | 0.2109 | 0.2093 |
| lam1_nit2 | 0.2077 | 0.2074 | 0.2080 | 0.2072 | 0.2076 | 0.2079 | 0.2076 |
| lam1_nit4 | **0.2031** | **0.2027** | **0.2038** | **0.2025** | **0.2031** | 0.2032 | 0.2031 |
| lam10_nit2 | 0.2194 | 0.2194 | 0.2195 | 0.2193 | 0.2193 | 0.2195 | 0.2194 |
| lam10_nit4 | 0.2148 | 0.2147 | 0.2150 | 0.2146 | 0.2146 | 0.2150 | 0.2148 |

| sweep | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| lam0.01_nit2 | 0.0704 | 0.0828 | 0.0785 | 0.0605 | 0.0567 | 0.0805 | 0.0716 |
| lam0.01_nit4 | 0.0796 | 0.0845 | 0.0839 | 0.0917 | 0.3687 | 0.0890 | 0.1329 |
| lam0.1_nit2 | **0.0551** | **0.0508** | 0.0564 | 0.0519 | 0.0459 | **0.0468** | 0.0511 |
| lam0.1_nit4 | 0.0625 | 0.0535 | **0.0551** | **0.0460** | **0.0444** | 0.0491 | 0.0517 |
| lam1_nit2 | 0.0709 | 0.0701 | 0.0732 | 0.0755 | 0.0692 | 0.0732 | 0.0720 |
| lam1_nit4 | 0.0626 | 0.0626 | 0.0662 | 0.0670 | 0.0595 | 0.0642 | 0.0637 |
| lam10_nit2 | 0.1226 | 0.1220 | 0.1237 | 0.1271 | 0.1210 | 0.1246 | 0.1235 |
| lam10_nit4 | 0.1024 | 0.1011 | 0.1038 | 0.1083 | 0.1003 | 0.1051 | 0.1035 |

| penalty | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| mu100 | 0.0763 | 0.1938 | 0.1790 | 0.0898 | 0.1832 | 0.1914 | 0.1522 |
| mu1000 | 0.0544 | 0.0516 | 0.0611 | 0.0508 | 0.0516 | 0.0402 | 0.0516 |
| mu10000 | **0.0319** | 0.0295 | 0.0332 | **0.0302** | 0.0318 | **0.0243** | 0.0301 |
| mu100000 | 0.0351 | **0.0276** | **0.0291** | 0.0313 | **0.0257** | 0.0281 | 0.0295 |

misfit not finite (a final curve could not be evaluated): draw 2 alone_lam0.01_nit4. Such a fit is left out of its row's mean. The choice against the truth reads errors only, so it did consider it.

### Paired comparisons with the Legendre table (six-draw means; draws in which the table is lower)

| Against | Its mean | Table mean | Ratio | Table lower in |
|---|---|---|---|---|
| Normal processing | 0.0680 | 0.0186 | 0.27 | 6 of 6 |
| Each frame alone, best against the truth | 0.2028 | 0.0186 | 0.09 | 6 of 6 |
| Each frame alone, fixed | 0.2031 | 0.0186 | 0.09 | 6 of 6 |
| Frame after frame, best against the truth | 0.0497 | 0.0186 | 0.37 | 6 of 6 |
| Frame after frame, fixed | 0.0511 | 0.0186 | 0.36 | 6 of 6 |
| Change penalty, best against the truth | 0.0281 | 0.0186 | 0.66 | 6 of 6 |
| Change penalty, fixed | 0.0301 | 0.0186 | 0.62 | 6 of 6 |
| Joint table, cosines | 0.0308 | 0.0186 | 0.60 | 6 of 6 |

### One-way sides (the toy's split: true points to the stored curve only)

| Method | Facing | Far |
|---|---|---|
| Normal processing | 0.057 (0.056 to 0.058) | 0.074 (0.070 to 0.080) |
| Each frame alone, best against the truth | 0.179 (0.177 to 0.180) | 0.237 (0.222 to 0.241) |
| Each frame alone, fixed | 0.179 (0.177 to 0.180) | 0.240 (0.239 to 0.241) |
| Frame after frame, best against the truth | 0.037 (0.035 to 0.041) | 0.061 (0.052 to 0.073) |
| Frame after frame, fixed | 0.038 (0.035 to 0.043) | 0.063 (0.054 to 0.073) |
| Change penalty, best against the truth | 0.022 (0.019 to 0.025) | 0.033 (0.026 to 0.042) |
| Change penalty, fixed | 0.024 (0.019 to 0.026) | 0.036 (0.026 to 0.042) |
| Joint table, Legendre | 0.008 (0.008 to 0.008) | 0.027 (0.020 to 0.034) |
| Joint table, cosines | 0.015 (0.015 to 0.016) | 0.042 (0.029 to 0.049) |

frames with an empty side, over the 9 rows above and all draws: 0
frames with an empty side, over every record (tuning grids and all term counts; frames count from 0): 5: draw 1 alone_lam0.1_nit2 frame 45 (far); draw 2 alone_lam0.1_nit2 frame 45 (far); draw 2 penalty_mu100 frame 47 (facing); draw 3 alone_lam0.1_nit2 frame 45 (far); draw 5 alone_lam0.1_nit2 frame 45 (far)

### Time and solves per task (wall seconds of the task, one thread each; six-draw mean, lowest to highest)

| Task | Seconds | Solves | Refused evaluations |
|---|---|---|---|
| static | 101 (90 to 124) | 205 (192 to 217) | 0 |
| alone_lam0.01_nit2 | 92 (67 to 105) | 206 (205 to 206) | 39 |
| alone_lam0.01_nit4 | 162 (128 to 202) | 384 (382 to 386) | 43 |
| alone_lam0.1_nit2 | 97 (72 to 122) | 213 (212 to 215) | 25 |
| alone_lam0.1_nit4 | 169 (137 to 211) | 398 (398 to 400) | 23 |
| alone_lam1_nit2 | 83 (64 to 113) | 216 (216 to 216) | 0 |
| alone_lam1_nit4 | 146 (117 to 181) | 408 (408 to 408) | 0 |
| alone_lam10_nit2 | 89 (73 to 101) | 216 (216 to 216) | 0 |
| alone_lam10_nit4 | 146 (117 to 183) | 408 (408 to 408) | 0 |
| sweep_lam0.01_nit2 | 134 (113 to 163) | 345 (345 to 345) | 0 |
| sweep_lam0.01_nit4 | 242 (190 to 351) | 633 (633 to 633) | 0 |
| sweep_lam0.1_nit2 | 142 (111 to 170) | 345 (345 to 345) | 0 |
| sweep_lam0.1_nit4 | 260 (156 to 331) | 633 (633 to 633) | 0 |
| sweep_lam1_nit2 | 142 (96 to 189) | 345 (345 to 345) | 0 |
| sweep_lam1_nit4 | 226 (150 to 298) | 633 (633 to 633) | 0 |
| sweep_lam10_nit2 | 111 (90 to 136) | 345 (345 to 345) | 0 |
| sweep_lam10_nit4 | 243 (144 to 315) | 633 (633 to 633) | 0 |
| penalty_mu100 | 2365 (1610 to 3088) | 6130 (4353 to 8311) | 277 |
| penalty_mu1000 | 2372 (1413 to 3041) | 6246 (3801 to 7494) | 107 |
| penalty_mu10000 | 975 (607 to 1131) | 2854 (2662 to 3047) | 10 |
| penalty_mu100000 | 945 (566 to 1308) | 2888 (2760 to 3048) | 0 |
| table_leg_nt2 | 1495 (1159 to 2003) | 4640 (3744 to 5808) | 0 |
| table_leg_nt3 | 670 (298 to 1419) | 1888 (816 to 3840) | 0 |
| table_leg_nt4 | 826 (228 to 2802) | 1960 (864 to 6576) | 0 |
| table_leg_nt5 | 1064 (461 to 1852) | 3736 (1344 to 7248) | 0 |
| table_cos_nt2 | 1647 (848 to 2637) | 4368 (2784 to 6144) | 0 |
| table_cos_nt3 | 768 (395 to 2104) | 2064 (1152 to 4896) | 0 |
| table_cos_nt4 | 1133 (486 to 1373) | 4008 (1152 to 6528) | 0 |
| table_cos_nt5 | 616 (337 to 980) | 1776 (1104 to 2592) | 0 |
| table_cos_nt6 | 1200 (669 to 1677) | 3752 (1824 to 5184) | 0 |

all tasks: 31.10 task wall hours (the sum of the tasks' seconds), 30.84 CPU hours, 317258 solves; per solve 0.353 s of task wall time, 0.350 s of CPU time; refusals by reason: {'curve check: Curve self-intersects.': 437, 'curve check: Node-based solver geometry must be counterclockwise so normals are outward. Reverse the continuous parameterization before discretizing.': 85, 'solver: ValueError: Graf expansion requires every source and receiver outside the coefficient bounding circle of the curve.': 2}
records by status: {'ok': 180}

### Run time per method (task wall seconds; six-draw mean)

| Method | What is counted | Seconds |
|---|---|---|
| Normal processing | the one task | 101 |
| Each frame alone | the fixed setting alone | 146 |
| Each frame alone | the grid of 8, to tune it | 985 |
| Frame after frame | the fixed setting alone | 142 |
| Frame after frame | the grid of 8, to tune it | 1499 |
| Change penalty | the fixed weight alone | 975 |
| Change penalty | the grid of 4, to tune it | 6658 |
| Joint table, Legendre | the selected fit alone | 670 |
| Joint table, Legendre | every term count tried | 4055 |
| Joint table, Legendre | its start (the fixed-penalty solve, counted once) | 975 |
| Joint table, cosines | the selected fit alone | 1133 |
| Joint table, cosines | every term count tried | 5364 |
| Joint table, cosines | its start (the fixed-penalty solve, counted once) | 975 |

### Verdict

```json
{
 "rule": "six-draw mean of the Legendre table <= 0.5 x six-draw mean of static, and <= 0.025; both limits inclusive",
 "draws": [
  0,
  1,
  2,
  3,
  4,
  5
 ],
 "flags": [],
 "table_mean": 0.018563047990236736,
 "static_mean": 0.0680303467373717,
 "ratio": 0.27286422722345666,
 "passed": true
}
```

code heads in the records: ['4a154f2d1', 'b5039908c']; module hashes equal over all records: True; solvers changed in any record: False
misfit limit 1.1

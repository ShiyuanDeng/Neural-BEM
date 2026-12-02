# Activity 33: full tables

Generated from [`summary.json`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/summary.json) and
[`added_after_first_look.json`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/added_after_first_look.json). The report is [results.md](results.md).

- An arm's cell shows **mean image error / mean area error at the truth level**. Lower is better.
- A pair's cell shows the mean of the second arm minus the first, with its 95% paired interval. **Positive favours the first arm.**
- "All rows" is each scene's mean over its rows.
- Every recovery reading is post hoc, except the selector of activity 12 against each control on image error, clean and noisy apart.

## Activity 12, CYLINDER, 24 scenes 

| Arm | clean | 5% noise | all rows |
|---|---|---|---|
| Selector | 0.243 / 0.111 | 0.258 / 0.122 | 0.250 / 0.116 |
| Boundary fit alone | 0.321 / 0.195 | 0.325 / 0.202 | 0.323 / 0.198 |
| April network | 0.333 / 0.181 | 0.340 / 0.186 | 0.337 / 0.183 |
| April network, clipped | 0.333 / 0.181 | 0.340 / 0.186 | 0.337 / 0.183 |
| October network | 0.436 / 0.306 | 0.443 / 0.305 | 0.440 / 0.305 |
| October network, clipped | 0.431 / 0.306 | 0.439 / 0.305 | 0.435 / 0.305 |
| BIM | 0.739 / 0.855 | 0.745 / 0.852 | 0.742 / 0.854 |
| Same rule, no boundary fit (April, BIM) | 0.424 / 0.336 | 0.431 / 0.345 | 0.427 / 0.341 |
| Same rule, no boundary fit (April, BIM, October) | 0.424 / 0.336 | 0.431 / 0.345 | 0.427 / 0.341 |

| Pair (first against second) | Metric | clean | 5% noise | Reading |
|---|---|---|---|---|
| Selector against Boundary fit alone | image | +0.078 [+0.004, +0.168] | +0.067 [+0.004, +0.150] | Selector ahead |
| Selector against Boundary fit alone | area | +0.084 [-0.007, +0.194] | +0.080 [-0.005, +0.188] | not shown |
| Selector against April network | image | +0.091 [+0.026, +0.156] | +0.082 [+0.034, +0.134] | Selector ahead |
| Selector against April network | area | +0.070 [+0.019, +0.129] | +0.064 [+0.016, +0.118] | Selector ahead |
| Selector against April network, clipped | image | +0.091 [+0.026, +0.156] | +0.082 [+0.034, +0.134] | Selector ahead |
| Selector against April network, clipped | area | +0.070 [+0.019, +0.129] | +0.064 [+0.016, +0.118] | Selector ahead |
| Selector against October network | image | +0.193 [+0.112, +0.279] | +0.185 [+0.115, +0.262] | Selector ahead |
| Selector against October network | area | +0.196 [+0.113, +0.288] | +0.183 [+0.103, +0.271] | Selector ahead |
| Selector against October network, clipped | image | +0.189 [+0.108, +0.276] | +0.181 [+0.112, +0.259] | Selector ahead |
| Selector against October network, clipped | area | +0.196 [+0.113, +0.288] | +0.183 [+0.103, +0.271] | Selector ahead |
| Selector against BIM | image | +0.497 [+0.426, +0.565] | +0.487 [+0.430, +0.544] | Selector ahead |
| Selector against BIM | area | +0.744 [+0.684, +0.805] | +0.730 [+0.666, +0.789] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM) | image | +0.181 [+0.113, +0.253] | +0.173 [+0.102, +0.248] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM) | area | +0.225 [+0.123, +0.333] | +0.223 [+0.118, +0.340] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM, October) | image | +0.181 [+0.113, +0.253] | +0.173 [+0.102, +0.248] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM, October) | area | +0.225 [+0.123, +0.333] | +0.223 [+0.118, +0.340] | Selector ahead |

## Activity 16, zeros, 5 scenes: numbers only 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Two-fit rule | 0.831 / 0.920 | 0.841 / 0.916 | 0.417 / 0.226 | 0.433 / 0.245 | 0.631 / 0.577 |
| Solid fit always | 0.888 / 1.000 | 0.891 / 1.000 | 0.417 / 0.226 | 0.433 / 0.245 | 0.657 / 0.618 |
| Nested fit always | 0.819 / 0.903 | 0.818 / 0.869 | 0.482 / 0.339 | 0.479 / 0.287 | 0.649 / 0.599 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Two-fit rule against Solid fit always | image | +0.057 [-0.010, +0.180] | +0.050 [-0.020, +0.169] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule against Solid fit always | area | +0.080 [-0.082, +0.322] | +0.084 [-0.064, +0.317] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |

## Activity 18, zeros, 5 scenes: numbers only 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Two-fit rule, `original` | 0.782 / 0.836 | 0.779 / 0.817 | 0.319 / 0.158 | 0.328 / 0.164 | 0.552 / 0.494 |
| Solid fit always, `original` | 0.852 / 1.032 | 0.854 / 1.028 | 0.319 / 0.158 | 0.328 / 0.164 | 0.588 / 0.595 |
| Nested fit always, `original` | 0.773 / 0.836 | 0.771 / 0.817 | 0.578 / 0.409 | 0.517 / 0.281 | 0.660 / 0.586 |
| Two-fit rule, `moves33` | 0.769 / 0.965 | 0.703 / 0.820 | 0.272 / 0.107 | 0.279 / 0.118 | 0.506 / 0.502 |
| Solid fit always, `moves33` | 0.829 / 1.046 | 0.819 / 1.000 | 0.272 / 0.107 | 0.279 / 0.118 | 0.550 / 0.568 |
| Nested fit always, `moves33` | 0.816 / 0.880 | 0.765 / 0.807 | 0.416 / 0.204 | 0.408 / 0.190 | 0.601 / 0.520 |
| Two-fit rule, `nodes128` | 0.774 / 0.771 | 0.676 / 0.634 | 0.319 / 0.158 | 0.328 / 0.164 | 0.524 / 0.432 |
| Solid fit always, `nodes128` | 0.852 / 1.032 | 0.854 / 1.028 | 0.319 / 0.158 | 0.328 / 0.164 | 0.588 / 0.595 |
| Nested fit always, `nodes128` | 0.778 / 0.840 | 0.701 / 0.707 | 0.544 / 0.371 | 0.399 / 0.191 | 0.605 / 0.527 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Two-fit rule, `original` against Solid fit always, `original` | image | +0.069 [-0.080, +0.219] | +0.075 [-0.089, +0.240] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `original` against Solid fit always, `original` | area | +0.195 [-0.089, +0.468] | +0.210 [-0.068, +0.489] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `moves33` against Solid fit always, `moves33` | image | +0.060 [-0.011, +0.164] | +0.115 [-0.011, +0.259] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `moves33` against Solid fit always, `moves33` | area | +0.081 [-0.176, +0.353] | +0.180 [-0.162, +0.550] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `nodes128` against Solid fit always, `nodes128` | image | +0.078 [-0.064, +0.227] | +0.179 [-0.042, +0.373] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `nodes128` against Solid fit always, `nodes128` | area | +0.260 [+0.053, +0.468] | +0.394 [+0.172, +0.590] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `moves33` against Two-fit rule, `original` | image | +0.013 [-0.115, +0.130] | +0.076 [+0.000, +0.180] | +0.047 [-0.006, +0.105] | +0.049 [-0.003, +0.102] | ring: numbers only; copy: numbers only |
| Two-fit rule, `moves33` against Two-fit rule, `original` | area | -0.128 [-0.291, +0.034] | -0.002 [-0.083, +0.081] | +0.051 [-0.001, +0.109] | +0.045 [-0.002, +0.099] | ring: numbers only; copy: numbers only |
| Two-fit rule, `nodes128` against Two-fit rule, `original` | image | +0.008 [-0.000, +0.025] | +0.103 [+0.000, +0.292] | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | ring: numbers only; copy: numbers only |
| Two-fit rule, `nodes128` against Two-fit rule, `original` | area | +0.065 [+0.000, +0.195] | +0.184 [+0.000, +0.437] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: numbers only; copy: numbers only |

## Activity 19, zeros, 10 scenes 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Two-fit rule, `original` | 0.815 / 0.887 | 0.857 / 0.990 | 0.534 / 0.354 | 0.536 / 0.332 | 0.686 / 0.641 |
| Solid fit always, `original` | 0.879 / 1.034 | 0.883 / 1.033 | 0.534 / 0.354 | 0.536 / 0.332 | 0.708 / 0.688 |
| Nested fit always, `original` | 0.814 / 0.819 | 0.845 / 0.875 | 0.660 / 0.450 | 0.656 / 0.456 | 0.744 / 0.650 |
| Two-fit rule, `nodes128` | 0.779 / 0.876 | 0.836 / 1.011 | 0.534 / 0.354 | 0.536 / 0.332 | 0.671 / 0.643 |
| Solid fit always, `nodes128` | 0.879 / 1.034 | 0.883 / 1.033 | 0.534 / 0.354 | 0.536 / 0.332 | 0.708 / 0.688 |
| Nested fit always, `nodes128` | 0.773 / 0.807 | 0.816 / 0.868 | 0.646 / 0.431 | 0.640 / 0.414 | 0.719 / 0.630 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Two-fit rule, `original` against Solid fit always, `original` | image | +0.064 [+0.011, +0.128] | +0.026 [+0.002, +0.056] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: Two-fit rule, `original` ahead; copy: not shown |
| Two-fit rule, `original` against Solid fit always, `original` | area | +0.147 [-0.007, +0.310] | +0.043 [-0.040, +0.129] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: not shown; copy: not shown |
| Two-fit rule, `nodes128` against Solid fit always, `nodes128` | image | +0.100 [+0.019, +0.211] | +0.047 [-0.001, +0.109] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: not shown; copy: not shown |
| Two-fit rule, `nodes128` against Solid fit always, `nodes128` | area | +0.158 [-0.053, +0.372] | +0.023 [-0.128, +0.181] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: not shown; copy: not shown |
| Two-fit rule, `nodes128` against Two-fit rule, `original` | image | +0.036 [-0.000, +0.091] | +0.021 [-0.005, +0.058] | +0.000 [-0.000, +0.000] | +0.000 [-0.000, +0.000] | ring: not shown; copy: not shown |
| Two-fit rule, `nodes128` against Two-fit rule, `original` | area | +0.011 [-0.126, +0.125] | -0.021 [-0.152, +0.096] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | ring: not shown; copy: not shown |

## Activity 29, zeros, 20 scenes 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Two-fit rule | 0.770 / 0.856 | 0.772 / 0.844 | 0.424 / 0.265 | 0.427 / 0.268 | 0.598 / 0.558 |
| Solid fit always | 0.861 / 0.984 | 0.854 / 0.975 | 0.424 / 0.265 | 0.427 / 0.268 | 0.641 / 0.623 |
| Nested fit always | 0.793 / 0.905 | 0.787 / 0.919 | 0.487 / 0.336 | 0.492 / 0.354 | 0.640 / 0.628 |
| Air-core fit | 0.743 / 0.829 | 0.771 / 0.840 | 0.425 / 0.262 | 0.426 / 0.261 | 0.591 / 0.548 |
| Air-core nested fit always | 0.760 / 0.870 | 0.791 / 0.912 | 0.701 / 0.376 | 0.700 / 0.375 | 0.738 / 0.633 |
| BIM | 0.922 / 1.174 | 0.933 / 1.186 | 0.923 / 1.039 | 0.915 / 1.038 | 0.923 / 1.109 |
| Learned network | 0.267 / 0.239 | 0.276 / 0.244 | 0.321 / 0.154 | 0.329 / 0.154 | 0.298 / 0.198 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Two-fit rule against Learned network | image | -0.504 [-0.585, -0.420] | -0.496 [-0.568, -0.419] | -0.103 [-0.179, -0.030] | -0.098 [-0.170, -0.030] | ring: Learned network ahead; copy: Learned network ahead |
| Two-fit rule against Learned network | area | -0.617 [-0.744, -0.485] | -0.601 [-0.714, -0.482] | -0.111 [-0.206, -0.031] | -0.114 [-0.205, -0.037] | ring: Learned network ahead; copy: Learned network ahead |
| Air-core fit against Learned network | image | -0.476 [-0.554, -0.398] | -0.495 [-0.564, -0.425] | -0.104 [-0.181, -0.031] | -0.097 [-0.166, -0.030] | ring: Learned network ahead; copy: Learned network ahead |
| Air-core fit against Learned network | area | -0.590 [-0.732, -0.454] | -0.597 [-0.701, -0.483] | -0.108 [-0.202, -0.030] | -0.106 [-0.195, -0.033] | ring: Learned network ahead; copy: Learned network ahead |
| Two-fit rule against BIM | image | +0.152 [+0.069, +0.245] | +0.161 [+0.075, +0.258] | +0.499 [+0.430, +0.563] | +0.487 [+0.418, +0.553] | ring: Two-fit rule ahead; copy: Two-fit rule ahead |
| Two-fit rule against BIM | area | +0.318 [+0.179, +0.469] | +0.342 [+0.196, +0.503] | +0.774 [+0.675, +0.865] | +0.769 [+0.671, +0.863] | ring: Two-fit rule ahead; copy: Two-fit rule ahead |
| Air-core fit against BIM | image | +0.179 [+0.093, +0.271] | +0.162 [+0.087, +0.246] | +0.498 [+0.429, +0.562] | +0.488 [+0.422, +0.553] | ring: Air-core fit ahead; copy: Air-core fit ahead |
| Air-core fit against BIM | area | +0.345 [+0.168, +0.525] | +0.346 [+0.206, +0.498] | +0.777 [+0.677, +0.867] | +0.777 [+0.680, +0.867] | ring: Air-core fit ahead; copy: Air-core fit ahead |
| Air-core fit against Two-fit rule | image | +0.028 [-0.061, +0.116] | +0.001 [-0.079, +0.072] | -0.001 [-0.004, +0.000] | +0.001 [-0.005, +0.008] | ring: not shown; copy: not shown |
| Air-core fit against Two-fit rule | area | +0.027 [-0.098, +0.150] | +0.004 [-0.075, +0.080] | +0.003 [+0.000, +0.008] | +0.007 [+0.000, +0.021] | ring: not shown; copy: not shown |
| Learned network against BIM | image | +0.655 [+0.578, +0.724] | +0.657 [+0.586, +0.720] | +0.602 [+0.562, +0.640] | +0.586 [+0.541, +0.627] | ring: Learned network ahead; copy: Learned network ahead |
| Learned network against BIM | area | +0.935 [+0.810, +1.041] | +0.942 [+0.831, +1.043] | +0.885 [+0.837, +0.930] | +0.883 [+0.826, +0.937] | ring: Learned network ahead; copy: Learned network ahead |

## Activity 32, zeros, 38 scenes 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Two-fit rule | 0.808 / 0.964 | 0.832 / 1.001 | 0.463 / 0.281 | 0.457 / 0.273 | 0.640 / 0.630 |
| Solid fit always | 0.844 / 1.074 | 0.843 / 1.075 | 0.463 / 0.281 | 0.457 / 0.273 | 0.652 / 0.676 |
| Nested fit always | 0.813 / 0.945 | 0.834 / 0.951 | 0.587 / 0.398 | 0.591 / 0.400 | 0.706 / 0.673 |
| Network alone | 0.250 / 0.217 | 0.258 / 0.223 | 0.341 / 0.181 | 0.353 / 0.191 | 0.300 / 0.203 |
| Network, interpolated input | 0.250 / 0.217 | 0.268 / 0.232 | 0.341 / 0.181 | 0.361 / 0.200 | 0.305 / 0.208 |
| Checked network, held-out | 0.250 / 0.217 | 0.268 / 0.232 | 0.322 / 0.149 | 0.342 / 0.167 | 0.296 / 0.191 |
| Checked network, replay | 0.250 / 0.217 | 0.258 / 0.223 | 0.322 / 0.148 | 0.336 / 0.160 | 0.291 / 0.187 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Checked network, held-out against Network alone | image | +0.000 [-0.000, +0.000] | -0.011 [-0.020, -0.002] | +0.018 [+0.013, +0.025] | +0.011 [+0.002, +0.021] | ring: not shown; copy: Checked Network alone, held-out ahead |
| Checked network, held-out against Network alone | area | -0.000 [-0.001, +0.000] | -0.010 [-0.020, -0.000] | +0.032 [+0.023, +0.041] | +0.025 [+0.013, +0.037] | ring: not shown; copy: Checked Network alone, held-out ahead |
| Checked network, held-out against Network, interpolated input | image | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.018 [+0.013, +0.025] | +0.019 [+0.013, +0.026] | ring: not shown; copy: Checked network, held-out ahead |
| Checked network, held-out against Network, interpolated input | area | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.032 [+0.023, +0.041] | +0.033 [+0.023, +0.044] | ring: not shown; copy: Checked network, held-out ahead |
| Checked network, replay against Network alone | image | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.019 [+0.013, +0.025] | +0.017 [+0.013, +0.023] | ring: not shown; copy: Checked Network alone, replay ahead |
| Checked network, replay against Network alone | area | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.032 [+0.024, +0.042] | +0.031 [+0.023, +0.040] | ring: not shown; copy: Checked Network alone, replay ahead |
| Network, interpolated input against Network alone | image | +0.000 [-0.000, +0.000] | -0.011 [-0.020, -0.002] | -0.000 [-0.000, +0.000] | -0.007 [-0.015, -0.001] | ring: not shown; copy: not shown |
| Network, interpolated input against Network alone | area | -0.000 [-0.001, +0.000] | -0.010 [-0.020, -0.000] | -0.000 [-0.000, +0.000] | -0.009 [-0.018, -0.000] | ring: not shown; copy: not shown |
| Two-fit rule against Network alone | image | -0.558 [-0.595, -0.519] | -0.574 [-0.610, -0.539] | -0.122 [-0.168, -0.078] | -0.103 [-0.146, -0.063] | ring: Network alone ahead; copy: Network alone ahead |
| Two-fit rule against Network alone | area | -0.747 [-0.824, -0.672] | -0.778 [-0.852, -0.707] | -0.100 [-0.154, -0.053] | -0.082 [-0.131, -0.039] | ring: Network alone ahead; copy: Network alone ahead |

## Activity 32, sixes and nines, 44 scenes 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Network alone | 0.260 / 0.228 | 0.273 / 0.243 | 0.345 / 0.239 | 0.353 / 0.246 | 0.308 / 0.239 |
| Network, interpolated input | 0.260 / 0.229 | 0.288 / 0.256 | 0.345 / 0.239 | 0.367 / 0.263 | 0.315 / 0.247 |
| Checked network, held-out | 0.260 / 0.229 | 0.288 / 0.256 | 0.325 / 0.209 | 0.347 / 0.230 | 0.305 / 0.231 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Checked network, held-out against Network alone | image | +0.000 [-0.000, +0.000] | -0.016 [-0.024, -0.008] | +0.020 [+0.012, +0.029] | +0.007 [-0.004, +0.018] | ring: not shown; copy: not shown |
| Checked network, held-out against Network alone | area | -0.000 [-0.001, +0.000] | -0.013 [-0.022, -0.004] | +0.030 [+0.019, +0.041] | +0.016 [+0.002, +0.031] | ring: not shown; copy: Checked Network alone, held-out ahead |
| Checked network, held-out against Network, interpolated input | image | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.020 [+0.012, +0.029] | +0.020 [+0.013, +0.029] | ring: not shown; copy: Checked network, held-out ahead |
| Checked network, held-out against Network, interpolated input | area | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.030 [+0.020, +0.042] | +0.033 [+0.022, +0.045] | ring: not shown; copy: Checked network, held-out ahead |
| Network, interpolated input against Network alone | image | +0.000 [-0.000, +0.000] | -0.016 [-0.024, -0.008] | +0.000 [-0.000, +0.000] | -0.014 [-0.020, -0.007] | ring: not shown; copy: not shown |
| Network, interpolated input against Network alone | area | -0.000 [-0.001, +0.000] | -0.013 [-0.022, -0.004] | -0.000 [-0.001, +0.000] | -0.017 [-0.027, -0.007] | ring: not shown; copy: not shown |

## Activity 12: the two sensitivity readings of the area error

| Arm | own half peak: clean | noisy | every cylinder: clean | noisy |
|---|---|---|---|---|
| Selector | 0.118 | 0.138 | 0.143 | 0.140 |
| Boundary fit alone | 0.195 | 0.202 | 0.234 | 0.223 |
| April network | 0.235 | 0.232 | 0.224 | 0.233 |
| April network, clipped | 0.226 | 0.223 | 0.224 | 0.233 |
| October network | 0.371 | 0.345 | 0.383 | 0.382 |
| October network, clipped | 0.330 | 0.329 | 0.383 | 0.382 |
| BIM | 0.614 | 0.638 | 1.024 | 1.041 |
| Same rule, no boundary fit (April, BIM) | 0.348 | 0.360 | 0.407 | 0.419 |
| Same rule, no boundary fit (April, BIM, October) | 0.348 | 0.360 | 0.407 | 0.419 |

| Pair (first against second) | Metric | clean | 5% noise | Reading |
|---|---|---|---|---|
| Selector against Boundary fit alone | area, own half peak | +0.077 [-0.010, +0.187] | +0.064 [-0.010, +0.156] | not shown |
| Selector against Boundary fit alone | area, every cylinder | +0.092 [-0.002, +0.203] | +0.083 [-0.003, +0.191] | not shown |
| Selector against April network | area, own half peak | +0.117 [+0.047, +0.197] | +0.094 [+0.030, +0.171] | Selector ahead |
| Selector against April network | area, every cylinder | +0.081 [+0.031, +0.136] | +0.093 [+0.050, +0.141] | Selector ahead |
| Selector against April network, clipped | area, own half peak | +0.108 [+0.043, +0.186] | +0.085 [+0.021, +0.164] | Selector ahead |
| Selector against April network, clipped | area, every cylinder | +0.081 [+0.031, +0.136] | +0.093 [+0.050, +0.141] | Selector ahead |
| Selector against October network | area, own half peak | +0.253 [+0.151, +0.363] | +0.206 [+0.109, +0.311] | Selector ahead |
| Selector against October network | area, every cylinder | +0.241 [+0.142, +0.350] | +0.242 [+0.148, +0.347] | Selector ahead |
| Selector against October network, clipped | area, own half peak | +0.212 [+0.123, +0.312] | +0.191 [+0.098, +0.293] | Selector ahead |
| Selector against October network, clipped | area, every cylinder | +0.241 [+0.142, +0.350] | +0.242 [+0.148, +0.347] | Selector ahead |
| Selector against BIM | area, own half peak | +0.496 [+0.418, +0.570] | +0.499 [+0.424, +0.570] | Selector ahead |
| Selector against BIM | area, every cylinder | +0.881 [+0.672, +1.158] | +0.902 [+0.695, +1.174] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM) | area, own half peak | +0.231 [+0.127, +0.341] | +0.222 [+0.119, +0.333] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM) | area, every cylinder | +0.265 [+0.148, +0.389] | +0.279 [+0.147, +0.424] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM, October) | area, own half peak | +0.231 [+0.127, +0.341] | +0.222 [+0.119, +0.333] | Selector ahead |
| Selector against Same rule, no boundary fit (April, BIM, October) | area, every cylinder | +0.265 [+0.148, +0.389] | +0.279 [+0.147, +0.424] | Selector ahead |

## Activities 29 and 32: area error at each map's own half peak

In order: activity 29; activity 32, zeros; activity 32, sixes and nines.

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy |
|---|---|---|---|---|
| Two-fit rule | 1.171 | 1.298 | 0.275 | 0.279 |
| Solid fit always | 1.944 | 1.986 | 0.275 | 0.279 |
| Nested fit always | 1.036 | 1.052 | 0.327 | 0.333 |
| Air-core fit | 1.077 | 1.142 | 0.273 | 0.272 |
| Air-core nested fit always | 1.025 | 1.067 | 0.376 | 0.375 |
| BIM | 1.282 | 1.274 | 1.056 | 1.043 |
| Learned network | 0.246 | 0.255 | 0.165 | 0.165 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Two-fit rule against Learned network | area, own half peak | -0.925 [-1.179, -0.680] | -1.043 [-1.342, -0.756] | -0.111 [-0.223, -0.020] | -0.114 [-0.224, -0.025] | ring: Learned network ahead; copy: Learned network ahead |
| Air-core fit against Learned network | area, own half peak | -0.831 [-1.060, -0.613] | -0.887 [-1.129, -0.662] | -0.108 [-0.221, -0.019] | -0.106 [-0.215, -0.022] | ring: Learned network ahead; copy: Learned network ahead |
| Two-fit rule against BIM | area, own half peak | +0.110 [-0.160, +0.363] | -0.024 [-0.350, +0.293] | +0.780 [+0.689, +0.866] | +0.764 [+0.667, +0.853] | ring: not shown; copy: Two-fit rule ahead |
| Air-core fit against BIM | area, own half peak | +0.205 [-0.023, +0.425] | +0.132 [-0.114, +0.356] | +0.783 [+0.691, +0.868] | +0.771 [+0.675, +0.858] | ring: not shown; copy: Air-core fit ahead |
| Air-core fit against Two-fit rule | area, own half peak | +0.095 [-0.076, +0.280] | +0.156 [-0.078, +0.411] | +0.003 [+0.000, +0.008] | +0.007 [+0.000, +0.021] | ring: not shown; copy: not shown |
| Learned network against BIM | area, own half peak | +1.036 [+0.973, +1.099] | +1.019 [+0.956, +1.082] | +0.891 [+0.840, +0.941] | +0.877 [+0.823, +0.929] | ring: Learned network ahead; copy: Learned network ahead |

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy |
|---|---|---|---|---|
| Two-fit rule | 1.326 | 1.346 | 0.281 | 0.273 |
| Solid fit always | 1.693 | 1.689 | 0.281 | 0.273 |
| Nested fit always | 1.054 | 1.052 | 0.356 | 0.363 |
| Network alone | 0.220 | 0.228 | 0.192 | 0.203 |
| Network, interpolated input | 0.219 | 0.236 | 0.192 | 0.213 |
| Checked network, held-out | 0.219 | 0.236 | 0.155 | 0.173 |
| Checked network, replay | 0.220 | 0.228 | 0.154 | 0.165 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Checked network, held-out against Network alone | area, own half peak | +0.000 [-0.000, +0.000] | -0.007 [-0.018, +0.002] | +0.037 [+0.027, +0.047] | +0.030 [+0.017, +0.044] | ring: not shown; copy: Checked Network alone, held-out ahead |
| Checked network, held-out against Network, interpolated input | area, own half peak | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.036 [+0.027, +0.047] | +0.040 [+0.028, +0.053] | ring: not shown; copy: Checked network, held-out ahead |
| Checked network, replay against Network alone | area, own half peak | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.038 [+0.028, +0.048] | +0.038 [+0.028, +0.049] | ring: not shown; copy: Checked Network alone, replay ahead |
| Network, interpolated input against Network alone | area, own half peak | +0.000 [-0.000, +0.000] | -0.007 [-0.018, +0.002] | +0.000 [-0.000, +0.000] | -0.010 [-0.019, -0.001] | ring: not shown; copy: not shown |
| Two-fit rule against Network alone | area, own half peak | -1.106 [-1.287, -0.935] | -1.117 [-1.291, -0.950] | -0.089 [-0.145, -0.041] | -0.070 [-0.121, -0.026] | ring: Network alone ahead; copy: Network alone ahead |

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy |
|---|---|---|---|---|
| Network alone | 0.233 | 0.246 | 0.248 | 0.254 |
| Network, interpolated input | 0.233 | 0.260 | 0.247 | 0.272 |
| Checked network, held-out | 0.233 | 0.260 | 0.215 | 0.236 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy | Reading |
|---|---|---|---|---|---|---|
| Checked network, held-out against Network alone | area, own half peak | -0.000 [-0.001, +0.001] | -0.013 [-0.022, -0.005] | +0.033 [+0.022, +0.045] | +0.018 [+0.003, +0.033] | ring: not shown; copy: Checked Network alone, held-out ahead |
| Checked network, held-out against Network, interpolated input | area, own half peak | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.032 [+0.021, +0.044] | +0.035 [+0.024, +0.048] | ring: not shown; copy: Checked network, held-out ahead |
| Network, interpolated input against Network alone | area, own half peak | -0.000 [-0.001, +0.001] | -0.013 [-0.022, -0.005] | +0.000 [+0.000, +0.001] | -0.018 [-0.027, -0.009] | ring: not shown; copy: not shown |

## Added after the first look: the boundary fit alone on CYLINDER

Not in the plan. Numbers only, no reading.

| Pair (first against second) | Metric | clean | 5% noise |
|---|---|---|---|
| Boundary fit alone against April network | image | +0.013 [-0.105, +0.120] | +0.015 [-0.089, +0.105] |
| Boundary fit alone against April network | area | -0.014 [-0.144, +0.099] | -0.016 [-0.143, +0.090] |
| Boundary fit alone against April network | area, own half peak | +0.040 [-0.101, +0.167] | +0.030 [-0.084, +0.139] |
| Boundary fit alone against April network | area, every cylinder | -0.010 [-0.144, +0.103] | +0.010 [-0.119, +0.116] |
| Boundary fit alone against October network | image | +0.115 [-0.009, +0.235] | +0.118 [-0.000, +0.228] |
| Boundary fit alone against October network | area | +0.112 [-0.036, +0.248] | +0.103 [-0.036, +0.233] |
| Boundary fit alone against October network | area, own half peak | +0.176 [+0.062, +0.292] | +0.143 [+0.004, +0.276] |
| Boundary fit alone against October network | area, every cylinder | +0.149 [-0.010, +0.302] | +0.159 [-0.001, +0.308] |
| Boundary fit alone against BIM | image | +0.419 [+0.293, +0.532] | +0.420 [+0.311, +0.515] |
| Boundary fit alone against BIM | area | +0.661 [+0.518, +0.782] | +0.650 [+0.527, +0.755] |
| Boundary fit alone against BIM | area, own half peak | +0.419 [+0.313, +0.514] | +0.436 [+0.324, +0.531] |
| Boundary fit alone against BIM | area, every cylinder | +0.790 [+0.542, +1.087] | +0.818 [+0.566, +1.115] |

## Activity 32, sixes and nines, by digit: numbers only

**Sixes, 10 scenes.** 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Network alone | 0.284 / 0.255 | 0.292 / 0.260 | 0.345 / 0.241 | 0.354 / 0.253 | 0.319 / 0.252 |
| Network, interpolated input | 0.284 / 0.255 | 0.301 / 0.270 | 0.345 / 0.242 | 0.367 / 0.267 | 0.324 / 0.259 |
| Checked network, held-out | 0.284 / 0.255 | 0.301 / 0.270 | 0.320 / 0.205 | 0.344 / 0.232 | 0.312 / 0.241 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy |
|---|---|---|---|---|---|
| Checked network, held-out against Network alone | image | -0.000 [-0.000, +0.000] | -0.008 [-0.024, +0.009] | +0.025 [+0.007, +0.045] | +0.011 [-0.011, +0.032] |
| Checked network, held-out against Network alone | area | -0.001 [-0.001, +0.000] | -0.010 [-0.025, +0.006] | +0.036 [+0.011, +0.065] | +0.022 [-0.006, +0.048] |
| Checked network, held-out against Network, interpolated input | image | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.025 [+0.007, +0.045] | +0.023 [+0.008, +0.041] |
| Checked network, held-out against Network, interpolated input | area | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.037 [+0.012, +0.065] | +0.036 [+0.013, +0.064] |
| Network, interpolated input against Network alone | image | -0.000 [-0.000, +0.000] | -0.008 [-0.024, +0.009] | +0.000 [-0.000, +0.000] | -0.012 [-0.027, +0.001] |
| Network, interpolated input against Network alone | area | -0.001 [-0.001, +0.000] | -0.010 [-0.025, +0.006] | -0.001 [-0.001, +0.000] | -0.014 [-0.030, +0.002] |

**Nines, 34 scenes.** 

| Arm | rings, clean | rings, noisy | copies, clean | copies, noisy | all rows |
|---|---|---|---|---|---|
| Network alone | 0.253 / 0.220 | 0.267 / 0.238 | 0.345 / 0.238 | 0.353 / 0.244 | 0.304 / 0.235 |
| Network, interpolated input | 0.252 / 0.221 | 0.285 / 0.251 | 0.345 / 0.239 | 0.367 / 0.261 | 0.312 / 0.243 |
| Checked network, held-out | 0.252 / 0.221 | 0.285 / 0.251 | 0.326 / 0.210 | 0.347 / 0.229 | 0.303 / 0.228 |

| Pair (first against second) | Metric | rings, clean | rings, noisy | copies, clean | copies, noisy |
|---|---|---|---|---|---|
| Checked network, held-out against Network alone | image | +0.000 [+0.000, +0.000] | -0.018 [-0.028, -0.009] | +0.018 [+0.010, +0.028] | +0.006 [-0.007, +0.019] |
| Checked network, held-out against Network alone | area | -0.000 [-0.001, +0.000] | -0.014 [-0.024, -0.004] | +0.028 [+0.017, +0.040] | +0.015 [-0.003, +0.033] |
| Checked network, held-out against Network, interpolated input | image | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.018 [+0.010, +0.028] | +0.020 [+0.011, +0.029] |
| Checked network, held-out against Network, interpolated input | area | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.028 [+0.017, +0.040] | +0.032 [+0.020, +0.045] |
| Network, interpolated input against Network alone | image | +0.000 [+0.000, +0.000] | -0.018 [-0.028, -0.009] | -0.000 [-0.000, +0.000] | -0.014 [-0.022, -0.006] |
| Network, interpolated input against Network alone | area | -0.000 [-0.001, +0.000] | -0.014 [-0.024, -0.004] | -0.000 [-0.001, +0.000] | -0.017 [-0.029, -0.006] |


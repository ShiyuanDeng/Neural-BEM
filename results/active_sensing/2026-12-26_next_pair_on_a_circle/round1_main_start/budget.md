Run `round1_main_start`, arm `fixed:close`, 64 shapes, counts 2 to 4.

| pairs | 2 | 3 | 4 |
|---|---|---|---|
| mean area error | 0.290 | 0.121 | 0.107 |
| median area error | 0.222 | 0.089 | 0.083 |
| mean image error | 0.517 | 0.330 | 0.306 |
| median predicted area error | 0.306 | 0.134 | 0.092 |

| best layout of each count | 0.290 | 0.138 | 0.098 | (counts 2 to 4, mean area error)

### Lines set on these 64 shapes for a mean of [2.5, 3.0, 3.5] pairs

| line | mean pairs | area error: rule | same count | difference [95%] | best layout | difference [95%] | image error: rule | same count | difference [95%] | best layout | difference [95%] | below 0.10: rule, same | at the last count |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.548 | 2.50 | 0.201 | 0.205 | -0.004 [-0.037, +0.029] | 0.214 | -0.013 [-0.049, +0.023] | 0.412 | 0.424 | -0.012 [-0.049, +0.023] | 0.433 | -0.021 [-0.062, +0.017] | 0.27, 0.28 | 0.14 |
| 0.208 | 3.00 | 0.151 | 0.121 | +0.030 [+0.005, +0.058] | 0.138 | +0.012 [-0.019, +0.045] | 0.367 | 0.330 | +0.037 [+0.009, +0.065] | 0.349 | +0.018 [-0.018, +0.055] | 0.41, 0.55 | 0.38 |
| 0.080 | 3.50 | 0.123 | 0.114 | +0.009 [-0.005, +0.030] | 0.118 | +0.005 [-0.015, +0.029] | 0.330 | 0.318 | +0.012 [-0.005, +0.032] | 0.324 | +0.006 [-0.025, +0.036] | 0.58, 0.58 | 0.64 |

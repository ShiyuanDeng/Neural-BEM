64 shapes, start ((0, 2), (24, 26)), each candidate scored by its mean over 6 noise draws of the added pair.
Area error: the fixed pair (48, 50) 0.131; an average candidate 0.160; the best pair of the shape, named on half of the draws and scored on the others, 0.115 (named and scored on all: 0.086).

| Rule | shapes with a pick | area error at its pick | less the fixed pair [95%] | image error at its pick | less the fixed pair [95%] | share of candidates better than its pick | rank correlation of its scores with the table [95%] | the same with the shape's own part only [95%] |
|---|---|---|---|---|---|---|---|---|
| `information` | 64 | 0.136 | +0.005 [-0.006, +0.017] | 0.354 | +0.007 [-0.008, +0.025] | 0.28 | +0.50 [+0.45, +0.54] | +0.18 [+0.11, +0.24] |
| `outline_information` | 64 | 0.135 | +0.004 [-0.006, +0.015] | 0.350 | +0.003 [-0.018, +0.025] | 0.30 | +0.43 [+0.38, +0.49] | +0.13 [+0.06, +0.20] |
| `area_information` | 64 | 0.137 | +0.006 [-0.004, +0.016] | 0.359 | +0.012 [-0.002, +0.027] | 0.38 | +0.32 [+0.26, +0.38] | +0.11 [+0.05, +0.18] |
| `information@valley` | 64 | 0.134 | +0.003 [-0.008, +0.015] | 0.351 | +0.005 [-0.011, +0.022] | 0.29 | +0.50 [+0.45, +0.55] | +0.18 [+0.11, +0.25] |
| `outline_information@valley` | 64 | 0.135 | +0.004 [-0.005, +0.014] | 0.349 | +0.003 [-0.013, +0.021] | 0.29 | +0.47 [+0.41, +0.52] | +0.15 [+0.08, +0.22] |
| `profiled@valley` | 64 | 0.138 | +0.007 [-0.007, +0.021] | 0.351 | +0.004 [-0.018, +0.024] | 0.38 | +0.26 [+0.20, +0.32] | +0.13 [+0.06, +0.19] |
| `held@valley` | 64 | 0.141 | +0.010 [-0.001, +0.022] | 0.361 | +0.014 [-0.007, +0.037] | 0.36 | +0.29 [+0.23, +0.35] | +0.10 [+0.04, +0.16] |
| `raw@valley` | 64 | 0.129 | -0.002 [-0.012, +0.007] | 0.345 | -0.001 [-0.019, +0.016] | 0.27 | +0.39 [+0.34, +0.45] | +0.16 [+0.10, +0.23] |
| `mixture@valley` | 64 | 0.134 | +0.003 [-0.008, +0.015] | 0.350 | +0.003 [-0.013, +0.021] | 0.29 | +0.50 [+0.45, +0.55] | +0.18 [+0.11, +0.25] |
| `profiled@image` | 3 | 0.264 | +0.048 [-0.011, +0.125] | 0.536 | +0.090 [-0.022, +0.256] | 0.41 | +0.25 [-0.24, +0.58] | +0.09 [-0.44, +0.40] |
| `raw@image` | 3 | 0.274 | +0.057 [-0.011, +0.150] | 0.554 | +0.108 [-0.022, +0.301] | 0.46 | +0.44 [-0.08, +0.74] | +0.30 [-0.23, +0.61] |
| `aimed` | 64 | 0.157 | +0.026 [+0.008, +0.049] | 0.392 | +0.046 [+0.014, +0.087] | 0.41 | +0.15 [+0.09, +0.21] | +0.15 [+0.08, +0.21] |
| `oracle` | 64 | 0.122 | -0.009 [-0.020, +0.002] | 0.331 | -0.016 [-0.036, +0.002] | 0.22 | +0.50 [+0.45, +0.55] | +0.22 [+0.15, +0.28] |

The shape's own part: the logarithm of a candidate's mean area error for the shape, less its mean over the other shapes (investigator-fits' split). The mean ranking of the other shapes alone has a rank correlation of +0.41 [+0.36, +0.45] with a shape's table.

Runs confirm_a, confirm_b, confirm_a_swapped, confirm_b_swapped: 512 shapes (seeds 1000 to 1511), arms layout:free, information@valley, given:swapped, random.

## Primary

The rule less the fixed layouts, mean area error over n = 4 to 6: **-0.0094 [-0.0144, -0.0046]**.
Bands fixed beforehand: wholly below zero = more precise; wholly inside -0.01 to +0.01 = as good for practice. Reading: **the rule is more precise**.

## Second read-outs

- Image error, the rule less the fixed layouts: -0.0149 [-0.0228, -0.0064].
- With the answer from the bank starts only: -0.0086 [-0.0190, +0.0016].
- Share of shapes where the rule is better: 0.658; level: 0.000. Median of the paired differences: -0.0059.
- The fixed layouts less random pairs: -0.0155 [-0.0208, -0.0103]; image error -0.0277 [-0.0368, -0.0195].
- The rule less random pairs: -0.0249 [-0.0306, -0.0195].
- The rule less another shape's picks of the same rule: -0.0132 [-0.0189, -0.0074]; better in 0.684 of the shapes. Another shape's picks less the fixed layouts: +0.0038 [-0.0015, +0.0092].

| Arm | n=3 | n=4 | n=5 | n=6 | mean over n = 4 to 6 | median over shapes |
|---|---|---|---|---|---|---|
| fixed layout of each count (`layout:free`) | 0.145 / 0.096 / 0.52 | 0.125 / 0.077 / 0.60 | 0.097 / 0.063 / 0.69 | 0.088 / 0.055 / 0.73 | 0.1036 | 0.0679 |
| the rule (`information@valley`) | 0.145 / 0.096 / 0.52 | 0.112 / 0.069 / 0.64 | 0.089 / 0.056 / 0.72 | 0.082 / 0.048 / 0.75 | 0.0942 | 0.0585 |
| another shape's picks (`given:swapped`) | 0.145 / 0.096 / 0.52 | 0.120 / 0.076 / 0.62 | 0.106 / 0.066 / 0.67 | 0.096 / 0.056 / 0.70 | 0.1074 | 0.0669 |
| random pairs (`random`) | 0.145 / 0.096 / 0.52 | 0.128 / 0.086 / 0.57 | 0.118 / 0.076 / 0.61 | 0.111 / 0.070 / 0.63 | 0.1191 | 0.0770 |

Cells by n: mean / median area error / share of shapes below 0.10.

| Arm | n | pools | two answers far apart in image | upper 95% limit | two answers by area | no passing state | fitted again from the grid | search stuck (truth diagnosis) |
|---|---|---|---|---|---|---|---|---|
| `layout:free` | 3 | 512 | 0.008 | 0.020 | 0.008 | 0.004 | 0.010 | 0.021 |
| `layout:free` | 4 | 512 | 0.057 | 0.080 | 0.016 | 0.004 | 0.004 | 0.000 |
| `layout:free` | 5 | 512 | 0.068 | 0.094 | 0.014 | 0.004 | 0.004 | 0.012 |
| `layout:free` | 6 | 512 | 0.051 | 0.074 | 0.010 | 0.002 | 0.002 | 0.010 |
| `information@valley` | 3 | 512 | 0.008 | 0.020 | 0.008 | 0.004 | 0.010 | 0.021 |
| `information@valley` | 4 | 512 | 0.049 | 0.071 | 0.016 | 0.004 | 0.004 | 0.010 |
| `information@valley` | 5 | 512 | 0.031 | 0.050 | 0.008 | 0.004 | 0.008 | 0.002 |
| `information@valley` | 6 | 512 | 0.027 | 0.045 | 0.012 | 0.004 | 0.004 | 0.004 |
| `given:swapped` | 3 | 512 | 0.008 | 0.020 | 0.008 | 0.004 | 0.010 | 0.021 |
| `given:swapped` | 4 | 512 | 0.068 | 0.094 | 0.018 | 0.000 | 0.002 | 0.012 |
| `given:swapped` | 5 | 512 | 0.047 | 0.069 | 0.018 | 0.000 | 0.002 | 0.008 |
| `given:swapped` | 6 | 512 | 0.043 | 0.064 | 0.018 | 0.000 | 0.000 | 0.012 |
| `random` | 3 | 512 | 0.008 | 0.020 | 0.008 | 0.004 | 0.010 | 0.021 |
| `random` | 4 | 512 | 0.047 | 0.069 | 0.012 | 0.008 | 0.008 | 0.010 |
| `random` | 5 | 512 | 0.045 | 0.067 | 0.020 | 0.006 | 0.006 | 0.004 |
| `random` | 6 | 512 | 0.025 | 0.043 | 0.014 | 0.008 | 0.008 | 0.008 |

Shapes with two answers far apart in image at any count of the fixed layouts: 58 of 512 (0.113, upper 95% limit 0.144). For these layouts and five frequencies only.

Work a shape, pairs 3 to 6: `layout:free` 8732 fit solves and 0.0 states scored for the picks; `information@valley` 8722 fit solves and 9.1 states scored for the picks; `given:swapped` 8415 fit solves and 0.0 states scored for the picks; `random` 8384 fit solves and 0.0 states scored for the picks. The fixed layout of six pairs alone needs one fit: 1644 solves.


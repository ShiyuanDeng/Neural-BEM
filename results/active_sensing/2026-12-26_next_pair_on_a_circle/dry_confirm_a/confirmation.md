Runs dry_confirm_a, dry_confirm_b, dry_confirm_a_swapped, dry_confirm_b_swapped: 128 shapes (seeds 392 to 519), arms layout:free, information@valley, given:swapped, random.

## Primary

The rule less the fixed layouts, mean area error over n = 4 to 6: **-0.0037 [-0.0118, +0.0047]**.
Bands fixed beforehand: wholly below zero = more precise; wholly inside -0.01 to +0.01 = as good for practice. Reading: **undecided**.

## Second read-outs

- Image error, the rule less the fixed layouts: -0.0066 [-0.0191, +0.0089].
- With the answer from the bank starts only: +0.0003 [-0.0196, +0.0216].
- Share of shapes where the rule is better: 0.609; level: 0.000. Median of the paired differences: -0.0048.
- The fixed layouts less random pairs: -0.0289 [-0.0426, -0.0164]; image error -0.0456 [-0.0707, -0.0250].
- The rule less random pairs: -0.0326 [-0.0456, -0.0208].
- The rule less another shape's picks of the same rule: -0.0065 [-0.0162, +0.0038]; better in 0.641 of the shapes. Another shape's picks less the fixed layouts: +0.0028 [-0.0069, +0.0134].

| Arm | n=3 | n=4 | n=5 | n=6 | mean over n = 4 to 6 | median over shapes |
|---|---|---|---|---|---|---|
| fixed layout of each count (`layout:free`) | 0.162 / 0.099 / 0.51 | 0.119 / 0.074 / 0.59 | 0.104 / 0.067 / 0.64 | 0.099 / 0.061 / 0.67 | 0.1074 | 0.0729 |
| the rule (`information@valley`) | 0.162 / 0.099 / 0.51 | 0.116 / 0.072 / 0.62 | 0.104 / 0.066 / 0.65 | 0.091 / 0.054 / 0.71 | 0.1037 | 0.0675 |
| another shape's picks (`given:swapped`) | 0.162 / 0.099 / 0.51 | 0.128 / 0.075 / 0.60 | 0.108 / 0.062 / 0.64 | 0.095 / 0.061 / 0.66 | 0.1102 | 0.0688 |
| random pairs (`random`) | 0.162 / 0.099 / 0.51 | 0.141 / 0.087 / 0.54 | 0.139 / 0.070 / 0.59 | 0.129 / 0.070 / 0.61 | 0.1363 | 0.0760 |

Cells by n: mean / median area error / share of shapes below 0.10.

| Arm | n | pools | two answers far apart in image | upper 95% limit | two answers by area | no passing state | fitted again from the grid | search stuck (truth diagnosis) |
|---|---|---|---|---|---|---|---|---|
| `layout:free` | 3 | 128 | 0.008 | 0.043 | 0.000 | 0.008 | 0.016 | 0.016 |
| `layout:free` | 4 | 128 | 0.055 | 0.109 | 0.016 | 0.000 | 0.000 | 0.016 |
| `layout:free` | 5 | 128 | 0.062 | 0.119 | 0.000 | 0.000 | 0.000 | 0.008 |
| `layout:free` | 6 | 128 | 0.078 | 0.139 | 0.000 | 0.008 | 0.016 | 0.008 |
| `information@valley` | 3 | 128 | 0.008 | 0.043 | 0.000 | 0.008 | 0.016 | 0.016 |
| `information@valley` | 4 | 128 | 0.062 | 0.119 | 0.016 | 0.008 | 0.008 | 0.008 |
| `information@valley` | 5 | 128 | 0.031 | 0.078 | 0.008 | 0.000 | 0.000 | 0.008 |
| `information@valley` | 6 | 128 | 0.023 | 0.067 | 0.008 | 0.000 | 0.000 | 0.008 |
| `given:swapped` | 3 | 128 | 0.008 | 0.043 | 0.000 | 0.008 | 0.016 | 0.016 |
| `given:swapped` | 4 | 128 | 0.078 | 0.139 | 0.023 | 0.008 | 0.008 | 0.023 |
| `given:swapped` | 5 | 128 | 0.047 | 0.099 | 0.016 | 0.008 | 0.008 | 0.008 |
| `given:swapped` | 6 | 128 | 0.047 | 0.099 | 0.008 | 0.008 | 0.008 | 0.023 |
| `random` | 3 | 128 | 0.008 | 0.043 | 0.000 | 0.008 | 0.016 | 0.016 |
| `random` | 4 | 128 | 0.094 | 0.158 | 0.000 | 0.008 | 0.008 | 0.016 |
| `random` | 5 | 128 | 0.047 | 0.099 | 0.008 | 0.008 | 0.008 | 0.000 |
| `random` | 6 | 128 | 0.070 | 0.129 | 0.016 | 0.008 | 0.008 | 0.000 |

Shapes with two answers far apart in image at any count of the fixed layouts: 17 of 128 (0.133, upper 95% limit 0.204). For these layouts and five frequencies only.

Work a shape, pairs 3 to 6: `layout:free` 8626 fit solves and 0.0 states scored for the picks; `information@valley` 8393 fit solves and 9.1 states scored for the picks; `given:swapped` 8720 fit solves and 0.0 states scored for the picks; `random` 8305 fit solves and 0.0 states scored for the picks. The fixed layout of six pairs alone needs one fit: 1789 solves.


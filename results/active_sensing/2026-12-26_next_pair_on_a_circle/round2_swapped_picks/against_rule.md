Runs round2_three_fixed_then_rule, round2_swapped_picks: 128 shapes (seeds 264 to 391), arms layout:free, information@valley, given:swapped.

## Primary

The rule less the fixed layouts, mean area error over n = 4 to 6: **+0.0034 [-0.0106, +0.0208]**.
Bands fixed beforehand: wholly below zero = more precise; wholly inside -0.01 to +0.01 = as good for practice. Reading: **undecided**.

## Second read-outs

- Image error, the rule less the fixed layouts: -0.0046 [-0.0247, +0.0199].
- With the answer from the bank starts only: +0.0022 [-0.0110, +0.0188].
- Share of shapes where the rule is better: 0.695; level: 0.000. Median of the paired differences: -0.0056.
- The rule less another shape's picks of the same rule: -0.0050 [-0.0200, +0.0124]; better in 0.641 of the shapes. Another shape's picks less the fixed layouts: +0.0083 [-0.0015, +0.0188].

| Arm | n=3 | n=4 | n=5 | n=6 | mean over n = 4 to 6 | median over shapes |
|---|---|---|---|---|---|---|
| fixed layout of each count (`layout:free`) | 0.184 / 0.104 / 0.48 | 0.126 / 0.091 / 0.56 | 0.112 / 0.071 / 0.64 | 0.101 / 0.064 / 0.63 | 0.1132 | 0.0746 |
| the rule (`information@valley`) | 0.184 / 0.104 / 0.48 | 0.150 / 0.076 / 0.65 | 0.106 / 0.064 / 0.65 | 0.094 / 0.062 / 0.66 | 0.1165 | 0.0669 |
| another shape's picks (`given:swapped`) | 0.184 / 0.104 / 0.48 | 0.134 / 0.088 / 0.55 | 0.121 / 0.078 / 0.63 | 0.110 / 0.066 / 0.61 | 0.1215 | 0.0761 |

Cells by n: mean / median area error / share of shapes below 0.10.

| Arm | n | pools | two answers far apart in image | upper 95% limit | two answers by area | no passing state | fitted again from the grid | search stuck (truth diagnosis) |
|---|---|---|---|---|---|---|---|---|
| `layout:free` | 3 | 128 | 0.023 | 0.067 | 0.023 | 0.016 | 0.000 | 0.055 |
| `layout:free` | 4 | 128 | 0.102 | 0.167 | 0.016 | 0.023 | 0.000 | 0.023 |
| `layout:free` | 5 | 128 | 0.094 | 0.158 | 0.023 | 0.000 | 0.000 | 0.016 |
| `layout:free` | 6 | 128 | 0.055 | 0.109 | 0.023 | 0.008 | 0.000 | 0.000 |
| `information@valley` | 3 | 128 | 0.023 | 0.067 | 0.023 | 0.016 | 0.000 | 0.055 |
| `information@valley` | 4 | 128 | 0.070 | 0.129 | 0.016 | 0.016 | 0.000 | 0.062 |
| `information@valley` | 5 | 128 | 0.055 | 0.109 | 0.016 | 0.031 | 0.000 | 0.023 |
| `information@valley` | 6 | 128 | 0.023 | 0.067 | 0.016 | 0.023 | 0.000 | 0.008 |
| `given:swapped` | 3 | 128 | 0.023 | 0.067 | 0.023 | 0.016 | 0.000 | 0.055 |
| `given:swapped` | 4 | 128 | 0.086 | 0.149 | 0.031 | 0.008 | 0.000 | 0.023 |
| `given:swapped` | 5 | 128 | 0.062 | 0.119 | 0.031 | 0.000 | 0.000 | 0.016 |
| `given:swapped` | 6 | 128 | 0.055 | 0.109 | 0.016 | 0.008 | 0.000 | 0.016 |

Shapes with two answers far apart in image at any count of the fixed layouts: 18 of 128 (0.141, upper 95% limit 0.213). For these layouts and five frequencies only.

Work a shape, pairs 3 to 6: `layout:free` 13212 fit solves and 0.0 states scored for the picks; `information@valley` 12953 fit solves and 9.2 states scored for the picks; `given:swapped` 13219 fit solves and 0.0 states scored for the picks. The fixed layout of six pairs alone needs one fit: 3232 solves.


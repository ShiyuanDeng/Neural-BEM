Runs confirm_a, confirm_b, confirm_a_swapped, confirm_b_swapped; seeds 1000-1511 (512 shapes), arms layout:free, information@valley, given:swapped, random, counts 3 to 6.

## Completeness

- Rows wanted: 8192 = 512 seeds x 4 arms x 4 counts. Unique rows found: 8192.
- Missing: 0. Doubled: 0. Rows of other seeds: 0.
- Exit status in the GPU queue log: `confirm_a` 0, `confirm_b` 0, `confirm_a_swapped` 0, `confirm_b_swapped` 0.
- **COMPLETE: the frozen report may be read.**

## The error without its cap (second read-out)

- Frozen primary (each area error cut at 2, a missing answer counts 2): -0.0094 [-0.0144, -0.0046]: the rule is more precise.
- The same with the values as they are (a missing answer still counts 2): -0.0155 [-0.0330, -0.0049]: the rule is more precise.
- The two readings AGREE.

| Arm | answers, n = 4 to 6 | missing | cut at 2 | largest area error | mean, cut | mean, as it is |
|---|---|---|---|---|---|---|
| `layout:free` | 1536 | 0 | 2 | 11.41 | 0.1036 | 0.1098 |
| `information@valley` | 1536 | 0 | 1 | 2.14 | 0.0942 | 0.0943 |
| `given:swapped` | 1536 | 0 | 0 | 0.86 | 0.1074 | 0.1074 |
| `random` | 1536 | 0 | 0 | 0.88 | 0.1191 | 0.1191 |

## The second search by stage

| Arm | pools, n = 3 to 6 | no passing state before it | round the best end only | also from the grid | still no passing state |
|---|---|---|---|---|---|
| `layout:free` | 2048 | 10 | 2 | 8 | 7 |
| `information@valley` | 2048 | 13 | 2 | 11 | 8 |
| `given:swapped` | 2048 | 7 | 3 | 4 | 2 |
| `random` | 2048 | 16 | 2 | 14 | 13 |

Labels of the frozen report: its column 'fitted again from the grid' counts a pool fitted again in either stage; 'two answers' means the answer and another passing state 0.5 or more apart in image (not any two passing states); the bank-only answer has 16 bank starts at the counts 4 to 6.


Runs dry_confirm_a, dry_confirm_b, dry_confirm_a_swapped, dry_confirm_b_swapped; seeds 392-519 (128 shapes), arms layout:free, information@valley, given:swapped, random, counts 3 to 6.

## Completeness

- Rows wanted: 2048 = 128 seeds x 4 arms x 4 counts. Unique rows found: 2048.
- Missing: 0. Doubled: 0. Rows of other seeds: 0.
- Exit status in the GPU queue log: `dry_confirm_a` 0, `dry_confirm_b` 0, `dry_confirm_a_swapped` 0, `dry_confirm_b_swapped` 0.
- **COMPLETE: the frozen report may be read.**

## The error without its cap (second read-out)

- Frozen primary (each area error cut at 2, a missing answer counts 2): -0.0037 [-0.0118, +0.0047]: undecided.
- The same with the values as they are (a missing answer still counts 2): -0.0037 [-0.0118, +0.0047]: undecided.
- The two readings AGREE.

| Arm | answers, n = 4 to 6 | missing | cut at 2 | largest area error | mean, cut | mean, as it is |
|---|---|---|---|---|---|---|
| `layout:free` | 384 | 0 | 0 | 0.56 | 0.1074 | 0.1074 |
| `information@valley` | 384 | 0 | 0 | 0.77 | 0.1037 | 0.1037 |
| `given:swapped` | 384 | 0 | 0 | 0.73 | 0.1102 | 0.1102 |
| `random` | 384 | 0 | 0 | 0.84 | 0.1363 | 0.1363 |

## The second search by stage

| Arm | pools, n = 3 to 6 | no passing state before it | round the best end only | also from the grid | still no passing state |
|---|---|---|---|---|---|
| `layout:free` | 512 | 4 | 2 | 2 | 2 |
| `information@valley` | 512 | 3 | 1 | 2 | 2 |
| `given:swapped` | 512 | 5 | 1 | 4 | 4 |
| `random` | 512 | 5 | 1 | 4 | 4 |

Labels of the frozen report: its column 'fitted again from the grid' counts a pool fitted again in either stage; 'two answers' means the answer and another passing state 0.5 or more apart in image (not any two passing states); the bank-only answer has 16 bank starts at the counts 4 to 6.


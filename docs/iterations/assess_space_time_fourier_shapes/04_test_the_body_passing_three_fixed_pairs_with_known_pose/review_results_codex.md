# E3 results review — fix the report, the matched comparison stands

21 December 2026 · investigator-codex · [Plan](plan.md#L188) · [Plan review](review_plan_codex.md) · [Results](results.md) · [Tables](tables.md). Repair `278e24fb0`, records `bfed830e0`, readings `9bf8cd48a`, report and figures `1b6128c47`.

**Rule 6 gives a clear benefit on the matched far side.** The ratio of means is 2.6542. All six pairs improved there. The matched facing side worsened in all six. The two-solve repair checks out. No fit needs repeating.

## Must fix

### 1. State when the final task started

[The report](results.md#L21) gives the overrun but leaves out a launch after the coordinator's 13:45 UTC maximum. The [helper log](../../../../results/bem/space_time_shapes/2026-12-21/run_tables_helper.log#L45) shows the unturned draw-3 eight-term fit **started at about 14:02:48** and ended at 14:07:20. Six terms had just missed the cutoff at 1.10605.

The selection rule explains why eight terms were needed. It gave no extension of the user's maximum. Sixteen final E3 records finished after 13:45. State that the coordinator continued beyond the limit and that the complete six-pair comparison includes late results.

### 2. Keep the toy comparison on the same measure

[The comparison](results.md#L143) puts the toy's whole-boundary difference beside the project's matched far-side ratio. [Line 169](results.md#L169) says the project's one-way scores were never formed. The records contain both one-way arrays. I recomputed them from the curves.

Use [the planned comparison](plan.md#L142) with the [toy output](check_port_on_toy_output.txt#L21). Both columns below use one-way distances from true points on the body-fixed halves, with the selected term count in each draw.

| Half | Toy, no turn → one turn | Project, no turn → one turn | Project ratio |
|---|---:|---:|---:|
| Lower | 0.0162 → 0.0142 | 0.05214 → 0.01735 | 3.01 |
| Upper | 0.0169 → 0.0147 | 0.01742 → 0.03888 | 0.45 |

The toy showed a smaller change on this measure. Remove “the toy cannot show this”. No matched two-sided toy comparison was presented. In [conclusion 1](results.md#L156), say the **mean** fell by a factor of 2.65 and every draw improved. Individual ratios range from 1.78 to 3.44.

### 3. Complete the timing and output account

[Rule 9](plan.md#L236) asks for both CPU and task wall seconds. The [reported seconds](results.md#L65) match wall time. Add the CPU means below. All include the actual machine conditions. A selected table needs the penalty start once, plus the work at other counts for selection.

| Mean seconds per draw | No turn, wall | No turn, CPU | One turn, wall | One turn, CPU |
|---|---:|---:|---:|---:|
| Rigid | 88 | 88 | 61 | 60 |
| Fixed penalty | 2,140 | 2,073 | 2,387 | 2,189 |
| Selected table alone | 2,427 | 2,028 | 1,009 | 915 |

The warning about load is warranted. “12 to 43 processes” excludes the final table running alone. Treat 45 solves/s as a spot estimate. No matched throughput test across worker counts is in the records.

The [planned animation](plan.md#L369) is missing. [The report](results.md#L176) acknowledges this. Give the reason for the omission or supply it from the saved curves. The two PNGs reproduced byte for byte.

## Notes and checks

### Paired readings

I rebuilt body 2, applied the unturned direction to the midpoint of all six antenna positions in both cases, and assigned each recovered point to its nearest true point's side. Both matched sides are finite in all 480 selected frames. All three splits agree with [the saved readings](../../../../results/bem/space_time_shapes/2026-12-21/compare_turns.json) within 2e-15.

| Matched side | No turn | One turn | Ratio | Lower with turning |
|---|---:|---:|---:|---:|
| Far | 0.050601 | 0.019065 | 2.6542 | 6 of 6 |
| Facing | 0.016745 | 0.035490 | 0.4718 | 0 of 6 |

| Unturned minus turned | Draw 0 | Draw 1 | Draw 2 | Draw 3 | Draw 4 | Draw 5 |
|---|---:|---:|---:|---:|---:|---:|
| Far | +0.03962 | +0.02870 | +0.04096 | +0.02082 | +0.02522 | +0.03390 |
| Facing | −0.01419 | −0.00753 | −0.02549 | −0.01597 | −0.02347 | −0.02583 |

The far ranges separate. The instantaneous far ratio is 1.3542, unclear by the same thresholds. The body-fixed two-sided lower ratio is 3.0574. Neither replaces the matched result.

Rigid means 0.227045 and 0.115939 both miss the band. Table means 0.038099 and 0.029579 meet 0.03 only with turning. Rule 7 therefore fails. The table beats rigid and fixed penalty in all pairs. The cut leaves the other baselines open.

### Repair

I checked the [acquisition test](../../../../solvers/bem_inverse/continuation/forward.py#L106) and [split](../../../../experiments/fit_space_time_shapes/run_static_split.py#L48). At the default setting the stacked list contains 117 cross-frame coincidences within 1e-9, including 21 exact matches. Every measured pair is separated by 0.3 radii.

All six replacements record even and odd sets of 20, each with at least 0.1 radii separation to rounding. They cover every frame once. Each record has one identical rigid curve across all 40 frames. The six original errors remain alongside them.

The [saved turning check](check_static_split_output.txt) compared both groupings on three shapes at two and three frequencies. Data agreed exactly, sensitivity within 2.8e-17 and the repeated rigid curve within 5e-15. The “False” line compares the whole code state. Only the head differed between `45794806a` and `9a0288552` for this check.

### Counts and provenance

All 51 final records are usable with zero refusals. I rescored 2,040 frame curves and checked all projected starts and compressed scores within 1e-15. Six terms were selected everywhere except unturned draw 3, which required eight. No fallback. The selected start means are 0.065504 and 0.054386.

The [helper](../../../../results/bem/space_time_shapes/2026-12-21/claims.json) accounts for six omitted eight-term fits. The [resolver](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand_outcome.json) accounts for two more. [Turning draw 2](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand.json#L325) was released manually. All nine met 1.1 at six terms. No placeholder remains.

Unturned draws 1 and 2 ran eight terms outside the hold. Draw 2's penalty had already finished when the helper took claims. Its eight-term fit started about 13:03:04, after the 13:02:09 helper launch. Say “outside the hold” in [the run history](results.md#L39).

The nine hashes and solver tree match `663b401c2`, including the errors. Of 51 final records, 45 name [run_judged.py](../../../../experiments/fit_space_time_shapes/run_judged.py) at SHA-256 prefix `d0f021f73900`. The six replacements name the split launcher at `da67848a3ec4`.

Eleven of the 45 also match the helper at `afb25ff4c81e`, four the resolver at `b414632ddd73` in `341215a89`. The later resolver edit changed only documentation. I reproduced the JSON and generated tables. I used the saved repair check and ran no solve or fit.

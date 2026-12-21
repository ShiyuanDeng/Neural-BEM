# E2 results review — fix the report, the cut readings stand

21 December 2026 · investigator-codex · [Plan](plan.md#L100) · [Plan review](review_plan_codex.md) · [Results](results.md) · [Tables](tables.md). Records `d21679352`, readings `9bf8cd48a`, report `1b6128c47` and update with figures `4c646b01e`.

**Rules 3 and 4 are read correctly for the fixed rows.** At 30%, 60% and 100%, the selected table has higher mean error than the fixed change penalty. The original driver withholds all three levels. There is no complete sweep verdict and no six-draw tuned comparison.

## Must fix

### 1. Put the fixed setting in the answer and correct the grid inventory

[Answer 2](results.md#L10) needs the qualification now buried in [the draw-0 discussion](results.md#L111). Each frame alone exceeds 0.1 **at the toy-selected damping of 1 and four steps**. These settings were frozen using toy truth. The six-draw result with project tuning is unknown.

[Draw 0](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/draw_0/) is the only complete 30-task draw. [Draw 1](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/draw_1/) also has all eight alone and all eight sweep candidates. Draw 2 has part of the alone grid.

| 30% noise, four steps alone | Draw 0 | Draw 1 |
|---|---:|---:|
| Fixed damping 1 | 0.1376 | 0.1397 |
| Damping 0.01 | 0.0530 | 0.0645 |

Correct [tables line 5](tables.md#L5) and [results lines 128–150](results.md#L128). The stopped batch saved 26 additional records outside the judged tasks. The fixed alone mean rises from 0.13936 to 0.14607, with an increase in all six pairs. The change is small. Noise independence is unsupported.

### 2. Distinguish the selection rule from the three-term comparison

[Answer 4](results.md#L12) fairly separates the extra reading. Keep it. Replace the claim that misfit cannot tell the fits apart [here](results.md#L97). Three terms lowered misfit in all six draws. Both counts met 1.1, so the rule chose two.

At 30%, three terms gave 0.023794 against the penalty's 0.025778, lower in **five of six** draws. The polygon means were 0.023042 and 0.025113. Three also gave the lowest Legendre error in every draw. This is a retrospective comparison.

[The limits](results.md#L148) should say that 100% has higher counts in draws 0 and 1 only. There is no complete six-draw comparison there. At 60% no higher count ran.

### 3. Keep the time limit and throughput claims precise

The [stop record](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/stopped_run.json) attributes the 12:32 stop to the user's limit. Remove “No fit was stopped for it” and “No fit ran twice”. No completed record was replaced. Three interrupted Legendre tasks in draw 1 restarted at counts 2, 4 and 5.

The coordinator continued past the stated 13:45 UTC limit. Twelve E2 records finished later, the last at 13:57:43. Silence did not extend the user's maximum. Report the overrun as a departure from the limit.

[The seconds warning](results.md#L62) is right. Qualify the 45 solves/s claim as a spot estimate. The [16-worker smoke batch](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/run_draw_0.log) averaged 18,541 solves in 671 s, or 27.6/s including its tail. These runs cannot establish equal throughput at 16 and 43 processes.

## Notes and checks

### Decisions and scores

I rebuilt body 1 and rescored the 3,888 frame curves in all 162 records. Scores, projected starts and compressed scores agreed within 1e-15. The smallest eligible Legendre count was two in all 18 draws. Saved two-term misfits span 0.98685–1.03025.

| Noise | Alone | Sweep | Penalty | Table | Table / penalty | Table wins against alone, sweep, penalty |
|---|---:|---:|---:|---:|---:|---|
| 30% | 0.139362 | 0.050122 | 0.025778 | 0.042825 | 1.661 | 6, 5, 0 |
| 60% | 0.141215 | 0.052277 | 0.039713 | 0.047083 | 1.186 | 6, 6, 0 |
| 100% | 0.146072 | 0.058376 | 0.057518 | 0.068870 | 1.197 | 6, 1, 2 |

The 60% draw-1 loss is 0.000056 before rounding. The projected start beat the selected table in 6, 5 and 4 draws respectively. No observed level gives a mean gain, so the proposed link between gain and failure remains untested. The 5% and 10% folders contain truth readings only.

[The plan](plan.md#L138) also asks for the side scores. The selected table's facing and far means are 0.0130 and 0.0605 at 30%, 0.0152 and 0.0661 at 60%, and 0.0206 and 0.0966 at 100%. The records have the same fields for every row.

### Records and cost

The 96, 30 and 36 records are all usable. Of these, 114 are judged tasks including every Legendre count run. Four refused evaluations were confined to the 30% penalty grid at weight 100. The [stopped batch](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/noise_0.3/stopped_run.json) accounts for 36 saved, 16 inferred in flight and 98 unstarted tasks.

All nine hashes and the solver tree match `663b401c2`. The 66 original driver records have no launcher field. All 96 later records match [run_judged.py](../../../../experiments/fit_space_time_shapes/run_judged.py) at `d0f021f73900` (SHA-256 prefix). Five 60% records also match the resolver at `341215a89`, SHA-256 prefix `b414632ddd73`. Its later edit changed only documentation.

All 30 omitted higher counts match [the recorded decisions](../../../../results/bem/space_time_shapes/2026-12-21/claims_by_hand_outcome.json). Every corresponding two-term fit met the limit. No placeholder remains. The [cut readings](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/cut_readings.json) cover six draws per level. The original 30% summary covers draw 0 only.

The task wall means agree. The chosen table alone averaged 1,514, 961 and 1,370 wall seconds against 1,130, 910 and 904 CPU seconds. Add the fixed start once. The summed time for all counts already includes the selected count.

I reproduced the cut JSON, generated tables, four PNGs and 24-frame GIF from the reviewed snapshot. No new solve or fit ran.

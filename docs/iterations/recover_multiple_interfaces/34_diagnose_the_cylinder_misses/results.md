# Results: why the boundary fit misses some cylinder scenes

Run on 2 December 2026, about 05:45 UTC, by `investigator-claude`, under the [plan](plan.md) pushed at `ade2adfd9`.
**Open cases only: 64 scenes, 128 rows. No fit, no network run, no forward solve.** The reserve and every unopened case stay sealed.

This is a diagnosis on scenes seen before. **Nothing here is evidence of an advantage.**

## Answer

**The fit misses when true cylinders touch or overlap. Almost nowhere else.**

| Clean rows | Rows | Boundary fit | April network | Misses | Large misses |
|---|---|---|---|---|---|
| **One cylinder** | 20 | **0.099** | 0.289 | 0 | 0 |
| **Several, none touching** | 14 | **0.270** | 0.408 | 3 | 3 |
| **Several, some touching** | 30 | 0.576 | **0.377** | 26 | 16 |
| All | 64 | 0.360 | 0.356 | 29 | 19 |

Mean image error; lower is better. With 5% noise the picture is the same: 0.132 against 0.296, 0.344 against 0.410, and 0.523 against 0.378.

- **Where the scene suits the model, the fit is far ahead**: about a third of the network's error on one cylinder.
- **26 of the 29 clean misses are scenes with touching cylinders.** They are 30 of the 64 scenes, so they set the mean.
- **Why:** the fit's bodies must stay apart from each other. Two materials that share an edge cannot be drawn. The run then stops early, by one of two rules.

So the answer to "which single cause" is **the count of cylinders, through the stopping rules, when cylinders touch**. It is a limit of the scene model more than of the search.

![The 19 large misses of the clean rows](figures/large_misses.png)

## Checks

| Check | Result |
|---|---|
| One fit setting across the three sets | One `settings_sha256` on all 128 rows |
| Saved scores reproduced | 48 rows of the final set; largest difference 0. The saved development scores are of another run's files, so they were not compared |
| A kept scene redrawn reproduces its saved map | 122 scenes; largest difference 0 |
| Cases | 64 open scenes; reserve not read |

## The plan's cause table

Main cause of each miss, clean rows. A miss is a row where the fit's image error is above the April network's; a large miss is above it by more than 0.10.

| Cause | Misses | Large | Mean of all 64 if these rows scored as the network |
|---|---|---|---|
| **Stopping, too few bodies** | 21 | 13 | 0.287 |
| **Stopping, nothing returned** | 4 | 4 | 0.326 |
| Start | 2 | 1 | 0.355 |
| Count | 1 | 1 | 0.355 |
| Local minimum or shape | 1 | 0 | 0.358 |
| Contrast bounds | 0 | 0 | 0.360 |

- **25 of 29 misses are a run that stopped before every cylinder was found.** With both stopping groups at the network's error, the mean would be 0.253, against the network's 0.356.
- Noisy rows: 23 of 28 misses are stopping.
- **Contrast bounds are a side effect, not a main cause.** A body sits at the 1.5 bound in 4 of the 29 clean misses. In three large ones the fit made one small, bright body where the truth has a large, weaker cluster, and its map is worse than the empty one (`c0762`, `c0859`, `c0304`).

### How the stopping misses ended

| The run ended because | Clean misses | Large | Noisy misses |
|---|---|---|---|
| The next body did not lower the held-out error enough | 13 | 9 | 13 |
| The next body came too close to another body, and the update was thrown away | 12 | 8 | 10 |

Six of the 13 clean refusals came from a fit that had also hit its work cap.

### By the number of cylinders

| True cylinders | Rows | Fit | Network | Rows with every cylinder found | Fit on those | Network on those |
|---|---|---|---|---|---|---|
| 1 | 20 | 0.099 | 0.289 | 20 | 0.099 | 0.289 |
| 2 | 20 | 0.302 | 0.345 | 11 | 0.137 | 0.378 |
| 3 | 21 | 0.625 | 0.415 | 2 | 0.530 | 0.537 |
| 4 or 5 | 3 | 0.633 | 0.469 | 0 | | |

Clean rows. **When the fit finds both cylinders of a pair, its error is about a third of the network's.** It found all three of a triple in 2 rows of 21.

This split and the split by touching were added after the first run, outside the plan.

## Would keeping the refused body help?

**No, not by itself.** The refused body's map is in the saved record, so it was drawn and scored.

- Of 61 clean runs that ended on a refused body, its map is better than the returned one in 20.
- Keeping every refused body would raise the clean mean from 0.360 to 0.369, and the noisy one from 0.362 to 0.395.
- Keeping it only where nothing was returned changes the clean mean to 0.356.

So the stopping rule is right about the bodies it sees. The fault is earlier: the body it is offered cannot be the right one, because the right one touches its neighbour.

## What the figure shows

- **Overlapping pairs and triples** (`c1173`, `c0507`, `c0353`, `c0485`, `c0864`, `c0872`): the fit returns one body over the cluster with one material value, or nothing.
- **The refused body is often inside or against the first one** (`c0729`, `c0485`, `c0172`, `c1008`): the fit was trying to draw the second material and was stopped by the no-touch rule.
- **A small bright body in place of a large cluster** (`c0762`, `c0859`, `c0304`).

## Limits

- 64 open scenes from one simulated data set, all seen in earlier activities. I had seen the final set's per-case errors before writing the plan.
- The causes are assigned by fixed rules from saved records. A row can have several; the table gives the first.
- "Touching" is read on the 64 by 64 truth grid: two cylinders whose pixels are neighbours.
- A scene of touching cylinders is half of this data set. In another data set the share would differ.

## What this points to next

**One general change is named: let a body end against its neighbour instead of throwing the update away.**

When a fitted body ends too close to another, the next activity will keep it at the nearest shape that still clears the neighbour, then apply the same held-out rule. The gap this leaves is under a quarter of a pixel. Two smaller changes will be tried beside it, each on its own: looking one body ahead after a refusal, and a higher shape order for a body that covers a cluster.

These are changes to the search loop, written in `experiments/` on the solver's public pieces. They are tried on the 128 open rows first, with the one-cylinder rows as the guard. A blind test on a fresh cohort follows only if the open rows improve.

## Evidence

| What | Where |
|---|---|
| All 128 rows: status, bodies, held-out errors, errors, cause | [`per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/per_row.csv) |
| Cause sizes, the split by cylinder count, how runs ended | [`summary.json`](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/summary.json) |
| The split by touching | [`by_touching_cylinders.json`](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/by_touching_cylinders.json) |
| Check record | [`checks.json`](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/checks.json) |
| Code | [`diagnose.py`](../../../../experiments/diagnose_cylinder_misses/diagnose.py), [`plot.py`](../../../../experiments/diagnose_cylinder_misses/plot.py) |

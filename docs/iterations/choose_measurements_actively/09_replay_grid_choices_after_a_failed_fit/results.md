# The centre alone reproduced all 24 grid choices after a failed fit

**Use the checked grid when the fit passes. When the fit fails but is
physically possible, rank the grid at that centre alone and flag the
result as provisional.** Keep the data warning visible. Only an
unusable centre needs a fixed fallback. No such case occurred here.

All 12 paths could be replayed through six pairs from saved evidence.
The rule matched the original grid on 35 of 36 choices, including
all 24 made after failed fits. The remaining choice was the sixth
pair for the circle in draw 3. It moved from (150°, 160°) to
(140°, 150°). Both continuations had been measured on the exact
same prefix. Their area errors were 0.737% and 0.732%.

## Area error on the recorded paths

| Policy | Returned fit | With reporting safeguard |
|---|---:|---:|
| Original grid | 14.71% | 14.61% |
| Original free angles | 17.59% | 17.49% |
| Checked grid with fixed fallback | 33.20% | 22.66% |
| Checked free angles with fixed fallback | 33.18% | 22.64% |
| Fixed sequence | 33.16% | 22.62% |
| Checked grid with provisional centre | **14.71%** | **14.61%** |

The provisional rule met the [replay target](plan.md). The gap
from the original grid was under 0.001 percentage points. The
reason to prefer it here is that it avoids scoring physically
impossible guesses. The original grid used them in 17 choices.
Using the centre on a failed fit remains a heuristic. It cannot
establish that the fitted shape or its uncertainty is right.

The [reporting safeguard](../../../../experiments/choose_next_pair/provisional_grid.py#L63)
compares the previous answer with the new one on all current readings.
If the previous answer fits better by more than one misfit unit at
both resolutions, show it provisionally for that count. This leaves
the acquisition path unchanged. It uses measured values only.

On the provisional grid it changed just one answer, the peanut
at four pairs in draw 2. Its area error went from 14.77% to 11.16%.
On the fixed paths it stopped both six-pair peanut jumps. It could
not prevent the C-shape error at pair four. Neither observation
justifies treating a failed data check as a good fit.

## Scope and evidence

This was a post hoc check after the [six-shape comparison](../08_check_states_before_choosing_pairs/results.md).
No new angles were measured and no states refitted. The earlier
comparison remains unchanged. Use these numbers for diagnosis.
They give no independent confirmation of the revised rule.

- [Selector and replay](../../../../experiments/choose_next_pair/provisional_grid.py)
  · [settings](../../../../results/active_sensing/2026-12-28_replay_grid_choices/run.json)
  · [choices](../../../../results/active_sensing/2026-12-28_replay_grid_choices/choices.jsonl)
  · [summary](../../../../results/active_sensing/2026-12-28_replay_grid_choices/summary.json).
  The replay ran on one CPU thread for 1.23 seconds on 28 December
  2026 at 16:26:38 UTC.
- Two draws per TG-002 shape. Five-frequency scattered readings and
  all fits came from the previous comparison. Each shape, draw and
  count from four to six had equal weight. Missing plus excess area
  was divided by true area and capped at 200% as before.
- Three tests passed. An independent read checked all 36 ordered
  histories, the physical limits, the original grid matches and the
  input hashes. Recomputing previous answers on the same readings
  at both resolutions reproduced the one replacement and both means.
  No default inverse code changed.

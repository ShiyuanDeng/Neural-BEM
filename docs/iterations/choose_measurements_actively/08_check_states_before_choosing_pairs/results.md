# Checking alternatives worked, the fixed fallback lost accuracy

**Do not adopt this fallback.** The previous grid selector gave the
lowest mean error here, 14.71%. The checked grid reached 33.20%.
The checked selectors spent two thirds of their choices following
the same fixed path. Two shapes account for most of the difference.

## Where it went wrong

![Uncapped area errors on the peanut and C shape](figures/fallback.png)

- **Peanut.** The fixed sequence reached about 10% error at five
  pairs, then 230% and 228% in the two draws after (40°, 50°).
  The summary caps each at 200%. The previous grid stayed near 10%.
- **C shape.** With identical first fits, the fixed fourth pair
  gave 137.0% mean error, the old grid 19.9% and the original free
  choice 70.6%. No fit of this shape passed the data check.
- **Asymmetric.** The fixed sequence helped here. At four to six
  pairs its mean error was 12.47% against 16.27% on the old grid.
  A useful fallback for one shape failed badly on others.

### Did the sixth reading force the jump on the peanut?

No. The [post hoc check](../../../../experiments/choose_next_pair/check_previous.py)
evaluated each previous answer unchanged on **all** the new data.
No fit was restarted or replaced. Both fixed-path peanut answers at
five pairs predicted all six pairs far better than the new fits.

| Noise draw index | Five-pair answer on all six | New fit on all six | Previous area error | New area error |
|---|---:|---:|---:|---:|
| 2 | 386.25 | 12,236.21 | 9.80% | 229.88% |
| 3 | 349.94 | 12,176.82 | 10.77% | 228.48% |

Smaller measured misfit is better. Even the previous answers failed
the data check. [Four of 119 distinct transitions](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/previous.json)
had a previous answer better by more than one unit at both resolutions.
The other two were the peanut at four pairs under the original grid
and free selectors in draw 2. This issue predates the fallback.
The C-shape failure at pair four did not show this reversal.

## Results of the five policies

Mean area error is missing plus excess area over true area, capped
at 200%. Each shape, draw and count has equal weight.

| Policy | Four pairs | Five | Six | Mean | Time per choice |
|---|---:|---:|---:|---:|---:|
| Fixed sequence | 34.12% | 19.72% | 45.64% | 33.16% | 0.09 ms |
| Original grid | 16.39% | 14.52% | 13.22% | **14.71%** | 66.2 ms |
| Original free | 24.83% | 14.58% | 13.35% | 17.59% | 308.4 ms |
| Checked grid | 34.20% | 19.80% | 45.59% | 33.20% | 20.8 ms |
| Checked free | 34.18% | 19.76% | 45.59% | 33.18% | 67.2 ms |

The checked grid and checked free policies lost 18.49 and 15.59
percentage points respectively against the original policies. Each
won on two of six shape means, below the [planned](plan.md) four.
Uncapped means were 34.78%, 14.71%, 17.59%, 34.82% and 34.80%
in table order. Every returned shape was valid. The original free
search had five refinement warnings on the C shape, all status 2.
Its best evaluated candidates were retained.

### On the same usable starting fits

The circle and kite passed in both draws. At pair four the checked
grid gave 2.570% mean area error and checked free gave 2.514%.
The 0.056 percentage point improvement fell short of 0.25. Only
two shapes had usable starts, below the planned three.

Over pairs 4–6 on those two shapes the checked grid gave 1.984%,
checked free 1.919% and fixed 1.872%. All 12 active free choices
were effectively coincident. Six were exact and six within 0.00001°.
For active decisions only, grid and free took 62 and 201 ms each.

### What the checks changed

Each checked arm had 12 active decisions and 24 fallbacks, all for
failed data checks. Each scored the centre with one alternative 11
times and with two once. All 50 contributions passed the geometry,
uniqueness and measured data checks at both resolutions. The original
grid and free selectors used out-of-range alternatives in 17 and 18
of 36 decisions. Their accuracy here does not validate those states.

## Evidence and scope

- [Settings and hashes](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/run.json)
  · [steps](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/steps.jsonl)
  · [summary](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/summary.json)
  · [field checks](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/checks.json).
  Run on 28 December 2026, 16:19:44 to 16:21:38 UTC, in 113.47 seconds.
- The [serial comparison](../../../../experiments/choose_next_pair/compare_checked.py)
  used the planned six TG-002 shapes, two fresh draws, contrast 4,
  one centred start and the earlier modal Müller and slider warm-up.
  All policies used the same ten-number fit with the constrained
  continuation. Only the selection rule differed.
- Of 180 choices plus 12 common starts, 131 distinct histories needed
  fits. They took 56.97 seconds including 49 continuations. Earlier
  readings and identical histories were checked. No workers.
- Sixteen tests passed. Independent checks reproduced each retained
  state's misfits from the measured prefix, confirmed every fallback
  and verified the means and hashes. The largest relative difference
  in the field checks was below 2 in 10 trillion. These results apply
  to scattered fields with the direct field removed.
- [Selector](../../../../experiments/choose_next_pair/checked_rule.py)
  · [figure from saved steps](../../../../experiments/choose_next_pair/plot_checked.py).
  Both are experimental. No default inverse settings changed.

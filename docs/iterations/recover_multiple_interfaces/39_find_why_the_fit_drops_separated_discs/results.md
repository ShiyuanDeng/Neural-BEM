# Results: the fit drops separated discs in its search, mostly at the held-out rule; look-ahead brings part back

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md) and its addendum.
**Development rows only: the 360 rows of activity 38, every one seen with its truth. Nothing here is evidence of an advantage.**
Nothing under `solvers/` changed. No run failed.

## Answer

1. **Cause.** Of 226 rows where the committed fit is worse than the April network, 196 are runs that stopped with nothing (137) or with too few bodies (59). 173 of those stopped on the held-out rule and 23 on a collision.
2. **Objective or search: the search.** Started from the true discs, the fit's last stage stays there, with a mean image error of **0.228** over the 360 rows against the committed fit's **0.715**. That holds at +1.0 (0.195) and at +2.0 (0.173).
3. **The held-out rule refuses true discs.** Offered the exact discs one at a time, strongest first, with no fit, it refuses one on **136 of 360 rows**: never with one disc, on 51 of 120 rows with two, on 85 of 120 with three.
4. **One driver switch passes the selection rule: look-ahead.** Mean image error 0.665 against 0.715; gain +0.050, interval +0.023 to +0.080; the one-disc guard holds. It is named for the blind retest, activity 40.
5. **What stays open.** Above the training permittivity look-ahead changes little (0.839 at +1.0, 0.947 at +2.0, against floors of 0.195 and 0.173). There the first body is born outside every true disc on 67 of 72 rows, and no driver switch reached that.

| Over the 360 rows | Mean image error |
|---|---|
| Floor: the fit's last stage from the true discs | 0.228 |
| Selector of activity 38 | 0.627 |
| **Look-ahead** | **0.665** |
| April network | 0.676 |
| Joint held-out gain | 0.695 |
| Second site | 0.711 |
| Committed fit | 0.715 |
| More work | 0.717 |

No figure was drawn for this activity.

## Step 1: the cause of each loss

From the saved activity 38 records; no fit. A loss is a row where the fit's image error is above the April network's.

| Group | Rows | Losses | No body kept | Fewer bodies than discs | First body born outside every true disc |
|---|---|---|---|---|---|
| Control | 72 | 35 | 15 | 32 | 12 |
| +0.5 | 72 | 39 | 24 | 42 | 56 |
| +1.0 | 72 | 54 | 38 | 49 | 67 |
| +2.0 | 72 | 58 | 51 | 59 | 67 |
| Noise 30% | 72 | 40 | 14 | 40 | 9 |
| **All** | 360 | **226** | 142 | 222 | 211 |

| Main cause of a loss | Losses | Mean of all 360 if these rows scored as the April network |
|---|---|---|
| **Nothing returned** | 137 | 0.651 |
| **Too few bodies** | 59 | 0.674 |
| Local minimum or shape | 19 | 0.709 |
| Start | 10 | 0.705 |
| Material at a bound | 1 | 0.715 |

**How the 196 "nothing" and "too few" losses ended:**

| The run ended on | Losses | Of them with nothing returned | Refused body born outside every true disc | One of the two held-out groups had passed |
|---|---|---|---|---|
| The held-out rule, at the work limit | 100 | 71 | 76 | 68 |
| The held-out rule, after a finished fit | 73 | 66 | 49 | 54 |
| A collision | 23 | 0 | 14 | – |

- **In 122 of the 173 held-out refusals one group of four receivers had passed and the other had not.**
- **The start limit is not the main cause.** The truth lies above it only at +2.0 (54 of these losses). At +1.0, where it does not, the fit still keeps no body on 38 rows.
- **By discs:** one disc 41 losses of 120 rows, two discs 81, three discs 104.

## Step 2: floors without search

360 truth-start refits, every one finished; 13 endpoints were not eligible and the true discs stood. Every true scene passed the solver's own spacing rule, the four close pairs included.

| Group | Floor from the true discs | Committed fit | April network | Losses where the search fails | Losses where the row cannot tell |
|---|---|---|---|---|---|
| Control | **0.183** | 0.483 | 0.358 | 26 | 9 |
| +0.5 | **0.201** | 0.644 | 0.620 | 39 | 0 |
| +1.0 | **0.195** | 0.861 | 0.877 | 53 | 1 |
| +2.0 | **0.173** | 0.952 | 0.988 | 58 | 0 |
| Noise 30% | **0.387** | 0.637 | 0.534 | 14 | 26 |
| **All** | **0.228** | 0.715 | 0.676 | **190** | 36 |

- **The fit as built can hold these bodies, at +1.0 and +2.0 too.** From the true discs it ends at the noise level of the row (median residual 0.046) with materials near the truth.
- **"The search fails":** the scene the fit returned misses the row by more than the noise allows, against the truth-start endpoint. That is 190 of 226 losses.
- **At 30% noise the row often cannot tell**: on 26 of 40 losses the returned scene fits the row about as well as the truth-start endpoint. There one view at that noise does not pin the scene down. Even the floor is 0.387.
- By discs the floor is 0.198, 0.226 and 0.259 for one, two and three discs.

**The held-out rule on the true discs, with no fit.** Rows on which the rule keeps every true disc, offered strongest first:

| Discs | Rows | Committed rule: every disc kept | Committed rule: the first disc kept | A joint rule over all eight receivers: every disc kept |
|---|---|---|---|---|
| 1 | 120 | 120 | 120 | 120 |
| 2 | 120 | 69 | 79 | 96 |
| 3 | 120 | 35 | 58 | 80 |
| **All** | 360 | **224** | 257 | 296 |

**So the rule stops the run on exact bodies.** With several discs, one true disc alone often does not lower the error on both groups of four receivers by a tenth, because the other discs still scatter into them. The first true disc is refused on 103 rows.

## Step 3: four driver switches, each alone

The driver with every switch off returns the saved activity 38 maps exactly, on 24 of 24 rows. Each switch ran once on all 360 rows; none failed.

| Switch | Mean image error | Gain over the committed fit, with its interval | One-disc rows: change of the mean | Guard | Passes |
|---|---|---|---|---|---|
| **Look-ahead** | **0.665** | **+0.050** [+0.023, +0.080] | +0.001 | holds | **yes** |
| Joint held-out gain | 0.695 | +0.020 [−0.004, +0.047] | −0.002 | holds | no |
| Second site | 0.711 | +0.004 [−0.006, +0.015] | +0.004 | holds | no |
| More work | 0.717 | −0.002 [−0.016, +0.011] | −0.023 | holds | no |

The interval is over 10,000 resamples of the 72 geometries, each with its five rows.

- **Look-ahead is the only one whose lower end is above zero. It is named for activity 40.**
- **Joint held-out gain** helps in the control (+0.076) and at +0.5 (+0.047) and hurts at +1.0 (−0.035). Its interval includes zero.
- **More work** was used 339 times and taken 319 times, and changed the mean by nothing. The work limit is where runs stop, not why.
- **Second site** was tried 376 times and kept 36 times.

**Look-ahead, by group and by discs** (a description):

| | Committed fit | Look-ahead | April network |
|---|---|---|---|
| Control | 0.483 | **0.356** | 0.358 |
| +0.5 | 0.644 | 0.588 | 0.620 |
| +1.0 | 0.861 | 0.839 | 0.877 |
| +2.0 | 0.952 | 0.947 | 0.988 |
| Noise 30% | 0.637 | 0.596 | 0.534 |
| One disc | 0.449 | 0.449 | 0.584 |
| Two discs | 0.774 | 0.668 | 0.685 |
| Three discs | 0.923 | 0.878 | 0.758 |

- It tried a second body 266 times and kept the pair 65 times. Rows with no body fall from 142 to 81. 47 rows get better, 18 worse, 295 stay the same.
- **It costs work:** 158,529 units over the 360 rows against the committed fit's 105,616.
- **In the control it brings the fit level with the April network.** That is on development rows, and the selector there is at 0.325.
- Three discs stay far behind: the switch can add one partner, and only while no more than one body is kept.

## Checks and failures

- **Fits: 1,848 of the 2,000 budget.** 360 floors, 48 with every switch off, 1,440 for the four switches. The investigation stands at 7,451.
- **A fault of mine, told in the plan's addendum.** The first 24 runs with every switch off lost their records to a fault in my record line; their maps were identical to the saved ones and are kept. They were run again.
- **A fault of order, also in the addendum.** I ran each switch on the 24 check rows, 96 fits, before pushing the addendum that fixes the list. I saw body counts, not scores. The four were already chosen from steps 1 and 2, and the driver holds no other switch.
- The selection rule was in the plan before any switch ran.

## Limits

- **Development rows.** Look-ahead was chosen on rows whose truth was open. Its gain is not a result until a blind test repeats it.
- **Separated true circles, simulated, one transmitter, one frequency.**
- **Four of six candidates were run.** The start ladder and the two birth sizes were not.
- **The floors use the truth.** They say what a search could reach with this objective, not what a method does.
- **"The search fails" is a reading against the noise share of the row**, a rule I fixed in the plan; another margin would move rows between the two columns.
- Driver switches only. The birth, the work allowance inside a fit and the gain thresholds live in `solvers/`.

## What this adds up to

1. **The fit's objective is sound on these scenes; its search is not.** The gap between 0.228 and 0.715 is search.
2. **The largest single cause is the stopping rule with several bodies.** A rule that keeps a body only if it lowers the held-out error alone will refuse true discs that need their partners. Look-ahead answers the simplest case of that and gains 0.05.
3. **Above the training permittivity the start is the open cause.** The score map puts the first body outside every true disc on 67 of 72 rows at +1.0 and +2.0, and the fit rarely recovers from there. A second site from the same map does not help. That is a `solvers/` matter.

Not started, for the coordinator to decide:

- **Activity 40**, the blind retest on a fresh seed with the frozen activity 38 pipeline and only the fit changed to look-ahead. It needs its own plan and go.
- A start that finds dense bodies, and a stopping rule made for several bodies at once. Both are `solvers/` matters.

## Evidence

- Plan and addendum: [plan.md](plan.md)
- Run folder: `results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/`
  - `causes/per_row.csv`, `causes/summary.json`
  - `floors/per_row.csv`, `floors_records.tar.gz`, `floors_maps.tar.gz`
  - `judge.json`, `changes_per_row.csv`, `changes_records.tar.gz`, `changes_maps.tar.gz`; the logs and state files
- Code: `experiments/find_why_the_fit_drops_discs/`: `causes.py`, `floors.py`, `driver.py`, `judge.py`
- The rows: [activity 38](../38_test_the_fit_off_the_training_distribution/results.md)

# Starting at zero gap improved the mean on three of six shapes

29 December 2026. [Plan](plan.md) · [Summary](../../../../results/active_sensing/2026-12-29_zero_gap_start/summary.json) · [Fits and readings](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)

The three starting pairs now have zero gap. For paired readings the mean area error across
three to six pairs fell from 19.81% with the old 10° starts to 16.64%. Most of this came from
C shape. Only three shape means improved, short of the planned four. Keep the default because
the user chose it for the theoretical setting. This comparison gives no general ranking of starts.

**Allowing every receiver to hear every transmitter helped most early.** At six pairs the old
placement rule gave almost identical area errors with and without the extra readings. Joint
placement gave the lowest mean at six, with a caveat about how we count almost identical links.

## Area and contrast recovery

A uses paired readings. B adds all distinct cross links at A's positions. C scores all new links
jointly when placing the next pair. The first column reuses [activity 11's 10° baseline](../11_rerun_without_the_material_limit/results.md).
All other columns come from the new 0° run. Each entry averages twelve fits.

| Pairs | Old A, 10° | A, 0° | B, 0° | C, 0° |
|---|---:|---:|---:|---:|
| 3 | 26.08% | 18.91% | 16.03% | 16.03% |
| 4 | 25.27% | 18.92% | 14.42% | 14.28% |
| 5 | 14.36% | 15.54% | 13.42% | 12.89% |
| 6 | 13.51% | 13.19% | 13.21% | 12.59% |

![Change in A's area error by shape and count](figures/start.png)

At every count and in every arm, **4 of 12 fits passed** the 95% data check at both resolutions.
Only circle and kite passed. All fits were valid. At six pairs 10, 8 and 10 of 12 were stationary
in A, B and C respectively. Extra readings did not resolve all fitting problems.

| Mean absolute relative contrast error, 0° starts | 3 pairs | 4 | 5 | 6 |
|---|---:|---:|---:|---:|
| A | 3.39% | 3.62% | 2.38% | 1.86% |
| B | 2.21% | 1.33% | 1.95% | 1.88% |
| C | 2.21% | 1.82% | 1.72% | 2.10% |

- B against A across three to six pairs gave 14.27% against 16.64% area error. B won on five shapes.
- C against B across four to six gave 13.25% against 13.69%. C won on circle, kite, peanut and star.
  Both comparisons meet the planned rule. With two draws per shape these are small-sample results.
- Three connected pairs gave 16.03% against 13.19% for six ordinary pairs. They lost on every
  shape mean despite both designs using six distinct links. The starting layout samples three sites.
  Six ordinary pairs can sample more sites and use three adaptive choices.

## Did the extra readings improve the views?

![Recovery and modelled information gain](figures/recovery.png)

At each paired A fit we estimated the reduction in local uncertainty in nats over A.
Repeat A weights the paired readings as if they had been repeated independently and evenly
to match B's distinct count. The numbers describe information at a common fit. They cannot
separate causes of actual area error without fitting a repeat control.

| Pairs | Repeat A | B | B minus repeat | C |
|---|---:|---:|---:|---:|
| 3 | 3.46 | 3.16 | −0.30 | 3.16 |
| 4 | 4.58 | 4.02 | −0.56 | 5.43 |
| 5 | 5.49 | 4.39 | −1.10 | 6.05 |
| 6 | 6.53 | 5.13 | −1.40 | 7.02 |

Repeating A predicted more information than B in 45 of 48 cases. Count alone covers the
average predicted gain. C scored above B at all 36 later steps but also acquired more readings.
The experiment does not isolate how much C benefits from the angles alone.

## When Tx and Rx separate

| Later choices from 0° starts | Exactly together | Gap above 0.001° | Above 1° | Above 90° |
|---|---:|---:|---:|---:|
| A and B, same positions | 15/36 | 3/36 | 3/36 | 3/36 |
| C | 0/36 | 36/36 | 19/36 | 15/36 |

All three clear separations for paired A came at pair six, on both peanut draws and one
asymmetric draw. C often put sensors far apart on circle and star. Both peanut draws instead
clustered near 205° to 210°. The median gap in C was 1.89°. Lines follow the shorter arc.

![Positions in both draws with 0° starting gaps](figures/angles.png)

**Fourteen of C's choices were only 0.0016° to 0.0031° apart.** The [duplicate rule](../../../../experiments/choose_next_pair/cross_pair.py#L46)
merges sites within 0.001°. Moving just outside that threshold turns three reciprocal twins
with the starting sites into three extra independent readings. At pair four this changes ten
links to thirteen. The abrupt score change can favour a tiny split. These cases provide weak
evidence for physically separating the sensors.

Of 36 joint searches, 21 had a refinement warning and 12 chose a result with a precision warning.
All 12 were among the 14 tiny splits. A had one winning refinement with a warning. Both
rules retained the best evaluated score. Neither used fallback. The experiment leaves open
how a strict one-angle rule or correlated noise would affect recovery.

| Pairs | A links | B links retained | B distinct by exact angles | C links retained and exact |
|---|---:|---:|---:|---:|
| 3 | 3 | 6 | 6 | 6 |
| 4 | 4 | 10 | 10 or 13 | 13 |
| 5 | 5 | 15 | 19 or 22 | 22 |
| 6 | 6 | 21 in nine cases, 26 in three | 26, 30 or 33 | 33 |

Each link gives five complex readings. The [older cross-pair study](../12_test_cross_pair_reception/results.md)
started with 10° gaps and nine links. The new 0° start has only six distinct links.

## What changed

The ring now starts at [0°, 120° and 240°](../../../../experiments/choose_next_pair/continuous.py#L16)
with Tx and Rx together. Later choices still allow independent angles with no minimum gap.
The [fixed fallback](../../../../experiments/choose_next_pair/checked_rule.py#L14) follows the same
prefix and keeps its earlier fourth pair. The old 10° starts are named `INITIAL_10`.
Use `--legacy-start` in compare_continuous, compare_checked or cross_pair to select them.
The last command reuses activity 11's paired data.

Other uses of 10° stay in place. The [36 sites](../../../../experiments/choose_next_pair/continuous.py#L19)
are spaced by 10°. The [rotate comparison](../../../../experiments/choose_next_pair/continuous.py#L124)
keeps the pair 10° apart. It also seeds a free search. The [joint search](../../../../experiments/choose_next_pair/cross_pair.py#L142)
tries a 10° seed as well as coincidence and its best grid choice.
The [older close rule](../../../../experiments/choose_next_pair/rules.py#L58),
[round zero](../../../../experiments/choose_next_pair/round0.py#L41) and frozen layouts are unchanged.

## Checks and evidence

The [32 tests](plan.md#commands-and-budget) passed before the run. On the first circle draw,
both initial fits gave two distinct, allowed nearby states and positive finite gains.
The largest relative discrepancy between the ten derivative columns and centred differences
was 6.61e-10. See the [saved checks](../../../../results/active_sensing/2026-12-29_zero_gap_start/start_checks.json).
These checks cover the simulated scattered field, without hardware leakage.

Settings followed the [plan](plan.md). Six TG-002 shapes, two draws each, contrast 4, one centred
start per fit. Five real frequencies with fixed noise, low-frequency modal Müller and slider warm-up,
then the ten-number ring fit without an upper contrast limit. B preserves A's measured values exactly.
Earlier readings stay unchanged as pairs are added. Repeated reciprocal links share one draw and
enter the fit and score once. Noise on distinct links is independent, including for very similar sites.
A new receiver can hear earlier transmitters on another firing. There is no time or energy constraint.

All [132 fits](../../../../results/active_sensing/2026-12-29_zero_gap_start/state.json) finished in 154 seconds on one CPU thread.
Selection took 11.33 seconds for A and 35.47 for C. The [field checks](../../../../results/active_sensing/2026-12-29_zero_gap_start/checks.json)
passed with maximum relative error below 2.25e-13. The report verified earlier and shared
readings exactly. All recorded input and code hashes matched. [Information records](../../../../results/active_sensing/2026-12-29_zero_gap_start/steps.jsonl).

## Added after the run on 29 December — did the nearby shapes change the choice?

On the [filmed circle](../10_visualise_grid_and_free_placement/results.md#the-nearby-shapes-on-the-circle-are-not-good-alternatives)
with **10° starts**, all three free choices moved less than 0.76° under either alternative.
Halving the nearby displacements twice, twice and three times respectively made both sides pass.
Keeping the filmed choices cost under 0.00075 nats each.

At each saved paired fit before choices 4–6, we repeated the free search using the fit alone,
then using the fit plus each original nearby shape halved until it passed at both resolutions.
If the fit failed, both alternatives used it alone. We held earlier readings fixed. Each cell shows
**moves above 1° out of six / largest loss in nats** from keeping the original pair under the new score.
Movement is the larger endpoint shift around the ring after matching reciprocal pairs.

| Shape | 0° fit alone | 0° shortened | Earlier 10° fit alone | Earlier 10° shortened |
|---|---:|---:|---:|---:|
| Circle | 1 / 0.021425 | 1 / 0.019039 | 0 / 0.000747 | 0 / 0.000684 |
| Kite | 0 / 0.000010 | 0 / 0.000006 | 0 / 0.000053 | 0 / 0.000029 |
| Peanut | 0 / 0.000729 | 0 / 0.000729 | 0 / 0.001055 | 0 / 0.001055 |
| Star | 0 / 0.000185 | 0 / 0.000185 | 1 / 0.052157 | 1 / 0.052157 |
| Asymmetric | 0 / <0.000001 | 0 / <0.000001 | 0 / <0.000001 | 0 / <0.000001 |
| C shape | 0 / <0.000001 | 0 / <0.000001 | 0 / 0.000030 | 0 / 0.000030 |

Both alternatives moved the same two choices above 1°. With 0° starts the circle's sixth pair on
draw 2 moved from 326.48° to 293.16° or 293.28°. With 10° starts the star's fourth pair on draw 3
moved from 89.50° to 196.12°. Its fit failed the check. Under the original score, switching to
these alternatives cost at most 0.00875 and 0.01340 nats respectively. The [rescore](../../../../experiments/choose_next_pair/rescore_nearby.py)
verified all 72 saved scores. [Full comparisons](../../../../results/active_sensing/2026-12-29_zero_gap_start/rescore_nearby.json) took 18 seconds.
No new fits, so the effect on final recovery remains unknown.

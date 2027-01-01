# Joint failed before buying a fourth link

1 January 2027 · [Plan](plan.md) · [45 failure histories and raw links](cases.md) · [Offline scorer](diagnose.py) · [18](../18_screen_new_shapes/results.md) · [20](../20_repair_crossed_fits/results.md) · [21](../21_recheck_crossed_fits/results.md)

**Revise the joint work limits first.** All 41 development failures of
111 stopped with three links. Five crossed pairs passed 39 of those 41.
The two shared failures were concave star 5. The fixed method finished
its schedule both times. Its problem was poor shape recovery, even when
material error was small.

## Where joint spent time

These are saved development runs from different activities, matched by
object and draw. They differ in layout, release, frequency choice and
work limits. Runtime varies across runs. No causal speedup follows from
the comparison. Both had 5 links, 25 readings and .9265184944 s available.

| Group | N | Mean loss | Warm-up s | Online s | Choosing s | Factors / RHS | Paid links |
|---|---:|---:|---:|---:|---:|---:|---:|
| 111 failures | 41 | .8819 | .6504 | .8827 | .0085 | 165 / 1579 | 3.00 |
| 111 successes | 23 | .0529 | .2817 | .8806 | .0307 | 437 / 5231 | 3.43 |
| Five on the 41 | 41 | .0852 | .2203 | .5265 | 0 | 142 / 2639 | 5.00 |
| Five failures | 2 | .3150 | .2297 | .6200 | 0 | 131 / 2445 | 5.00 |
| Five successes | 62 | .0596 | .2035 | .4751 | 0 | 133 / 2474 | 5.00 |

Joint failures included 14 concave stars, 12 narrow notches, 10 fine
lobes and 5 smooth cases, each family out of 16 draws. Fourteen
warm-ups ended at the deadline before a checkpoint, averaging .888 s.
Their saved error ends in `release.Deadline`. No shape was returned.
The other 27 all missed the .25 overlap threshold and 18 also missed
the 20% material threshold. Their mean warm-up was .527 s.

One stopped during frequency choice. The other 26 stopped while fitting
stages 1–5, respectively 6, 6, 4, 5 and 5 times. The returned estimates
used those stages 9, 5, 3, 8 and 2 times. An interrupted stage can
leave an earlier answer. Three links alone do not imply failure.

| Completed stages in failed 111 runs | Count | Accepted | Trials | Total fit s |
|---|---:|---:|---:|---:|
| 1 | 21 | 474 | 850 | 2.143 |
| 2 | 14 | 42 | 153 | .566 |
| 3 | 11 | 207 | 447 | 2.189 |
| 4 | 5 | 69 | 181 | .878 |
| 5 | 0 | — | — | — |

**Where extra work might be avoidable.** Of 1,631 recorded trials,
839 did not yield accepted steps. Twelve stages used 180 trials and
.344 s collectively without accepting a single step. No successful
joint run had such a stage. Counted trials include rejected proposals.
The whole-stage time includes checks and cannot be counted as a saving.

The [driver](../../../../experiments/joint-inversion/local/release.py)
retained stage endpoints and counts. Partial stages lack complete counts.
No saved per-trial residual, trajectory or timing establishes when useful
progress stopped. Rejections may be needed to find a valid next step.
Residuals below use squared misfit per real component in noise units.
Each new band changes the data, so consecutive residuals are not a
within-stage convergence curve.

## Development concave star 5

| Method and draw | Loss after warm-up | Stage 2 | Stage 3 | Stage 4 | Stage 5 | Returned material error |
|---|---:|---:|---:|---:|---:|---:|
| Five, 0 | .2817 | .2787 | .3209 | .3037 | invalid | 5.34% |
| Five, 1 | .2820 | .2795 | .3270 | .3300 | .3264 | 1.62% |
| 111, 0 | .3211 | .3173 | .3645 | .5420 partial | — | 15.66% |
| 111, 1 | .3081 | .3511 | .2900 | .4334 partial | — | 1.33% |

Five fit the first two bands at residuals below 1.21. Stage 3 moved
roughly a fifth of the outline area by the overlap measure, worsening
loss on both draws. At stage 4 residuals reached 181.67 and 148.80.
The fine checks gave 181.89 and 148.41. More mesh resolution alone
looks unlikely to explain the miss. No saved stage passed the loss limit.

Stage 5 spent 111 and 122 ms, four accepted steps in twelve trials each.
Draw 0 fell back to stage 4. Draw 1 gained only .0036 in loss.
The returned outlines missed 18.1% and 22.1% of true area and added
17.7% and 15.6% outside it. Centroid errors were 5.7 and 5.5 mm.
This suggests a persistent shape mismatch. The logs cannot distinguish
an inadequate basis from convergence to the wrong outline.

Joint held 12 numbers through stage 3. That stage took 273 and 318 ms
for 30/39 and 22/49 accepted steps/trials. The partial fourth stage moved
the outline substantially and worsened both losses. Its residuals were
51.78 and 69.01. On draw 1 material improved from 4.80% error to 1.33%
while loss rose from .2900 to .4334. Both fits ran out of time.

## One proposed development test

Give 111 [five's work schedule](../../../../experiments/joint-inversion/local/repair.py)
as a single treatment. Cap warm-up at six iterations and each prefix at
six accepted steps or twelve trials, including the private frequency
models in [menu.py](../../../../experiments/joint-inversion/local/menu.py).
Keep its acquisition and decision rules unchanged. Check the caps on
actual selected frequencies. Run unchanged 111, bounded 111 and five
interleaved on the same development objects and noise. Match the clock,
hardware, starts, exposure limits, fallback, and instrumentation.

Predict fewer missing answers and more fourth links. Require fewer
failures and lower mean loss than original 111. Judge competitiveness
against five separately using loss, failures, actual time and readings.
Record trial time, objective, residual, acceptance and checkpoint changes
equally for each arm. Do not use truth to stop. This is a recommendation
only. The coordinator owns the next assignment.

## Regression observation only · original concave star 29

Both five runs reached every stage with all 25 readings. Draws 0 and 1
took .8593 and .7461 s, 204/3905 and 159/3005 factors/RHS respectively.
The loss after stage 3 was .2565 and .3091. Stage 4 moved the outlines
by .2217 and .2383, ending at .2609 and .2717. Stage 5 took 189 and
129 ms, returning .2593 and .2677. No saved stage cleared .25.

On draw 0 the last stage reduced material error from 8.73% to 1.54%
despite little overlap gain. On draw 1 it stayed near 15.7%. Final
residuals were 74.86 and 265.23. Boundary p95 was 24.6 and 38.9 mm.
Draw 1 added 28.2% outside the true area and missed 6.1%. The last
stage had four accepts in twelve trials. Small overlap change alone
would have missed the material improvement on draw 0.

No regression setting was selected or changed. The independent new
block was unopened. Offline checks reproduced the scores of all valid
returned failures and reconciled work counts on all 45 traces.

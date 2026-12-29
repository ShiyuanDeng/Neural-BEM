# The expanded range held 97 whole kites in 100 attempts

29 December 2026 · [Plan](plan.md) · [Review](review_plan.md) · [Counts][summary] · [All draws][draws]

**97 of 100 hits at 5.697 mm mean width** clears the mark of 91.
The two-sided 95% Wilson interval is 91.5–99.0%. Under the planned
one-sided 5% test this shows at least 90% coverage for this kite,
material, sensor layout and noise model. It cannot confirm 95%.
A hit requires all 4,096 sampled points, including boundaries. It
says nothing about gaps between samples.

**The search missed 0 of 94 passing truths at 5.821 mm mean width.**
The two-sided 95% Wilson interval for this miss rate is 0–3.93%.
No range was missing. The scattered stand-ins forecast **92.72 hits
against 94 observed** on those same 94 draws at 5.821 mm. That is
the sum of the 94 fractions saved [before scoring][frozen].

## What the plain bands did

Each cell gives whole hits over attempts and the mean width in mm.
Both plain bands use constant distance on either side of the fit.
Widths are area divided by fitted perimeter. All draws have widths.

| Band | All draws | Truth passes | Truth rejected | Misses beyond 0.25 mm, all draws | Worst miss, mm |
|---|---:|---:|---:|---:|---:|
| Expanded | 97/100 · 5.697 | 94/94 · 5.821 | 3/6 · 3.743 | 2 | 0.566 |
| Plain, matched per fit | 92/100 · 5.697 | 90/94 · 5.821 | 2/6 · 3.743 | 3 | 1.440 |
| Plain, fixed from draw 0 | 98/100 · 5.660 | 93/94 · 5.660 | 5/6 · 5.660 | 1 | 0.760 |

The expanded range won five times against the matched band and lost
zero times at 5.697 mm mean width each. The two-sided exact paired
test gives **p = 0.0625**. These draws show no clear benefit from
where the search puts the width at the planned 5% level. The matched
band still needs that search to choose its width.

One search on draw 0 of this same kite, layout and noise level set
the fixed width of 5.660 mm. After that, the fit alone was enough
here. The fixed band covered draws 11 and 18
where the expanded range missed, but missed draw 44 where the expanded
range reached farther. Both missed draw 84. One extra hit overall gives
little reason to prefer either on coverage alone.

| Width across 100 fits, mm | Mean | Median | Min–max | At most 4 mm |
|---|---:|---:|---:|---:|
| Expanded and matched | 5.697 | 5.869 | 2.963–6.977 | 4 |
| Fixed | 5.660 | 5.660 | 5.660–5.660 | 0 |

Widths matched to within 0.000001 mm on every fit. The smallest
constant **half-width** needed for each whole truth is in
[`required_half_mm`][draws]. Its mean was 1.641 mm, median 1.601,
range 0.566–3.590. This uses truth only for scoring. All three bands
were sized beforehand.

## The range narrowed when the fit was worst

The [reviewer's recount](review.md#2-what-the-records-add) sorted
draws by the sum of squared noise components in noise units. The
quietest quarter had the widest mean range. The noisiest quarter
had the narrowest, even though its fits needed the most room.

| Noise quarter | Expanded mean width, mm | Mean plain half-width needed, mm | Whole hits |
|---|---:|---:|---:|
| Smallest | 6.39 | 1.47 | 25/25 |
| Second | 5.93 | 1.42 | 25/25 |
| Third | 5.63 | 1.70 | 25/25 |
| Largest | 4.84 | 1.98 | 22/25 |

The rank correlation of width with noise size was −0.79 and with
needed half-width was −0.12. A poor fit leaves less room under the
fixed misfit limit for other outlines. All three misses came in the
noisiest quarter. The width measures how much passing shapes differ
and can mislead as a guide to how far the fit is from the truth.

## Where the expanded range missed

All three misses were among draws where the true state exceeded
43.773 rounded at both resolutions. Their fits passed. All 16 initial
sides bracketed the limit on each and each range stopped growing.
The six rejected truths were draws 11, 18, 20, 23, 46 and 84.
A band made from many passing shapes can still hold a rejected outline.

| Draw | True misfit, larger | Width, mm | True points outside | Worst miss, mm | Scattered held | Edge held |
|---|---:|---:|---:|---:|---:|---:|
| 11 | 57.545 | 3.913 | 51 | 0.064 | 91/92 | 98/100 |
| 18 | 49.473 | 3.074 | 333 | 0.252 | 31/32 | 98/100 |
| 84 | 60.962 | 2.963 | 347 | 0.566 | 34/34 | 99/100 |

Draws 18 and 84 exceeded 0.25 mm. The rejections mean the three
truth misses alone cannot establish a search failure. The stand-ins
do show omissions among other passing states, even on these draws.

| Stand-ins | Passing shapes held | Mean width per passing shape, mm | Misses | Beyond 0.25 mm | Worst miss, mm |
|---|---:|---:|---:|---:|---:|
| Scattered around fit | 13,896/14,096 | 5.789 | 200 | 85 | 1.052 |
| Pushed toward limit | 9,167/9,998 | 5.697 | 831 | 472 | 1.775 |

Each draw supplied 150 scattered states and 100 edge directions.
904 scattered states and two edge directions (draws 52 and 59)
did not yield passing states. Only passing stand-ins were checked,
at 1,024 points each. The edge check found omissions on every draw.
These local examples never enlarged the range.

## Stops and failures

All 100 fits passed and were stationary. No fit, search, diagnostic
or scoring job failed. All 100 returned a range at 5.697 mm mean width.
On 93 draws the range stopped growing by the two-start check
(90/93 whole hits at 5.666 mm). Draws 3, 5, 12, 32, 33, 59 and 98
still grew (7/7 at 6.111 mm). All stayed in the main count.

- Of 1,600 initial sides, 1,392 bracketed the limit, 186 stopped in
  the solver across 94 draws, 21 stayed open and one reached a geometry
  limit while passing (draw 67). For the separate rise of 3.84, nine
  sides lacked a crossing and 1,591 bracketed it.
- Across both profile checks, 651 targets stalled, 453 failed the fine
  convergence check and 50 hit the step limit. The remaining targets
  were 11,923 passes and 3,597 over the limit.
- Of 25,600 expanded endpoints, 1,076 reached the evaluation limit,
  four stopped on a short step and 24,520 on a small gain. Speed-edge
  contacts numbered 75 and can overlap these stops. No side remained
  stuck across all four starts under the planned motion check.
- The matched band missed draws 2, 11, 18, 44, 46, 51, 53 and 84.
  The fixed band missed 44 and 84. [Scores][scores] include the
  distances and [archived records][raw] retain every individual stop.

## Run record

Ran `d7e87848d` on 29 December 2026 from 21:09:43 to 21:18:54 UTC.
The [runner][runner] used 12 CPU workers, one numerical thread each,
no time limit. [Elapsed time][state] was 551 seconds and worker CPU
time 6,274 seconds. Placement could share the machine, so elapsed
time is specific to this run.

Used TG-002 kite at contrast 4, three coincident pairs at 0, 120 and
240 degrees, five real frequencies, independent Gaussian noise of
SD 0.0004445 per component and one centred start with recovered
material. The [timing draw](timing.md) was excluded. The search,
seeds and pass mark stayed frozen. The roster was classified before
scoring once. Further search changes need fresh draws.

[summary]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/summary.json
[draws]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/draws.csv
[frozen]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/classification.json
[scores]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/scores.json
[state]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/state.json
[raw]: ../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/receipts.tar.xz
[runner]: ../../../../experiments/test_kite_coverage/run.py

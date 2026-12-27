# When an extra shape term helps

27 December 2026. **Use the wider family as a sensitivity check.**
It restored most band hits for a known omission on a fresh object. Each of
its candidate bands there carried a warning. With a different omission
both families missed every outline.

![Coverage, missing returns, physical errors and widths on the paired draws](figures/bands.png)

## Primary result

The [plan](plan.md#L71) specified one test before any new observations.
On 100 fresh measurements of one object containing order +2, A returned
96 candidates and covered the sampled outline 3 times. C returned 99
and covered it 94 times. A candidate passes the minimum and data checks.
A further warning can still prevent a trusted return.

| Local fits, new +2 | A | C |
|---|---:|---:|
| Checked minima | 100 | 100 |
| Covering bands per 100 attempts | 3 | 94 |
| Hits among candidates | 3/96 | 94/99 |
| Wilson 95% range among candidates | 1.1–8.8% | 88.7–97.8% |
| Candidates without warnings | 96 | 0 |
| Separate area hits among candidates | 93/96 | 95/99 |
| Separate permittivity hits among candidates | 90/96 | 96/99 |

Across all 100 paired draws C gained 91 covering answers and lost none.
The [one-sided exact test][test] gives p = 4.04e−28. This tests the
direction of the change for this object under repeated noise. It cannot
establish a population coverage rate or support an automatic switch.

On the 96 draws with both candidates, three bands covered in both
families, 88 only in C, none only in A and five in neither. The other
three gains came from draws with only a C candidate. One draw had neither.

C reduced the worst normal error in 82 of the 96 pairs. The median fell
from 1.14 to 0.81 mm. The median arc-weighted half-width grew from 0.88
to 1.25 mm. The median ratio was 1.43. Both accuracy and width changed.

## What the controls say

Each row uses 100 attempts. Fractions show hits among candidates.
The next column counts candidates that passed every warning check.
The last column counts pairs with both candidates. Only the fresh
+2 row with a local start was the primary test.

| Object and start | A hits | C hits | Without warnings A, C | Both |
|---|---:|---:|---:|---:|
| Fresh base, local | 95/99 | 94/99 | 99, 0 | 99 |
| Fresh +2, local | 3/96 | 94/99 | 96, 0 | 96 |
| Fresh −4, local | 0/90 | 0/95 | 90, 0 | 90 |
| Fresh +2, circle search | 3/95 | 93/98 | 95, 0 | 95 |
| Earlier 1, MANY, base | 97/100 | 72/91 | 100, 0 | 91 |
| Earlier 1, MANY, +2 | 29/100 | 67/86 | 100, 0 | 86 |
| Earlier 2, MIDDLE, +2 | 0/72 | 93/100 | 72, 33 | 72 |
| Earlier 2, MANY, +2 | 0/42 | 97/99 | 42, 81 | 42 |

The fresh rows share the same standard noise draws. The circle search
used one centred 65 mm start per available draw and the same projected
endpoint for both refits. Its similar result uses the same measurements.
It gives a check on the starting point, with no independent replication.

With no extra term, C increased the fresh median worst error from
0.52 to 0.82 mm. With −4 it grew from 4.23 to 4.58 mm. The median
reduction in noise-scaled squared error on shared candidates was 4.27
for −4 and 4.87 for +2. A lower misfit alone cannot select the family.

In the −4 control all 90 A candidates passed the warnings. Area covered
in 83 of them and permittivity in 82, despite zero outline hits.
An omitted term can defeat the band while leaving plausible scalars.

The four earlier settings were chosen after seeing [the failures][old].
On object 1 with +2 the median error **increased** from 1.11 to 1.65 mm
on 85 comparable pairs. Half-widths rose from 0.98 to 2.37 mm on all
86 shared returns. More hits need not mean more accurate shapes.

Object 2 on MIDDLE shows a different effect. Across both sets of 100
minima the mean signed log-permittivity error in estimated standard
deviations fell from +1.41 to +0.25. Empirical scatter divided by the
root mean predicted variance was 1.02 in both. Most of the change was
in bias. On MANY the 81 C candidates without warnings had 79 band hits.

## Why the warnings matter

All 99 fresh local +2 C candidates failed the [straight probe check][warn]
on the weakest scaled direction. The median largest ratio of actual
to predicted rise across joint probes was 19.24. The allowed range
is 0.5 to 2. For the two scalar endpoint checks the range was 0.942
to 1.086. Those directions ask different questions.

On −4 the corresponding median largest ratio was 18.93. A warning
alone cannot tell a nearly covering band from one that never covers.
The split by direction is descriptive, added after scoring. No warning
threshold, fit or decision was changed. A constrained profile would
test how much of this straight-line rise remains after refitting.

## Design and independent checks

A fits seven outline coordinates and log permittivity. C frees the two
components of +2 as well. [Both starts][fit] represent the same curve.
The fresh base has centre (−28, 128) mm, radius 32 mm and permittivity
11.5. Local runs supply this base, including material, as an oracle start.

The fresh MANY data have 80 real components. We added independent
Gaussian errors with known standard deviation 5% of the clean component
RMS. The +2 amplitude was 10% of radius. The −4 control was 8%.
C contains the first term by design. Both families omit the second.

The [plan](plan.md#L48) fixed the noise seeds, refits and checks. Doubling
the nodal reference from 128 to 256 changed the fresh fields by at most
2.06e−15 relatively. Modal differences at truth were below 7.16e−13
in total noise units at both 24/48 and 48/96 cutoff and workspace.

The [scoring code][score] uses separate 1.96 standard deviation ranges
on the log scalars and the unchanged [simultaneous multiplier][multi].
It projects 4,096 true samples onto the fitted curve, interpolating
widths from 512 nodes. Using every eighth true sample changed no decision.
Hits do not prove containment between nodes.

Four C projections on object 1 did not make one ordered circuit, three
on the base and one with +2. They count as no covering answer. Error
comparisons exclude both members of those four pairs. Width comparisons
retain all shared candidates.

The [independent check][verify] recomputed scalar errors, standard
deviations, band multipliers, mean widths and counts for all 800 pairs.
A conservative disk bound confirmed all 200 misses at the checked
−4 minima and all 97 A misses at the fresh local +2 minima.
It gives sufficient evidence for a miss. It cannot prove a hit.

After scoring I checked all 200 primary minima again by [bisecting][bisect]
the distance derivative around the nearest of 512 fitted samples.
This independently reproduced the projection at 4,096 true samples
per fit, including the winding test, both maximum errors and every
band decision. No fit or scoring rule changed.

All 400 earlier A records reproduced the original scalar scores and
band decisions exactly. The [rates][csv] give conditional and per-attempt
Wilson intervals. The [full results][report] include paired gains and
losses, warnings, conditioning, widths, scalar scatter and bias,
and comparisons with the misfit at truth when represented.

## Execution and failures

The [first launch][manifest] at 20:42:32 UTC stopped before the first
circle solve. The [dispatch error](interruption.md) and 14 completed
local fits are preserved. The [continuation][resume] ran from 20:44:12
to 20:55:00 UTC on 12 low-priority single-thread CPU workers.

No started slot was retried. Search draw 0 counts as missing for both
families. The other 99 searches projected successfully. The 120 CPU
second limit for each family included the full common search time.
The 1,200 new refit slots yielded 399 finished A fits and
796 finished C fits, three C timeouts and two missing starts.

All three timeouts were on object 1, one on the base and two with +2.
The other C losses there were 17 edges and three fits without a minimum.
The saved [phase records][records] distinguish losses from minima above
the data threshold. The default path was unchanged.

The new phases used 7,294.31 CPU seconds counting each search once,
plus 3.07 for preparation. Recorded work includes 626,454 factorisations,
4,804,612 forward right-hand sides and 71,808 reciprocal solves with
553,744 right-hand sides. Preparation added 60 factorisations and 480
forward right-hand sides. Four records have incomplete work counters.
These figures are lower bounds. No recorded solve failed.

Use the [plan commands](plan.md#L121) for the offline report and
verification steps. Run `"$python_exe" -B -m experiments.check_a_wider_shape_family.figures`
for the chart. The [scores][scores], [verification][checks], [log][log]
and [hashes][hashes] preserve the full comparisons.

[old]: ../03_check_local_coverage/results.md#L90
[warn]: ../../../../experiments/quantify_shape_uncertainty/pools.py#L195
[fit]: ../../../../experiments/check_a_wider_shape_family/fit.py#L79
[multi]: ../../../../experiments/quantify_shape_uncertainty/spread.py#L24
[score]: ../../../../experiments/check_a_wider_shape_family/report.py#L64
[test]: ../../../../experiments/check_a_wider_shape_family/report.py#L189
[verify]: ../../../../experiments/check_a_wider_shape_family/verify.py#L92
[bisect]: ../../../../experiments/check_a_wider_shape_family/verify.py#L53
[manifest]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/manifest.json
[resume]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/continuation.json
[csv]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/coverage.csv
[report]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/report.json
[records]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/records/
[scores]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/scores.jsonl.gz
[checks]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/verification.json
[log]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/resume.log
[hashes]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/sha256.txt

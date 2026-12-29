# Review of the plan: the kite coverage test

reviewer-fable, 29 December 2026. Reviewed before the 100 draws: [plan](plan.md) (`dc6205bbe`, basis
line changed in `16b4cd206`), the [runner](../../../../experiments/test_kite_coverage/run.py),
[bands and stand-ins](../../../../experiments/test_kite_coverage/bands.py), the
[report](../../../../experiments/test_kite_coverage/report.py) and the [timed draw 0](timing.md) (`d4cf7efbb`).

**Basis.** The coordinator's brief to me says this is a follow-up under the Iterations rule of
`AGENTS.md`, not a user approval. The plan now records a later "go" from the user. Make the two agree.

Read only. No draw, fit or solve was run. I read the saved records of draw 0 and did binomial arithmetic.

## Verdict: run with the named changes

The plan follows all six points of [my list](../15_expand_the_passing_range/review.md). The method,
seeds and draws are sound and stay as they are. The changes fix wording and add counts from values
the run already saves. None needs a new timing.

## Required changes

1. **Do not repair the search after draw 0.** Run it frozen. In the report call a stable range
   "stopped growing", not "complete" (finding 3).
2. **Fix now what each count will be allowed to say** (finding 1):
   - 90 or fewer: coverage below 95% is shown.
   - 91 to 95: not shown to be below 95%. Not shown to reach 90% either.
   - 96 or more: at least 90%, at the one-sided 5% level.
   - Never "95% confirmed".
3. **Give the search its own line.** Among draws where the true state passes, a complete search
   misses none. Report those misses with their interval beside the count of all 100.
4. **Count misses by size as well.** Keep the strict whole hit as the main count. Add the count of
   misses beyond 0.25 mm, the search's own local tolerance, for the truth and for the stand-ins.
5. **Test the stand-ins' forecast.** Per draw, the share of passing scattered shapes that the range
   holds is a forecast for a passing truth. Sum it over the draws whose truth passes and report it
   beside the actual hits. It is saved before scoring already.
6. **Plain band: fix what a tie means, and add two rivals that cost no solve** (finding 2):
   - A tie means that where the range is wide or narrow adds nothing that 100 draws can show. It
     does not mean the search is not needed, since the plain band takes its width from it.
   - Add a band of one fixed width round every fit, 5.660 mm, taken from draw 0.
   - Save for each draw the smallest plain half-width that would hold the whole truth.
7. **No second scoring of draws 1 to 100.** If the search is changed afterwards, test it on new draws.

## Findings

### 1. The pass mark is right for the whole procedure and lenient for the search

The mark is coherent. In draw 0 the true state's misfit equals the noise sum of squares to seven
figures (36.894364). So the true state passes in 95% of draws, and the number rejected in 100 is
expected to be 5 (likely 1 to 10). A complete search that never holds a rejected truth scores 90 or
fewer with probability 2.8%. That is the stated false alarm.

Counting failures as misses is right. The claim is about the procedure, and dropping draws without a
range would select the easy ones. Keep the breakdown, and list fits that pass but did not settle apart.

What a pass can say is limited:

| True rate | Chance of 91 or more |
|---:|---:|
| 95% | 97% |
| 92% | 72% |
| 90% | 45% |
| 88% | 23% |
| 85% | 6% |

A bare pass at 91 does not show 85% at the 5% level, and 95 hits do not show 90% (5.8%). Hence change 2.

The mark is lenient for the search. Rejected truths are known at scoring, so the built-in 5% can be
taken out exactly. If 5 truths are rejected and 3 of them still lie in the range, the search may
miss 7 passing truths and pass. Hence change 3. With about 95 passing truths, no miss bounds the
miss rate below 3.1%. Three misses mean 1% to 9%.

### 2. The plain band is fair in size, not in cost, and the test of it is weak

Fair: same fit, same area per fitted perimeter to 0.000001 mm, same 4,096 samples, same boundary
rule, both frozen before the truth is read. I read the code and the draw 0 record: 5.660036 mm each.

Not fair in cost: the plain band's width is known only after the search has run on that draw. So
it cannot show that the search is unnecessary. It tests only whether the placing of the width
matters. A band of one fixed width chosen beforehand is the rival that needs no search.

Weak: with both hit rates above 90% few draws will differ. The sign test needs six differing draws
all one way to reach 0.05. Five give 0.0625. So "no advantage shown" is the likely outcome whatever
the truth. The smallest half-width that holds each truth gives a number where the sign test gives none.
In [activity 15](../15_expand_the_passing_range/review.md) the four truths needed ±1.7 to ±2.5 mm.

### 3. Draw 0: this is what the test should measure

The range held the true kite and was stable by the rule. The stand-ins still found shapes that
pass the data check and are not wholly inside it:

| Stand-ins | Passing | Held | Misses in mm |
|---|---:|---:|---|
| Scattered as fresh truths | 146 | 141 | 0.02, 0.02, 0.04, 0.08, 0.74 |
| Pushed to the edge of the check | 100 | 90 | 0.00, 0.01, 0.13, 0.16, 0.20, 0.22, 0.41, 0.53, 0.67, 1.32 |

Three readings of this:

- **Stable is not complete.** The rule says the last two starts added under 0.10 mm on average and
  0.25 mm locally. The third start added 0.241 mm locally, just inside. All four starts come from
  earlier passing endpoints, so they can agree and share a blind spot.
- **Most misses are hair-line.** Four of five scattered misses are at most 0.08 mm, on 1 to 4 of
  1,024 points. One is real: 0.74 mm on 31 points. Beyond 0.25 mm the range misses 1 of 146
  scattered and 4 of 100 edge shapes. Hence change 4.
- **It forecasts the test.** If draw 0 is typical, a passing truth is held 96.6% of the time (92%
  to 99%). The two saved kites of activity 15 gave 150 of 150 and 146 of 146. So expect about 92 to
  97 whole hits. That is mostly the band where a pass says little.

Do not fix it first, for three reasons. The question of the test is how often the found range holds
the truth, and gaps in the search are that question. A repair tuned on one draw needs a new
stability rule and a new timing, and would still be untested. Adding the stand-ins to the range
would use up the only independent check. The run costs 1.4 CPU hours and about ten minutes.

If the count fails, the stand-ins and the trace say which misses belong to the search. A better
search then goes to new draws (change 7).

## What was checked

| Point of my list for activity 15 | In the plan |
|---|---|
| Kites first, alone | Yes |
| Circles wait until settled | Yes |
| Pass mark fixed first | Yes, 91 of 100, Wilson interval |
| Width with every rate, plain band of equal width | Yes, matched per fit |
| Stand-in on each fresh draw | Yes, 150 scattered and 100 edge, never added to the range |
| Every draw kept, code committed before the first draw | Yes. Draw 0 ran on revision `dc6205bbe` |

| Other check | Result |
|---|---|
| Workers get readings only | Yes. The draw number seeds the stand-ins and nothing else |
| Classification saved before scoring | Yes, per draw and for the roster |
| Noise order and seeds | As the plan states: pair, component, frequency. Draw 0 is outside the test |
| No clock cutoff | None in the runner |
| A diagnostic or scoring error voids the pass claim | Yes, in the report code |
| Not checked | No draw was run. I did not re-run draw 0 |

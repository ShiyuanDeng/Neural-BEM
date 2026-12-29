# Review of the results: stopping at the noise level

reviewer-fable, 29 December 2026. Reviewed: [results](results.md) (`2788e0ebf`), the [plan](plan.md), the
[runner](../../../../experiments/choose_next_pair/noise_ladder.py) and the
[saved records](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/).
**I proposed this test** in [the review of activity 17](../17_add_frequencies_from_a_circle/review.md#5-one-next-test),
so section 3 looks for what flatters it.

[My check](review_check.py) ([output](review_check.txt)) reads the saved records and replays two finished paths,
one in each arm. No batch. It runs in the run's own environment, as the plan's command does.

## Verdict

1. **Every number recounts.** 17 and 13 of 21, 29 matched and one lower of 34, the six-pair means.
2. **All six misses of the saved-answer path fail their own data check.** No answer that reached the right
   valley fails it. From the circle two of eleven misses pass, so that arm cannot be trusted by its check.
3. **The failure and the resume changed nothing else.** The 95 finished paths are byte-for-byte as first saved.
   Two of them replayed under the final code are identical in every stage.
4. **The plan and its limits were pushed before the run.** Only the note on the interruption came later.
5. **The result is real but smaller than "17 of 21" sounds.** The 21 rows are eight histories, each of which I
   had already looked at. Without asymmetric it is 12 of 16. Star is 3 of 8.
6. **The decision: yes as the fit that scores the four shapes, not yet as the fit that places sensors.** Report
   flagged answers apart, and do not rank placements on star until it is fixed.

## 1. Recount

| Statement | From the records | Holds |
|---|---|---|
| From the saved answer 17 of 21, from its circle 13 | 17 and 13. The saved labels agree on all 96 | Yes |
| By shape, saved: peanut 6, star 1, asymmetric 5, C shape 5 | Same. Circle: 3, 4, 5, 1 | Yes |
| Of the 34 untouched: 29 matched, one lower, four higher | 29, 1, 4. From the circle 25, 0, 9 | Yes |
| The 14 reviewed: 11, 1, 2 and 12, 0, 2 | Same. Both arms give my single fits again on all 14, to the digit | Yes |
| Saved arm loses none of 22 all-at-once matches; circle arm loses one of 11 ladder matches | 0 of 22. One: C shape 3 at four | Yes |
| All misses of the saved-answer path fail their paired check | 6 of 6 on all 48 rows. Matched or lower rows that fail it: 0 of 42 | Yes |
| Circle arm: peanut 3 at four passes although it misses | Yes, and kite 2 at five too: 9 of 11 misses flagged | Yes |
| Mean area on the 21: saved 24.09%, 8.41% and 21.53% raw, 11.71% by the cost rule | Same | Yes |
| Earlier counts on the 21: all at once 11, ladder 8, cheaper of those 15 | Same | Yes |
| Six-pair means, both arms, raw and cost rule | All twelve | Yes |
| Six-pair unused scores against their own lines | Same, star 2 from saved 20.558 against 1.797 | Yes |
| Stage stops 183, 15, 39, 3 and 137, 40, 58, 5 | Same | Yes |
| Refusal test: both five-pair peanuts from the circle | Yes. Also five C shape rows there, and both five-pair stars from saved | Yes |
| Side count: the cheaper of the two arms matches 20 of 21 | 20 | Yes |

For scale on the 21 rows: all at once had 14.35% mean area error, the ladder as run 23.68%, and the fit started
from the right outline 4.38%.

## 2. The failure, the resume and the plan

| Step | Committed | Pushed |
|---|---|---|
| My review with the proposal (`8b426f764`) | 22:19:29 | 22:19:31 |
| Plan with all four limits (`9344cc3cb`) | 22:21:29 | 22:21:31 |
| Runner and tests (`9d8fc57f0`) | 22:23:16 | 22:23:18 |
| First launch, 22:23:19 to 22:23:27: 95 paths, one failure, no score | | |
| The 95 paths and the failure record (`09d27c6af`) | 22:23:48 | 22:23:51 |
| Runner fix and the plan's note (`0b8487c93`) | 22:24:17 | 22:24:19 |
| Resume, 22:24:21: the one missing path, then all scores | | |

- **Plan before the run: yes.** "11 of 21", "three or more of the 34", "15 of 21 or more" and "1.21 per real
  value" are in the plan as launched. One line changed before the launch (the test command). The 15 lines added
  afterwards are the note on the interruption.
- **Nothing scored before the fix.** The failure record holds 95 finished paths and no diagnosis.
- **Nothing else changed.** Between the failure commit and the report, the only search records added are the fit
  and forecast of C shape 2 at five from the circle. The only input whose hash changed is the runner.
- **The fix cannot touch a finished path.** It turns an error inside a damped trial into a rejected trial. A path
  that finished the first time met no such error. Replayed under the final code, peanut 2 at five from the saved
  answer and star 3 at four from the circle are identical to their first-launch records in every stage.
- **One thing to know.** The same replays in another Python environment differ in the last digits. The run and
  the plan name the environment, so this is not a fault, but the records are tied to it.
- The affected path is in the weaker arm, fails its check and is not adopted. It moves no headline number.

## 3. What makes it look better than it is

1. **The 21 rows are not 21 tests.** They are eight histories (four shapes, two draws). A row with four pairs
   holds the readings of the row with three. Every one of the eight contains a row I had looked at before I
   picked the path. So "untouched" means untouched rows of touched draws. No fresh draw has been run.
2. **Five of the 17 are asymmetric**, which every search matches. Without them: 12 of 16, against 8 for all at
   once and 8 from the circle. That is the honest size of the gain.
3. **Star is hidden in the total.** From the saved answer star is 1 of 4 on the new rows and 3 of 8 in all.

   | Shape, from the saved answer | Draw 2, pairs 3 4 5 6 | Draw 3, pairs 3 4 5 6 |
   |---|---|---|
   | Peanut, asymmetric | All match | All match |
   | Star | Miss, match, miss, miss | Miss, match, miss, match |
   | C shape | Miss, match, match, match | All match |
   | Circle, kite | All match or lower | All match or lower |

4. **My third test let star off.** I listed circle, kite, peanut and asymmetric for the refusal test. Both
   five-pair stars from the saved answer end with every trial refused, exactly the trap the stop was meant to
   cure. The test passes for that arm only because star was not on my list.
5. **"Match" means the right valley, not the truth.** At three pairs the right valley itself is 6.15% from the
   truth. On circle and kite the wide answers are worse than the ten-number ones (2.94% against 0.73%, 6.49%
   against 1.87% at six pairs), which is why the rule keeps the ten-number answer there.
6. **The noise level is known exactly** to the stop and to the data check. With real readings it would be
   estimated.

What does **not** flatter it: the saved arm does no worse on the rows I had not seen (30 of 34 at or below the
right valley's cost) than on the ones I had (12 of 14). The circle arm drops, 25 of 34 against 12 of 14.

## 4. The decision: this path as the fit in the placement and mixing comparisons

The rule: keep today's ten-number answer where it passes its own data check. Where it fails, run this path from
it (28 numbers, one frequency at a time, each early stage stopped at the noise level).

**What it does on the 48 saved rows.**

| Shape | Ten-number answer | The rule | Fit from the right outline | The rule by pairs 3, 4, 5, 6 |
|---|---:|---:|---:|---|
| Circle | 1.34% | 1.34% | 4.35% | Ten numbers kept on all 8 rows |
| Kite | 3.58% | 3.58% | 7.36% | Ten numbers kept on all 8 rows |
| Peanut | 13.17% | 5.06% | 5.06% | 6.1, 4.5, 5.3, 4.3 |
| Asymmetric | 19.25% | 4.60% | 4.60% | 6.3, 4.5, 4.0, 3.6 |
| Star | 36.18% | 11.11% | 3.81% | 16.9, 3.8, 15.9, 7.8 |
| C shape | 26.32% | 10.25% | 3.81% | 31.7, 3.4, 3.2, 2.7 |

- The ten-number answer passes its check on all 16 circle and kite rows and on none of the other 32.
- 42 of 48 kept answers pass their own check. The six that fail are the six misses: five star rows and C shape
  2 at three (57.7% area error, the worst row).
- Four shapes: 23.73% falls to 7.76%. Without the six flagged rows it is 4.29%, the right valley's own level.
- One path costs 0.61 seconds on one thread.

**What speaks for it.** Every comparison so far scored the four shapes with fits that fail their data check, 0
of 8 in every arm at every count. With this rule 26 of 32 such rows explain their readings.

**What speaks against it.**

1. **Thin evidence**, as in section 3: eight histories, all seen before the path was picked.
2. **Star would decide the comparisons by luck.** A star row lands either in the right valley (2% to 6%) or far
   off (13% to 20%). That gap is larger than any difference between placements found so far. A placement arm
   could win on star only because its search happened to get through.
3. **It has only ever run on paired readings.** Cross-pair and repeated readings give many more values per
   frequency. The first stages and the stop may behave differently. Not tried.
4. **It cannot choose sensors yet.** In 18 the next angles were the recorded ones. The rule that picks the next
   pair works on the ten numbers. A version for 28 numbers with a penalty does not exist.
5. **Two kinds of fit in one table.** Ten numbers on circle and kite, 28 with a penalty elsewhere. In these
   records the split is by shape and the same in every arm, so arms stay comparable. Shapes do not.

**What stays weak.** Star at five pairs (both draws miss) and at six (draw 2 misses, 13% area error). C shape
at three pairs (draw 2). Star at three pairs (both draws). From the circle star is 8 of 8, but that is a second
search, and whether to keep two is the user's earlier open question.

**What must be checked first.**

1. **The path on cross-pair and repeated readings**, on the saved readings of
   [activity 15](../15_keep_every_ordered_reading/results.md). This is also the first step of the re-scoring.
2. **Fresh draws** of the four shapes with paired placement, with the pass mark fixed beforehand.
3. **Agree what a flagged answer counts as.** I advise: report flagged rows apart, and give every mean with and
   without them.

**Would activities 12, 14 and 15 have to be rerun?**

| Case | What changes | Cost |
|---|---|---|
| Circle and kite | Nothing. The rule keeps their ten-number fits | None |
| Four shapes, sensors still placed by the ten-number fit | The saved readings stay valid. Only the scores change: replay the path on them | About 100 new paths for 15, 64 for 14: two CPU minutes. The work is teaching the runner cross-pair and repeated readings, and its checks |
| Four shapes, sensors placed by the new fit | Every history changes. 14 and 15 run again in full | About ten CPU minutes. The work is a next-pair rule for 28 numbers, which is new |
| Activity 12 | It used the 10° start that the zero-gap default replaced | Leave it as history |

**My advice.** Adopt the rule for scoring the four shapes, by replaying 14 and 15 on their saved readings.
Keep placing sensors with the ten-number fit for now. Read the re-scored tables for peanut, asymmetric and
C shape from four pairs on. Show star and every flagged row apart. Do not claim a ranking of placements on
star. The conclusions on circle and kite stand as they are.

## 5. What to correct in results.md

- **The title.** Add "of eight histories" or the count without asymmetric (12 of 16).
- **Test 3.** Say that both five-pair stars from the saved answer end with every trial refused too. The test
  passes for that arm only because the review's list left star out.
- **"Fitting below the noise cannot explain every trapped search"** holds. Keep it.
- Everything else stands.

## 6. One next test

**Replay this path on the saved readings of activity 15, all four arms, four shapes.** Same rule, same checks,
the cost rule as in 18. It answers at once whether the path works on cross-pair and repeated readings, and it
gives the re-scored comparison.

- **Cost.** About 100 new paths, one CPU minute. Runner work for the extra readings.
- **Fix beforehand** that flagged rows and star are reported apart.
- **It would prove the rule unfit** if, on peanut, asymmetric and C shape from four pairs on, an arm with extra
  readings has more flagged answers than paired placement has (none of 18 there). Then the path depends on the
  kind of readings, and the arms cannot be compared with it.

## What was checked

| Check | Result |
|---|---|
| Every count, mean and score in the report, both arms | Section 1 |
| Both arms against my 14 single fits | Same cost on all 14, to the digit |
| Commit, push and launch times; the plan as launched | Section 2 |
| Records and inputs changed after the failure | One fit, one forecast, the runner |
| Two finished paths replayed under the final code | Identical in every stage |
| The rule on all 48 rows | Section 4 |
| Not checked | Any fresh draw. The path on cross-pair or repeated readings. The other 93 paths by replay |

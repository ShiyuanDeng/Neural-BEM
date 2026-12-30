# Review of activity 21: one fit continued through six pairs

Reviewer-fable, 30 December 2026. Reviewed: [results.md](results.md) at `eac91a9af`, against [plan.md](plan.md),
the [runner](../../../../experiments/choose_next_pair/mixed_circle.py) and the
[saved states](../../../../results/active_sensing/2026-12-30_continue_one_fit_to_six_pairs/).

**No fit was run.** The recount reads the saved states and scores, and evaluates the misfit once at each of 324
saved states. Script and output: [review_check.py](review_check.py), [review_check.txt](review_check.txt).

## Verdict

**The run did what the plan and the user's words ask, and every number in results.md recounts.** The single
start, the release 6, 12, 16, 22, 28 and all 144 carries hold on the saved states themselves. The planned test
is passed: no flag on peanut, asymmetric or C shape in any setup.

What the evidence supports, on peanut, asymmetric and C shape, at the six-pair end of the fit:

| Comparison | Mean difference | Lower on | Range over the paths |
|---|---:|---:|---:|
| Mixed minus ordinary (B minus A) | -1.33 points | 6 of 6 paths | -2.70 to -0.41 |
| Mixed minus repeated (B minus R) | -0.15 points | 2 of 6 paths | -2.02 to +0.79 |
| Joint positions minus mixed (C minus B) | +0.77 points | 0 of 6 paths | +0.28 to +1.33 |

- **Mixing beats ordinary reception** on every one of the six paths. It has 36 readings a frequency there
  against 6.
- **Mixing is not shown to beat repeating** the ordinary readings to the same count of 36.
- **Joint positions were worse on all six paths**, which is stronger than the report's "no additional
  improvement". Those positions were chosen in activity 15 with the ten-number fit.

Four things in results.md need a correction or a caveat: section 6. None changes a number.

## 1. Start, release and carries

| Check | Result |
|---|---|
| The 36 three-pair records start at centre (0,0), radius 65 mm, permittivity 8, all else zero | Exact, all 36 |
| Each has a fresh warm-up that moved centre, radius and material only | Yes. 3 to 13 iterations |
| No record after three pairs has a warm-up or a new start | Yes, 144 of 144 |
| My own list of the numbers in the plan's bands (-1..+1, -3..+2, -4..+3, -5..+5, -7..+6) | 6, 12, 16, 22, 28 |
| The runner held exactly the other numbers, and they stayed at zero | Yes, all 180 stages |
| Each stage starts at the end of the one before (misfit recomputed there) | Yes, 180 of 180 |
| Each pair count starts at the exact end of the one before, bit for bit | Yes, 144 of 144 |
| C at four pairs starts from B at three | Yes, 12 of 12 |
| The carried state's misfit on the new readings equals the recorded entry misfit | Yes, 144 of 144 |
| Each later stage: all five frequencies, all 28 numbers free, no noise stop | Yes, 144 of 144 |
| New readings keep every earlier reading unchanged in front | Yes |
| Control: a start with the radius 0.0001 mm off fails the entry test | Yes |

The search reads only angles and readings from the saved files, and its own earlier states
([mixed_circle.py:33](../../../../experiments/choose_next_pair/mixed_circle.py#L33),
[:164](../../../../experiments/choose_next_pair/mixed_circle.py#L164)). No ten-number answer and no truth enters
it. Truth is read only in the later scoring phase.

## 2. Recount

- **All six tables agree**: 96 area cells, 96 pass and match cells, 64 group cells, 6 comparison rows, 7 rows
  against activity 18, 5 timing rows.
- **States**: 180, 164 pass, 156 pass and match, 8 pass without a match (5 higher, 3 lower, all circle or kite),
  16 flagged, all higher. All 180 reference fits pass.
- **Stages**: 324, stopped 127 at the noise line, 104 with no lower trial, 71 at the drop target, 22 at 120
  iterations. No singular solve, no failed field.
- **Work**: 67 to 485 iterations and 0.697 to 4.373 s a fit. Shared starts counted once: 10,259 iterations, 91.47 s.
- **Order of events**: plan pushed 01:15:31, first fit started 01:16:01, the rest 01:16:16. The changed runner
  was committed with the first fit, not with the plan. Its files have the same hash in both launches and today.

## 3. Failures

**All 16 flagged states are star on ordinary (A) and repeated (R) readings, both draws, every count.** Star on
mixed readings passes 8 of 8 (B) and 6 of 6 (C). Nothing else is flagged.

- **Where it goes wrong.** All four paths fail in the same stage: three pairs, third frequency, 16 numbers.
  They end it at 5.3 to 6.9 misfit per value with 31 to 36 trials refused by the outline checks. Mixed readings
  end it at 2.1 to 2.5 with 0 or 1 refused.
- **What the saved states show there.** A five-lobed outline needs orders -4 and +6 together: the true star has
  each at 12.5% of the radius. The release frees -4 in that stage and +6 only in the last. All six star paths
  load -4 alone (9.5% to 22.9%). When +6 is freed, B moves to 12% to 13% on both and passes. In A and R three
  of the four paths make no or one iteration in that stage and +6 stays at zero.
- **This is a reading, not a tested cause.** The earlier probe of activity 17 already tried a release that frees
  such partner orders together, on ordinary readings from another circle: it still lost 2 or 3 of 4 star rows
  ([review_check_probe.txt](../17_add_frequencies_from_a_circle/review_check_probe.txt), schedules J and K).
- **More pairs did not help.** Of the 12 later stages on these paths, 9 made no iteration: 14 or 15 of their
  15 trials were refused. R never moved after three pairs (35.3% and 37.9% area error at every count).
  "Remained flagged throughout" is right, and the continued fit carries a stuck state forward by design.
- **The readings are not the reason.** On the same ordinary star readings, activity 18 passed 8 of 8 from a
  circle with all 28 numbers freed at once (3.81%). That start used the ten-number answer's circle, so it is
  evidence about the readings only. The probe of 17 showed the same trade on its six star and C shape rows:
  freeing all at once kept all four star rows and lost both C shape rows, and the gradual releases kept one
  C shape row and lost two to four star rows.

## 4. The comparison

- **The test as written is passed**: 0 of 18 flags in A, B, C and R. Counting star too it would still pass,
  since R has as many flags as A and B and C have fewer.
- **Star stays unranked, rightly.** On star the gap between setups is a search that worked against one that did
  not. It says nothing yet about which readings carry more about a star.
- **"Other four" rows mix unlike sets.** Their passing-only means use 8 rows in B and C (star included) and 6 in
  A and R (star excluded). Use the "Three without star" rows for any comparison.
- **Circle and kite.** The 28-number answer is worse than the saved ten-number answer in all 60 states. All 8
  passes that miss the reference cost are here, and 18 of the 19 passing states whose outline sits at the
  speed floor. B minus A is -2.13 at six pairs (4 of 4 paths). B minus R is -1.27 over all counts but -0.11
  at six pairs (3 of 4 paths, -0.74 to +0.74).

## 5. Sample limits

- **Six paths, not 24 rows.** The three shapes give six fits (four on circle and kite). The four counts of one
  fit are one path, so a miss at three pairs repeats at four, five and six.
- **Two draws a shape, one start, one noise level, contrast 4.** A, B and R share positions and the noise on
  the shared readings, so their differences are paired. C has other positions.
- **Positions are a replay.** Pairs four to six were chosen in activity 15 from the ten-number fit, which fails
  its data check on the four shapes. Nothing here says where the new fit would put them.
- **Budget.** Every stage stayed within 120 iterations and 300 trials. Five completed fits ended their last
  stage at 120 iterations; all five pass and match. 18 of 48 ends are settled.

## 6. What to correct in results.md

1. **Joint placement.** Say it was worse on all six paths at six pairs (+0.77), and that its positions came
   from the ten-number fit.
2. **Paths and ends.** Say the 24 rows are six paths, and add the six-pair differences: -1.33, -0.15, +0.77.
   On circle and kite: -2.13, -0.11, -0.05.
3. **Star.** Add where the four fits fail (three pairs, 16 numbers), that 9 of their 12 later stages made no
   iteration, and that activity 18's circle arm passed 8 of 8 on the same readings. The table against 18 shows
   only its other arm, as planned, so "lost three star passes" reads smaller than the loss is.
4. **"Other four".** Mark its passing-only means as not comparable across setups.

No next test is proposed: the brief asks for none.

## What was checked

| Check | Result |
|---|---|
| Start, release, holds, stage chain, carries, reading prefixes | Section 1 |
| Every table and count in results.md | Section 2 |
| Commit, push and launch times; runner hashes | Section 2 |
| Stage paths, outline speed and orders -4 and +6 of the star states in A, B and R | Section 3 |
| The test, the comparisons by path, circle and kite | Sections 4 and 5 |
| Not checked | Any new fit. Any fresh draw. The cause of the star failures. The figure pixel by pixel |

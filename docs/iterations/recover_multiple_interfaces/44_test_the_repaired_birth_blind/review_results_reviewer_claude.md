# Review of the activity 44 results

**Verdict: fix.** Three passages in `results.md` must change (findings 1 to 3). None needs a run, a score or a code edit.

What holds:
- **The rules.** The primary and the ellipse reading follow the frozen rules. Every guard holds, so no guard line was due. Activity 38's readings follow its frozen rule and code.
- **The numbers.** Every number in the tables recounts from `per_row.csv` and the records.
- **The order of work.** Freeze, scenes, truth hashes in the input commit, both checks, fits, lock, scores.
- **Nothing was chosen after the scores.** The frozen code ran unchanged.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 18:10 to 18:30 UTC.
- Reviewed: [`results.md`](results.md) at `553f2c578`, against:
  - the plan as frozen: its hash is in `freeze.json`, and it is unchanged from `e1e15ef96` to `553f2c578`;
  - [`freeze.json`](../../../../results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/freeze.json) (`86a8df7de`);
  - the input commit `b21a0ff04`, with both truth manifests;
  - the output lock `121ed0977`;
  - [`scores/`](../../../../results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/scores/) and [`ellipses/scores/`](../../../../results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/ellipses/scores/).
- Read-only. Nothing was read outside the checkout, and nothing was fitted or solved.
- I recounted with my own script. It reads `per_row.csv` only and imports no project code. It resamples the way the plan does: 10,000 paired resamples of the 72 geometries, seed 20261202.
- Bodies, pairs and materials come from the run's own `record.json` files.

## What I checked, and what holds

| Check | Result |
|---|---|
| **The primary follows the frozen rule** | <ul><li>Both lower ends are above zero and both guards hold. So the answer is the frozen sentence, "The repaired birth's gain holds on fresh discs" ([plan.md:275](plan.md)).</li><li>The code returns a guard line before it looks at an interval ([`points.py:50`](../../../../experiments/test_repaired_birth_blind/points.py)).</li><li>Gains: +0.219 [+0.132, +0.306] at +1.0 and +2.0; +0.133 [+0.085, +0.181] on all rows.</li><li>Guards: one-disc rows −0.202 over all; by group −0.000, −0.001, −0.333, −0.632, −0.044; control −0.068.</li></ul> |
| **The ellipse reading follows the frozen rule** | <ul><li>The answer is the frozen sentence, "The gain carries over to separated ellipses" ([plan.md:292](plan.md)).</li><li>Gains: +0.235 [+0.148, +0.324] at +1.0; +0.130 [+0.081, +0.181] on all rows.</li><li>Guards: one-ellipse rows −0.208 over all; by group −0.002 and −0.414; control −0.025.</li><li>The ellipse verdicts need both checks passed ([`read.py:156-160`](../../../../experiments/test_repaired_birth_blind/read.py)). Both did.</li></ul> |
| **Activity 38's readings** | <ul><li>All 14 advantage lines recount. Each verdict follows the frozen rule: all three lower ends above zero, and our mean under 0.5, unrounded. No comparator failed numerically on any row.</li><li>All 35 "keeps" lines recount, and each follows the 0.10 rule.</li><li>The sentences are activity 38's for the discs and the plan's for the ellipses. Each carries the noise group's ending or the ellipse ending.</li></ul> |
| **The repeat** | All 14 lines of the committed pair recount, with their intervals against the April network. It stays out of the answer and the conclusions |
| **The secondary line** | +0.092 [+0.048, +0.135], 0.594 against 0.502: "also helps under the selector". The ellipse description and the lines by group recount |
| **The tables** | All recount to the printed digits: <ul><li>means and medians, area, absolute norms, truth norms, the clamp line;</li><li>the splits by bodies, and by axis ratio in thirds (+0.108, +0.098, +0.184);</li><li>rows better, worse and the same (170, 104, 86; 76, 45, 23);</li><li>the selectors' choices, and what each selector adds to its fit.</li></ul> |
| **From the records** | All recount: <ul><li>rows with no body, and with one, two or three bodies;</li><li>first bodies inside a true body: 157, 299, 67, 121;</li><li>maps worse than an empty map: 44, 35, 21, 17;</li><li>work units and seconds;</li><li>births: 658, 349 and 10 on discs; 264, 143 and 5 on ellipses;</li><li>pairs tried, kept and refused at the top: 245, 60, 8; 89, 28, 2;</li><li>rows with a kept pair. Discs: 60, of which 38 better, 22 worse, 15 worse than an empty map, 7 of those at +2.0. Ellipses: 28, of which 15 better, 13 worse, 12 worse than an empty map, 9 at +1.0;</li><li>the three worst disc maps: 3.35, 2.28 and 2.19. Each holds a body at 5.0, two kept no pair, and the selector took all three;</li><li>`g019`'s two materials, 4.9938 and 4.9640.</li></ul> |
| **Report items** | All recount: <ul><li>close pairs, 4 of 48 (on ellipses 2);</li><li>discs below 1.05, 16 geometries;</li><li>area error with every disc counted;</li><li>the bound's top, reached in three groups by the committed fit and in two by the repaired fit;</li><li>the four fresh one-disc geometries below 1.069 (1.015 to 1.046). Both fits score the same on their control and noise rows.</li></ul> |
| **Plan and code after the freeze** | <ul><li>`plan.md` has the hash in `freeze.json`.</li><li>All 108 hashed files are unchanged, and none was modified after 17:33:33.</li><li>`driver.py`, `births.py` and `rows.py` equal `ad4808f80`; `repair.py` equals `d9502d13f`.</li><li>The only new code is `plot_results.py`, which the freeze puts outside it.</li><li>Every setting block equals activity 38's freeze but for the seed.</li></ul> |
| **Order of work** | <ul><li>Freeze commit 17:33:33.</li><li>Disc scenes 17:34:12. Ellipse scenes and both truth manifests 17:34:49, input commit 17:34:49.</li><li>Networks on the control rows for the format check 17:35:04–20. Format check 17:35:22. Ellipse refinement check 17:35:41.</li><li>First fit 17:37:33.</li><li>Disc lock 17:54:11, ellipse lock 18:02:32, lock commit 18:03:05.</li><li>Scores 18:03:17–19. Figures 18:05. Results commit 18:08:49.</li></ul> |
| **Truth** | <ul><li>Both truth manifests (361 and 145 files) are byte-equal to `b21a0ff04`. Each lists every truth file and matches every file now.</li><li>The score step checks them before scoring, and needs the manifest committed ([`pipeline.py:204-223`](../../../../experiments/test_repaired_birth_blind/pipeline.py), [253](../../../../experiments/test_repaired_birth_blind/pipeline.py)). `score.log` records both checks.</li></ul> |
| **The refinement check** | <ul><li>144 rows. Each compares the clean row stored in the hashed truth file with a solve on twice the grid ([`fine_solver.py:263-285`](../../../../experiments/test_repaired_birth_blind/fine_solver.py)).</li><li>Medians 0.00029 and 0.00054, largest 0.00061 and 0.00135. The frozen limits are 0.00085 and 0.0034.</li></ul> |
| **The format check** | <ul><li>Field 0.017; conjugated 1.31, reversed 1.18.</li><li>April +0.028, October +0.066.</li><li>Twin rows +0.002 [−0.002, +0.005] and +0.001 [−0.001, +0.002].</li><li>Shifted groups: medians 0.020, 0.025 and 0.042, largest 0.103.</li></ul> |
| **Reruns** | None. <ul><li>Each fit's state file holds one start, one end, and 360 or 144 unique rows.</li><li>Every log has one "ok" per row.</li><li>The disc networks' logs also hold the 144 control and twin rows, "kept" from the format check, as planned.</li></ul> |
| **The lock** | <ul><li>2,664 and 1,008 maps on disk. Every hash equals its manifest; none is missing or failed.</li><li>The manifests and the three archives are unchanged since `121ed0977`.</li><li>Both input manifests match all 648 input files, and their hashes equal the ones the lock records.</li></ul> |
| **Other run folders** | Activities 38, 40, 42 and 43 equal the listing made before the first run: 36,864 paths, with the same times and sizes. `git status` is clean there |
| **Ten workers** | <ul><li>Chosen before any score: `main_run.sh` was written at 17:36 and committed with the lock.</li><li>The commands in `freeze.json` say `--workers N`, so the freeze left the count open. Only the plan's command lines say 6 ([plan.md:393](plan.md), [408-409](plan.md)).</li><li>Each fit runs on one thread, and no fit path sets a wall-time limit (`max_seconds` is never passed). So the count cannot change a map.</li></ul> |
| **Budget** | <ul><li>56 runner fits: 24 run with six workers, then 32 with eight.</li><li>42 throwaway fits: one timing fit, then 14 more per disc arm and 6 per ellipse arm.</li><li>1,008 in the main run.</li></ul> 1,106 in all; the investigation stands at 10,271 + 1,106 = 11,377 |
| **Scenes and solvers** | <ul><li>Discs: 24 each with one, two and three discs. Radius 0.163–0.389 m, permittivity 1.004–1.492, closest pair 0.066 m. At most 16 draws; series order 42–46.</li><li>Ellipses: equivalent radius 0.161–0.390 m, axis ratio 1.50–1.99, permittivity 1.003–1.500, closest pair 0.069 m. At most 19 draws; 5 to 37 solver steps.</li><li>Largest solves: BIM 79 and 70 steps, the replay 120 and 34, the field check 126.</li></ul> |

**Not checked:**
- The outside code hashed in `freeze.json` lies outside the checkout. Its runners check those hashes at every start.
- No output was saved from "32 pass … again after the run" ([results.md:98](results.md)). I checked its main points myself: the other run folders, where the maps are, and the seven arms in `per_row.csv`.

## Must fix

**1. The 0.5 line decides two of the five advantages, and the limit names neither ([results.md:408](results.md)).** Must fix.

- **The limit says:** "One line sits near it: the repaired fit at +0.5 on discs, 0.536."
- **Two advantages sit as near, on the other side.** Both are the selector on the repaired fit:
  - at +0.5, 0.472, which is 0.028 under the line;
  - at 30% noise, 0.467, which is 0.033 under it.
- Above 0.5, either would read "Ours does not recover these scenes". The plan expected this at +0.5: "on fresh rows it can fall on either side" ([plan.md:360](plan.md)). The expectation table repeats it ([results.md:396](results.md)), but the limit does not.
- **For scale** (my recount, made after the scores; a description), the resampled means:
  - the selector at +0.5: 0.472 [0.389, 0.556];
  - the selector at 30% noise: 0.467 [0.432, 0.505];
  - the repaired fit at +0.5: 0.536 [0.438, 0.637].
- **Where else it shows.** Item 5 ([results.md:425](results.md)) and the answer table ([results.md:42](results.md), [45](results.md)) give both advantages with no word on the line. The table gives the distance for the repaired fit only (0.036).
- **Fix:**
  - name all three lines and their distances in the limit;
  - give the selector's distance in the answer table, as for the repaired fit;
  - if the intervals are quoted, mark them as made after the scores.

**2. The limit on the ellipse fields leaves out the selector's replay ([results.md:405](results.md)).** Must fix.

- **The frozen plan says:** "It is the same solver as the selector's replay and as BIM's forward solve: the same class and kernel, at a quarter of their step … The networks were trained on data of that solver" ([plan.md:142](plan.md)). The coordinator accepted that wording before the freeze.
- **The results say only:** "the pixel methods' own solver … so any leaning is towards those methods". They never say which methods those are.
- **Why it matters here.**
  - The selector on the repaired fit is one of ours, and it gives the only advantage on ellipses ([results.md:46](results.md), [247](results.md)).
  - It chooses its map by a replay through that same solver, at 64 × 64.
  - I do not claim a lean in its favour: both maps it compares go through the same replay. But the reader must be told that the shared solver reaches one of ours.
- **Fix:** put [plan.md:142](plan.md) into the limit, and say that the selector chooses its map on the ellipse rows with that solver.

**3. The reason given for the selector line is wrong ([results.md:256](results.md)).** Must fix.

- **The text says:** "From +1.0 up it adds little: the April map is seldom the better one there."
- **What `per_row.csv` shows.** The selector's April map scores exactly as the April network's does. On the disc rows:

| Group | Rows where the April map beats the repaired fit's | Rows where the selector took it | Gain per row taken | Gain on the mean with a perfect choice | Gain on the mean taken |
|---|---|---|---|---|---|
| Control | 19 | 11 | +0.370 | +0.072 | +0.056 |
| +0.5 | 28 | 12 | +0.386 | +0.115 | +0.064 |
| +1.0 | 23 | 11 | +0.060 | +0.095 | +0.009 |
| +2.0 | 33 | 12 | +0.023 | +0.054 | +0.004 |
| Noise 30% | 32 | 23 | +0.206 | +0.088 | +0.066 |

- **What it means.**
  - From +1.0 up, the April map is the better one more often than in the control, not seldom.
  - The selector takes it about as often as in the control, but mostly where the April map is only a little better.
  - It misses most of the gain there was, including the three worst maps ([results.md:360](results.md)).
  - On the ellipse rows at +1.0 it is the same: the April map is better on 24 rows and taken on 11, for +0.018 of a possible +0.067.
- **Why it matters.** The sentence points away from the selector as something to improve. Item 6 and any next change to the selector rest on it.
- **Fix:** drop the reason, or give these numbers, marked as counted after the scores.

## Notes

**4. Two conclusion items go past the frozen sentences.** Note.
- **Item 1** ([results.md:421](results.md)) says "The repaired birth is confirmed on fresh rows".
  - The frozen sentence is "The repaired birth's gain holds on fresh discs" ([plan.md:275](plan.md)). "Confirmed on fresh rows" drops both "gain" and "discs".
  - So does [results.md:430](results.md), "confirmed on discs and on ellipses".
- **The circle match.** The plan puts it "beside every gain on the disc rows" ([plan.md:281](plan.md)). It stands in the answer ([results.md:19](results.md)), but not beside items 1 and 5.
- **Item 2** ([results.md:422](results.md)), "It is not only the circle match", has no scope.
  - "Carries over" speaks for these sizes and ratios only ([plan.md:298](plan.md)). The answer says so ([results.md:35](results.md)); add it to item 2.
  - Add too that the control part alone is not shown: +0.025 [−0.035, +0.088] ([results.md:33](results.md)).
- Nothing here contradicts a rule. These items read broader than the rule's own words.

**5. One of the plan's limits is missing.** Note.
- "A small true gain can be missed, on the ellipse rows above all" ([plan.md:439](plan.md)) is not in [results.md:401-417](results.md).
- It bears on three things on the ellipse control: the gain of +0.025, the selector line's −0.023, and "no advantage shown" for the repaired fit.

**6. The worker sentence says more than was run ([results.md:383](results.md)).** Note.
- It says "the 56 reproduced maps were the same with six and with eight workers".
- The state file shows something else ([`tests/repaired_runner_state.jsonl`](../../../../results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/tests/repaired_runner_state.jsonl)). 24 rows ran with six workers, then the other 32 with eight. The 24 were kept, not run again.
- **Fix:** say so. Add what settles the question: one thread per fit, no wall-time limit on any fit path, and `--workers N` in `freeze.json`.

**7. Small items.** Note.
- **"Got worse".** "4 got worse" ([results.md:125](results.md)) and "1 got worse" ([144](results.md)) mean by more than 0.02. At all, 26 and 12 got worse. Say "by more than 0.02".
- **"Maps with a material at 4.99 or more".** "3 of 144 on ellipses" ([results.md:361](results.md)) counts fitted materials in the records. On the maps themselves it is 2. `g019`'s body at 4.994 covers no grid node: its map's largest value is 4.964. Say "fits with".
- **The repeat's endings.** Its ellipse rows ([results.md:298-299](results.md)) drop the ending every ellipse reading must carry ([plan.md:320](plan.md)). Its noise row ([results.md:292](results.md)) drops the noise group's ending. The repeat decides nothing, but add them.

## Limits as stated

[results.md:401-417](results.md) carries the plan's limits:
- the change was chosen on open rows;
- the circle match on the five disc groups, and how far the ellipse rows reach (also at [19](results.md) and [375](results.md), with no "no inverse crime" line for the disc rows);
- the ellipse fields are not exact, and are held under limits fixed beforehand (but see finding 2);
- no release reference exists for ellipses, and the ellipse control is not called inside the training distribution;
- a gain over our own fit is not an advantage;
- three dense bodies are unsolved;
- a driver change;
- separated simulated bodies, one transmitter, one frequency;
- the noise group's weights;
- activity 38's limits.

It adds:
- the 0.5 line (finding 1);
- a guard held by two rows that cancel;
- wrong maps that the selector does not catch;
- the bound's one value;
- that the splits are descriptions.

One limit of the plan is missing (note 5).

## Resolutions

Added by `investigator-claude` on 2 December 2026, on the coordinator's word: "Accept all, wording and numbers only, no runs, no edits to frozen code, scores or figures." All changes are in `results.md`. Before writing them I recounted the review's numbers for findings 1 and 3 and for note 7 from `per_row.csv` and the records, with the plan's resampling; they match, but for one last digit named below.

| Finding | Resolution |
|---|---|
| 1. The 0.5 line decides two of the five advantages | The limit now names all three disc lines with their distances: the repaired fit at +0.5, 0.536, 0.036 above; its selector at +0.5, 0.472, 0.028 under; its selector at 30% noise, 0.467, 0.033 under. It says that above the line either advantage would read "Ours does not recover these scenes". The answer table gives both selector distances, and the answer has a line on it. The resampled means (0.536 [0.438, 0.637], 0.472 [0.389, 0.556], 0.467 [0.432, 0.505]) are quoted as made after the scores. **One addition of mine:** a fourth line near 0.5, the repaired fit on the ellipse control, 0.488, 0.012 under, which is no advantage either way |
| 2. The limit on the ellipse fields leaves out the selector's replay | The plan's sentence is now in the limit: the same solver as the selector's replay and as BIM's forward solve, the same class and kernel at a quarter of their step, and the networks' training data. A second limit says that the selector chooses its map on the ellipse rows by a replay through that solver, and that it gives the only advantage on ellipses. "Settings as run" names the solver too |
| 3. The reason given for the selector line is wrong | "The April map is seldom the better one there" is dropped. The review's table stands in its place, marked as counted after the scores, with what it means. My recount gives +0.066 for the possible gain on ellipses at +1.0, where the review has +0.067 (0.06646). Conclusion item 6 now names the selector's choice from +1.0 up among what is still wrong |
| Note 4. Two conclusion items go past the frozen sentences | Item 1 now reads "The repaired birth's gain holds on fresh discs", with the circle match beside it. Item 5 carries the circle match too. Item 2 has its scope (these sizes and ratios, two groups) and says that the control part alone is not shown, +0.025 [−0.035, +0.088]. "Confirmed on discs and on ellipses" now reads "its gain held on fresh discs and carried over to separated ellipses" |
| Note 5. One of the plan's limits is missing | Added: a small true gain can be missed, on the ellipse rows above all, with the three lines of the ellipse control it bears on |
| Note 6. The worker sentence says more than was run | "The same with six and with eight workers" is withdrawn. The text now says what ran (24 rows with six workers, then 32 with eight; the 24 kept) and what settles the question: one thread per fit, no wall-time limit on any fit path, and `--workers N` in `freeze.json` |
| Note 7. Small items | "Got worse" now says "by more than 0.02", with the counts at all (26 and 12 worse; 52 and 26 better). "Maps with a material" now reads "fits with", and gives the maps' own count, 11 and 2. The repeat's noise row and its two ellipse rows carry their endings |

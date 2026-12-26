# Brief: our rule against six evenly spaced pairs that stay put, on one scene

For `investigator-pairs`, from the coordinator, 26 December 2026. Open activity
`04_compare_the_rule_with_an_even_fixed_ring` under this folder.

## Why

The user saw `03_.../figures/rule_against_fixed_layout.mp4` and rejected the comparison. Their words: "why would you not include
previous measurements in optimisation?", "if thats the experiment you are doing then you shouldnt start with anything other than
circle. you see the sensors are literally moving even though we want them fixed right", and then "ask investigator to do this. run on
this scene, for both our rule and fixed uniform 6 sensor placement along the circle."

They are right: `layout:free` swaps pairs between counts, drops their data, and still starts from the answer that used them.

## What to run

One scene: seed 1282 (its data, noise and truth as in the confirmation run). Two arms:

1. **Fixed, even.** Six pairs, one every 60 degrees round the ring, each 10 degrees wide. They never move. Measured in the order
   `(0,2), (24,26), (48,50), (12,14), (36,38), (60,62)`: this is `SEQUENCES['close']`.
2. **Our rule.** `information@valley`: the same first three pairs, then its own three picks.

For both arms, at every count from 1 to 6:

- fit **all** pairs measured so far together; no measurement is ever dropped;
- start the fit **only from circles** (the start bank), never from the answer of the step before. The same bank and the same number of
  starts in both arms and at every count. No start from the truth and none from the refits;
- where no end passes, use the same truth-free remedy in both arms, from circles too, and say when it was used.

So the rule's picks must be made again from these fits. Say whether they differ from the saved ones: 30-32, 38-40, 18-20.

## Give back

- Area error, image error and misfit against its 95% line, for both arms at 1 to 6 pairs.
- The unsure area as in `video_sample.py`: 200 refits with fresh noise, also from circles only. Compare two halves of the
  refits, and say from which count on it is stable.
- A side-by-side video in the style of `video_compare.py`, saved in the activity's `figures/`, from pair 1 to pair 6. On the fixed side show all six places from the
  start, faint until measured, so that it is plain that nothing moves. Look at frames before you send it.
- `plan.md` before the run, `results.md` after it, both short. Commit and push by path, runs included.

One scene is an example and no evidence about the average; write that in the results and in the video. Report what comes out, also when the fixed
ring wins. Do not change the scene, the order or the starts after you have seen a result.

New files are fine; do not change the frozen files of activity 03 (`run_round.py`, `rules.py`, `fitter.py`, `fixed_layouts.json`). Seeds from 1512 on stay
closed. This is a small job: no subagents. No stop on time in a run. If something here cannot be done as written, tell me before
you run. When done, send me the commit, the table and the video's path.

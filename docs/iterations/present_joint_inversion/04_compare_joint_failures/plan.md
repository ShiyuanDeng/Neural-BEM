# Show where three methods fail on the final 320 cases, and how long they take

1 January 2027, by visualiser (Claude Opus 5.6), for the meeting at 14:00. The user wrote: “first a visualisation on these, including where
each fail and runtime”. The coordinator chose the three methods, the 320 cases and the contents, and gave me the whole page.

## Question and scope

**On which cases does each method fail, at which step does it go wrong, and what does each cost in online time?**

- **Evidence:** only the saved run `results/joint_inversion/2027-01-01_early_new`, reported in
  [activity 30](../../test_joint_inversion/30_recheck_early_choices/results.md). 160 new shapes, two noise draws each. Simulated data.
- **Tuned fixed** is `directstop_five`, **Repaired joint** is `before_111`, **Frequency only** is `before_001`.
- No fit, no new reading, no change to a solver or to an earlier page.

## What it shows

1. Failures, mean runtime and mean shape loss of each method, over a chart of runtime against shape loss with all 320 cases.
2. All 13 cases where at least one method failed, side by side, with a filter per method and the step where each went wrong.
3. A player for any of the 320 cases, in the format of activities 34 and 36: who hears whom, “Score of the new link” at top right, “Loss”,
   clocks, accepted iterations, step controls, a table with fitting and choosing apart, full screen and phone.
4. Why they fail, what the numbers support, and how the runs were made.

## Rules for the evidence

- **Times are saved clock times only.** The accepted steps inside a fit have no saved time on the run's clock, so the page does not place them.
- **Scores are the saved ones.** The joint method scored two places for link 5. Every other place is marked “not scored”, links already
  read are marked “not available”, and the two other methods have no link score.
- Failure as in activity 30: shape loss of 25% or more, permittivity off by more than 20%, or no valid answer in time.

## Success criteria

- `build.py` stops if a file hash, shape loss, material error, clock, count or total differs from the saved run and activity 30.
- Numbers on the page agree with the raw records for all 320 cases and three methods.
- The page holds from 360 to 1920 px, light and dark, in full screen and with no network.
- The hosted page is private to the user, with the same hash as the file here.

## Commands and outputs

`PLAYWRIGHT=<folder> bash docs/iterations/present_joint_inversion/04_compare_joint_failures/code/run.sh` builds `page/index.html`, one file that is
also the offline version, checks it and writes `figures/`. About a minute on CPUs 12 to 19.

# A page with videos of grid against free placement

29 December 2026, by a Claude session (`claude-opus-5-6`). The user asked for "a visualised doc with a video of our latest
results", explaining the rule at each frame and comparing grid with free. No plan was written first.

**No new reading and no new fit.** The rule's own score was evaluated again on saved fits, and saved answers were scored
on saved readings.

## Where it is

- [page/index.html](page/index.html), with 720p videos. Open it in a browser from a checkout.
- https://claude.ai/artifact/PpspWdGXBVa8wzovGSS6MP, private to its owner, with 1080p videos.

It shows the original grid and original free choices of [activity 08](../08_check_states_before_choosing_pairs/results.md),
first noise draw, on six shapes. The charts add [activity 06](../06_choose_tx_and_rx_continuously/results.md).
The latest rule is from [activity 09](../09_replay_grid_choices_after_a_failed_fit/results.md).

**Redrawn the same day after the user's questions.** The map now shows one sensor's angle against the other's, with a line
where both are equal. The first version showed direction against gap, so that line was its bottom edge. The ring now shows
the best score a sensor there can reach with any partner, where it used to show close pairs only.

## New findings from the saved evidence

**The C shape loss came from a stuck fit.** At pair four the grid's answer explains the free sensors' own readings about
three times better than the free fit does. The readings supported a better shape that the search did not find.

| C shape, four pairs, misfit on the free sensors' readings | Free fit | Grid's answer |
|---|---:|---:|
| First draw (index 2) | 4,810 | 1,433 |
| Second draw (index 3) | 4,968 | 1,647 |

**Without the C shape the six-shape run is a tie:** 13.68% on the grid and 13.65% free, against 14.71% and 17.59% with it.

**A higher score at pair four did not predict lower error.** Over both runs free scored higher in 20 of 20 matched starts,
by 0.075 on average. It gave the lower area error in 10 of 20.

**Free placement mostly closed the gap.** In 56 of 60 choices both sensors landed on one spot (gaps under 0.0004°). The
grid took its smallest gap, 10°, in 56 of 60. The other four on each side were wide pairs, all on the peanut.

These counts pool two runs whose fitting code differed slightly. They describe the saved runs and are no general test.

## How it was made

[video_grid_and_free.py](../../../../experiments/choose_next_pair/video_grid_and_free.py): `prepare`, `render`, `page`.
`prepare` stops unless every recorded pick gets its recorded score. All 72 matched, to within 6 in 10 trillion. It ran on the
code of commit `b48f0036e`, whose files match the hashes of the run. The working copy then held uncommitted changes that
remove the contrast limit of 4, so `prepare` can stop there.

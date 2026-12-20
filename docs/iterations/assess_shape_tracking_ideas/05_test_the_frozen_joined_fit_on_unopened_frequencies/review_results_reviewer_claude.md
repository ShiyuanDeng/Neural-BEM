# Review of the results: the frozen joined fit on unopened frequencies

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [results.md](results.md) at `67b00bd3f` (`investigator-claude`). Also:
- the raw run `results/multiple_interfaces/2026-12-20_test_unopened_frequencies/` (maps frozen at `e3d828cba`; code frozen at `85a245b08`);
- the [plan](plan.md) with the review applied at `e58cc4d56`, and its last edit `b78ca85ca`;
- the four block figures, and `visualiser-claude`'s slide `figures/slide_unopened.png` (`e497001e6`).

I ran no fit, no forward solve and no export.

## Verdict: fix (how BIM's failure is worded and drawn)

- **The order held, and every reading recounts.** The code was pushed before the first row was opened, and the maps before the scores were read. Every lead rule was applied as written.
- **BIM's failure is put down to "activity 37's settings".** But the evidence points at least as much at our new several-view code, and "BIM does not count" contradicts the rule, which counted it.
- **FoamTwinDiel at 4 GHz is reported correctly.**
- **The visualiser's slide does not overstate**, apart from its BIM line. The four block figures draw BIM's map with no word that it diverged.

## How I checked

- **Script:** [review_results_recount_reviewer_claude.py](review_results_recount_reviewer_claude.py), with its [output](review_results_recount_reviewer_claude_output.txt).
- **What it reads:** every record and map, each checked against its hash in `maps_freeze.json`; the comparators' timing records; git's commit times; and the times at which pushes updated `origin/organised`.
- **What it rewrites:** it shares no code with `score_unopened.py`. It writes again the truth circles, image error, registered image error, both area errors, the misfit, the choice, the oracle and every reading rule.
- **The one solver function it uses** is activity 37's geometry check.

**The order, from git and the run's own times:**

| Step | Time (UTC) |
|---|---|
| Plan with the review applied (`e58cc4d56`) | committed 05:17:54, pushed 05:17:56 |
| Last plan edit (`b78ca85ca`) | committed 05:36:39, pushed 05:36:42 |
| Freeze of the code (`85a245b08`; `freeze.json` written 05:36:56.65) | pushed 05:36:58 |
| Launch, and first export (FoamDielInt 4 GHz) | 05:37:06; later blocks 05:39, 05:44, 05:46, 05:49 |
| Our fits end, comparators start | 05:50:50 |
| Comparators end | 06:26:02 |
| Freeze of the maps (`e3d828cba`) | pushed 06:26:37 |
| `scores.json` written | 06:26:45 |
| The four figures | 06:26:46 |

- **The freeze holds.**
  - All 21 frozen code files match the freeze commit and today's files.
  - Nothing under `experiments/` or `solvers/` changed since the freeze.
  - 206 records name their source, and none differs from the freeze.
  - `solvers/` is unchanged since `20c1257fb`.
  - `scores.json` names the hash of `maps_freeze.json` and was first committed after it.
- **Exports:** each block parsed 241 values per view: 1,928 for each eight-view block and 4,338 for FoamTwinDiel.

**What recounts:**

- **Our answers:** the chosen scene, walls, misfit, oracle, "picks well", "explained" and "below the averaged single views", on all four blocks.
  - The chosen scene is the lowest misfit on every block, so the guard decided nothing.
  - No returned scene fails the geometry check.
  - FoamDielExt 4 GHz kept its start.
- **All image, registered and area errors** of ours, MR-CSI, BIM and GauGal match the tables to three decimals.
- **Readings:** recovers at 4 and 6 GHz, so "replicates". The misfit warns at both frequencies.
- **Leads:** "no lead" on FoamDielInt (ours −0.010 at 4 GHz, +0.015 at 6 GHz). "MR-CSI leads" on FoamDielExt (+0.294 and +0.372).
- **Comparators:** own residuals, seconds and labels match.
- **Counts:** 50 single-view and 82 joined fits, all `ok`, so 132 spent; 12 comparator runs, all `ok`.
- **FoamTwinDiel at 4 GHz:**
  - 114 fits were spent before its export, leaving 36. Its least cost, 18, fitted, so the rule had to try it.
  - After its 18 single-view fits it listed 35 joined fits; 53 in all does not fit into 36.
  - Its 18 single-view maps are under the freeze of the maps and absent from `scores.json`.

## Must fix

1. **BIM: say that the failure may come from our several-view code, and stop saying it "does not count".**
   - **What the records show:**
     - Its own residual falls at the first update (0.83, 0.83, 0.97, 0.98), then rises above 1 on every block. It ends at 1.11 to 1.45, and the runner returns that tenth update.
     - The 5 GHz timing run shows the same: 0.89, then 1.30 to 1.51.
     - One row alone, in activity 37 (5 GHz, same settings), brought its residual down at nearly every update, from about 1.4 to 0.34–0.41, on all eight FoamDielInt views. Its maps scored 0.95 on average, below an empty map. Eight rows stacked score 2.4 to 3.0.
     - So BIM, in the several-view form we wrote today with settings picked for one row, diverges.
   - **The plan's evidence that "this is the method with these settings, not the stacking"** is a check on made-up rows ("it fits a weak disc and not a strong one"). It has no record in the checkout, and it does not say whether one row fits the strong disc. The results drop that claim but put the failure on "activity 37's settings".
   - **Reword answer 5 and Limits:** "BIM, as we stacked it, with settings picked for one row, diverged on every block: its residual rose above 1 after the first update. Whether BIM or our stacking causes this is not shown."
   - **"BIM does not count as a comparator here" contradicts the rules section** ("Every block counts: MR-CSI and BIM both ran on all four"). Say: "it ran and enters the rule as written; since it diverged, every lead reading is in effect against MR-CSI alone".
   - **Figures:**
     - **The four block figures** show BIM's map at "image error 2.91" beside ours with no label. Add "diverged: own residual 1.45, worse than an empty map", or leave the panel out of any slide.
     - **On the slide,** change "BIM did not fit several views at its frozen settings" to "BIM, as we stacked it with settings picked for one row, diverged".

## Notes

1. **The comparators' several-view design was not reviewed.** The BIM stacking, the GauGal source scale and the timing runs entered the plan at `b78ca85ca`, after the review and 17 s before the freeze. The plan says so in its own words.
   - The results' "under the plan at `b78ca85ca`, after `opus-diagnostic`'s review" can read as if the review covered it. Say that it did not.
   - No setting was changed after BIM's poor timing run ("It runs as fixed").
2. **On FoamDielExt at 4 GHz our answer is view 3's single-view scene.** The joined fit from it kept its start, and nothing had a lower misfit.
   - Three labels read as if it were a fit of all eight rows: the table header "all views fitted", the figure's "Ours, joined", and the slide's "Both methods fit all eight rows at once".
   - A footnote on that block would do. It does not flatter us: it is the block we lose.
3. **Answer 1 compares our answer with "each view alone" (0.871 and 1.051).** Our averaged single-view maps, the stronger baseline, score 0.727 and 0.575. The table has both, but the answer should cite the averaged maps.
4. **"Picks well" distances:** FoamDielExt 6 GHz is 0.0032 from the oracle (0.744 against 0.740, unrounded), so "0.003", not "0.004". No reading changes.
5. **The MR-CSI timing run on 5 GHz used an earlier `comparators.py`** than the frozen one; the BIM and GauGal timing runs used the frozen file. The production runs all used the frozen code.
6. **Records name `33f962f89` or `54214ef46` as their source commit.** These are note commits made during the run, and the code is the freeze's (diff: two handoff notes). A line in the evidence section would save a reader the check.
7. **FoamTwinDiel:** say that its 18 single-view scenes are kept and unscored. Its 2, 3 and 6 GHz rows also stay unopened; Limits names only the eight-view targets.
8. **On the slide,** "(the rod touches the foam)" gives a cause the run does not test. "Outside our scene model: the rod touches the foam", as in Limits, is accurate.
9. **What the slide gets right:** it drops BIM from the panels and calls the nested result a tie, with its two margins and "no interval". It also says the hosted start was chosen on this target at 5 GHz, and labels GauGal's two settings.

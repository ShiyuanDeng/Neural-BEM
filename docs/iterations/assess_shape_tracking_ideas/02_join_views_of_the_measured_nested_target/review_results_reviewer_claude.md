# Review of the results: join views of the measured nested target

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [results.md](results.md) at `9f7bb428d`. Also the raw fits (`5b6fa3c8f`), the [plan](plan.md) at `f02b93d89`, the figure [joined_views.png](figures/joined_views.png) (`b8370544d`) and rows 3 and 4 of [slides_for_monday.md](../slides_for_monday.md) (`b9a19c5a0`).
While I worked, the coordinator passed on a finding by `visualiser-claude`: in `rod_in_host`, the rod reaches its place during the warm-up on view j's row alone. I checked it from the saved states, and it holds (must-fix 1).
I ran no fit and no forward solve.

## Verdict: fix (wording and the figure)

- **Every number recounts, and every rule was applied as written.** "No gain from joining" stands, and the two image-error bars are not passed.
- **The host result is mostly not a joining result.** In five of the eight host fits, one view's row alone puts the rod in place, at image error 0.33 to 0.39. The text and the figure give that gain to the eight views.
- **The figure overstates in one place**: the blue "8 views, host offered 0.32" bar (must-fix 2).

## How I checked

- **Script:** [review_results_recount_reviewer_claude.py](review_results_recount_reviewer_claude.py), with its [output](review_results_recount_reviewer_claude_output.txt).
- **What it reads:** only the raw `record.json` files, the maps, the replay records, the solver's saved accepted states, activity 37's saved maps and scenes, and the row grids.
- **What it rewrites:** it shares no code with `report.py`. It writes again the curves, areas, densest-body rule, rasters, image error, area errors, registered reading, endpoint rule and every aggregate.
- **Base check:** 8 of 8 replays are exact in scene, stop reason, work units and losses.
- **Endpoint rule:** applied again from each record's misfits and stop reason, it gives the same choice in 48 of 48 fits.
- **Maps:** a raster of each returned scene equals its saved map, in at least 99.98% of pixels for every fit.
- **Every cell of the "Every arm" table recounts**, and so do the registered errors, the readings table and the comparators' pixel averages: 0.300, 0.692, 0.706, 0.863.
- **Also recounted:** activity 37's row (1.069; 17.6 mm), the paper bar of 0.566, and the weak-body range of the saved scenes. That range is 1.356 to 1.705: ten bodies in seven scenes.
- **The host scene recounts too.** Rod: 15.81 mm, permittivity 3.200, at (−6.87, −0.33). Host: 39.68 mm, permittivity 1.442, at (−2.55, −0.67). Across the eight fits these vary by at most 0.05 mm and 0.0021 in permittivity.
- **The rod is inside the host in 8 of 8 by geometry as well as by label.** The nearest gap between the two walls is 18.9 to 19.2 mm.

## Must fix

1. **The text gives the eight views the rod's placement, but the host did most of it.**
   - **What the saved states show.** In each `rod_in_host` fit, the band-1 warm-up on view j's row alone already places the rod within 3 mm in **5 of 8**: 0.7, 1.4, 1.9, 2.1 and 2.3 mm, at image error 0.33 to 0.39.
   - The other three (views 3, 4 and 7) are left 19.1 to 27.7 mm off after the warm-up, at 0.90 to 1.05. The eight-row stage brings those three in and ends all eight at one scene, at 0.323.
   - The same one-row warm-up places nothing in the other two eight-row arms: 0 of 8 each. The lone body even moves further off, to 21.6 to 24.5 mm.
   - **So the topology fixes the range in most views.** What the eight views add is agreement across starts and the last trim, from 0.586 to 0.323 on average.
   - The plan's own one-view fit with a host (band 2, 160 units) was not run. A band-1 warm-up of 16 moves is only a lower bound on what one view can do.
   - **Where to change it:**
     - The title: "with a host offered, eight views give the rod and the foam".
     - Answer 5: "0.323 [...] against 1.067 for one view".
     - Answer 7: add the warm-up fact.
     - Limits: "whether a hosted rod needs eight views, or two, is not tested". One view already works in 5 of 8 warm-ups.
     - "What could follow" item 1: start at one view.
     - Row 3 of the slide index: "image error 0.32, against 1.07 for one view". Row 4 already says the opposite.
   - **Wording the evidence supports:** "With a host offered, one view's warm-up places the rod within 2.3 mm in 5 of 8 starts; all eight rows together bring the other three and end every start at one scene, 0.323. A one-view host fit at the plan's settings was not run."
   - **For the coordinator to decide:** eight one-view `rod_in_host` fits would settle this. That is exactly the 8 fits left of the 64.

2. **In the figure, the host bar reads as a lead and as a joining gain.**
   - It is blue, like the plan's arms, and it sits under "one view alone 1.07". It is three rows above the grey comparator bars: MR-CSI 0.71, GauGal 0.69, the trained network 0.30.
   - Only the 8-point footnote and the panel subtitle say it is a diagnostic.
   - **The fix:**
     - Label the bar itself "8 views, host offered (diagnostic)", and give it a fill no other bar uses, hatched or outlined.
     - Add one line to the side text: "one view with the host: rod within 2.3 mm in 5 of 8 warm-ups".
   - **The rest of the figure stands as drawn.** The side-text numbers recount. The panel labels are means and say so. "The eight range errors cancel" is check 5's reading of the average.

3. **"A lone dense body fixes the range from every start" claims more than the evidence shows** (title and answer 4).
   - **Only eight views were run.** By the plan's own reasoning, eight balanced views cannot tell a fix from a balance. That reasoning is what demoted the same reading in `eight` unless `two` also passed.
   - **The plan's per-row rule reads "compromise".** "A compromise raises every row's", and all 64 rows are raised: 0.287 to 0.531, against 0.077 to 0.247 for each row's own `one` fit.
   - **One view does not hold the lone body.** Its warm-up moves it to 21.6 to 24.5 mm off.
   - **The body stands in for both rod and foam**: 19.1 mm at 3.2, or 26.7 mm at 2.58.
     - It sits at (−5.04, −0.48) or (−5.43, −0.12). That is between the host fit's rod (−6.87, −0.33) and its foam centre (−2.55, −0.67).
     - So its 0.4 to 0.5 mm from the published rod centre is not a sign of precision. The best-fitting scene puts its own rod 1.9 mm from that centre.
   - **Reword as:** "lands within 0.5 mm of the published rod centre in 8 of 8, by the plan's rule for this arm; eight views only, every row's misfit rises, and the body stands in for rod and foam, so a range fix is not shown apart from a balance."

4. **The per-row misfit report is missing, which the results do not list as a deviation. One claim about it is wrong.**
   - **What the plan asked for:** "each fitted row's misfit is reported beside the `one` fit's misfit on its own row". `results.md` gives pooled means only, and says there are no deviations.
   - **The recount, against each row's own `one` fit** (output, section "Per-row misfit"):
     - `eight` raises 63 of 64 rows. The one exception is view 6's fit, which kept its start, so its row 6 is equal.
     - `densest` raises 64 of 64.
     - `rod_in_host` raises 8 of 64: row 1 in every fit, 0.095 against 0.089.
   - **So the host scene is not a compromise.** This is the strongest truth-free point of the run, and it belongs in the results.
   - **Correct this claim:** "better than each single-view scene explains its own row" becomes "better on seven of the eight rows; on row 1, 0.095 against 0.089".
   - **Fix the table label.** The table "What the misfit says" is labelled root mean square, but its numbers are plain means of per-row misfits, pooled over fits. That is why it disagrees with the "Every arm" table: 0.38 against 0.39, 0.46 against 0.47, 0.50 against 0.51. Relabel it, or give root mean squares (0.400, 0.480, 0.520).

## Notes

1. **"The rod is inside the host in 8 of 8" is counted from the topology label**, and `fit_regions` keeps the topology by construction. The geometry agrees (gap of about 19 mm), and every end state passed the geometry check. Say that, so the count is not read as a test the fit could have failed.
2. **"Both stages of every fit ended on the limit of 16 moves" is true for 15 of the 16 stages.** View 4's warm-up stopped with no decreasing step.
3. **Answer 2 says the bodies "move towards each other until the scene model refuses every step".** That is true for four of the six `eight` fits that returned an earlier state. Views 5 and 7 ran out of their 16 moves instead. All six last states failed on pair clearance, so the collision reading stands.
4. **"So more work alone changes nothing" claims more than the `one` arm shows.** `one` got another 160 units, and 7 of 8 hit the work limit again. That shows 160 more units change little; a larger budget was not tried.
   - The "Stop" column of `summary.md` shows the last finished stage's reason. That hides the work limit in those seven fits and in `two` views 3 and 4.
5. **View 4's single body "lands on the rod" only at its centre.** In every joint arm it grows to 26.7 mm, at permittivity 2.58 to 2.62.
6. **Time:** the 881 s include the 69 s of replays. The 48 fits took 812 s.
7. **Two end states in `densest`:** three fits end at 19.1 mm (misfit 0.505), five at 26.7 mm (0.311). Here the counts out of eight measure how much the start decides, as the plan says.
8. **The comparator table sets the host's registered 0.192 beside the network's registered 0.287.** That needs the same care as the bar. "No lead is read" is already said there.
9. **The host's three warm-up misses (views 3, 4 and 7) may come from the start or from band 1.** These runs cannot tell which.

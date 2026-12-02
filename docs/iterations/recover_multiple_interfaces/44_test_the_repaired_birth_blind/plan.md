# Test the repaired birth blind, on fresh discs and on ellipses

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists and before any scene is made.
It follows [activity 43](../43_repair_the_weak_disc_birth/results.md), which repaired the birth chosen in [activity 42](../42_start_bodies_inside_dense_discs/results.md). It reuses the pipeline of [activity 38](../38_test_the_fit_off_the_training_distribution/plan.md), driven as in [activity 40](../40_retest_the_look_ahead_fit_blind/plan.md).

**Plan only. Nothing is run, and no test scene exists.** Codex (`investigator-codex`) reviews this plan. Code and tests wait for the coordinator's go; the freeze waits for its second word.

To write it I read this checkout only: the plans, results, reviews and code of activities 38, 40, 42 and 43, and their committed score files. I ran no fit, no solve and no scene. The new seeds were searched for as numbers; nothing was drawn from them.

## Questions

1. **Primary. Does the repaired birth's gain over the committed fit hold on fresh discs?** By activity 42's four points: the gain at +1.0 and +2.0, the gain on all rows, the one-disc guard and the control guard.
2. **Is the gain only the circle match?** The birth scans exact circles, and every scene so far is exact circles. The same two fits run on separated ellipses, whose fields come from a pixel solver on a finer grid than any method uses.
3. **Activity 38's readings, for the repaired fit and for its selector.** In each group: an advantage over both released networks and BIM, 10 updates? Does it keep its image error from the control?

The answer covers separated bodies, simulated, one transmitter at one frequency.

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by image error or area error of the material map | The user, 2 December 2026: "it is to recover the actual material distribution. so its always image error/area error" |
| "a blind test on a fresh seed with the frozen 38 pipeline, the repaired change against the committed fit, both selectors, April, October, BIM; 38's rules unchanged, the 0.5 floor included; hash the truth file in the input commit; and the non-circular group from an independent forward model on a finer grid than any method uses, or the reason it cannot be done" | The coordinator, 2 December 2026 |
| "plan a check that the gain is not only that match: e.g. one extra group of non-circular separated bodies (ellipses or rounded squares) made by an independent forward model on a finer grid than any method uses, or say clearly why it cannot be done and keep it as a stated limit" | The coordinator |
| "the 0.004 loss at +1.0 and +2.0 in activity 43 is accepted: it is inside the margin fixed before the run; no further development variant. The repaired change (exact_or_born birth with look_ahead_no_top) goes to the blind test as it stands" | The coordinator |
| "Activity 44 budget: up to 1,100 fits including throwaway and tests; ask before 1,200" | The coordinator |
| Plan only; "Codex (investigator-codex) reviews it before the freeze" | The coordinator |
| The seeds. The primary rule's wording. Ellipses, their draw rule and their two groups. The finer grid, its two sizes and its limits. The reading of the ellipse rows. How the frozen code is driven. The tests before the freeze | Mine, in this plan |
| Three things the coordinator has not named: the locked-range control diagnostic is left out, as in activity 40; one secondary line compares the two selectors; the selector is replayed on activity 43's saved maps before the freeze, to write down what to expect | Mine. They are the coordinator's to accept |

## What is tested: the repaired change

A fit of our own, at experiment level. **Nothing under `solvers/` changes.**

- **Birth.** At every site in air two births are priced by the share of the row they would explain: the exact field of a disc of one, two or three birth radii over 24 materials across the bound; and the solver's own bounded first-Born disc, whose material is continuous. The body is born where the larger share is. Inside a kept body the first-Born rule is the only one.
- **Acceptance.** Look-ahead: a body the held-out rule refuses is left in place once, and one more is born beside it; the pair is kept if it passes the same rule. A pair with a material at the top of the bound is refused.
- **Code.** Rule `exact_or_born` of [`repair.py`](../../../../experiments/repair_the_weak_disc_birth/repair.py) with acceptance `look_ahead_no_top`, through [`driver.py`](../../../../experiments/start_bodies_inside_dense_discs/driver.py) and [`births.py`](../../../../experiments/start_bodies_inside_dense_discs/births.py) of activity 42. Its constants: 24 materials, three sizes, at most three bodies, 0.005 for "at the top".
- **Which commits.** Activity 42's three files (`driver.py`, `births.py`, `rows.py`) have one commit, `ad4808f80`. Activity 43's `repair.py` has one commit, `d9502d13f`.
- **No development row of activity 43 came from committed code.** Its 360 rows ended at 16:41 UTC; its code was first committed with its results at 16:42:57. No record carries a code hash. The 24-row test under "Tests before the freeze" is the check of this.

## What is reused, and what is new

**Reused from activity 38, unchanged**, for the disc rows:

- the generator and its draw rule: 72 geometries, 24 each with one, two and three separated discs; radius 0.16 to 0.39 m inside ±0.92 m; permittivity 1.001 to 1.5; every pair at least two pixels apart;
- the five groups on the same geometries: control, permittivity +0.5, +1.0, +2.0, noise 30%;
- the exact cylinder series, its convergence rule, the release's noise rule with one draw per geometry;
- the one wide material bound, 1.0 to 5.0, for the fits, BIM and the selector;
- the runners of the April network, the October network and BIM, 10 updates; the committed fit's runner; the selector's rule;
- the pixel solver's step limit, 40 × 100;
- the data-format check, its limits (0.10 and 0.15) and its reference numbers (April 0.296 on 20 rows, October 0.425 on 12);
- the scorer and every reading rule.

**New:**

| Item | In this activity |
|---|---|
| The second fit | The repaired change, on every row beside the committed fit. The selector runs once on each fit's map |
| The ellipse rows | A second set of scenes, with its own generator and forward model: see "Scenes" |
| Seeds, run folder, freeze | New |
| The truth files' hashes | In the input commit, before any method runs |

**Left out, as in activity 40:** step 0 and the hand-made worst cases of activity 38 (its three fixed files are copied and their hashes go into the freeze, so the release archive is not read); the locked-range control diagnostic (the generator still writes those inputs; no method runs on them); GauGal, MR-CSI and the two replay pools.

### New code

**No file of activity 38, 40, 42 or 43 is edited.** The freeze checks activity 38's 94 files against its freeze, and the four files above against their commits. New code goes in `experiments/test_repaired_birth_blind/` and stays thin:

| File | What it does |
|---|---|
| `pipeline.py` | Runs a named activity 38 script on this activity's folder, for one set of scenes. Copied from activity 40's entry, with the set added. Its `prepare` step lists the run folders of activities 38, 40, 42 and 43 and copies the three fixed files. Its `hash_truth` step writes the truth manifest |
| `run_repaired.py` | The repaired fit: `repair.install()`, then `driver.reconstruct(..., birth="exact_or_born", accept="look_ahead_no_top")`, called as activity 43 called it, writing a map in activity 38's layout |
| `run_selectors.py` | Activity 38's `select()` once per fit, with the same April map |
| `make_ellipses.py`, `fine_solver.py` | The ellipse scenes, and the pixel solver on a finer grid with its checks |
| `points.py`, `read.py` | The four points as one function; then activity 38's `reading()` |
| `freeze.py`, `test_blind.py`, `plot_results.py` | The freeze, the tests, the figures |

### How the frozen code is driven, and in which order each value is set

Activity 38's code fixes some values when a module is imported, and two runners restart themselves in another python. Activity 40's review found both. The order here:

1. **One process handles one set.** The set (`discs` or `ellipses`) is read from the command line before any module of activity 38 is imported.
2. **`pipeline.py SCRIPT` first re-executes itself** in the python that script asks for, with its own arguments, before anything is set. So no activity 38 script re-executes.
3. **Then `configure()` sets, on activity 38's `scenes` module:** `RUN`, `SEED`, `THROWAWAY_SEED`, `PLAN` and `FIT_GROUPS`. It replaces the contents of `lock_outputs.GROUPS_OF` in place with the seven arms; `score.py` holds that same dict.
4. **For the ellipse set it also sets** `RUN` to the sub-folder `ellipses/`, and `GROUPS`, `FIT_GROUPS` and `NETWORK_GROUPS` to the two ellipse groups. They keep activity 38's names, `control` and `eps_plus_1.0`, so that the frozen reading code finds its control group. The folder tells the sets apart.
5. **`report` is imported after `configure()`**, since it fixes its shifted groups and its seed at import. Then `report.SEED` is set back to 20261202. `readings()` refuses any other value.
6. **`report.OURS` and `report.METHODS` are never changed.** `read.py` hands `reading()` rows in which the repaired fit is named `fit` and its selector `selector`, with the committed pair left out; and the rows as they are for the committed pair.
7. **Activity 38's `make_scenes` and `check_format` are never called for the ellipse set.** `make_ellipses.py` writes its inputs with activity 38's `write_observation`, unchanged. So every input file of the activity carries the same data set label, and none names its set or group. It writes the truth in the layout the scorer reads.
8. **`require_freeze` reads the freeze from the run root.** So `ellipses/` holds a byte-identical copy of `freeze.json`, committed in the same commit, and the three fixed files.
9. **`run_repaired.py` never calls `driver.one` or `driver.main`.** After `repair.install()` those write into activity 43's run folder.
10. **One value is not set back**, as in activity 40: `check_format.py` resamples the twin rows' interval with the scene seed. It is a diagnostic.

The tests that a setting arrived are under "Tests before the freeze".

## Scenes

### Discs: five groups, as in activities 38 and 40

| Item | Value |
|---|---|
| **Seed** | **2026120244.** It appears in no file of this checkout, tracked or not, also not as digits inside another number. I have drawn nothing from it |
| Geometry draw | `numpy.random.default_rng([2026120244, 38, geometry])`, activity 38's function unchanged. The 38 is a constant of the frozen generator |
| Noise draw | `default_rng([2026120244, 38, geometry, 1]).standard_normal((2, 32, 16))`, one draw per geometry, shared by the five groups |
| Throwaway seed | 44000001: three geometries that test the code, one each with one, two and three bodies |
| Rows | 72 geometries × 5 groups = 360, and the 72 twin rows |

Seeds used or named before, and not used here: 20261202, 38000001, 20261240, 40000001, 20261241.

**If a draw or a series fails after the freeze**, the scene script stops and has written no input file. The next seed, **2026120245**, is then frozen in a new commit before any method sees a row.

### Ellipses: two groups

**Why ellipses.** A rounded square of a disc's area stays within about a tenth of the disc's radius. An ellipse whose long axis is 1.5 to 2 times its short one is 22 to 41% longer than that disc and 18 to 29% narrower: no single disc is its model.

| Item | Rule |
|---|---|
| Geometries | 72: numbers 0 to 23 hold one ellipse, 24 to 47 two, 48 to 71 three |
| Draw | `default_rng([2026120244, 44, geometry])`. Per body, in this order: equivalent radius, uniform in 0.16 to 0.39 m, so the areas are the discs'; axis ratio, uniform in 1.5 to 2.0; angle of the long axis, uniform in 0 to π; centre x, then y, uniform so that the body's bounding box stays inside ±0.92 m; permittivity, uniform in 1.001 to 1.5 |
| Separation | Every two bodies at least two pixels apart, edge to edge (0.0635 m), from 720 points on each edge, and neither holds a point of the other. A scene that breaks this is drawn again whole, up to 1,000 times |
| Groups | **Control** (as drawn, 5% noise) and **permittivity +1.0** (every body raised by 1.0, 5% noise), on the same 72 geometries |
| Noise | The release's rule, as for the discs. One draw per geometry, `default_rng([2026120244, 44, geometry, 1]).standard_normal((2, 32, 16))`, shared by both groups |
| Truth map | A node of the release's 64 × 64 grid takes the permittivity of the body it lies in, else 1: the discs' rule |

- **Why two groups.** Each group costs 144 fits. A third would pass the coordinator's 1,200.
- **Why +1.0 and not +2.0.** On the development rows the gain was the same size in both (+0.248 and +0.245). The pixel solver's error grows with the permittivity, so +1.0 gives the cleaner data.
- The ellipse geometries are their own draw. They are not the disc geometries with another shape, so the two sets are not paired.

### The forward model of the ellipse rows

**What it is.** The release's kind of volume solve, [`NativeOperator`](../../../../experiments/single_view_development_baselines/classical_geometry.py), which takes its grid from the arrays it is given. Here it runs on **256 × 256 cells with a quarter of the release's step** (0.0079 m), centred on the box, so each release pixel holds 4 × 4 cells.

- **The solver's map.** A cell's contrast is the body's contrast times the share of the cell inside the body, from 4 × 4 points in the cell.
- All 16 transmitters are solved, for the noise scale. The step limit is activity 38's, 40 × 100.
- **Finer than any method.** BIM, the selector's replay and both networks work on 64 × 64. Our fits use boundary elements and no grid.

**How independent it is, said plainly.**

- **It shares no code and no discretisation with our boundary solver.** Our solver is the fit's own, so it cannot make the data.
- **It is the same kind of solver as BIM's forward solve and the selector's replay**, at a quarter of their step, and the networks were trained on that kind of data. Any leaning is towards the pixel methods, not towards our fits.
- **It is not exact.** No series exists for ellipses in this checkout. Its error is measured in three ways, below.

**Before the freeze, on open circles: which grid.** The solver is run on activity 38's 72 development geometries, in the control and at +1.0, and compared with the exact series.

| Check | Passes if, in each of the two groups |
|---|---|
| Transmitter 0's clean row against the exact series, relative difference | The median is at most 0.005 and the largest is at most 0.02 |

- **Why these limits.** The rows carry 5% noise. A data error of 0.02 is under half of that on every row, and a tenth of it at the median.
- **Two sizes are tried, in this order: 256, then 512.** The first that passes is used and goes into the freeze. For scale: at 64 × 64, on activity 40's rows, the same difference had a median of 0.017 in the control and 0.025 at +1.0.
- **If neither passes, the ellipse set is not made.** I tell the coordinator before the freeze. The results then give the measured numbers and keep the circle match as an untested limit. The disc set does not depend on this.

**Before the freeze, on hand-made ellipses.** Two and three ellipses of the largest size and ratio, two pixels apart, at 1.5 and at 2.5; and one of the smallest size. Each must converge inside the step limit, and its row at the chosen grid must differ from the row at twice that grid within the same two limits.

**After the freeze, on the ellipse rows themselves, before any fit.** Transmitter 0's clean row at the chosen grid against twice that grid, for all 144 rows, with the same two limits per group. **If it fails, no method runs on the ellipse set**, the disc set goes on, and the results say so.

## Arms and settings, fixed now

Every arm reads the observation file only: transmitter 0's 32 complex values, the acquisition, the range 1.0 to 5.0 and the noise record. All seven run on every row of both sets.

| Arm | Settings | Cost per row |
|---|---|---|
| **Committed fit** | `reconstruct_single_view(arm="bounded_raw", budget_endpoint="last_accepted")` through activity 38's `run_fit.py`, unchanged | One fit |
| **Repaired fit** | Activity 42's driver with `birth="exact_or_born"`, `accept="look_ahead_no_top"`: the same pieces, settings and bound | One fit, more work |
| **Selector on the committed fit** | Activity 38's rule: replay the April map and the fit's map through the pixel solver; keep the lower residual on all 32 receivers; a tie goes to the network; a failed replay drops that map | Two replays |
| **Selector on the repaired fit** | The same rule and the same April map, with the repaired fit's map | Two replays |
| **April network** | As released, 5%-trained weights, its own clamp of 1 to 1.6 | – |
| **October network** | `cylinder_noise05_N1`, as released | – |
| **BIM, 10 updates** | `eispy2d`, cutoff 0.05, contrast limited to 0 to 4.0 | – |

- Both fits run on the CPU with one thread.
- **A fit that fails writes no map.** That row is scored as the empty map, 1.000, for that arm, and counted. A row is run again only if its process died before writing an output; the first output always stands.

## Tests before the freeze

All on open rows, hand-made scenes or the throwaway sets. None uses a fresh scene.

**That the rules and the code are those of activities 38, 42 and 43:**

| Test | Passes if | Cost |
|---|---|---|
| **The disc generator** | With activity 38's seed it returns activity 38's 72 geometries exactly, and the saved input rows of `g000`, `g024` and `g048` in every group | 15 series scenes |
| **The scorer** | On activity 38's saved maps it returns the image error, area error and absolute norm of all 1,800 main rows of its `per_row.csv` | No fit |
| **The readings, in both places** | Given activity 38's scored rows, with repaired rows that copy the committed fit's, `read.py` returns every verdict and interval of activity 38's `reading.json`, for the repaired pair and for the committed pair | No fit |
| **The four points** | On activity 43's saved development rows `points.py` returns its `judge.json`: +0.2466 [+0.1485, +0.3454] at +1.0 and +2.0; +0.1475 [+0.0990, +0.1946] on all rows; one-disc change −0.2392, worst group −0.0012; control −0.0815; all four hold. On activity 42's check rows with its chosen change it returns that `judge.json`: the one-disc guard fails (+0.038 and +0.041), and the headline is the guard line | No fit |
| **The wording, by case** | Every row of the two wording tables below comes out of made-up numbers for its case | No fit |
| **The resampling index** | The index used by every rule equals `default_rng(20261202).integers(0, 72, (10000, 72))` | No fit |
| **The repaired runner, and activity 43's maps** | On the 24 check rows of activity 42's driver (development rows: eight geometries in the control, at +1.0 and at 30% noise) the runner returns the saved activity 43 maps exactly. **If any of the 24 differs, the freeze does not go ahead and the coordinator decides**: activity 43's numbers would then rest on other code | **24 fits** |
| **The birth's cases** | Activity 43's three no-fit tests still pass: the weak disc of activity 40 gets a body; a dense row keeps the exact scan's proposal; a row where the first-Born disc explains more takes it | No fit |
| **The selector runner** | On activity 38's 360 rows, with its saved fit and April maps, it returns its saved selector maps exactly | Replays |
| **The frozen runners** | Activity 38's four reproductions of saved activity 12 maps still pass | No fit |
| **Unchanged files** | Every file of activity 38's freeze has that hash. `driver.py`, `births.py` and `rows.py` equal `ad4808f80`; `repair.py` equals `d9502d13f`. The three copied files have the hashes in activity 38's freeze | – |

**That the finer solver and the ellipse scenes are what this plan says:**

| Test | Passes if |
|---|---|
| **At the release's grid** | With the release's own 64 × 64 arrays the finer solver's code returns activity 38's pixel solver's field exactly |
| **The maps** | An ellipse of ratio 1 gives activity 38's truth map of that disc exactly. The solver's map of an ellipse sums to its area within 0.1% |
| **The circles and the hand-made ellipses** | The limits under "The forward model of the ellipse rows" |

**That the settings arrive in every script and every python, for both sets.** These run on the throwaway sets, after they have gone through `pipeline.py` for every script:

| Test | Passes if |
|---|---|
| **The disc scenes** | The three geometries equal a direct draw, written out in the test with numpy only, from `[44000001, 38, geometry]`, and differ from activity 38's and activity 40's. The noise equals a direct draw from `[44000001, 38, geometry, 1]` |
| **The ellipse scenes** | The three geometries equal a direct draw, written out in the test with numpy only, from `[44000001, 44, geometry]`; the noise likewise. Each input file records its seed, and the two sets' input files have the same fields and the same data set label |
| **Where the maps are** | Every expected map is under this activity's folder: 111 files for the discs and 42 for the ellipses, for exactly the seven arms. No folder exists for a locked-range row |
| **The lock and the scores** | Each set's outputs manifest and `per_row.csv` list exactly the seven arms over that set's groups. Nothing is missing or failed |
| **The other run folders** | Nothing under the run folders of activities 38, 40, 42 and 43 was created, removed or changed: every path, modification time and size equals a listing made before the first run, and `git status` is clean there |
| **The freeze copy** | The two `freeze.json` files are byte-identical |
| **The truth hashes** | The truth manifest lists every truth file of both sets, and the scoring step refuses a set whose truth file differs from it |
| **The readings on the throwaway rows** | Every score file is written with the resampling seed 20261202 |

**One development replay, deciding nothing.** The selector is run on activity 43's 360 saved maps of the repaired change: replays only, on rows whose truth is open. Its means go into this plan before the freeze, under "What the development rows lead me to expect". No arm, setting or rule changes after it.

**Throwaway run.** Three geometries from seed 44000001 in each set, through every arm: 30 fits on the discs and 12 on the ellipses. Their scores are never results. No setting changes after them; a code fault found on them is fixed and listed in the results.

## Order of work

1. **This plan, pushed.** Codex reviews it. Then the coordinator's go.
2. **Code, tests, the development replay, the finer solver's checks, the throwaway run.** First of all `pipeline.py prepare`. Review fixes go into this plan and are listed at its end.
3. **Freeze**, on the coordinator's word. `freeze.json` holds this plan's commit and hash, the seeds, every setting and rule, the grid chosen for the ellipse rows with its measured differences, the test results, and the hashes of the code, weights and outside sources. Committed and pushed. **No test scene exists before this commit.**
4. **Scenes.** The disc rows and the ellipse rows. **One input commit holds, for both sets, the manifest of input hashes and the truth manifest**: the hash of each `truth_scoring_only/scenes.json` and of every truth array.
5. **Checks, before any fit.** The data-format check on the disc control group: **if it fails, nothing else runs and I report.** The refinement check on the ellipse rows: if it fails, the ellipse set stops there.
6. **Runs.** Every arm on every row, once: networks, BIM, the committed fit, the repaired fit, then both selectors.
7. **Lock the outputs.** One manifest per set of every map's hash, with failures, committed and pushed.
8. **Score once.** The truth files are checked against the truth manifest first. Then the rules below, and `results.md`.

Truth is mine by construction, so the lock is this order: settings before scenes, truth hashes before runs, maps before scores. The runners read `inputs/` only.

## Scoring

As in activity 38, with its code, for both sets.

- **Primary: image error.** The norm of the map minus the truth over the norm of the truth minus the background, on the 64 × 64 grid. An empty map scores 1.
- **Secondary: area error at the truth level.** Reported with the same intervals. It enters no rule.
- **Diagnostic: absolute error norm**, beside every "keeps" line.
- A missing or invalid map is scored as the empty map and counted.
- **Intervals:** the 95% percentile interval of 10,000 paired resamples of the 72 geometries. **The resampling seed stays 20261202 in every rule.** It picks which geometries enter a resample and draws no scene.

## Reading rules, written before any run

### Primary: activity 42's four points, on the 360 disc rows

The repaired fit against the committed fit, image error:

1. **Dense discs.** The committed fit's error minus the repaired fit's over the 144 rows of +1.0 and +2.0: lower end above zero.
2. **All rows.** The same over the 360 rows: lower end above zero.
3. **One-disc guard.** On the 120 one-disc rows the repaired fit's mean is not above the committed fit's by more than 0.01, and not by more than 0.02 in any group.
4. **Control guard.** On the 72 control rows the repaired fit's mean is not above the committed fit's by more than 0.01.

| Outcome | Wording |
|---|---|
| A guard fails | "The repaired birth fails the one-disc guard", or "the control guard", or both. The gains are reported and do not count as held. **This line wins** whatever the intervals say |
| Guards hold, both lower ends above zero | "The repaired birth's gain holds on fresh discs", with both gains and intervals |
| Guards hold, one lower end above zero | "The gain holds on dense discs but is not shown on all rows", or the other way round |
| Guards hold, neither lower end above zero | "The repaired birth's gain is not shown on fresh discs" |

- A part whose upper end is below zero reads "there the committed fit is ahead" in place of "not shown".
- **"Holds" is about our own fit only.** It is not an advantage over any comparator; that is activity 38's rule, below.
- **The circle match stands beside every gain on the disc rows**, in these words: the birth scans exact circles on scenes of exact circles, with its own code and the same physics.
- The results give the fresh gains beside the development ones and say so plainly if they are smaller.

### The shape reading: the same four points, on the 144 ellipse rows

With the ellipse set's two groups in place of five: the gain on the 72 rows at +1.0; the gain on all 144 rows; the guard on the 48 one-ellipse rows (0.01 over all, 0.02 in either group); the control guard (0.01).

| Outcome | Wording |
|---|---|
| A guard fails | "On ellipses the repaired birth fails the one-body guard", or "the control guard", or both. **This line wins** |
| Guards hold, both lower ends above zero | "The gain carries over to separated ellipses" |
| Guards hold, one lower end above zero | "On ellipses the gain holds at +1.0 but is not shown on all rows", or the other way round |
| Guards hold, neither lower end above zero | "On ellipses the gain is not shown" |

- **This line is always given with the primary answer**, whatever it says.
- **How much carries over is a description.** The ellipse gains stand beside the disc gains of the same two groups. The two sets are not paired, so no rule compares them. If the ellipse gain is the smaller, the results say by how much.
- "Carries over" speaks for ellipses of these sizes and ratios only.

### Activity 38's readings, unchanged, for the repaired fit and its selector

"Ours" is the repaired fit alone or the selector on its map; each is read on its own, and each group on its own. The rules are those of the [activity 38 plan](../38_test_the_fit_off_the_training_distribution/plan.md), "Reading rules", run by the same code:

- **Advantage in a group.** The data-format check passed. The comparator's image error minus ours has a lower end above zero against the April network, the October network and BIM, 10 updates. No comparator failed numerically on more than 3 of the 72 rows. **Our mean image error is below 0.5, in the control too.**
- **No advantage.** Any of those intervals includes zero, or our mean is 0.5 or more. An upper end below zero reads "that comparator leads".
- **Keeps its image error.** The change from the control, paired by geometry: upper end at most 0.10 keeps; lower end above 0.10 loses; otherwise unresolved. Applied to every method, with the change of the absolute error norm beside each line.
- **The wording table** of activity 38, including "Ours does not recover these scenes" at a mean of 0.5 or more, and the noise group's ending.
- **Both of ours in every summary line. The selector against its own fit**, as a separate line. **No correction for the number of comparisons.**

**On the two ellipse groups the same code gives the verdicts**, and its first condition is that both checks passed: the disc set's data-format check and the ellipse rows' refinement check. The sentences are this plan's, since activity 38's speak of discs and of the training distribution:

| Verdict | Sentence |
|---|---|
| Advantage, control | "On separated ellipses under the wide bound, ours leads" |
| Advantage at +1.0, and ours keeps | "On dense ellipses ours leads and keeps its error" |
| Advantage at +1.0, ours loses or is unresolved | "On dense ellipses ours leads, but its own error rises" |
| No advantage, ours below 0.5 | "No advantage shown" |
| Ours at or above 0.5 | "Ours does not recover these scenes" |

Every reading of an ellipse group ends "on ellipses; fields from the finer pixel solver; the networks were trained on cylinders". The ellipse control is never called inside the training distribution.

### One secondary line: the two selectors

The selector on the committed fit minus the selector on the repaired fit, image error, over the 360 disc rows. A lower end above zero reads "the repaired birth also helps under the selector". Otherwise "not shown under the selector". The same line on the ellipse rows is a description.

### Reported beside the rules, deciding nothing

- **The committed fit and its selector, read by the same code.** A repeat of activity 38 on fresh rows. It enters no headline.
- The gains per group and by number of bodies, and on area error.
- **Weak discs.** Every one-disc row whose disc is below 1.069, the scan's first material, with both fits' errors: the hole of activity 42, looked for on fresh rows.
- **Three dense bodies**, where the development rows were worse than an empty map.
- What each fit drew: bodies kept, rows with no body, maps worse than an empty map, births by the exact scan and by the first-Born disc, pairs tried, kept and refused at the top, work units, seconds. First bodies inside a true body are counted at scoring time only.
- The ellipse gains by axis ratio, in thirds.
- Activity 38's report items: the clamp line, the twin rows, pairs closer than 0.08 m, near-invisible discs, area error with every body counted.

### Figures

Three, named now: each geometry's image error under the committed fit against the repaired fit, by group, for the discs and for the ellipses; and the image error of every geometry by group and method. The figure script reads the score files only and is **outside the freeze**. A figure decides nothing.

## What the development rows lead me to expect

From activity 43's saved rows, and from activity 42's run on activity 40's rows. Expectations, not rules.

- **The gains will probably clear zero, and be smaller than in development.** Development: +0.247 [+0.149, +0.345] at +1.0 and +2.0, +0.148 [+0.099, +0.195] on all rows. Activity 42's change on a second open set: +0.243 and +0.124. The change was chosen on the first set, which flatters it.
- **The one-disc guard is the point that can fail.** One row of 24 can move a group's one-disc mean by 0.04, twice the limit. A single one-disc geometry that loses its body breaks it; that happened to activity 42's change. The repair closed the hole that was found. A hole not yet found would read "fails the one-disc guard", as written.
- **The repaired fit alone will probably read "does not recover" in every shifted group**, also where it is far ahead. Its development means were 0.401, 0.531, 0.613, 0.707 and 0.587, against the committed fit's 0.483, 0.644, 0.861, 0.952 and 0.637. Four of the five are above the 0.5 line, which stays.
- **Where that mean comes from.** At +1.0 and +2.0 activity 42's change scored 0.168 with one disc, 0.715 with two and 1.086 with three. The repaired change differs from it on 7 of those 144 rows.
- **In the control** the repaired fit's 0.401 sat above the April network's 0.358, so "no advantage shown" is likely.
- **Its selector:** not known yet. The development replay's means go here before the freeze.
- **The ellipses: no expectation.** No fit of ours has run on an ellipse, and nothing was chosen with one in view.
- **What 72 geometries can resolve.** In development the standard error was 0.024 on all rows and 0.050 on the dense rows. If the ellipse rows are alike, a true gain of 0.05 on all rows is shown about half the time. So "not shown" never reads "no gain".

## Budget

| Fits | Count |
|---|---|
| The repaired runner's test: 24 development rows | 24 |
| Throwaway run: 3 geometries × (5 + 2) groups × 2 fits | 42 |
| Discs: 72 geometries × 5 groups × 2 fits | 720 |
| Ellipses: 72 geometries × 2 groups × 2 fits | 288 |
| **Total** | **1,074** |

- The coordinator's budget is 1,100. **I stop and ask before fit 1,101.** The 26 between are for rows whose process died. The coordinator's line is 1,200.
- The investigation stands at 10,271 fits; this would bring it to 11,345.
- **Time, from saved runs with six workers.** 360 rows took 8.6 minutes with the committed fit, and 9 to 18 with a fit of this birth. The first fit of each arm and the first finer solve are timed before any total is quoted.
- Other runs, none a fit: the networks, BIM and two selections on every row; 360 series scenes; the finer solver on 144 open circle scenes per size tried, on the hand-made ellipses, on the 144 ellipse rows and on their refinement; and the replays of the tests.
- Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1`. The scripts do not exist yet; these names are fixed here and the exact lines go into `freeze.json`.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/test_repaired_birth_blind
RUN=results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind
$PY $E/pipeline.py prepare                        # list four run folders; copy activity 38's three fixed files
$PY -m pytest $E/test_blind.py -q                 # no fit: the rules on saved rows; after the throwaway run, that the settings arrived
$PY $E/run_repaired.py --reproduce --workers 6    # 24 fits: the saved activity 43 maps
$PY $E/run_selectors.py --reproduce               # replays: the saved activity 38 selector maps
$PY $E/run_selectors.py --development             # replays: activity 43's maps, for the expectation
$PY $E/fine_solver.py --validate                  # open circles against the exact series: picks the grid
$PY $E/fine_solver.py --worst-cases               # hand-made ellipses
# the throwaway run: every line from make_scenes to read.py below with --throwaway; then the tests once more
$PY $E/freeze.py                                  # commit and push
$PY $E/pipeline.py make_scenes                    # discs: the 360 rows and the twin rows
$PY $E/make_ellipses.py                           # ellipses: the 144 rows
$PY $E/pipeline.py hash_truth                     # both sets; commit and push the input and truth manifests
for N in april october; do $PY $E/pipeline.py run_networks --release $N --groups control control_twin; done
$PY $E/pipeline.py check_format                   # discs: stop everything if it fails
$PY $E/fine_solver.py --refine                    # ellipses: stop the ellipse set if it fails
for S in discs ellipses; do
  for N in april october; do $PY $E/pipeline.py --set $S run_networks --release $N; done
  $PY $E/pipeline.py --set $S run_bim
  $PY $E/pipeline.py --set $S run_fit --workers 6 # the committed fit
  $PY $E/run_repaired.py --set $S --workers 6
  $PY $E/run_selectors.py --set $S                # one selector per fit
  $PY $E/pipeline.py --set $S lock_outputs
done                                              # commit and push both output manifests
for S in discs ellipses; do $PY $E/pipeline.py --set $S score && $PY $E/read.py --set $S; done
$PY $E/plot_results.py
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/`. The name is fixed today, the day of this plan. The ellipse set has the same layout under `ellipses/`.
  - `freeze.json`, `inputs/manifest.json`, `inputs/truth_manifest.json`, `format_check.json`, `outputs_manifest.json`; `ellipses/refinement_check.json`
  - `scores/per_row.csv`, `scores/primary.json`, `scores/reading.json`, and `scores/reading_committed.json` for the repeat
  - The inputs, maps and records as `inputs.tar.gz`, `maps.tar.gz` and `records.tar.gz`
  - `tests/` for the test outputs, the listings of the four run folders, the finer solver's checks and the development replay; `throwaway/` for the test runs
- Code: `experiments/test_repaired_birth_blind/`
- Report: `results.md` here, figures in `figures/`

## Outside the checkout

As in activities 38 and 40 and no more: the code the runners already import and check by hash at every start. That is `eispy2d` and its python, the April release's files, and the October release's files and checkpoint. The release archive, the release's paper and code, and the web are not read.

## What this cannot show

- **The change was chosen on open rows.** Development picked it on activity 38's rows, and activity 40's rows showed the fault it repairs. The fresh disc rows differ from both by the draw only.
- **The circle match, on the five disc groups.** The ellipse rows speak to it for ellipses of ratio 1.5 to 2, in two groups. Other shapes, touching bodies and +2.0 on ellipses stay untested.
- **The ellipse fields are not exact.** Their error is held under limits fixed here, on circles and by refinement. They come from the pixel methods' kind of solver.
- **No release reference exists for ellipses.** The network part of the data-format check cannot be made for them, and the networks were trained on cylinders.
- **A gain over our own fit is not an advantage.** Only activity 38's rule speaks about the networks and BIM, and its 0.5 line stays.
- **Three dense bodies are unsolved**, and were worse than an empty map in development.
- **A small true gain can be missed**, on the ellipse rows above all.
- **A driver change.** The fit of one body, its work allowance and the gain thresholds live in `solvers/`, unchanged.
- **Separated bodies, simulated, one transmitter, one frequency.**
- **The noise group runs the 5%-trained weights.** The October release's 30%-trained weights are not run.
- Every limit listed in the [activity 38 plan](../38_test_the_fit_off_the_training_distribution/plan.md) under "What this cannot show" holds here too.

## For the reviewer

The places where I would look first:

1. **The ellipse set through the frozen code**, items 4, 7 and 8 of "How the frozen code is driven". Activity 38's code was not written for a second set.
2. **The finer solver's limits and its two sizes.** I could not run it, so 0.005 and 0.02 are set from the noise level, not from a measurement.
3. **The wording tables**, where a guard and an interval disagree.
4. **The seeds**, and the commits named for activities 42 and 43.

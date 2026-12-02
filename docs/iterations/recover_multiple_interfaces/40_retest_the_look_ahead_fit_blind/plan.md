# Retest the look-ahead fit blind, on fresh separated discs

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists and before any scene is made.
It follows [activity 39](../39_find_why_the_fit_drops_separated_discs/results.md), which picked the look-ahead switch on 360 open rows, and reuses the pipeline of [activity 38](../38_test_the_fit_off_the_training_distribution/plan.md).

**No test scene exists yet, and none is made before the freeze.** The freeze waits for the coordinator's word.
This plan was changed once before the freeze, after `reviewer-claude`'s [review](review_reviewer_claude.md) (verdict: hold). Every change is listed under "Changes before the freeze" at the end.

To write it I read this checkout only: the plans, results, reviews and code of activities 38 and 39, and their committed score files. I ran no fit, no solve and no scene. The new seed was searched for as a number; nothing was drawn from it.

## Questions

1. **Primary. Does the look-ahead gain hold on fresh rows?** By activity 39's rule: over all rows, the committed fit's image error minus the look-ahead fit's has a 95% interval clear of zero, and the one-disc guard holds.
2. **Activity 38's readings, for the look-ahead fit and for its selector.** In each group: an advantage over both released networks and BIM, 10 updates? Does it keep its image error from the control?

The answer covers separated circular discs, simulated, one transmitter at one frequency, drawn by the generator that drew the development rows.

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by image error or area error of the material map | The user, 2 December 2026: "it is to recover the actual material distribution. so its always image error/area error" |
| "a fresh seed fixed in the plan, never used before; the frozen activity 38 pipeline (generator, groups, 72 geometries of one to three separated discs, runners, scorer, the 1.0 to 5.0 bound) with only the fit changed; a new freeze before any scene" | The coordinator, 2 December 2026 |
| "Arms: the look-ahead fit (activity 39 driver, switch look_ahead) and the committed fit, both on every row, so the gain is paired; the selector on each of the two fits (replays only); April, October, BIM 10 updates" | The coordinator |
| "Primary question: does the look-ahead gain over the committed fit hold on fresh rows, by activity 39's rule (gain interval over all rows clear of zero, one-disc guard). Then activity 38's readings, rules unchanged (advantage, keeps, the 0.5 floor, the 3-of-72 numerical rule, the noise wording), for the look-ahead fit and its selector" | The coordinator |
| "Image error primary, area secondary" | The coordinator |
| "Budget about 750 fits including a throwaway run; ask before 1,000" | The coordinator |
| "No reads outside the checkout except the committed hash-checked loaders and code the runners import, as in 38. reviewer-claude reviews the plan before the freeze, as in 38" | The coordinator |
| The seeds. How the frozen code is driven. The tests before the freeze, with 24 fits for one of them. The wording of the primary answer | Mine, in this plan |
| Three things the coordinator had not named: the locked-range control diagnostic of activity 38 is left out; one secondary line compares the two selectors; the selector is replayed on activity 39's saved look-ahead maps before the freeze, to write down what to expect | Mine. **The coordinator accepted all three** on plan `650d57d7b`; the replay "deciding nothing" |
| "GO for everything before the freeze: code, tests, the 24-fit runner check, the replay, the throwaway run. HOLD at the freeze" | The coordinator, on plan `650d57d7b` |
| "accept must-fix 1 to 3 as written", and notes 6, 7 and 8. "if any of the 24 differ, do not freeze and tell me" | The coordinator, on the [review](review_reviewer_claude.md) |

## What is reused, and the one change

**Reused from activity 38, unchanged:**

- the generator and its draw rule: 72 geometries, 24 each with one, two and three separated discs; radius 0.16 to 0.39 m inside ±0.92 m; permittivity 1.001 to 1.5; every pair at least two pixels apart;
- the five groups on the same geometries: control, permittivity +0.5, +1.0, +2.0, noise 30%;
- the exact cylinder series, its convergence rule, the release's noise rule with one draw per geometry;
- the one wide material bound, 1.0 to 5.0, for the fits, BIM and the selector;
- the runners of the April network, the October network and BIM, 10 updates; the committed fit's runner; the selector's rule;
- the pixel solver's step limit, 40 × 100;
- the data-format check, its limits (0.10 and 0.15) and its reference numbers (April 0.296 on 20 rows, October 0.425 on 12);
- the scorer and every reading rule.

**The one change: the fit.** A second fit, look-ahead, runs on every row beside the committed fit. The selector runs once on each fit's map.

**What that forces, and what I leave out:**

| Item | In this activity |
|---|---|
| Seed, run folder, freeze | New: see "Scenes" and "Order of work" |
| Step 0 (the control's ranges) and the hand-made worst cases | **Not repeated.** The draw rule, the ranges and the limits are the same. Activity 38's `control_ranges.json`, `acquisition.json` and `worst_cases.json` are copied and their hashes go into the new freeze. So the release archive is not read at all this time |
| The locked-range control diagnostic (the fit and BIM told the range 1 to 1.5) | **Left out.** Activity 38 answered it: knowing the range was worth 0.020 to the fit and 0.007 to the selector. Here it would cost 144 fits. The generator still writes those input files; no method runs on them |
| Twin rows (the networks on the pixel solver's rows) | Kept: the data-format check needs them, and they cost no fit |
| GauGal, MR-CSI, the two replay pools | Left out, as in activity 38 |

### How the code is reused

**No file of activity 38 or 39 is edited.** Activity 38's freeze hashes its 94 files, and the new freeze checks that each still has that hash. Activity 39 has no freeze file: the driver's reference is its one commit, `a88cf8022`, and the new freeze checks the file against that commit.

New code goes in `experiments/retest_look_ahead_fit_blind/` and stays thin:

| File | What it does |
|---|---|
| `pipeline.py` | Runs a named activity 38 script on this activity's folder: see "How activity 38's scripts are driven" below. Its `prepare` step copies activity 38's three fixed files and lists activity 38's run folder |
| `run_look_ahead.py` | The look-ahead fit: `driver.reconstruct(..., switch="look_ahead")` of activity 39, called as `driver.one` calls it, writing a map in activity 38's layout |
| `run_selectors.py` | Activity 38's `select()` once per fit: the same April map against the committed fit's map, and against the look-ahead fit's map |
| `gain.py` | Activity 39's rule as one function on scored rows |
| `read.py` | The primary rule, then activity 38's `reading()` with the look-ahead fit and its selector in the places of the fit and the selector |
| `freeze.py`, `test_retest.py` | The freeze and the tests below |

Nothing under `solvers/` changes.

### How activity 38's scripts are driven, and in which order each value is set

Activity 38's code fixes some values when a module is imported, and two of its runners restart themselves in another python. So the order matters:

1. **`pipeline.py SCRIPT` first re-executes itself** in the python that script asks for (the October network's, BIM's), with its own arguments. It does this before `scenes` is imported or anything is set. To learn which python, it imports `run_networks` or `run_bim`, which load the standard library only.
2. **Then `configure()` sets, on activity 38's `scenes` module:** `RUN` (this activity's folder), `SEED` (20261240), `THROWAWAY_SEED` (40000001), `PLAN`, and `FIT_GROUPS` (the five groups). Every script reads these when it runs, not when it is imported.
3. **`configure()` also replaces the contents of `lock_outputs.GROUPS_OF`, in place,** with the seven arms: the two fits, the two selectors and BIM over the five groups; the two networks over the five groups and the twin rows. `score.py` imported that same dict, so the lock and the scores list the same arms.
4. **Then the script's own `main()` is called.** Its own check of the python now passes, so no activity 38 script re-executes.
5. **`report.SEED`.** `report.py` copies the scene seed when it is imported. `read.py` and `freeze.py` import it after `configure()` and then set it back to 20261202. `readings()` refuses to run on any other value.
6. **`report.OURS` and `report.METHODS` are never changed.** `read.py` hands `reading()` rows in which the look-ahead fit is named `fit` and the selector on its map `selector`, with the committed pair's rows left out. The committed pair is read from the rows as they are, with the look-ahead pair left out.
7. **One value is not set back.** `check_format.py` takes the seed of the twin rows' interval from the scene seed when it runs, so that interval resamples with 20261240. It is a diagnostic and decides nothing.

**The locked-range rows.** The generator is unchanged, so it still writes those 72 input files (3 in the throwaway run), and they are packed with the inputs. **No method runs on them**: `FIT_GROUPS` is the five groups, and the two new runners take the five groups only.

## Scenes

| Item | Value |
|---|---|
| **Seed** | **20261240.** It appears nowhere in this checkout, tracked or untracked. I have drawn nothing from it |
| Geometry draw | `numpy.random.default_rng([20261240, 38, geometry])`, activity 38's function unchanged. The 38 is a constant of the frozen generator and stays |
| Noise draw | `default_rng([20261240, 38, geometry, 1]).standard_normal((2, 32, 16))`, one draw per geometry, shared by the five groups |
| Throwaway seed | 40000001: three geometries that test the code, one each with one, two and three discs |
| Rows | 72 geometries × 5 groups = 360, and the 72 twin rows |

- **If the draw or the series fails after the freeze**, `make_scenes.py` stops and has written no input file, as in activity 38. The next seed, **20261241**, is then frozen in a new commit before any method sees a row.
- Everything else about the scenes is in the [activity 38 plan](../38_test_the_fit_off_the_training_distribution/plan.md), under "Scenes" and "Forward model".

## Arms and settings, fixed now

Every arm reads the observation file only: transmitter 0's 32 complex values, the acquisition, the range 1.0 to 5.0 and the noise record. No file names its group.

| Arm | Settings | Cost per row |
|---|---|---|
| **Committed fit** | `reconstruct_single_view(arm="bounded_raw", budget_endpoint="last_accepted")` through activity 38's `run_fit.py`, unchanged | One fit |
| **Look-ahead fit** | Activity 39's driver with `switch="look_ahead"`: the same pieces, settings and bound | One fit, more work |
| **Selector on the committed fit** | Activity 38's rule: replay the April map and the fit's map through the pixel solver; keep the lower residual on all 32 receivers; a tie goes to the network; a failed replay drops that map | Two replays |
| **Selector on the look-ahead fit** | The same rule and the same April map, with the look-ahead fit's map | Two replays |
| **April network** | As released, 5%-trained weights, its own clamp of 1 to 1.6 | – |
| **October network** | `cylinder_noise05_N1`, as released | – |
| **BIM, 10 updates** | `eispy2d`, cutoff 0.05, contrast limited to 0 to 4.0 | – |

**What look-ahead does.** The committed fit adds bodies one at a time and keeps a body only if both groups of four held-out receivers improve enough. When that rule refuses a body, the run ends. With look-ahead, a refused body is left in place once and one more body is born beside it; the pair is kept if it passes the same rule against the last kept scene. It acts only while at most one body is kept, since the fit draws at most three.

- The switch's code is [`driver.py`](../../../../experiments/find_why_the_fit_drops_discs/driver.py), which has one commit, `a88cf8022`, and no edit since. Its one constant, at most three bodies, is the committed fit's own limit.
- **Not every development row came from that commit.** 336 of the 360 look-ahead rows were written after it. The 24 check rows were written from 13:16:47 UTC on, before the commit at 13:19:06, and the full run kept them. The test of those 24 rows is under "Tests before the freeze".
- Both fits run on the CPU with one thread.
- **A fit that fails writes no map.** That row is scored as the empty map, 1.000, for that arm, and counted. A row is run again only if its process died before writing an output; the first output always stands.

## Tests before the freeze

All on open rows or on the throwaway set. None uses a fresh scene. The results are under "Tests and throwaway run" below.

**That the rules and the code are those of activities 38 and 39:**

| Test | Passes if | Cost |
|---|---|---|
| **The generator** | With activity 38's seed it returns activity 38's 72 geometries exactly, and the saved input rows of `g000`, `g024` and `g048` in every group | 15 series scenes |
| **The scorer** | On activity 38's saved maps it returns the image error, area error and absolute norm of all 1,800 main rows of its `per_row.csv` | No fit |
| **The readings, in both places** | Given activity 38's scored rows, with look-ahead rows that copy the committed fit's, `read.py` returns every verdict and interval of activity 38's `reading.json` for the look-ahead pair and for the committed pair | No fit |
| **The primary rule** | On activity 39's saved rows `gain.py` returns its `judge.json` numbers for look-ahead: gain +0.0504, interval +0.0229 to +0.0804, one-disc change +0.0007, guard holds | No fit |
| **The resampling index** | The index used by the primary rule, the secondary line and both readings equals `default_rng(20261202).integers(0, 72, (10000, 72))` | No fit |
| **The look-ahead runner, and activity 39's pre-commit maps** | On activity 39's 24 check rows the committed driver returns the saved look-ahead maps exactly. **If any of the 24 differs, the freeze does not go ahead and the coordinator decides**: activity 39's gain would then rest partly on another driver | **24 fits** |
| **The selector runner** | On activity 38's 360 rows, with its saved fit and April maps, it returns its saved selector maps exactly | Replays |
| **The frozen runners** | Activity 38's four reproductions of saved activity 12 maps still pass: both networks and BIM on four rows each, the selector on 48 | No fit |
| **Unchanged files** | Every file hashed in activity 38's freeze has that hash. `driver.py` equals its one commit, `a88cf8022`. The three copied files have the hashes in activity 38's freeze | – |

**That the settings arrive in every script and every python.** These run on the throwaway set, after it has gone through `pipeline.py` for every activity 38 script. A setting that did not arrive fails them:

| Test | Passes if |
|---|---|
| **The scenes** | The three geometries equal a direct draw, written out in the test with numpy only, from `[40000001, 38, geometry]`, and differ from activity 38's. The noise equals a direct draw from `[40000001, 38, geometry, 1]`, and each input file records that seed |
| **Where the maps are** | Every expected map is under this activity's folder: 111 files, for exactly the seven arms. No folder exists for a locked-range row |
| **The lock and the scores** | The outputs manifest and `per_row.csv` list exactly the seven arms over the planned groups, the networks' twin rows and the two reference lines. Nothing is missing or failed |
| **Activity 38's run folder** | Nothing in it was created, removed or changed: every path, modification time and size equals a listing made before the first run, and `git status` is clean there |
| **The readings on the throwaway rows** | Both score files are written with the resampling seed 20261202, and the identity check holds |

**One development replay, deciding nothing.** The selector is run on activity 39's 360 saved look-ahead maps: replays only, on rows whose truth is open. Its means go into this plan before the freeze, under "What the development rows lead me to expect". No arm, setting or rule changes after it.

**Throwaway run.** Three geometries from seed 40000001, in every group, through every arm: 30 fits. Their scores are never results. No setting changes after them; a code fault found on them is fixed and listed in the results.

## Order of work

1. **This plan, pushed.** Then the coordinator's go.
2. **Code, tests, the development replay, the throwaway run.** First of all `pipeline.py prepare`: it lists activity 38's run folder and copies the three fixed files. `reviewer-claude` reads the plan meanwhile. Its fixes go into this plan, in one commit with the tests, and are listed at its end.
3. **Freeze**, on the coordinator's word after the review. `freeze.json` holds this plan's commit and hash, the seeds, every setting and rule, the test results, and the hashes of the code, weights and outside sources. Committed and pushed. **No test scene exists before this commit.**
4. **Scenes.** The 360 rows and the twin rows. The manifest of input hashes is committed.
5. **Data-format check** on the control group, as in activity 38. **If it fails, nothing else runs and I report.**
6. **Runs.** Every arm on every row, once: networks, BIM, the committed fit, the look-ahead fit, then both selectors.
7. **Lock the outputs.** One manifest of every map's hash, with failures, committed and pushed.
8. **Score once.** Then the primary rule, activity 38's readings, and `results.md`.

Truth is mine by construction, so the lock is this order: settings before scenes, maps before scores. The runners read `inputs/` only; the discs stay in `truth_scoring_only/`.

## Scoring

As in activity 38, with its code.

- **Primary: image error.** The norm of the map minus the truth over the norm of the truth minus the background, on the 64 × 64 grid. An empty map scores 1.
- **Secondary: area error at the truth level.** Reported with the same intervals. It enters no rule.
- **Diagnostic: absolute error norm**, beside every "keeps" line.
- A missing or invalid map is scored as the empty map and counted.
- **Intervals:** the 95% percentile interval of 10,000 paired resamples of the 72 geometries. **The resampling seed stays 20261202 in both rules**, as activities 38 and 39 wrote it. It picks which geometries enter a resample and draws no scene.

## Reading rules, written before any run

### Primary: activity 39's rule, unchanged

- **Gain.** The committed fit's image error minus the look-ahead fit's, averaged over the 360 rows. Its interval resamples the 72 geometries, each with its five rows.
- **Guard, on the 120 one-disc rows.** The look-ahead fit's mean image error is not above the committed fit's by more than 0.01 over all 120, and not by more than 0.02 in any group.
- **The gain holds** if the guard holds and the lower end is above zero.

| Outcome | Wording |
|---|---|
| Guard holds, lower end above zero | "The look-ahead gain holds on fresh rows", with the gain and its interval |
| Guard holds, interval includes zero | "The look-ahead gain is not shown on fresh rows" |
| Upper end below zero | "On fresh rows the committed fit is ahead of look-ahead" |
| Guard fails | "Look-ahead fails the one-disc guard"; the gain is reported and does not count as held. **This line wins** whatever the interval says, also when its lower end is above zero |

- The results give the fresh gain beside the development one, +0.050 with interval +0.023 to +0.080, and say so plainly if it is smaller.
- **"Holds" is about our own fit only.** It is not an advantage over any comparator; that is the next rule.

### Activity 38's readings, unchanged, for the look-ahead fit and its selector

"Ours" is the look-ahead fit alone or the selector on the look-ahead fit; each is read on its own, and each group on its own. The rules are those of the [activity 38 plan](../38_test_the_fit_off_the_training_distribution/plan.md), "Reading rules", run by the same code:

- **Advantage in a group.** The data-format check passed. The comparator's image error minus ours has a lower end above zero against the April network, the October network and BIM, 10 updates. No comparator failed numerically on more than 3 of the 72 rows. Our mean image error is below 0.5, in the control too.
- **No advantage.** Any of those intervals includes zero, or our mean is 0.5 or more. An upper end below zero reads "that comparator leads".
- **Keeps its image error.** The change from the control, paired by geometry: upper end at most 0.10 keeps; lower end above 0.10 loses; otherwise unresolved. Applied to every method. The change of the absolute error norm stands beside each line.
- **The wording table** of activity 38, by case, including "Ours does not recover these scenes" at a mean of 0.5 or more.
- **The noise group's wording.** Every reading of it ends "against the 5%-trained weights; the release's 30%-trained weights were not run". It is never called off the training distribution for the October release.
- **Both of ours in every summary line**, so that no headline comes from the better one alone.
- **The selector against its own fit**, as a separate line.
- **No correction for the number of comparisons.** Five groups and two of ours give ten lines; all ten are reported.

### One secondary line: the two selectors

The selector on the committed fit minus the selector on the look-ahead fit, image error, over all 360 rows, with the primary's interval. A lower end above zero reads "look-ahead also helps under the selector". Otherwise "not shown under the selector". It is not the primary answer and changes no other reading.

### Reported beside the rules, deciding nothing

- **The committed fit and its selector, read by the same code.** This repeats activity 38 on fresh rows. It enters no headline of this activity.
- The gain per group and by number of discs, and the gain on area error.
- **An identity check.** On every row where no pair was kept, the look-ahead map must equal the committed fit's map exactly. On the development rows that was 295 of 360. **If a row breaks it,** the rows are listed as a fault, and the gain is given a second time with those rows set to the committed map. The primary answer stays the one from the maps as run; the second number stands beside it.
- What each fit drew: bodies kept, rows with no body, pairs tried and kept, work units, seconds.
- Activity 38's report items: the clamp line, the twin rows, pairs closer than 0.08 m, near-invisible discs, area error with every disc counted, the fit's starting limit, and the two leanings that remain without an inverse crime.

### Figures

Two, named now: each geometry's image error under the committed fit against the look-ahead fit, by group; and the image error of every geometry by group and method, as in activity 38. The figure script is this activity's own, reads `per_row.csv` only and is **outside the freeze**, so a fault in a figure can be fixed. A figure decides nothing. Activity 38's `plot_results.py` is never called: it writes into activity 38's figures.

## What the development rows lead me to expect

From activity 39's saved rows. These are expectations, not rules.

- **The gain will probably be smaller than +0.050.** Look-ahead was the best of four switches on those rows, and the best of several is flattered by its own rows.
- **What 72 geometries can resolve.** On the development rows the gain's standard error was 0.015, so the interval reaches about 0.03 either side. A true gain of 0.05 passes about nine times in ten; a true gain of 0.03 about half the time. So an interval that includes zero reads "not shown", never "no gain".
- **The gain sat in a few places.** By group: +0.127 in the control, +0.056 at +0.5, +0.041 at 30% noise, +0.022 at +1.0, +0.006 at +2.0. By discs: none with one, +0.106 with two, +0.046 with three.
- **The look-ahead fit alone.** In the control it was level with the April network (0.356 against 0.358), so "no advantage shown" is the likely reading there. In every shifted group its mean was above 0.5 (0.588 to 0.947), so "does not recover" is likely.
- **Its selector, from the development replay** (run 2 December 2026 on the 360 open rows; [`development_reading.json`](../../../../results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/tests/development_reading.json)). Mean image error:

| Group | Selector on the look-ahead fit | Selector on the committed fit | April network | Reading of the look-ahead selector on these open rows |
|---|---|---|---|---|
| Control | 0.303 | 0.325 | 0.358 | Leads all three comparators; the April network by +0.056 [+0.018, +0.091] |
| +0.5 | **0.493** | 0.508 | 0.620 | Leads all three, and its mean is under the 0.5 line by 0.007 |
| +1.0 | 0.817 | 0.820 | 0.877 | Does not recover |
| +2.0 | 0.945 | 0.949 | 0.988 | Does not recover |
| Noise 30% | 0.534 | 0.532 | 0.534 | Does not recover |

- **One line sits on a threshold.** At +0.5 the selector on the look-ahead fit reads as an advantage on the development rows only because 0.493 is below 0.5. On fresh rows it can fall on either side. **The line stays at 0.5, unrounded**, and the results will give the distance to it.
- **Under the selector the gain nearly vanishes.** The selector on the committed fit minus the selector on the look-ahead fit is +0.009 [−0.008, +0.026] on the development rows: "not shown under the selector". So the secondary line is likely to read "not shown" on fresh rows too.
- The selector kept the look-ahead fit's map on 64, 54, 49, 59 and 56 of the 72 rows of the five groups.
- These numbers changed no arm, setting or rule.

## Budget

| Fits | Count |
|---|---|
| The look-ahead runner's test: 24 development rows | 24 |
| Throwaway run: 3 geometries × 5 groups × 2 fits | 30 |
| The committed fit: 72 geometries × 5 groups | 360 |
| The look-ahead fit: 72 geometries × 5 groups | 360 |
| **Total** | **774** |

- The coordinator's "about 750" is the last three lines. The 24 test fits are mine.
- **I stop and ask before fit 801.** The 26 between are for rows whose process died. The coordinator's line is 1,000. The investigation stands at 7,451 fits.
- **Used before the freeze: 54.** The 24 test fits and the 30 throwaway fits. 720 remain.
- **Time, from saved runs with six workers.** The committed fit took 5.8 s at the median and 0.5 GiB: about 8 minutes for 360 rows. Look-ahead took 16 s at the median and 33 s at most: about 15 minutes. The first throwaway fit of each arm is timed before any total is quoted.
- Other runs, none a fit: 360 passes of each network and 72 on the twin rows, 360 BIM runs, 720 selections of two replays each, 360 series scenes of 16 transmitters, and the replays of the tests.
- Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1`. The scripts do not exist yet; these names are fixed here and the exact lines go into `freeze.json`.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/retest_look_ahead_fit_blind
RUN=results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind
$PY $E/pipeline.py prepare                       # list activity 38's run folder; copy its three fixed files
$PY -m pytest $E/test_retest.py -q               # no fit: the rules on saved rows; after the throwaway run, that the settings arrived
$PY $E/run_look_ahead.py --reproduce --workers 6 # 24 fits: the saved activity 39 maps
$PY $E/run_selectors.py --reproduce              # replays: the saved activity 38 selector maps
$PY $E/run_selectors.py --development            # replays: activity 39's look-ahead maps, for the expectation
$PY $E/pipeline.py make_scenes --throwaway       # then every run line below with --throwaway, and the tests once more
$PY $E/freeze.py                                 # commit and push
$PY $E/pipeline.py make_scenes                   # the 360 rows and the twin rows
for N in april october; do $PY $E/pipeline.py run_networks --release $N --groups control control_twin; done
$PY $E/pipeline.py check_format                  # stop here if it fails
for N in april october; do $PY $E/pipeline.py run_networks --release $N; done
$PY $E/pipeline.py run_bim
$PY $E/pipeline.py run_fit --workers 6           # the committed fit
$PY $E/run_look_ahead.py --workers 6
$PY $E/run_selectors.py                          # one selector per fit
$PY $E/pipeline.py lock_outputs                  # commit and push
$PY $E/pipeline.py score && $PY $E/read.py       # scored once; the primary rule, then activity 38's readings
$PY $E/plot_results.py
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/`. The name is fixed today, the day of this plan.
  - `freeze.json`, `inputs/manifest.json`, `format_check.json`, `outputs_manifest.json`
  - `scores/per_row.csv`, `scores/primary.json`, `scores/reading.json`, and `scores/reading_committed.json` for the repeat of activity 38
  - The inputs, maps and records as `inputs.tar.gz`, `maps.tar.gz` and `records.tar.gz`
  - `tests/` for the test outputs, the listing of activity 38's run folder and the development replay; `throwaway/` for the test run
- Code: `experiments/retest_look_ahead_fit_blind/`
- Report: `results.md` here, figures in `figures/`

## Outside the checkout

As in activity 38 and no more: the code the runners already import and check by hash at every start. That is `eispy2d` and its python, the April release's files, and the October release's files and checkpoint. The new freeze records the same hashes. The release archive, the release's paper and code, and the web are not read.

## What this cannot show

- **The same generator.** The fresh rows differ from the development rows by the draw only. This tests whether the gain was fitted to those 72 geometries. It does not test other shapes, touching bodies or measured data.
- **Separated true circles, simulated, one transmitter, one frequency.** The scenes are the fit's own shape class.
- **A gain over our own fit is not an advantage.** The primary answer compares two of our fits. Only activity 38's rule speaks about the networks and BIM.
- **A small true gain can be missed.** See "What 72 geometries can resolve".
- **Look-ahead is a driver switch.** It answers the simplest case of the stopping rule: one missing partner. Three discs, and a first body born outside every true disc, stay open; those are `solvers/` matters for the coordinator.
- **Above the training permittivity little is expected.** On the development rows look-ahead moved +1.0 by 0.022 and +2.0 by 0.006.
- **The noise group runs the 5%-trained weights.** The October release's 30%-trained weights are not run.
- **The control's size and position ranges** are those activity 38 measured on 64 open test scenes.
- Every limit listed in the [activity 38 plan](../38_test_the_fit_off_the_training_distribution/plan.md) under "What this cannot show" holds here too.

## Tests and throwaway run, 2 December 2026

Run on the coordinator's go, before the freeze. **No number here is a result.**

| Check | Outcome |
|---|---|
| Tests | **16 pass** ([`test_retest.py`](../../../../experiments/retest_look_ahead_fit_blind/test_retest.py)), the five on the throwaway set among them. The two runner checks and the frozen runners are scripts with their own lines below |
| **Activity 39's 24 check rows through the committed driver** | **24 of 24 maps identical** to the saved look-ahead maps; 2 of them kept a pair. So the 24 rows made before the driver's commit are what the committed driver returns ([`look_ahead_runner.json`](../../../../results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/tests/look_ahead_runner.json)) |
| The selector on activity 38's rows | 360 of 360 saved selector maps reproduced exactly |
| The frozen runners | Both networks and BIM on four saved activity 12 rows each, the selector on 48: all reproduced exactly |
| Unchanged files | All 94 files of activity 38's freeze, and the driver against `a88cf8022` |
| Throwaway run | Three geometries from seed 40000001 with one, two and three discs, in every group. **111 maps, none missing or failed**; 141 scored rows; the readings ran |
| Where the throwaway went | Every map is under this activity's folder. **Nothing under activity 38's run folder was created or changed**: 14,398 paths, same times and sizes; `git status` clean |
| Identity check on the throwaway rows | Holds: on the 12 rows where no pair was kept, the two fits' maps are identical. Look-ahead tried a pair on 10 rows and kept it on 3 |
| **The first fit of each arm, alone** | Committed fit: 7.6 s in the fit, 8.3 s with start-up, 0.52 GiB. Look-ahead fit: 15.2 s, 15.3 s with start-up, 0.52 GiB. One thread each |
| Other times per row | April network 0.04 s, October network 0.10 s, BIM 0.12 s |
| Series | Converged at order 44 to 46 |
| Field check, throwaway | Control median 0.012 against the pixel solver; 1.31 with the row conjugated, 1.05 with the receivers reversed. Shifted groups: 0.014 to 0.039, largest 0.044 |
| Freeze record, dry run | `freeze.py --check` builds the record: every setting block equals activity 38's freeze but for the seed; 102 files hashed |

**Two things the throwaway run showed, told here so that they are no surprise later.**

- **The network check reads "failed" on the throwaway set, and that decides nothing.** It compares one-disc rows, and three geometries hold one such row. The October network scored 0.273 on it against the reference 0.425: a difference of 0.152, over the 0.15 limit by 0.002. Activity 38's own throwaway row gave 0.147. On the main run the check uses 24 one-disc rows; in activity 38 those gave 0.355 with a spread of 0.116, a difference of 0.071.
- **A code fault of mine, fixed before the freeze.** `read.py` stopped while writing its third file, on a key named twice. The scores and maps were not touched; the script was run again after the fix. No setting changed.

## Changes before the freeze

None changes an arm, a setting or a reading rule.

**The coordinator's decisions on plan `650d57d7b`, 2 December 2026** ("checked; it meets my terms"):

1. The three things it had not named are accepted: no locked-range diagnostic; the two-selector secondary line; the development replay, "deciding nothing".
2. "GO for everything before the freeze: code, tests, the 24-fit runner check, the replay, the throwaway run. HOLD at the freeze: reviewer-claude reviews the plan now; I give the freeze go after its verdict and your fixes. Plan edits before the freeze are fine; list them."

**The coordinator's decisions on the [review](review_reviewer_claude.md) (verdict: hold):** "accept must-fix 1 to 3 as written", and notes 6, 7 and 8. What was done, in one commit with the code and the tests:

| Finding | Done |
|---|---|
| 1. Two runners restart in another python, so the settings would not reach them | `pipeline.py` re-executes itself in the runner's python before anything is imported or set, so no activity 38 script re-executes. Three tests on the throwaway set, which went through `pipeline.py` for every script: the scenes are a direct draw from `[40000001, 38, g]` and differ from activity 38's; all 111 maps are under this activity's folder; nothing under activity 38's run folder was created or changed, by modification times and by `git status` |
| 2. Values fixed at import; the locked-range rows | "How activity 38's scripts are driven" now writes how and in which order each value is set: the five names on `scenes`, `GROUPS_OF` in place, `report.SEED` set back after import, and the places `read.py` gives the look-ahead pair. `FIT_GROUPS` is set to the five groups, so no command needs `--groups`. The locked-range inputs are written and never read. Three tests: the resampling index; the lock and the scores list exactly the seven arms; `read.py` on look-ahead rows that copy the committed fit's returns activity 38's verdicts in both places |
| 3. 24 of the 360 development look-ahead rows were made before the driver's commit | The line under "Arms and settings" is corrected. The 24-row test is named as the test of those maps, with the rule "if any differs, no freeze, and the coordinator decides". **Result: 24 of 24 identical** |
| Note 6 | The guard line wins over any interval. A broken identity check lists its rows, and the gain is given a second time with those rows set to the committed map |
| Note 7 | "Their freeze hashes them" and "It holds no constant of its own" are corrected: activity 39 has no freeze file, and the driver holds the limit of three bodies |
| Note 8 | The figure script is this activity's own; activity 38's is never called |

**Mine, found while writing the code:**

- **`pipeline.py prepare`** is a new first step: it lists activity 38's run folder for the test above and copies the three fixed files, each checked against activity 38's freeze.
- **The twin rows' interval in the format check resamples with 20261240.** Activity 38's code takes that seed from the scene seed when it runs. It is a diagnostic. Both rules use 20261202, and a test checks it.
- **The scorer test covers the 1,800 main rows** and three scores each, not the image error alone.
- **The readings test is one test for both places**, as the review asked, in place of the plan's "readings through this activity's code".
- **Output names.** The look-ahead fit's map is `maps/look_ahead/<group>/<scene>/map.npz` with a `record.json`; its selector is `maps/selector_look_ahead/`. The readings go to `scores/primary.json`, `scores/reading.json` and `scores/reading_committed.json`.
- **The development replay's numbers** are under "What the development rows lead me to expect".

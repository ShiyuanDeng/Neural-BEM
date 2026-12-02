# Retest the look-ahead fit blind, on fresh separated discs

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists and before any scene is made.
It follows [activity 39](../39_find_why_the_fit_drops_separated_discs/results.md), which picked the look-ahead switch on 360 open rows, and reuses the pipeline of [activity 38](../38_test_the_fit_off_the_training_distribution/plan.md).

**Nothing is run yet, and nothing runs before the coordinator's go.** `reviewer-claude` reviews this plan before the freeze.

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
| **Three things the coordinator did not name, for it to accept or strike:** the locked-range control diagnostic of activity 38 is left out; one secondary line compares the two selectors; the selector is replayed on activity 39's saved look-ahead maps before the freeze, to write down what to expect | Mine |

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

**No file of activity 38 or 39 is edited.** Their freeze hashes them, and the new freeze checks that each still has that hash.

New code goes in `experiments/retest_look_ahead_fit_blind/` and stays thin:

| File | What it does |
|---|---|
| `pipeline.py` | Runs a named activity 38 script on this activity's folder. It sets the run folder, the two seeds, the plan's path and the list of methods on activity 38's `scenes` module, then calls that script's own `main()` |
| `run_look_ahead.py` | The look-ahead fit: `driver.reconstruct(..., switch="look_ahead")` of activity 39, called as `driver.one` calls it, writing a map in activity 38's layout |
| `run_selectors.py` | Activity 38's `select()` once per fit: the same April map against the committed fit's map, and against the look-ahead fit's map |
| `gain.py` | Activity 39's rule as one function on scored rows |
| `read.py` | The primary rule, then activity 38's `reading()` with the look-ahead fit and its selector in the places of the fit and the selector |
| `freeze.py`, `test_retest.py` | The freeze and the tests below |

Nothing under `solvers/` changes.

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

- The switch's code is [`driver.py`](../../../../experiments/find_why_the_fit_drops_discs/driver.py) as it stood when the 360 development rows ran (`a88cf8022`). It holds no constant of its own.
- Both fits run on the CPU with one thread.
- **A fit that fails writes no map.** That row is scored as the empty map, 1.000, for that arm, and counted. A row is run again only if its process died before writing an output; the first output always stands.

## Tests before the freeze

All on open rows. None uses a fresh scene.

| Test | Passes if | Cost |
|---|---|---|
| **The generator through `pipeline.py`** | With activity 38's seed it returns activity 38's 72 geometries exactly, and the saved input rows of `g000`, `g024` and `g048` in every group | 15 series scenes |
| **The scorer and the readings through this activity's code** | On activity 38's saved maps they return its `per_row.csv` image errors and every verdict and interval of its `reading.json` | No fit |
| **The primary rule** | On activity 39's saved rows `gain.py` returns its `judge.json` numbers for look-ahead: gain +0.0504, interval +0.0229 to +0.0804, one-disc change +0.0007, guard holds | No fit |
| **The look-ahead runner** | On activity 39's 24 check rows it returns the saved look-ahead maps exactly | **24 fits** |
| **The selector runner** | On activity 38's 360 rows, with its saved fit and April maps, it returns its saved selector maps exactly | Replays |
| **The frozen runners** | Activity 38's four reproductions of saved activity 12 maps still pass: both networks and BIM on four rows each, the selector on 48 | No fit |
| **Unchanged files** | Every file hashed in activity 38's freeze has that hash. `driver.py` has the hash it had at `a88cf8022` | – |

**One development replay, deciding nothing.** The selector is run on activity 39's 360 saved look-ahead maps: replays only, on rows whose truth is open. Its means go into this plan before the freeze, under "What the development rows lead me to expect". No arm, setting or rule changes after it.

**Throwaway run.** Three geometries from seed 40000001, in every group, through every arm: 30 fits. Their scores are never results. No setting changes after them; a code fault found on them is fixed and listed in the results.

## Order of work

1. **This plan, pushed.** Then the coordinator's go.
2. **Code, tests, the development replay, the throwaway run.** `reviewer-claude` reads the plan meanwhile. Its fixes go into this plan, in one commit with the tests, and are listed at its end.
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
| Guard fails | "Look-ahead fails the one-disc guard"; the gain is reported and does not count as held |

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
- **An identity check.** On every row where no pair was kept, the look-ahead map must equal the committed fit's map exactly. On the development rows that was 295 of 360. A row that breaks it is listed as a fault.
- What each fit drew: bodies kept, rows with no body, pairs tried and kept, work units, seconds.
- Activity 38's report items: the clamp line, the twin rows, pairs closer than 0.08 m, near-invisible discs, area error with every disc counted, the fit's starting limit, and the two leanings that remain without an inverse crime.

### Figures

Two, named now: each geometry's image error under the committed fit against the look-ahead fit, by group; and the image error of every geometry by group and method, as in activity 38. The figure script reads `per_row.csv` only and is **outside the freeze**, so a fault in a figure can be fixed. A figure decides nothing.

## What the development rows lead me to expect

From activity 39's saved rows. These are expectations, not rules.

- **The gain will probably be smaller than +0.050.** Look-ahead was the best of four switches on those rows, and the best of several is flattered by its own rows.
- **What 72 geometries can resolve.** On the development rows the gain's standard error was 0.015, so the interval reaches about 0.03 either side. A true gain of 0.05 passes about nine times in ten; a true gain of 0.03 about half the time. So an interval that includes zero reads "not shown", never "no gain".
- **The gain sat in a few places.** By group: +0.127 in the control, +0.056 at +0.5, +0.041 at 30% noise, +0.022 at +1.0, +0.006 at +2.0. By discs: none with one, +0.106 with two, +0.046 with three.
- **The look-ahead fit alone.** In the control it was level with the April network (0.356 against 0.358), so "no advantage shown" is the likely reading there. In every shifted group its mean was above 0.5 (0.588 to 0.947), so "does not recover" is likely.
- **Its selector was never computed.** The development replay above fills this in before the freeze. One line sits near a threshold: at +0.5 the committed fit's selector was ahead of all three comparators at a mean of 0.508, just above the 0.5 line. With look-ahead it may fall on either side. **The line stays at 0.5, unrounded.**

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
- **Time, from saved runs with six workers.** The committed fit took 5.8 s at the median and 0.5 GiB: about 8 minutes for 360 rows. Look-ahead took 16 s at the median and 33 s at most: about 15 minutes. The first throwaway fit of each arm is timed before any total is quoted.
- Other runs, none a fit: 360 passes of each network and 72 on the twin rows, 360 BIM runs, 720 selections of two replays each, 360 series scenes of 16 transmitters, and the replays of the tests.
- Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1`. The scripts do not exist yet; these names are fixed here and the exact lines go into `freeze.json`.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/retest_look_ahead_fit_blind
RUN=results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind
$PY -m pytest $E/test_retest.py -q               # no fit: generator, scorer, readings and the primary rule on saved rows
$PY $E/run_look_ahead.py --reproduce --workers 6 # 24 fits: the saved activity 39 maps
$PY $E/run_selectors.py --reproduce              # replays: the saved activity 38 selector maps
$PY $E/run_selectors.py --development            # replays: activity 39's look-ahead maps, for the expectation
$PY $E/pipeline.py make_scenes --throwaway       # then every line below with --throwaway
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
  - `tests/` for the test outputs and the development replay; `throwaway/` for the test run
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

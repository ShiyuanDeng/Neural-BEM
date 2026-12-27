# Test one refit after a failed search

## Question and comparison

Can one fixed-family refit rescue a failed default fit within the same CPU time limit, and does the answer depend on whether the truth belongs to family A? Compare default alone, a cold A fit from the same centred circle, and default followed by at most one A refit. The hybrid reuses the exact default result and its full cost. A passing default is returned unchanged. After a failed check, attempt the rescue only if there is a stored endpoint and CPU time left. Use its nearest permitted A projection as the sole start. There are no fallback projections, second fits, random starts or restarts.

The user approved the checks, CPU fits and the exception to TG-002 for the E2 line-array setup. The lead chose the two cohorts of 100, the MANY layout, one noise draw per shape, the 120 CPU second cap, a maximum of three workers and review before generation or fitting. Raw output belongs only in this activity's results directory. The lead handles Git staging, commits and pushes.

## Inputs and fitting

Use the existing MANY line geometry and five frequencies. Draw centre, radius and permittivity using the line scene ranges. Draw the two A harmonics independently and uniformly in discs with radius fractions 0.25 and 0.10. In the outside cohort add an independent order −4 coefficient with uniform phase and magnitude between 0.04 and 0.10 of the radius. Check orientation, speed, self-crossing, depth and permittivity before accepting any geometry. The outside cohort has a nonzero coefficient absent from A, C and D. This defines the two synthetic populations and gives no minimum distance to another parametrization.

Use independent NumPy streams for subject geometry and complex noise, keyed by fixed activity entropy, cohort and ordinal. Reject invalid geometry before producing data and keep the rejection count. Fix the 200 subject slots in advance. A failed data generation occupies its slot and is reported, with no replacement. Generate on CPU with the independent nodal solver at 128 and 256 nodes and the existing doubling tolerance. Match E2's noise scale for each independent Gaussian component by taking 5% of the square root of half the mean squared complex magnitude. The fit receives only noisy data, trace layout and noise size. Store truth separately for scoring.

Use the line-array default settings for the modal Müller slider fit, including recovered material and its low-frequency band-1 warm-up. Use the same data-based centred circle for the cold and default arms and charge its work to each. Use the existing damped fixed-A loop for cold and rescue. The endpoint rule is the same for all arms. A geometrically valid end with finite noise-scaled misfit at both cutoffs (24 and 48) returns only if both values meet the 95% data cutoff. An A endpoint can pass this rule even if the fixed-family loop ended without a stationary minimum.

As in activity 02, the centred circle's data-based permittivity can already fall outside A's allowed support. Keep the cold arm's invalid start as an abstention, charge the start computation and report the reason. Keep every affected subject in the paired denominator.

## Budget and records

Limit each arm to 120 process CPU seconds from scratch. The hybrid can spend only the remaining default budget. Charge start construction, projection, attempted physics, fitting and final checks. Count successful and failed physics calls and RHS work. Retain interrupted calls separately. Record CPU time as well as counts. A time limit produces an abstention even if an earlier check or intermediate point was available. Guard data generation separately at 120 CPU seconds per subject. At most three one-thread workers. The three arms can be charged up to 20 CPU hours in total. Reuse of the exact default fit limits actual inverse CPU time to 13 hours 20 minutes before timeout overrun and process overhead. Generation adds up to 6 hours 40 minutes.

Save atomic phase records and a run manifest pinned to the experiment and reused code. Resume completed phases from disk. If a process dies after a phase starts, retain that phase as an interrupted abstention and continue from later eligible phases or subjects. Reopening a run must never silently repeat a started fit or data generation. Keep all planned slots and all failures in the report.

Count work at the modal and nodal CPU call sites, including LU factorisations and RHS columns, with separate counts for failed and interrupted calls. Gzip each finished phase's journal after writing its receipt. Preserve partial journals as written when a process dies.

## Scoring fixed before outcomes

Score returns only after all slots are complete. A recovered return has symmetric area difference below 0.10 of true area and relative contrast-image error below 0.35. Any other return is wrong. Report recoveries, wrong returns and abstentions, including timeouts and data failures, by arm and cohort. Report actual paired CPU and work differences and direction counts for every pair, including recovered-to-wrong and recovered-to-abstention harms.

Use paired recovery and wrong-return rate differences with conservative exact intervals from the two discordant multinomial cell proportions (Bonferroni Clopper–Pearson bounds). Keep the 100 slots per cohort in the denominator and identify generation failures. For the two hybrid comparisons within each cohort, use 98.75% two-sided intervals for the four comparisons across recovery and wrong returns. Claim a practical gain over a comparator only with at least ten recovery-discordant pairs, a recovery gain of at least five percentage points with a one-sided 98.75% lower bound above zero, and a one-sided 98.75% upper bound on the wrong-return increase of at most five points. A claim over both comparators requires both to meet the rule. Otherwise report the counts and uncertainty without an effect claim.

## Commands and output

From the repository root, the no-fit check is:

```bash
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m unittest discover -s experiments/test_one_refit_after_a_failed_search -p 'test_*.py'
```

After explicit launch instruction, start or resume with the same environment and interpreter:

```bash
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.test_one_refit_after_a_failed_search run --workers 3
```

Use the same command with `report` in place of `run --workers 3` to score the completed run. The fixed location is `results/shape_uncertainty/2026-12-27_test_one_refit_after_a_failed_search/`. The activity's `results.md` will link to the run report after review.

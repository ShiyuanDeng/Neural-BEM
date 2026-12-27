# Test a material fallback

## Question and choices

Does setting the initial permittivity of an otherwise unusable fixed-A rescue to 8 recover more objects than the activity 05 hybrid within the same CPU cap? How often does it return the wrong object, including among its new returns? The user approved the E2 synthetic exception and CPU-only checks. The lead chose the 8 permittivity, fresh cohorts, same activity 05 design and scoring, up to five workers at nice 10, and review before generation or fitting.

## Subjects and comparisons

Freeze entropy `(20261227, 0x7369F2AB, 0xD40C518E)` for this activity. Draw 100 within-A and 100 outside-A objects in independent subject and noise streams. Keep activity 05's geometry distribution, including order −4 outside A, C and D, and its geometry checks. Use the same MANY traces, five frequencies, CPU nodal solver and doubling check. Add one E2 noise draw per object at the activity 05 component scale. Keep truth out of the fit and in a separate scoring file. Use only the new subject slots. Keep generation failures in the denominators without replacing them.

1. Default is the activity 05 fit from its single data-based centred start. Charge start, fit and both endpoint checks.
2. The activity 05 hybrid keeps a passing default. After a failed default check with a stored endpoint and time left, project it once to the nearest A start. Check the projected start and attempt one A refit when allowed.
3. The fallback arm reuses both preceding paths. If the shared projection's starting permittivity is outside the inclusive range 4.2–60, change only its log-material coordinate to start the refit at permittivity 8. Check the repaired start against A's constraints. Fit the material freely thereafter. Attempt at most one refit and make no further projection. A failure of any other shared path leaves both hybrid arms with the same disposition.

Reuse the exact default receipt, projected start and ordinary refit receipt. A repaired fit can produce a new return only where the ordinary hybrid could not start because of the projection. Keep all previous returns, including wrong ones. Count the trigger from the original projected permittivity independently of the other start checks. Record the original and repaired start checks and all fit failures. Invalid projected geometry can still prevent a fit after a material trigger.

## Budget and output

Each arm has 120 process CPU seconds from scratch. Each rescue pays the shared default and projection cost and can use only the remainder. Charge work through the final endpoint checks. A timeout is an abstention. Separately cap data generation at 120 CPU seconds per subject. With shared trajectories the physical CPU ceiling is 120 seconds of inverse work and 120 seconds of generation per subject, up to 13 hours 20 minutes total before overhead or a delayed native timeout. At most five one-thread workers, with CUDA hidden.

Reuse activity 05's atomic receipts, gzip work journals, CPU timers and solver call accounting. Keep checkpoints for generation, default, projection and the sole eligible family fit. Resume completed phases from receipts and retain interrupted ones as abstentions without repeating a started phase. Pin the plan, entropy and all reused code in the manifest.

## Frozen scoring

Use activity 05's common valid endpoint and two-resolution 95% data check. Score recovered returns by symmetric area error below 0.10 and contrast-image error below 0.35. Score other returns as wrong. Tabulate outcomes, abstention and failure reasons, trigger counts, CPU and solve work by cohort. Report all paired changes, with the fallback versus activity 05 hybrid as the primary comparison and the default comparisons as context.

Use the activity 05 exact 98.75% paired intervals and one-sided decision bounds. A practical gain requires at least ten recovery-discordant pairs, at least five points of recovery gain, a recovery lower bound above zero and a wrong-return upper bound of at most five points. Where the rule falls short, give counts and intervals without an effect claim. Show recovered and wrong new returns over all 100 slots, over triggered cases and over new returns. The new-return denominator is descriptive and may be small. Keep the two shape cohorts separate.

## Commands

Run the targeted no-fit tests from the repository root.

```bash
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m unittest discover -s experiments/test_a_material_fallback -p 'test_*.py'
```

After launch approval, start or resume the run with:

```bash
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. nice -n 10 /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.test_a_material_fallback run --workers 5
```

After all subjects complete, use the same command with `report` in place of `run --workers 5`. Save raw files and the machine report under `results/shape_uncertainty/2026-12-27_test_a_material_fallback/`. Record the findings and evidence links in this activity's `results.md`.

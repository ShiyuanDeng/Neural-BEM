# Check a wider shape family

27 December 2026, before generating or fitting any new observation. The
user approved the proposed synthetic checks on CPU outside TG-002 and
then said “go” to the wider-family check. I chose this design. No GPU,
unopened data, solver change or grid search.

## Questions

Would fitting the omitted positive second harmonic have fixed the
[observed outline failures](../03_check_local_coverage/results.md#L90)?
How often does the wider family fail to return a checked fit, or return
a wider interval? Can it help on fresh data from a single centred search?

Family C is a favourable test. It contains the missing term by design.
Use two controls on the new object. The first needs no extra coefficient.
The second has an order −4 coefficient that neither family contains in
these coordinates. These are sensitivity checks, not a population of shapes.

## Paired comparisons

Use the unchanged 03 local checks and projection rule for both families.
A has seven shape parameters. C adds the real and imaginary parts of
order +2. Both fit log permittivity. Both start from the same physical
curve. Insert two zeros into A's starting vector for C. No warm start
from a fitted A optimum, no retries and no truth-based term selection
during fitting.

1. Reuse the 03 local A records, clean data and exact standard noise
   draws for four cells selected after the earlier results. Object 1
   on MANY with and without the extra term, object 2 on MIDDLE and MANY
   with it. Fit only C, 100 draws per cell. Verify input hashes.
2. On a new object use MANY, centre (−28, 128) mm, radius 32 mm and
   permittivity 11.5. The order −1 coefficient in units of radius is
   −0.12 − 0.18i, and order −2 is 0.04 − 0.06i. I chose an intermediate
   depth and deformation without viewing any fits of this object.
3. Keep that base, add only order +2 at −0.06 + 0.08i, or add only
   order −4 at 0.048 + 0.064i. These sizes repeat 03's 10% omission
   and lie inside 05's 4% to 10% stress range respectively. Fit A and C
   locally on each version with 100 new draws. Start at the base outline
   and material, as an oracle diagnostic.
4. For the fresh +2 case also run the centred 03 search once per draw.
   Share its endpoint and nearest A projection between the two refits.
   This isolates the effect of freeing the extra coefficient in the
   refit. Both procedures lose a return if the default or common
   projection fails. Search sees only the observations and noise scale.

## Frozen settings

Use the [E2 nodal reference](../../../../experiments/tell_missed_from_ambiguous/line_data.py#L22)
at 128 and 256 nodes, keep the finer field and require relative agreement
within 1e−8. Compare modal predictions at truth with the reference at
both resolutions. Stop setup on mismatch over 0.01 in total noise units.
Use 5% of RMS across real and imaginary components as known independent
Gaussian noise SD. Use NumPy default generators with seeds
`[20261227, 8, draw]` for fresh draws 0 through 99. Share standard noise
across the three versions, arms and families. Keep 03's own seeds for
the reused data.

Use [03's search and fit settings](../03_check_local_coverage/plan.md#L62).
Band 1 warm-up followed by band 3 and five real frequencies. Fit and
check at modal cutoff / workspace 24 / 48 and 48 / 96. The fixed
coordinates enter B6 outside the default path. The experimental loop
uses at most 200 steps, initial damping 0.001, drop target 1e−8,
stationarity check 1e−6 and scaled singular-value limit 1e−4.
Keep the original small-step checks, warnings and data cutoff unchanged.
No added variance, prior or recalibration.

## Readings and success criteria

Primary comparison, fixed in advance, is the **new +2 local** setting.
For each draw count whether the method returns a candidate whose 95%
simultaneous band contains the sampled true outline. A candidate passes
the local minimum checks and the absolute data threshold at both
resolutions. Test if improvements outnumber losses with a one-sided
exact paired sign test on discordant draws at 5%. Count a missing
answer as no returned success, separately from a returned band miss.
A positive result supports a gain in this cell only. All other results
are descriptive. No calibration claim follows from a lack of rejection.

For each setting report all 100 attempts, checked local minima,
candidates, candidates without warnings and both-family returns.
Show both, A only, C only and neither, coverage among returns and the
number of covering answers per 100 attempts. Show Wilson 95% intervals.
Count changes on shared returns to separate selection from geometry.
Report warnings, widths, bias and empirical scatter in both scalars,
conditioning, misfit changes and failures. For a represented truth
also compare the fitted score with the score at truth.

Use 1.96 for each separate log scalar. For the whole outline use the
[existing simultaneous multiplier](../../../../experiments/quantify_shape_uncertainty/spread.py#L24)
and the [03 normal projection](../../../../experiments/check_local_coverage/score.py#L17)
at 4,096 true samples. Count unresolved projections as no success.
Compare with 512 true samples and independently check missed curves
against a conservative geometric bound. Compare median physical band
half-widths and worst absolute normal error. Better coverage through
wider bands alone does not demonstrate reduced error.

## Budget, commands and records

There are 400 reused A results, 400 new C attempts on prior observations,
600 new local attempts and up to 200 new search refits sharing 100
defaults. The 1,200 new family slots each have 120 process CPU seconds,
including the shared search time in each search arm. This is at most
40 CPU hours before overhead and delayed native timeouts. Three new
clean fields and both modal checks are separate. Use up to 12 low-priority
single-thread workers. Record calls, work and elapsed CPU. Interrupted
phase work is a lower bound. Preserve failures, including timeouts,
and do not retry a started slot.

Use the repository root and the commands below. The output is
[`results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/`](../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/).
The manifest pins the plan, inputs and fit code. Report and verification
read finished records without performing any fits.

```bash
export CUDA_VISIBLE_DEVICES="" PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python_exe=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$python_exe" -B -m pytest -q -p no:cacheprovider experiments/check_a_wider_shape_family
nice -n 10 "$python_exe" -B -m experiments.check_a_wider_shape_family.run --workers 12
"$python_exe" -B -m experiments.check_a_wider_shape_family.report
"$python_exe" -B -m experiments.check_a_wider_shape_family.verify
```

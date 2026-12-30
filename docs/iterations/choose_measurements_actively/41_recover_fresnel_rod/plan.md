# 41 · Recover the measured Fresnel rod from crossed pairs

30 December 2026 · investigator-fresnel

The user asked to fix the failed real rod fit and put fixed pairs on the
left. Keep [38's protocol](../38_choose_fresnel_pairs/plan.md), one centred
start, the same measured links and the same frozen 144-link holdout.
No grid starts, truth in the fit or tuning on withheld data. Preserve
all failures. Visualiser owns activity 43.

## Questions and checks

- Where does the radius collapse while recovered permittivity rises?
  Replay [the saved warm-up](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/warm.json)
  and test this symptom before and after the change. Check incident
  calibration, units, start and residuals using only available readings.
- Can we remove the collapse and keep the outline simple? Test a change
  to the poorly constrained warm-up, then test delaying shape detail
  if needed. Define the rule before running each test. Use the three
  initial links alone for diagnosis and decisions. Check finer geometry
  on two shifted grids. Record the first rule that works and freeze it
  before either arm acquires a fourth link.
- Does adaptive selection beat fixed additions at six links? Use the
  same gain and preset order as 38. Require both arms to finish with
  valid geometry for comparison. Lower relative complex error on the
  144 links wins on this replay only. Measure at 96 nodes, root mean
  square over five frequency errors. Also report 48-node sensitivity,
  area and recovered contrast against the published rod after freezing.
  Unknown noise means there is no calibrated pass threshold.

## Limits and records

Start at 26 mm, centre zero, contrast 2, no localisation. Use the same
2–6 GHz air calibration and three nominal 120° crossings as 38. Keep
the lowest-frequency band-1 warm-up, then five cumulative stages and
one stage per new pair, unless documented here before running. Use
one CPU thread. Allow one reproduction, up to three corrected shared
prefix trials, one matched comparison, three score grids and one final
scoring pass. Each nodal stage has 120 accepted steps or 300 trials.
No retries chosen by comparing withheld or published values.

Activity 38 already exposed aggregate held-out errors and the published
geometry. They cannot serve as a fresh blind test. Do not load its
held-out arrays or reference fit to design or select the correction.
Freeze predictions, paths and selection inputs before decoding the
held-out targets or computing reference errors. Keep the same unavailable
and reserved keys out of the gain grid. Save picks before decoding.

From the repository root in `gf5` with its lib on LD_LIBRARY_PATH

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.recover_fresnel_rod diagnose
python -m experiments.choose_next_pair.recover_fresnel_rod prefix
python -m experiments.choose_next_pair.recover_fresnel_rod compare
python -m experiments.choose_next_pair.recover_fresnel_rod score
```

Save runs, checks, failures, clocks, hashes and the activity 38 film
format in [the run directory](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/).
Record outcomes here in results.md. Keep all changes in the experiment.

### Diagnosis before testing changes

Use the saved 44-step trace instead of spending the reproduction fit.
Flag a collapse if radius falls below one quarter of the start while
contrast rises above four times the start. This is a symptom check,
not a material bound. Look for nearly parallel radius and material
columns and compare their separation with a second frequency at the
same states. Check whether the three phase residuals at the centred
start shrink together or keep a common bias after translation. Verify
the pinned raw data, incident factors, units and all 15 starting readings
independently. Run `diagnose` and the separate `check` regression command.

### Freeze the corrections before the first prefix trial

The old 2 GHz derivatives are nearly parallel after translation. The
angular separation is identical for all three links. These are the two
reasons to limit early work and stabilise shape changes.

1. Test early stopping alone as a diagnostic control. At 2 GHz stop at
   the first accepted state with relative field error at or below the
   existing 20% working scale. This scale comes from 38 and is not an
   estimate of measured noise. At the 2 GHz nodal stage check this same
   criterion and carry the state if met. Resume 38's usual schedule at
   2–3 GHz. Compare to the old trajectory, including the first step to
   meet the criterion. Command `prefix` saves this control in `control/`.
2. For the comparison use the same early exit and extend 38's smoothness
   penalty to the previously unpenalised shape terms. The 2–3 GHz fit
   has twelve real readings for twelve free numbers, all at the same
   opening angle. Cap the width for each deformation coefficient at
   that of the first already penalised order (3), 0.005 in internal
   lengths. This changes only orders −1, −2, +2. Keep centre, scale
   and material free. No radius, material value or shape from a reference
   is supplied. The acquisition rule and its prior stay fixed for comparison.
   Command `regularize` reuses the identical early prefix and times.
3. Compare training loss, shape size, material, geometry and 48/96
   agreement of the two prefixes. Use the regularised path as specified
   above, regardless of which has lower fitted loss. Require no joint
   collapse by the previous check, no intersections at 65,536 points
   on both grids (offsets zero and half a sample), and a relative field
   difference below 1% between resolutions at each endpoint, one
   twentieth of the working scale. Stop for diagnosis if it fails.
   No fourth link, published scoring or held-out scoring in either test.

### 30 December · Early-stop control failed

[Shared control](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/control/fits/shared_3.json)
met the scale after three warm-up steps. The unchanged nodal release
collapsed again at 2–4 GHz (5.84 mm and 13.08). No new pair was acquired.
Keep the warm-up receipt under `control/warm.json`. Proceed with the
planned smoothness extension using the same first two stages.

### 30 December · Smoothing alone failed

[The smoothness trial](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/fits/shared_3.json)
avoided the early collapse. At 2–6 GHz its endpoint passed 16,384
samples but crossed itself on both 65,536-point grids. No fourth link.
Keep this failed path under `failed_smoothing/` for the next trial.

### Third prefix · Penalise the poorly observed material change

The stopped warm-up left the 2–3 GHz error at 18.9%, already inside the
working scale. The first subsequent step raised contrast from 3.55 to
4.71 despite smoothing. The shape penalty still leaves the diagnosed
size–material direction free. Change one more term. In every nodal fit
apply the acquisition rule's existing log material prior, centred on
the prescribed initial contrast 2. The width is half the log span from
[the rule](../../../../experiments/choose_next_pair/rules.py), about 0.67,
independent of the published target. No bound, size prior or centre
prior. Keep recovering contrast. Use the same comparison criteria.
Run `material` and `check`. Save the common stages under `fits/`.

### Freeze before any new acquisition

The third path passed the stated checks. Its 2–6 GHz fit stalled with
no decreasing step. All accepted outlines passed both grids, and both
local neighbours exist after eight halvings. Retain the stall flag.
Use the third path for both arms. No further changes to the objective
or releases. At every addition check geometry on the same two grids
for each accepted frame and both local neighbours. Reject a trial that
fails the shifted checks in addition to 38's guards. Charge those checks
to the new fits and choices. Freeze both predictions at 48 and 96 nodes
before scoring. Run `compare`, push the frozen records, then `score`.

### Preflight receipt error

[The receipt check](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/failed_receipt.json)
stopped before the first choice. The reloaded JSON keys were lists
and the mask check requires hashable pairs. Reload them as tuples
and resume from the same shared fit. No fit, ranking or reveal occurred.

### Correct the missed crossing before scoring · 30 December

The first locked comparison in `58931544a` has a numerical failure.
Fixed six collapsed and missed the resolution tolerance. More seriously,
fixed four passed both grids and then **crossed itself** on each shifted
131,072-point grid and at 262,144 points. The saved 65,536 checks
cannot establish a valid comparison. No holdout has been decoded here.

Keep that comparison, all predictions and the exact frozen receipts under
[failed_sampled](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/failed_sampled/).
Amend the budget by one shared continuation from the saved 2 GHz
state, one matched pair of paths and up to three new score grids.
This is a numerical correction before scoring. No further retry.
The first run exposed its six additions to the investigator. This is a
development replay. No previous extra reading is passed to the new
policy before its own reveal.

- Keep the same start, warm-up, data split, objective, releases, gain,
  preset and limits. The 2 GHz stop prevented a collapse there, but
  carrying single-frequency work past the same scale at later prefixes
  still admitted the failure. Apply that same 20% working discrepancy
  stop at entry and after each accepted change at every frequency and
  pair count. Record stops separately from stationarity. Never label
  this a noise test.
- Require a positive lower bound on squared chord length divided by
  squared unit-circle chord length for every trial and local neighbour.
  The diagonal limit measures speed. Use 48 points per angle, the
  working nodal resolution. The finite Fourier series gives uniform
  bounds on the quotient and its first two derivatives. Bound linear
  interpolation error of the squared modulus in both angles by the
  sum of the two second derivative bounds times grid spacing squared
  divided by eight. Reject inconclusive trials. This is conservative
  and evaluated in double precision. Keep the two shifted checks.
- Test the guard on the missed crossing and the centred start first.
  Run `guard`, `correct`, `compare` and `score`. Freeze this rule
  before fitting and the new paths before the sole held-out reveal.
  Score the first frozen paths only as diagnostics. Send the corrected
  records to the visualiser with the failures and history.

### Before reranking · Check local neighbours at the fine resolution

The corrected shared fit passed but stalled at the conservative
48-point bound. Using the three starting links only, the smallest
neighbour pair in 32 halvings still gave one inconclusive bound
(−5.98e−14). At 96 points both bounds were positive after two halvings.
Use the existing fine resolution of 96 for the continuous bound on
the two auxiliary shapes only, on all choices. Keep 48 for trial
acceptance. Both require positive clearance, plus the two shifted
65,536 grids. No target was opened to make this choice. No extra fit.

### Finish the stalled six-link fits before scoring

[The locked decisions](../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/stalled/closed.json)
at `33e38c50c` are final. No more starts, pair choices or readings.
The new guard kept the outlines simple but the active fit admitted
zero changes after link three. Of 45 refused proposals, 44 lacked
the bound. All three choices were made at that stalled shape, with
the then current readings. Both sides stopped at the clearance limit.

Preserve the stalled returns and their predictions. Withhold all 144
targets until both the stalled and continued returns are frozen.
Finish **only** the existing last stage on both sides within its
unused 120-step and 300-trial allowance. Use the same objective,
data, nodes, working-scale exit and acceptance checks. Account for
prior steps, failed trials and seconds.

Use constrained damped least squares so that the step accounts for the
chord condition itself. Enforce it in the proposal using the squared
divided differences on the same grid, with a small positive numerical
margin. Begin the new proposal calculation at standard initial damping.
This addresses a numerical stall and is a post hoc continuation.
Record both returns, including a failure to improve. This is not a
prospective test of a new acquisition rule. Run `finish`, push the
locked returns, then `score` once for all records. No retuning.

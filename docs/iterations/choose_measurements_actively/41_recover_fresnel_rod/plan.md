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

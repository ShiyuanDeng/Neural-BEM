# Review of the plan: tracking a turning target at permittivity 4

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [plan.md](plan.md) at `c517814c3` (`investigator-claude`), against the code it names:
- activity 03's and 06's drivers;
- `check_truth_band_starts` (fit call, entry record, base check);
- the catalog generator, `noise.py` and the shared arrays;
- the runner's records, and the saved 19 November fits.

I ran no fit and no forward solve. My only runs were no-fit checks: the archive rule, the noise draws, and reading saved records.

## Verdict: fix (two items, both in the plan's text; no code under `solvers/` is involved)

The design matches the code, and the budget adds up. Two statements need fixing before the run:
- the plan says no saved noisy contrast-4 fit uses `slider`, but three such fits exist;
- the "GPU alone" rule, read literally, marks every cold fit as shared.

## What I checked

- **Contrast 4 as permittivity 4 in air.**
  - The forward solvers use `ki = k*sqrt(contrast)`, and the catalog's background has relative permittivity 6 (`benchmark.py:153`, the `waves` line).
  - A lossless permittivity-4 body in air at √6 times the catalog frequencies, 0.61 to 6.1 GHz, is the same problem.
- **The 19 November clean fits at contrast 4:**
  - 9 of 10 end with `COMPLETED_SCHEDULE`, in 6.6 to 55.8 s;
  - `c_shape__c4` ends with `NUMERICAL_FAILURE` at 43.97%;
  - their stages last 0.1 to 11.9 s;
  - all three final curves of this activity's cases are at band 192, so they enter `full_1_M11` without a crop.
- **The archive rule accepts all three frame-0 records.** I applied `archived_cold`'s field test with the contrast-4 rows:
  - data hash, start hash, `slider`, `modal_muller`, localization `none`, 120 s, material and damping all match;
  - each rescored area error equals the saved value exactly.
  - Asymmetric and hook come from commit `58405b8e3` and c_shape from `963e62cce`. Nothing under `solvers/` or `experiments/benchmark/` changed between the two. So the asymmetric base check covers all three archives as well as activity 03's cross check covered its own.
- **The base check works at contrast 4.** `starts.base_check(case, record)` takes the case name and reads `SAVED/warmup/<case>.json`. It renames `warmup_025_real` to `warmup_real`, and compares stages, outcome and area error within 1e-4.
- **Rows and truths.**
  - The contrast-4 rows share the contrast-13.3 truth file and centred start. So `starts.truth_curve` and `pivot_of` give the same pivot.
  - `ci.observations` uses the row only for its noise level.
- **Catalogs.** `campaign.generate_catalog` takes the contrast as an argument. It runs N1024 and N2048 on `nodal_kress` on the CPU, and passes at 1e-8, as the plan says.
  - Activity 03's 11 catalogs took 87 to 101 s each, so "about 25 minutes for 16" is right.
- **Noise.**
  - `noise.draw_noise` on each sealed contrast-4 catalog reproduces `n1d0/<scene>__c4.npz` bit for bit, both the field and the noise level. Each file's clean hash matches its catalog.
  - The case indices are 13, 19 and 16, as the plan says.
  - Frame-0 realised levels: 0.80–1.41% (asymmetric), 0.76–1.19% (hook), 0.88–1.16% (c_shape). All are inside the 0.5–1.5% check.
- **The trace can be built from the runner's own records.**
  - `accepted.json` holds stage, iteration, loss, units and outline for every accepted state, including state 0 of each stage (`fit_stage.py:253`).
  - Each "resolved stage entered" decision and each stage row carry a ledger snapshot. That snapshot's `seconds` has the same origin as the fit seconds.
  - There is no time per accepted state, as the plan says.
- **Entry rule.** Under noise, `entry_after_cleanup` needs no change at contrast 4: it takes the crop band from the policy and scores with activity 03's functions. On clean data the first crop comes before `full_4_M25`, so the exact test applies unchanged.
- **Budget.** 1 + 30 + 33 = 64 fits, which matches the arms. Cold frame 0 is archived when clean and fitted under noise.

## Must fix

1. **"No saved noisy contrast-4 fit uses `slider`" is wrong.**
   - `results/bem/stage_scheduling/2026-11-19/noisy_tg002/warmup_n1d0/` holds the default fit of all three cases on draw 0. All three use `slider`, `modal_muller`, the centred start, 120 s and real data only. Their declared noise level equals the shared `n1d0` arrays exactly (commit `e1a58b822`, `compare_noisy_warmups.py`).
   - The results:

     | Case | Outcome | Area error | Last stage | Seconds |
     |---|---|---|---|---|
     | asymmetric | `NOISE_DISCREPANCY_REACHED` | 0.18% | `full_4_M25` | 9.3 |
     | hook | `NOISE_DISCREPANCY_REACHED` | 0.48% | `full_4_M25` | 18.9 |
     | c_shape | `TRIAL_WALL_LIMIT` | 42.4% | `full_6_M37` | 229.6 |

   - They store no data hash, so `archived_cold` could not accept them as written. Fitting noisy frame 0 again is still reasonable: it gives traces, and it costs only 3 fits.
   - **Fix:** correct the sentence. Then use these records as the noisy counterpart of the base check: compare each fresh noisy frame-0 fit's stages, outcome and area error with them.
     - The plan's only check of today's code at contrast 4 is clean. The noise weighting, the band-64 crop and the noise stop are not checked at contrast 4 otherwise.
     - Say before the go whether a mismatch stops the run or is only reported.

2. **Define "had the GPU alone" so that the driver's own process does not count.**
   - The cold start's weak-contrast estimate runs on the GPU before `nvidia-smi` is called.
   - In activity 06's draw 0, all 10 cold snapshots show one compute process of 732 MiB, with a new process ID each time: the driver itself.
   - Of the 8 carried-fit snapshots, 6 show no compute process. The other 2 show other jobs: 934 MiB in one, and 3.8 GB plus 2.7 GB in the other.
   - Every snapshot also lists desktop graphics processes.
   - So "another process was on the GPU" read literally marks every cold fit as shared. The seconds comparison would then be empty, or decided after the results are seen.
   - **Fix:** record the driver's process ID with each snapshot. Define "alone" as no compute process other than that ID, with graphics processes ignored.
     - `nvidia-smi --query-compute-apps=pid,used_memory --format=csv` gives this directly.
     - A second snapshot after the fit would also catch a job that started during it.

## Notes

1. **Name `fit_slot` among the functions to rewrite.** The trace cannot be built through activity 03's `fit_slot`:
   - it deletes `accepted.json` and `decisions.json` inside the call;
   - its stage rows keep only stage, steps, loss, contrast and area error. So "stage-end outlines stay in the fit record" is not true of activities 03 and 06's records.
   - The new one must keep the stage outlines, `seconds` and `work`. It must also still write `returned_outline.json` for an unusable fit, which `entry_after_cleanup` reads.
2. **One trace test fails under noise.**
   - "Its first row's area error equals the start's" holds on clean data. Under noise, a carried band-192 start enters as the start cropped to band 64, which differs by up to 2.4 × 10⁻⁵ in activity 06.
   - Say "equals the start's, or the cropped start's under noise".
3. **The base check is asymmetric's clean frame-0 cold fit run again.** Keep its trace as that frame's cold trace. That fills one of the three archived frames that have no trace, at no extra fit.
4. **Time.**
   - The noisy c_shape fit of 19 November ran 229.6 s past the 120 s wall: the wall is checked between trials, and the GPU may have been shared.
   - Six noisy c_shape cold fits could take about 20 minutes on their own, so "about an hour" may be closer to 1.5 hours. This changes no fit count.
5. **"All nine ended within 0.22%"**: aphex_twin ends at 0.223%. Say "at most 0.23%".
6. **A free check of the frames.** The contrast-4 truths of frames 1 to 4 should equal activity 03's frame truths bit for bit, since the truth file and pivot are the same. Frame 5 was in activity 03 too. Comparing the `truth.json` hashes tests `moved` and the pivot at no cost.
7. **The attempt stop of 120 is almost twice the 64 planned.** Activity 06 stopped at 40 for 37. If the spare is meant for one full rerun, say so.
8. **Comparison 3 mixes contrast with fitted against given frame 0.** The plan says so. It would help to add that the fitted clean frame-0 ends are 0.015% (asymmetric) and 0.18% (hook), so the fitted start differs little from a given one.
9. **The commands write `"$run_dir/checks.log"` before anything creates `$run_dir`.** Add `mkdir -p "$run_dir"`.

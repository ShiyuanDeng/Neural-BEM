# Compare at six links

1 January 2027 · investigator-placement · [Parent 08](../08_check_late_on_fresh_noise/results.md)
and [frozen clocks](../09_calibrate_four_and_six_links/results.md) · source 9cafa7d99.
The assignment requests strongest controls and equal caps at each budget.

**Prediction.** With an equidistant initial triangle, late may still help star but leave little time for the sixth link. Test whether fixed held gives a better result.
Keep [08's analysis and five paths](../08_check_late_on_fresh_noise/plan.md)
including late as candidate, fixed, fixed held, X and late held.
Change the uniform layout to [04's preexisting six-site order](../../../../experiments/joint-inversion/local/timing.py)
and stop acquisition after 6 links. For X use the same first three
crossed links and continue its public 120° increment if needed.
Keep the same warm-up, stage and fallback rules. No tuning or new starts.

**Limits.** 6 ordered links, 30 readings, 1.0071000597410602 s online with
50 ms reserve. [02 setup](../02_check_local_solver/plan.md) on CPU 6, one
thread. Use only C shape, hook, cross and star, ratio 4, paired noise
seed 2027010102 and fresh suffixes :6 and :7. Both budget studies use
the same noise keys. Analyse separately. Shuffle seed 2027010111.
Require 5% lower mean loss vs each rival, positive paired 95% intervals
and no extra failures. Average draws within object before resampling
5,000 times, seed 20261231. Check both star results. Select the fewest
failures then lowest mean loss, breaking exact ties by lower mean time.
Retain missing results at loss one. No safety claim from four objects.

Use 40 paths, about 50 s from 08, under 12 MB.
[Raw manifest and output](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/).
Check errors and exposure counts. Stop claims on an accounting failure.
Resume with `--resume` only after inspecting the last complete block.

```bash
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 11
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 11 --report > docs/iterations/test_joint_inversion/11_compare_at_six_links/tables.md
```

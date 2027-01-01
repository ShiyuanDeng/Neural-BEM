# Calibrate four and six links separately

1 January 2027 · R01 follow-up · investigator-placement · parent
[04](../04_time_paired_fits/results.md), following [08](../08_check_late_on_fresh_noise/plan.md).
The handoff asks for the two remaining reference caps. This calibration
is independent of the winner in 08. Do not remeasure the five-link cap.

Repeat [04's contract](../04_time_paired_fits/plan.md) on the eight
registered smoke objects with draw 0. Use only the original fixed
uniform terminal reference, separately with 4 links / 20 complex
readings and 6 / 30. Independent analysis by cap, no cross-budget
efficacy comparison. One centred start, no grid. CPU 6 and one thread.
Use [02's setup and scoring](../02_check_local_solver/plan.md).
Cache shared simulator tuples offline. Count every exposure within
each fit. Warm the same public fields. Interleave counts within object
with seed 2027010109, repeat first fixed timing per cap for jitter.
Save the first times only for calibration. No trajectory reuse.

**Prediction.** The added measurements cost less than a 2× change
in p90 online seconds. Regardless, take each p90 as its own cap only
if at least six of eight return valid estimates. Accuracy failures
remain in both the calibration and the tables. Same abort rule as
04 at 300 seconds and on any execution or accounting failure. Freeze
both clocks before a paired comparison. No inference from timings
alone. Report paired jitter separately and all individual scores.

18 paths at roughly 0.6 s each plus simulation and scoring, allow
35 s and 8 MB. Preserve interruptions. Resume with `--resume` only
after checking saved blocks. [Registered cases and output](../../../../results/joint_inversion/2027-01-01_calibrate_four_and_six_links/).

```bash
bash experiments/joint-inversion/local/cpu.sh calibrate.py
bash experiments/joint-inversion/local/cpu.sh calibrate.py --report > docs/iterations/test_joint_inversion/09_calibrate_four_and_six_links/tables.md
```

# Check late on four untouched noise draws

1 January 2027 · investigator-placement · [Parent 07](../07_repeat_on_paired_noise/results.md) · source `48141e3e4`

The coordinator requested a preregistered check of the post hoc late
control before choosing an incumbent. No equivalent check was registered.
Freeze [06's five requested paths](../06_compare_link_and_mode_timing/plan.md)
unchanged. Only the paired noise and method execution order change.
Use the four registered hard [smoke](../smoke.json) objects only. Same
[physics, instrument, machine and software](../02_check_local_solver/plan.md).
No tuning, reserve shapes, restarts or extra acquisitions.

**Prediction.** With three initial links, ordinary release and a late
addition, star more often reaches a valid full-band fit than with
all links present from the start. Check for lower loss on at least
three of four new star draws vs fixed, reporting every draw and the
same comparisons to fixed_hold, adaptive X and late_hold. Count ties
as no win. Check every shape for regressions. Smaller gains on C shape,
cross and hook would support a narrow explanation.

**Decision.** Seek 5% lower mean IoU loss than each rival, positive
paired 95% interval and no extra failures. Missing estimates score one.
Failure includes loss at least .25 or ratio error over .20. Small-sample
reliability stays unresolved. Select the lowest mean loss among methods
with the fewest failures as the next operational control. Break an exact
tie by lower mean seconds. Keep X as a separate control and retain
any close runner-up within 5% of the best loss. No per-case decisions.

Use noise seed 2027010102 and append :2, :3, :4 and :5 to each opaque
case ID before deriving noise, the same key at identical requests.
Average these four new draws within each object before 5,000 paired
object resamples (seed 20261231). Do not pool draws 0 and 1. Report
actual reads, timing, work, both area metrics, material and boundary
errors, and inspect returned checkpoints. These are seen objects.

Shuffle cases and methods with seed 2027010108. CPU 6, one thread,
no GPU. Cap every path at 5 placements, 25 complex readings and
0.9265184944088105 s, including selection and failed steps, with
the same 50 ms reserve. Exclude simulation and scoring. Reuse no
prior observations, states or choices. Allow 80 paths, about 100 s
from 07 (60.12 s for 56 paths), 15 MB. Keep all failures and stop
claims on a breached limit. Resume unfinished case blocks only with
`--resume` after inspecting interruptions. Register cases and methods
under [raw output](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/) before launch.

```bash
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 8
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 8 --report > docs/iterations/test_joint_inversion/08_check_late_on_fresh_noise/tables.md
```

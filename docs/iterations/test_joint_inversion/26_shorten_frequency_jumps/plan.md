# Prefer a smaller frequency jump for a modest gain

1 January 2027 · Coordinator · User asks to fix joint choices and check
failures, redundant work and time. [25](../25_resolve_detail_earlier/results.md)
found a wrong outline after stage three despite falling fit cost.
A large jump can make the missing detail harder to recover. Test gain
divided by the square root of the third frequency increment. A 200 MHz
jump now needs about 41% more information than 100 MHz. Apply only
to stage three. Optimise subsequent frequencies as before. The fifth
position uses the selected frequencies. Expect less drift on the stars.

Cross this change (jump_111) with stopping the final stage on the first
accepted cost improvement under 0.1% (stop_111, both_111). Check this
before any new proposal. Keep the usual terminal fine checks. Baseline
early_111 from 25. Include five, light_five, and a new deterministic
stronger fixed schedule direct_five with 6,12,22,28,28 parameters
suggested by the common release pattern on difficult fits. No truth
enters any policy. All methods except five use reuse and cutoff 12.
Preserve the same clock, splits, seeds, paired checks and thresholds
as 25. Source 5fa189629 plus choices.py.

Keep smaller jumps only for lower loss without new failures. Keep
the stop only if upper paired added loss is at most .005 with no new
failures and lower mean time. Require 20% and positive savings interval
for an efficiency claim. Check each failure and all late steps. Next
compare the surviving recipe against isolated choices and both strong
fixed designs before independent validation. No regression tuning.
Allow 65 s, 45 MB for 448 paths based on 25. Stop on accounting errors.
Output results/joint_inversion/2027-01-01_jump_dev.

`bash experiments/joint-inversion/local/cpu.sh choices.py jump dev`

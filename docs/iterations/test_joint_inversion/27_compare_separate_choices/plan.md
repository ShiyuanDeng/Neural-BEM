# Compare separate choices at equal fitting cost limits

1 January 2027 · Coordinator · User asks to fix joint adaptation,
diagnose every failure, within-stage wasted steps and online runtime.
Following [26](../26_shorten_frequency_jumps/plan.md) use its selected
recipe. Repeat all eight switches and the low-order frozen selector
from [23](../23_rebuild_joint_choices/plan.md) with that recipe and
the same cost optimisations in every arm. Compare original five, light
five and the deterministic earlier order control. Keep common cap,
development manifest, poses, seeds, paired intervals, per-case scoring,
CPU assignment and full trial accounting from 23–26.

Estimate whether current order affects the choice of new data and
whether a new location changes the next release. Inspect consumed
choices, not just recommendations. Test the position by order contrast
at both frequency settings. No claim of feedback without both positive
interaction and superiority to frozen. Expect the practical gain to
be larger against original five than an independently tuned combination.

Choose the best fixed (including the staged all-off arm), single switch
and pair of switches by mean development loss then failures then time.
For the independent combination use the previously screened isolated
choices that improved mean loss over all-off in 24, without joint tuning.
Select controls here only, before opening fresh evidence. Keep the full
joint policy for a fresh comparison even if development is inconclusive.
Seek the original paired 5% accuracy gain and reliability or 20% lower
time at equivalent quality from 23. No tuning on fresh or regression.
Stop on exposure or accounting errors. 832 paths, about 75 s and 65 MB.
Output results/joint_inversion/2027-01-01_separate_dev.

Retain the final plateau stop, ordinary information criterion and
earlier conditional stage-three detail. The three digits denote
position, order, frequency as in 23. The fixed rivals also have
the same cheaper warm-up, reuse and stop, with usual (stop_five)
or deterministic early (directstop_five) order. Keep original five
as historical anchor. Independent uses the position and order rules
from 24 with fixed frequencies and the same speed changes. The two
single arms had .06484 and .06466 against all-off .07028 whereas
frequency alone lost at .07176. The frozen arm uses the low-order
state for both acquisitions. Source 26 plus the two local choices scripts.

`bash experiments/joint-inversion/local/cpu.sh choices.py separate dev`

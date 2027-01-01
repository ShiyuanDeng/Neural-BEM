# The delayed joint gain did not transfer

1 January 2027 · [Plan](plan.md) · [Regression](regression_results.md)
· [160 new shapes](tables.md) · [Every failed joint draw](checks.md).
**Retire delayed joint.** Independent wall 251.63 s. All 2,240 paths
are scored. No cap overrun. Original five hit the internal warm-up
deadline on smooth 80 draw 1, preserved as an exception and scored one.

| Method | Mean loss | Failed / 320 | Mean s |
|---|---:|---:|---:|
| Original five | .05949 | 9 | .539 |
| Tuned five | .04795 | 2 | .384 |
| Independently selected position and order | .07827 | 20 | .416 |
| Order | .07805 | 21 | .395 |
| Position and order | .07842 | 21 | .418 |
| Frozen selector | .07753 | 21 | .431 |
| Joint | .07615 | 19 | .428 |

Joint added .02821 loss [.01100,.05018] against tuned fixed. It gained
.00211 [−.00447,.00987] against independent, both 97.5% intervals.
It recovered one tuned fixed failure and introduced 18. No advantage
in time or reliability. Original cases were also worse than tuned fixed.

All 1,600 decisions entered fitting. All 25 readings were exposed
in nine calls versus five calls for fixed. Joint spent .047 s choosing.
Its 1,599 duplicate entries were reused. The final stage had 128 tiny
accepts and 21 rejected tail trials. The last accept still improved
mean overlap by .00064 on comparable paths. Earlier problems dominate.

Of 19 joint failures, nine were stars, two fine lobes, four notches and
four smooth. Fifteen also missed material. Eighteen already exceeded
the shape threshold at the first return. Only three hit the clock.
Notch 38 draw 0 started with .934 loss. Smooth 40 draw 1 was typical.
Even the largest gain versus original five, smooth 80 draw 1, was a
failure. Tuned fixed missed star 133 draw 0 and star 141 draw 1.

Close this comparison. A separate experiment on development data,
[29](../29_choose_before_warmup/plan.md), tests the start problem
suggested by 24. No tuning on either set here.

`bash experiments/joint-inversion/local/cpu.sh choices.py before dev`

# Early selection fixed two bad starts but lost another star

1 January 2027 · [Plan](plan.md) · [64 paired cases](tables.md) ·
[Checks and failure traces](checks.md). 704 paths in 60.87 s.
**Keep for one fresh check.** Mean loss declined from .08539 to .06286
versus delayed, a gain of .02253 [−.00547,.07175]. Failures declined
from five to four. Both fine-lobe 3 failures passed, but star 25 draw 0
joined the failures. Fixed .05443 and frequency alone .05162 led joint.

Both draws of star 5 drifted in stage four. Both of star 25 improved
after adding frequencies but never got below .25. All four had large
residuals and material error under 20%. Star 21 draw 0 gained most
against fixed. Smooth 4 draw 0 was typical. The early policy changed
all 64 last locations and 41 ladders relative to nominal. It cannot
show feedback from order to position.

All 63 uninterrupted staged controls matched fixed exactly. Joint
averaged .369 s with .034 s choosing. One clock stop, no late returns.
All 320 joint decisions entered fitting. The last stage used 491 trials,
29 tiny accepts and two rejected tail trials. The stop triggered 24 times.
Joint used ten calls against five for fixed. All bought 25 readings.
The order and frequency arm without position had one truncated path.

Freeze the [30 comparison](../30_recheck_early_choices/plan.md).

`python experiments/joint-inversion/make_shapes.py --split validation --count 160 --seed 20270201 --out results/joint_inversion/2027-01-01_early_new/contours`

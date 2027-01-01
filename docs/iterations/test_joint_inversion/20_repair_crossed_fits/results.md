# Five crossed pairs led on development

1 January 2027 · [Plan](plan.md) · [64 matched cases](tables.md) ·
[State](../../../../results/joint_inversion/2027-01-01_repair_dev/state.json)

**Keep five.** The current control failed 24 times. The saved control
from 18 failed 21 times, so timing varies. Limiting warm-up to six
iterations reduced failures to nine (short). Capping each later
stage at six accepted steps and twelve trials reduced failures to
eight (bounded). With those limits, three fixed crossed pairs failed
ten times, three crossed plus two same-site pairs failed five times
and five uniformly spaced crossed pairs failed twice. Mean loss for
five fell to 6.76% from 32.42%. All methods stayed within the caps.

Select five for [21](../21_recheck_crossed_fits/plan.md). This changes
both the starting views and time allocation. No solver defaults changed.

# Five fixed crossed pairs rescued 18 of 20 failures

1 January 2027 · [Plan](plan.md) · [Original cases](regression.md) ·
[Independent cases](new.md) · [Driver](../../../../experiments/joint-inversion/local/repair.py)

**Keep the repair.** On the same two draws for the 32 original shapes,
all 44 previous successes still passed. Of 20 failures, 18 passed.
The ten missing answers now all have valid returns. Both remaining
failures are concave star 29 at 25.93% and 26.77% loss, just over 25%.

| Set and method | Loss | Failures | Mean readings | Median online seconds |
|---|---:|---:|---:|---:|
| Original 19, recorded | 26.28% | 20/64 | 15.23 | .880 |
| Original cases, concurrent control | 26.69% | 21/64 | 15.16 | .881 |
| Original cases, five crossed | 5.60% | 2/64 | 25 | .429 |
| New cases, concurrent control | 25.05% | 18/64 | 15 | .880 |
| New cases, five crossed | 4.96% | 0/64 | 25 | .435 |

On 32 independent shapes, mean loss fell by 20.09 percentage points,
paired 95% interval 9.51 to 32.40 points. Zero observed failures
does not bound the population failure rate to two percent. All fits
stayed inside five pairs, 25 readings and 0.927 seconds. One centred
start and recovered contrast. Fixed pairs start every 72° with each
receiver 120° ahead. Warm-up and later fitting work are bounded as
in [20](../20_repair_crossed_fits/results.md). The control had three
initial crossed pairs and chose later ones when time allowed.

The repair spent more readings. Neither feedback nor joint adaptation
explains this comparison. Keep this first independent check separate
from further experiments. Next examine the two residual failures
and test any change on development before another regression check.

[Regression state](../../../../results/joint_inversion/2027-01-01_repair_validation/state.json)
and [new state](../../../../results/joint_inversion/2027-01-01_repair_new/state.json).
Generate tables with `python experiments/joint-inversion/local/report_repair.py validation`
and the same command with `new`.

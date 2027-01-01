# Continuing a fit cost twice as much as choosing links

1 January 2027 · R01 · [Plan](plan.md) · [Every case and clock](tables.md) · [Rows](../../../../results/joint_inversion/2027-01-01_time_paired_fits/results.csv) · [Paired intervals](../../../../results/joint_inversion/2027-01-01_time_paired_fits/summary.json) · [State](../../../../results/joint_inversion/2027-01-01_time_paired_fits/state.json)

**Keep the fixed control and test link timing.** On the same chosen
readings, continuation added 0.632 s on average. Choosing added 0.313 s.
All eight replays reproduced every adaptive endpoint. With one centred
start, the timing difference includes how difficult each prefix was to fit.

| Five links, 25 readings | Mean loss, eight | Mean loss, hard four | Median seconds, eight |
|---|---:|---:|---:|
| Uniform from start | 0.0630 | 0.0697 | 0.624 |
| Uniform in sequence | 0.0505 | 0.0428 | 1.053 |
| Adaptive X | 0.0521 | 0.0525 | 1.479 |
| Replay X in sequence | 0.0521 | 0.0525 | 1.168 |
| Replay X from start | 0.0652 | 0.0720 | 0.559 |

Adaptive X improved mean loss over uniform from start by 17.3%.
Its paired difference was 0.0109 with 95% interval −0.0146 to 0.0409.
The adaptive path took 2.43 times as long on average. Uniform in sequence
did slightly better on mean loss and material error. All 40 returns were
valid with no failures. Reliability remains unresolved.

**Most of the hard-shape change came from star.** With identical fixed
readings, continuation reduced its loss from 0.1494 to 0.0419. On chosen
readings the corresponding reduction was 0.1341 to 0.0562. Hook worsened
from 0.0344 fixed to 0.0609 adaptive. C shape went from 0.0227 to 0.0309.
Cross improved from 0.0721 to 0.0621. A good path through the available
data may matter more than changing sites. Noise could change that ordering.

The frozen five-link development clock is **0.9265184944088105 s**,
the empirical p90 of uniform terminal fits. The calibration used the full
schedule as planned. It does not show an equal-time advantage. The batch
took 63.34 s wall, one thread on CPU 6, code `cef4dacf5`. No cap breaches
or execution failures. The only repeated timing differed by 0.0017 s.

Next use [saved transitions](../05_check_action_risk/plan.md) to test
whether any risk rule is warranted before changing release timing.
Run `bash experiments/joint-inversion/local/cpu.sh risk.py`.

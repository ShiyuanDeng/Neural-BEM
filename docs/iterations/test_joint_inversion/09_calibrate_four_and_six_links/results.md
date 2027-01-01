# Freeze separate four- and six-link clocks

1 January 2027 · [Plan](plan.md) · [All scores and timings](tables.md) · [State](../../../../results/joint_inversion/2027-01-01_calibrate_four_and_six_links/state.json)

**Keep both clocks.** On eight smoke objects all first fits were valid
and no accuracy failure occurred. Both kite timing repeats gave identical
scores. Six links took 1.06 times the four-link p90, below the predicted
upper limit. No efficacy comparison. No choice time. One thread on CPU 6,
`bcaf2d35b`, 27.70 seconds wall, peak RSS 1,190,364 KiB.

| Links / readings | Median s | Frozen p90 s | Repeat minus first s | Mean loss | Failures |
|---|---:|---:|---:|---:|---:|
| 4 / 20 | .6631 | .9502000230248085 | −.00853 | .04716 | 0 |
| 6 / 30 | .6796 | 1.0071000597410602 | −.00911 | .06108 | 0 |

Star was difficult with all six links from the start. The 0.1613 loss
and 9.59% material error still passed the failure thresholds. C shape
set the longest four-link time. Jitter on a single object cannot establish
timing stability. The five-link clock stays unchanged.

Next check the five controls at each new limit with
`bash experiments/joint-inversion/local/cpu.sh followup.py --batch 10`,
then `--batch 11` separately.

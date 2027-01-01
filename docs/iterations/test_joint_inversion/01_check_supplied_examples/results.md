# 01 · Both supplied checks passed

1 January 2027 · R00 · [Plan and commands](plan.md) · Source cc86d3ded

All 52 extracted files matched the archive. Both scripts ran with the
planned settings. The times include Python startup.

| Check | Outcome | Seconds | Peak KiB |
|---|---|---:|---:|
| [Analytic circle](../../../../results/joint_inversion/2027-01-01_check_supplied_examples/circle.log) | Both cutoffs and all six curvature checks passed | 0.29 | 75,068 |
| [Paired scoring](../../../../results/joint_inversion/2027-01-01_check_supplied_examples/score.log) | All assertions passed, including penalties and invalid inputs | 0.38 | 96,928 |

Mode 14 was stronger at 180° than 90° in common units (0.02407 versus
0.01686). Dividing by each angle's peak reversed the ranking (4.21%
versus 20.70%). Local descent moved away from the known answer even
with a gap of 0.013 inside the estimated 0.02944 range.

**Keep** both scripts as independent checks. There were no failures.
These fixtures have no local fits, acquisition costs or recovery scores.
The next check belongs to activity 02 and must use the actual instrument
and solver before any timing comparison.

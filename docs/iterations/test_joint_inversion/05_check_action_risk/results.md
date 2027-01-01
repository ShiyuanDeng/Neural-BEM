# Too few harmful additions to trust a veto

1 January 2027 · R02 · [Plan](plan.md) · [Features, labels and curves](../../../../results/joint_inversion/2027-01-01_check_action_risk/risk.json) · [Source data](../04_time_paired_fits/tables.md)

**Inconclusive.** Of 16 hard-shape additions only one hurt. Adding
the last uniform link to cross raised loss from 0.0446 to 0.0721.
The two-event minimum was missed. Keep the simple ladder. No live veto.

| 13 of 16 approved | Harmful approvals, development | Harmful approvals, hard | Good rejections, hard |
|---|---:|---:|---:|
| Residual | 2 | 0 | 2 |
| Conditioning | 2 | 1 | 3 |
| Curvature | 2 | 1 | 3 |
| Predicted spread | 2 | 1 | 3 |
| Combined | 2 | 1 | 3 |

Every diagnostic missed both development harms, the invalid fourth
adaptive circle outline and the final uniform peanut increase of 0.0323.
Residual caught cross but rejected two harmless actions. The spread
proxy cannot establish disagreement between independently fitted shapes.

All 32 actions came from activity 04. No new measurements, inference
paths or claims of improvement. Feature calculation averaged 9.57 ms,
with 480 field factorizations and 4,480 RHS overall. Wall 7.27 s,
peak 621,296 KiB on CPU 6. No execution failures. Code `341cf7004`.

Next run [timing by release schedule](../06_compare_link_and_mode_timing/plan.md)
with `bash experiments/joint-inversion/local/cpu.sh release.py --draw 0`.

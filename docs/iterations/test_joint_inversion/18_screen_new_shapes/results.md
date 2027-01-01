# The crossed starting layout led the development screen

1 January 2027 · [Plan](plan.md) · [All 832 fits and comparisons](tables.md) ·
[Run state and errors](../../../../results/joint_inversion/2027-01-01_fresh_dev/state.json)

**Retire the full joint rule for this budget.** All 32 development
contours ran on two paired draws. Wall time 75.22 s. The driver
recorded 179 warm-up timeouts as errors. All remain in the analysis
with loss one. Every method stayed within the time and reading caps.

| Method | Mean loss | Failures / 64 |
|---|---:|---:|
| Adaptive positions, three crossed pairs first | 27.53% | 21 |
| Five uniform pairs | 52.16% | 36 |
| Uniform in stages | 56.81% | 40 |
| Quadrants plus 45° | 57.45% | 38 |
| Quadrants plus 45° with frequency choice | 57.17% | 37 |
| Joint | 58.40% | 41 |

The crossed start beat uniform by 24.64 percentage points, paired
95% interval 10.07 to 39.64. It acquired a fourth pair in just 3 of
64 fits. Both the initial geometry and available time for fitting
differ. Smooth shapes gave the lowest loss for this method, 9.25%.
Narrow notches gave the highest, 39.21%. Its p90 was 100%.

The three digits in the tables switch position, outline order and
frequency choice on or off, in that order. The position-by-order
intervals include zero with either frequency setting. Joint also
missed against the frozen-feedback control. No support for feedback.
Proceed with the [unchanged validation plan](../19_check_fresh_shapes/plan.md).
Use its one-time generator then
`bash experiments/joint-inversion/local/cpu.sh fresh.py validation`.

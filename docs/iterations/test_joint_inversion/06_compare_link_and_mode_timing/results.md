# Holding detail helped star when all five links were present

1 January 2027 · R03, draw 0 · [Plan](plan.md) · [Every case, clock and interval](tables.md) · [Rows](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/results.csv) · [Paired comparisons](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/summary.json) · [Run](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/state.json)

**The preselected early link with delayed release missed the target.**
On the four hard shapes its mean IoU loss was 0.0713 against 0.0697
for fixed and 0.0758 for adaptive X. Across eight shapes the losses
were 0.0632, 0.0630 and 0.0722 respectively.

The strongest hard-shape control used all five uniform links from the
start and freed six numbers through 0.6 GHz. Its mean loss was 0.0428,
38.6% below ordinary fixed. Its mean relative material error was 0.0047
against 0.0077. Median runtime was 0.677 s against 0.634 s.

| Loss on draw 0 | Fixed | Adaptive X | Late | Early | Late held | Early held | Fixed held |
|---|---:|---:|---:|---:|---:|---:|---:|
| C shape | 0.0227 | 0.0648 | 0.0227 | 0.0227 | 0.0232 | 0.0227 | 0.0227 |
| Hook | 0.0344 | 0.0608 | 0.0318 | 0.0344 | 0.0571 | 0.0344 | 0.0344 |
| Cross | 0.0721 | 0.1035 | 0.0721 | 0.0721 | 0.0721 | 0.0721 | 0.0721 |
| Star | 0.1494 | 0.0740 | 0.0504 | 0.1556 | 0.0419 | 0.1558 | 0.0419 |

**Star drove the change.** The held terminal schedule cut its loss
by 0.1075 while leaving the other three unchanged to four decimals.
The paired hard-shape interval for mean gain included zero. The
gain from inserting early changed by 0.0043 with holding, interval
−0.0064 to 0.0190. The results do not establish feedback.

All 56 paths returned a valid estimate within 0.9265184944088105 s,
five placements and 25 readings. No failures or execution errors.
A 50 ms reserve left time to return a valid checkpoint. Adaptive X
stopped on time on all eight, averaging 3.75 placements and 18.75
readings. Its losses reflect less acquired data as well as location.

One CPU thread on CPU 6, code `85d44b8ed`, draw 0 from 04. Batch
wall time 49.38 s. Early and late have equal caps but differ in the
number of refits. These results concern the deployed schedules only.

**Inconclusive.** Repeat all controls unchanged on [fresh noise](../07_repeat_on_paired_noise/plan.md)
with `bash experiments/joint-inversion/local/cpu.sh release.py --draw 1`.

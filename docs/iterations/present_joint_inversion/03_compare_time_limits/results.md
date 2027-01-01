# When does it help to add pairs in stages?

1 January 2027 · [Full-size chart](figures/time_limits.png) · [All eight methods](../../test_joint_inversion/16_test_double_time/clocks.md) · [Plan](plan.md)

![With half the usual time, the staged fit reached all five pairs zero times. It reached five pairs in six of eight fits at the usual limit and all eight at double time.](figures/time_limits.png)

**For the meeting.** Read down each column. Each dot is a transmitter
and receiver in the same place. The top two layouts use all five pairs
from the start. The bottom one starts with the three solid dots and
adds the two open ones as time allows.

At the shortest deadline the bottom row ran out of time before the
fifth pair in every fit. Four of eight missed the accuracy threshold.
At the longest deadline it used all five every time and gave the lowest
mean loss. The advantage over the uneven layout at that deadline
remains uncertain across objects.

Each bar averages two draws on each of four known TG-002 shapes.
Loss is the fraction of the combined area where the outlines disagree.
The main [four-draw comparison](../../test_joint_inversion/14_recheck_nonuniform_layout/results.md)
includes two more draws. Use that comparison for the main time limit.

I checked 72 saved fits against the recorded angles, budgets, losses
and failures. [plot.py](plot.py) reads the saved records directly. The
[half](../../test_joint_inversion/15_test_half_time/results.md) and
[double](../../test_joint_inversion/16_test_double_time/results.md)
time reports include the adaptive methods. No new fits.

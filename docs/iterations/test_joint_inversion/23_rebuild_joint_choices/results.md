# Joint reached all five views but star 5 still failed

1 January 2027 · [Plan](plan.md) · [Smoke](smoke.md) ·
[Smoke tables](smoke_tables.md) · [Development and traces](tables.md).
640 paths, 63.34 s. **Revise.** These are exploratory. The timer included
warm-up but the wrapper bypassed the modal LU counter. Use the corrected
repeat in [24](../24_reduce_repeated_work/plan.md) for work comparisons.

All 64 joint paths bought five pairs and 25 readings. Mean shape loss
fell from .06757 for five to .05497. Paired gain .01260 [.00170,.02613].
Joint cost .486 versus .448 s on average. The staged arms used nine
reveal calls instead of five. Joint beat every single change in mean
loss, but the interval versus position alone crossed zero. Neither
interaction nor using the current fit over a frozen one was resolved.

Both failures were concave star 5. Stage three moved loss from .28 to
.32 on both draws despite falling cost within that stage. The next
stage entered with very high residual and many infeasible proposals.
Even all 28 parameters could not undo that drift. Relative material
errors stayed below 6%. This points to a wrong outline early in fitting.
High residual alone also occurred on successful stars. Development star
29 draw 0 improved to .022, though five hit its deadline. Smooth 4
draw 1 changed little. The per-case table includes all other failures.

Joint repeated 320 entry calculations taking 20 ms per case. Stage five
had 60 tiny accepts, but the last accept still gained .00036 on average.
Keep the fine checks and step caps. Warm-up alone averaged 190 ms.
Test reuse and a shorter warm-up with matched controls next.

`bash experiments/joint-inversion/local/cpu.sh choices.py reuse dev`

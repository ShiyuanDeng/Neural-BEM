# Stopping on a small gain removed 76 trials

1 January 2027 · [Plan](plan.md) · [448 trajectories](tables.md).
Wall 45.10 s. **Keep the stop, retire the shorter jump.** The stop
triggered 24 times, reducing final trials from 567 to 491 and mean
loss from .05084 to .05079. No new failures. Mean saving 4.49 ms
[−5.00,12.47] is uncertain. Keep fine checks. The shortcut changed
neither acquisition nor earlier stages.

Shorter jumps changed 17 ladders and 13 last pairs. The net gain was
.00001. Star 5 draw 1 improved from .347 to .258 but still failed.
Draw 0 regressed from .151 to .278. Both missed the outline before
the final band despite material errors under 2%. The smaller jump
changed the data without preventing drift. No other shape failed.
Star 21 draw 1 was the largest regression for the retained method,
smooth 4 draw 1 was typical and star 29 draw 0 gained the most.

The deterministic early schedule improved fixed loss to .05789 at
.328 s. Joint returned .05079 at .354 s, gain .00710 [.00016,.01578].
Original five was slower at .443 s. Check all components with the
same stop in [27](../27_compare_separate_choices/plan.md).

`bash experiments/joint-inversion/local/cpu.sh choices.py separate dev`

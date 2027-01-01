# Eight supplied shapes exposed a warm-up overrun

1 January 2027 · [Plan](plan.md) · [All methods and cases](tables.md) ·
[First pass](../../../../results/joint_inversion/2027-01-01_fresh_smoke/state.json) ·
[Repeat](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/state.json)

**Revise the timer.** The first 48 fits took 16.94 s. Six ran over
time inside the lowest-frequency warm-up. Two more left the permitted
ring. All failures remain saved. The timer now checks each warm-up
factorization for these experiments. No change to shared solver defaults.

The repeated 48 fits took 13.03 s, including setup. Six warm-ups hit
the time limit without an answer. Two ring failures remained. All
eight count as loss one. All methods stayed inside the caps. On the
second contour, I compared two same-site pairs and one crossed pair at
five frequencies with independent 512-node predictions. Maximum error
was below 1.3e-12 noise standard deviations.

Adaptive positions had 3.42% loss and zero failures. Uniform fixed had
87.50% and seven failures. Quadrants plus 45° had 87.89% and seven
failures. The adaptive method used only 3.125 pairs on average. It
starts with three crossed links, so the difference cannot be assigned
to online choices alone. This small check supports proceeding to
[18](../18_screen_new_shapes/plan.md).

`bash experiments/joint-inversion/local/cpu.sh fresh.py dev`

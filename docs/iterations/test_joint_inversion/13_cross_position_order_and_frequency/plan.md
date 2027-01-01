# Cross position, order and frequency under the five-link clock

1 January 2027 · R03 · investigator-placement · source 088b3524f
· [Incumbent](../08_check_late_on_fresh_noise/results.md) · [Menu](../12_check_intermediate_frequencies/results.md).
The assignment asks for stronger controls and tests of the actual joint
decisions. The four and six link studies showed different star failures.

**Hypothesis.** Waiting to fit uncertain high modes until a fourth link
arrives should make the next position more useful. Selecting frequencies
with greater conditional shape information may amplify that effect.
Predict a positive position × order interaction and lower loss for 111.
Falsify the practical case if it fails to improve on the strongest
controls by 5% or adds failures. Keep negative and interrupted paths.

## Frozen design

Use [08's conditions](../08_check_late_on_fresh_noise/plan.md), four
hard objects only, fresh independent draws :8 and :9, keyed noise
2027010102, one centred start, no grid. Same CPU 6, one thread,
5 ordered placements, 25 complex readings, 0.9265184944088105 s
including decisions with a 50 ms reserve. One full sweep per link
except in F=1 where three lowest-frequency observations precede
the remaining four frequencies on each initial link. Charge every
exposed tuple. The simulator may cache values outside the policy.
The policy gets only the requested rows. Stage limits, warm-up,
fallback and scoring as in [06](../06_compare_link_and_mode_timing/plan.md).
No per-object tuning or adaptive compute allocation. Different costs
can truncate paths differently. Log actual work and timing.

Use all eight binary combinations P,O,F. 000 is exactly late. All
begin with its three same-site links. The public layout is uniform.
Keep the original five frequencies as one subset of nine spaced
0.1 GHz apart over 0.4–1.2 GHz. Use the model's existing joint prior,
whitened derivatives and precision including log permittivity.

- P=1 refines each next nominal location continuously from one start
  with Tx 5° behind and Rx 5° ahead. Use one local linear estimate
  of gain in log precision for shape after marginalizing material.
  Take a bounded gradient step of up to 15° per coordinate, checking
  the score at the proposal. Fall back to the nominal pair if neither
  the proposal nor its start improves on nominal. Log gap and choice.
- O=1 keeps the first two stages unchanged. For stages 3–5 on the
  three-link prefix, release the next group only when its mean
  fractional prior variance reduction is at least half after accounting
  for all other modes and material. Otherwise retain the previous
  dimension. Open all at link four. Never use the true errors.
- F=1 uses the first fitted state at 0.4 GHz. Greedily choose one
  frequency in each of the four adjacent pairs 0.5/0.6 through
  1.1/1.2 GHz by the same marginal shape information. Add each
  selected block to the precision. Use those five frequencies
  throughout. No hidden field values enter these scores.

Also test ordinary fixed, fixed held and adaptive X unchanged, and a
fixed nonuniform control (four quadrants and 45° from the start) to
break fivefold spacing. A disconnected control uses 111 with the
six-number first fit frozen for position scoring. It still sees the
selected frequencies and acquired locations. Compare 111 with 000,
X, the best fixed and each single adaptive component. No optimization
over additional starts. Reuse each arm for all relevant contrasts.

## Analysis and stop

Use paired object means over the two draws, 5,000 resamples with
seed 20261231. Report 95% intervals, including P-only plus O-only
loss less neither and both, at each F. Inspect all regressions,
per-shape gains, material error, p90 loss, invalid or missing
(loss one) and failure counts. No claim of reliability or feedback
from a small point difference. A gain must repeat on fresh noise.
Carry the lowest mean among fewest failures as the next control,
keeping late and X. If all joint variants lose, isolate the most
promising single component or fixed alternative before any retest.

Shuffle seed 2027010113. 104 paths at about 1.2 s per path from 08
plus broader synthesis. Allow 180 s and 30 MB. [Cases and raw output](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/).
Stop claims on broken accounting. Resume after inspecting incomplete
blocks with `--resume` only.

```bash
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 13
bash experiments/joint-inversion/local/cpu.sh followup.py --batch 13 --report > docs/iterations/test_joint_inversion/13_cross_position_order_and_frequency/tables.md
```

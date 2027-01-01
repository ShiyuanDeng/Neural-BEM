# Check the local solver and resource counters

1 January 2027 · R00 · investigator-placement · parent [01](../01_check_supplied_examples/plan.md)
· checkout cc86d3ded. The user said “you go ahead and do it as it says”.
The coordinator restricted this to TG-002, one centred start, no grid,
external targets or GPU. The coordinator checks the supplied examples.

**Hypothesis.** The local ring and its derivatives agree with independent
near-field calculations at the noise scale. A selector can use the observed
prefix alone. Any failed tolerance or counter mismatch requires repair
before comparing speed. This is an integrity check, with no rival fit.

## Data contract and local calls

- [Scene](../../../../experiments/choose_next_pair/scene.py) uses metres
  from the ring centre, radius 0.30 m, angles counterclockwise from
  positive x in degrees. The solver unit is 0.05 m. One Tx and one Rx
  return a scattered complex scalar per frequency, including at coincidence.
  Use the outgoing Hankel line source with negative time exponent and
  E polarisation. Both the field and normal derivative are continuous.
- Use [continuous_data.fields](../../../../experiments/choose_next_pair/continuous_data.py)
  with modal Müller cutoff 64 for simulation. Compare 96 and independent
  nodal Kress at 512 nodes for all five frequencies from 0.4 to 1.2 GHz.
  Require the maximum complex change below 1% of 0.0004445, the independent
  Gaussian SD in each component. Key draws by case, ordered site angles
  rounded to a millionth of a degree, frequency and repeat. Noise seed
  2027010102. Equal requests reuse the same reading. Background relative
  permittivity 4, interior 16, unknown ratio 4. Store log interior permittivity.
- Use [35's active-sensing fit](../../../../experiments/choose_next_pair/compare_nodal_reception.py)
  as the historical method. One 65 mm centred circle at ratio 2, no
  localisation. Band-1 modal Müller and slider warm-up at 0.4 GHz.
  Fit nodal at 48 nodes, check 96. Free 6, 12, 16, 22, 28 numbers with
  cumulative frequency prefixes. Keep the prior and noise stops. At most
  120 updates or 300 trials per stage. No shared solver changes.
- Use crossed X at 0°, 120°, 240°, then the existing information score
  with a single continuous refinement from a fixed pair of free angles.
  No discrete search. Keep Tx and Rx roles and count exposures separately.
  [Readings](../../../../experiments/choose_next_pair/replay_fits.py) have
  frequencies in rows and links in columns. Freeze the prediction before
  using truth. Compare polygon IoU without alignment, boundary p95 in both
  directions at equal arc steps, material ratio and the historical
  [symmetric difference over truth](../../../../experiments/choose_next_pair/score.py).

## Checks and cost

Use the first three rows of [smoke](../smoke.json), circle, peanut and
C shape, one draw. Manifest SHA-256
`a2b0b2908dac79647630ed7bd617cf3f516192fa2b42006b607e9941cdaf13ae`.
Check reciprocity, units, a zero-scatter control, shape and log material
on representable outlines and both antenna angles. Compare central
differences at three scales with derivatives or an independent reference.
Require a stable relative error below 0.001 for both components.

One circle fit through four placements, 20 readings and six stages.
Trace admissions, replay the choice with changed hidden values, reject
over-budget requests and a late-only estimate. Check counts by hand on
a small solve. No speed or recovery claim. Use 30 online seconds as a
watchdog. Estimate 30 s total and under 10 MB. Time initialization,
all fitting, failed steps and selection. Exclude the simulator and
truth scoring. Record peak RSS, device, setup, LU sizes and RHS counts.

Run once from the root. A failed check stays in the run directory.
Resume with a new numbered activity after documenting the failure.

```bash
bash experiments/joint-inversion/local/cpu.sh check.py
```

[Output](../../../../results/joint_inversion/2027-01-01_check_local_solver/) includes
[cases](../../../../results/joint_inversion/2027-01-01_check_local_solver/cases.csv), traces,
settings and checks. Intel Core Ultra 9 285K, CPU 6, one thread,
double precision, gf5 Python 3.12.13, PyTorch 2.10, NumPy 2.4.6,
SciPy 1.17.1, Shapely 2.1.2. No CUDA. See the [ledger](../ledger.md).

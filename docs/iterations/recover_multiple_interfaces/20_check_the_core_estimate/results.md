# Air against a fitted core at the accepted boundary

Run on 1 December 2026 by `investigator-claude`. W7 reviewed the plan and code read-only until a usage limit stopped its pane; the coordinator then checked the final pin and approved the second pass. [Plan](plan.md).

This is a conditional diagnostic on scenes, receivers and endpoints that were already open. It is not a blind test, and nothing was tuned.

## Answer

**The check does not support a follow-up.** Fixing the core at air does not separate the rings from their filled copies.

- **Rings.** Air ties or helps on two of the three clean rings and on all three under noise. It helps in scene 296, ties in scene 271, and hurts in scene 183 on the clean row.
- **Filled copies.** Air hurts on only one of three, scene 271, and there it hurts strongly. On the other two the saved nested endpoint already has a core of air, so air ties by construction.
- **By the reading fixed beforehand,** a follow-up needed air to tie or help on at least two rings and to hurt on all three copies. The first holds, the second does not.

No observation was unresolved. Every saved endpoint was reproduced exactly.

![Held-back misfit with the core at air, fitted, and as saved, for the twelve endpoints](figures/core_check.png)

## What was run

Twelve saved endpoints of [activity 19](../19_test_the_fine_mesh/results.md), original 64-node schedule, nested model: scenes 183, 271 and 296, ring and filled copy, clean and at 5% stored noise. For each, the outer curve, the inner curve and the host value were kept. Three cores were evaluated with the same boundary solver, units, source strength and receivers as the fits:

- **saved:** the saved core, as a check;
- **air:** 1.00, nothing fitted;
- **fitted:** one number in 1 to 2.5, found by a bounded search on the 24 training receivers from one start at the saved core.

The eight held-back receivers were read only after each search had returned its estimate.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.check_core_estimate.core_check run      # after extracting inputs.tar.gz of activity 19
```

## Two passes, and why

| | First pass | Second pass |
|---|---|---|
| Method pin | `a57aecffc`, `method.json` SHA-256 `c3983829…40f8c08` | `6b907bcce`, `method.json` SHA-256 `6ed4f94f…bf50f3` |
| Code SHA-256 | `544e2698…` | `2e2cacfe…` |
| Where | [attempt_1_before_review](../../../../results/multiple_interfaces/2026-12-01_check_the_core_estimate/attempt_1_before_review/), kept unchanged | [results.json](../../../../results/multiple_interfaces/2026-12-01_check_the_core_estimate/results.json), [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_check_the_core_estimate/per_observation.csv) |
| Forward solves | 208 | 208 |
| Search time | 4.5 s | 4.5 s |

- **Why there are two.** W7 sent two more pre-run fixes while my command was already running the twelve checks under the first pin. That pin had W7's first set of points and not these two.
- **Timing, plainly.** I saw the first pass's outcomes before the code was updated.
- **What the updates changed.** The held-back receivers are now read after the search instead of before it; the search never read them in either version. A search that fails, does not report convergence or returns a non-finite number, a saved endpoint that is not reproduced, or a fitted core that ends worse on training than its start or than air, now gets the label "unresolved" and no sign.
- **What changed in the results: nothing.** Over the twelve rows and eight numbers each, the largest difference between the passes is exactly 0. Every label is the same. No row is unresolved under the new rule in either pass.

The second pass is a procedural reproduction under the reviewed pin. The numbers below are from it.

## The twelve endpoints

Misfits are relative to the data of the receiver group. Difference is fitted minus air on the held-back receivers; positive means air predicts them better.

| Scene | Object | Rows | Host | Saved core | Fitted core | Training: air, fitted | Held back: saved, air, fitted | Difference | Label |
|---|---|---|---:|---:|---:|---|---|---:|---|
| 183 | Ring | Clean | 1.85 | 1.42 | 1.36 | 0.573, 0.488 | 0.580, 0.619, 0.569 | −0.050 | Air hurts |
| 183 | Ring | Noisy | 1.80 | 1.42 | 1.32 | 0.577, 0.532 | 0.606, 0.612, 0.594 | −0.018 | Tie |
| 271 | Ring | Clean | 2.07 | 1.16 | 1.12 | 0.427, 0.413 | 0.554, 0.541, 0.546 | +0.005 | Tie |
| 271 | Ring | Noisy | 2.12 | 1.15 | 1.08 | 0.422, 0.416 | 0.560, 0.550, 0.549 | −0.001 | Tie |
| 296 | Ring | Clean | 2.50 | 1.26 | 1.22 | 0.415, 0.368 | 0.524, 0.424, 0.499 | +0.075 | Air helps |
| 296 | Ring | Noisy | 2.50 | 1.17 | 1.16 | 0.397, 0.372 | 0.526, 0.460, 0.518 | +0.057 | Air helps |
| 183 | Copy | Clean | 2.47 | 1.00 | 1.00 | 1.186, 1.186 | 1.282, 1.282, 1.282 | 0.000 | Tie, the same model |
| 183 | Copy | Noisy | 2.50 | 1.00 | 1.00 | 1.197, 1.197 | 1.279, 1.279, 1.279 | 0.000 | Tie, the same model |
| 271 | Copy | Clean | 2.31 | 1.96 | 1.90 | 0.534, 0.180 | 0.273, 0.702, 0.280 | −0.422 | Air hurts |
| 271 | Copy | Noisy | 2.31 | 1.94 | 1.90 | 0.536, 0.185 | 0.265, 0.699, 0.275 | −0.425 | Air hurts |
| 296 | Copy | Clean | 2.35 | 1.00 | 1.00 | 0.864, 0.864 | 1.434, 1.434, 1.434 | 0.000 | Tie, the same model |
| 296 | Copy | Noisy | 2.17 | 1.00 | 2.50 | 0.942, 0.886 | 1.572, 1.572, 1.556 | −0.016 | Tie |

**The searches.** All twelve reported convergence, in 0 to 4 iterations and 10 to 28 forward solves each. No fitted core ended worse on training than its start or than air. Four estimates sit on a bound:

- the copies of scene 183, both rows, and of scene 296 clean stay at 1.00. The training misfit rises on moving inward, with slopes of 0.45, 0.46 and 0.003, so each is a minimum at the bound. They are exactly 1.0, the same model as air;
- the noisy copy of scene 296 went from 1.00 to the upper bound, 2.50, where the training misfit is lower, 0.886 against 0.942.

Each estimate is a one-start estimate.

## Reading it

**Where air helps: the ring of scene 296.** Its fitted core, 1.22 clean and 1.16 noisy, fits the training receivers better than air and the held-back receivers worse, by 0.075 and 0.057. The core value there follows the training receivers past what the others support.

**Where the two cannot be told apart: the ring of scene 271, and scene 183's ring under noise.** In scene 271 the refit at the kept boundary puts the core at 1.12 and 1.08, and air predicts the held-back receivers to within 0.005. The core value is weakly determined: from 1.00 to 1.16 the held-back misfit moves by about 0.01.

**Where air hurts: scene 183's clean ring, slightly, and scene 271's copy, strongly.** The copy of scene 271 has a real dense core in its nested fit, 1.9, and air there raises the held-back misfit from 0.28 to 0.70.

**Why the copies do not separate.** In scenes 183 and 296 the copy's saved nested endpoint already had a core at 1.00. At that boundary the training receivers themselves prefer air, or a bound. So "air is no worse at the accepted boundary" is true for these solid objects too. Their nested fits are poor fits overall: the held-back misfit is 1.28 to 1.57, above the 1.0 of an empty map. In activity 19 they were refused by the held-back gain test against the outer-only fit, not by the core value.

**So:**

- The comparison alone cannot identify a cavity. A rule built on it would call holes in two of these three solid copies.
- For the three missed rings, the fitted core is a weakly constrained number near the 1.15 ceiling: refit at the kept boundary it lands at 1.12, 1.22 and 1.36 clean. Scene 271 would pass the ceiling after this refit; that is noted and not used as a call.
- What protects against spurious holes is the gain test. This check gives no reason to loosen the air ceiling by itself.

## Whether this supports a follow-up

By the fixed reading, no: 2 of 3 clean rings tie or help, but only 1 of 3 clean copies is hurt. Under noise it is 3 of 3 rings and again 1 of 3 copies.

If the question is still open, the lead this leaves is narrow: a core refit at the accepted boundary, as an extra step before the unchanged 1.15 and gain tests, moved one of three missed rings under the ceiling. That would be a method change, would need a prespecified blind test with the filled copies, and three open scenes do not justify it yet.

## Costs

| | Per pass |
|---|---:|
| Forward solves, twelve observations | 208 |
| Of which inside the one-parameter searches | 132 |
| Search time | 4.5 s |

One CPU thread. No geometry or host was refitted.

## Failures and departures

- No search failed and no row is unresolved.
- The first pass ran before the last review points were applied, as set out above. It is kept and counted apart.
- W7's pane stopped at a usage limit after its reviews; the coordinator cleared the final pin `6b907bcce` and approved the second pass.

## Limits

- Three scenes chosen because they were missed, seen before, with receivers seen before. No rate and no blind claim.
- The boundary and host come from one fit each. A different accepted boundary could give another core.
- One start per search. An estimate on a bound is a constrained minimum from that start.
- The 1.15 ceiling and every frozen result stand.

## Evidence

- Code: [core_check.py](../../../../experiments/check_core_estimate/core_check.py). Frozen method: [method.json](../../../../results/multiple_interfaces/2026-12-01_check_the_core_estimate/method.json).
- Inputs: the activity 19 files of scenes 183, 271 and 296, in its committed `inputs.tar.gz`; endpoints in its committed `cases/original/<file>/outer_plus_nested/result.json`.
- **Fresh-checkout check.** I copied the committed solver, this script and the activity 19 files with `git archive`, extracted the inputs, and ran the command above in the copy. All twelve rows came out equal to the committed ones, largest difference 0, labels the same, every saved endpoint reproduced. [Record](../../../../results/multiple_interfaces/2026-12-01_check_the_core_estimate/fresh_checkout_check.json). That was a third run of the same 208 forward solves, in the copy only.

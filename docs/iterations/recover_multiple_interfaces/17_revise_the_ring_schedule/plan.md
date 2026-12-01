# Revise the ring-fit schedule on the open scenes

Written 1 December 2026 by `investigator-claude`, after reading the saved fit histories and before any new fit.
It follows the [blind replication](../16_replicate_ring_recovery/results.md), which found two of five rings. This is development on open scenes. Its output is one frozen schedule for a fresh blind test in activity 18.

## Question

Why did the nested fit miss the rings of scenes 10, 13 and 69, and does one bounded change to the fit schedule recover them without drawing holes in the filled copies?

## Who chose what

| Choice | Who |
|---|---|
| I lead activities 17 and 18: plan, diagnosis, code, every fit, freeze, scoring, figures, results, commits. W7 reviews read-only and runs no fit | The user, through the coordinator, 1 December 2026 |
| Six open MNIST zeros, scenes 3, 10, 13, 28, 55 and 69, with their filled copies. Start from the saved histories. Targeted, predeclared, bounded one-factor comparisons, one centred start per method, no grid | The coordinator |
| All cavity criteria stay fixed, the 1.15 ceiling included. Reuse old evidence. Report numerical validity. Freeze one deployable revision before any new validation observation is exported | The coordinator |
| The three factors, their single alternative values, the adoption rule and the fit budget below | Me, fixed here |

## What the saved histories show

No new fit was run for this. Sources: the fit records of activities [15](../../../../results/multiple_interfaces/2026-12-01_diagnose_ring_recovery/cases) and [16](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/cases). W7's read-only check of the same records agrees.

| Effect | Evidence |
|---|---|
| **Curve separation.** The solver refuses a step when the two curves come closer than twice the node spacing, about 0.11 m at 64 nodes | Scene 10: the separation reached 0.110 m by move 5 with the inner radius at 0.31 m, true 0.49 m. The fit accepted 9 warm-up moves and none in the second stage, with 58 and 40 proposals refused for closeness; both stages ended with no decreasing step after 44 of 160 work units. Scene 13: the same by move 5, inner radius 0.29 m against 0.43 m; 9 and 11 moves were accepted among 62 and 201 refusals, with almost no change in loss. Closeness blocked many proposals; shorter steps still passed |
| **Move limit.** Each stage stops after 11 accepted moves | 20 of the 24 clean fits ended at the move limit in both stages. Scene 69's nested fit was still improving, loss 0.139 to 0.094 in its last stage, and ended at 115 work units |
| **Start and step size.** The inner curve starts at 0.25 m and a move changes a radius by about 0.012 m | No fitted inner curve passed 0.37 m. The three missed holes are 0.43 to 0.49 m |
| **Work cap.** 160 units | Reached once in 24 fits, by a copy. Not reached in any miss |

## Baseline and three one-factor changes

**Baseline, reused:** the saved fits of the pinned caller. 64 nodes per curve, 11 moves per stage, 160 work units, start circles of 0.50 m and 0.25 m at the box centre.

Each arm changes one thing and keeps one centred start.

| Arm | Change | Aimed at | New fits |
|---|---|---|---:|
| `nodes128` | 128 nodes per curve. The refused separation halves to about 0.055 m | Curve separation | 24 |
| `moves33` | A longer schedule: 33 moves per stage and a work cap of 480, changed together | Move and work limits, as one coupled factor | 24 |
| `inner375` | Inner start circle of 0.375 m, three quarters of the outer one | Start size | 12; the outer fits are the baseline's |

`moves33` changes two limits at once. Any gain from it belongs to the longer schedule as a whole; I report which limit each fit actually reached and do not credit one limit alone.

Each arm runs on the 12 clean open observations: six rings and six copies. The fit uses the same 24 receivers; receivers 3, 7, …, 31 stay held back.

## The cavity rule, unchanged

YES only if the fitted core is at most 1.15 and its contrast is below half the host's, with the host above background; the inner curve is validly enclosed with positive clearance and an equal-area radius of at least 0.10 m; and the nested fit lowers the held-back misfit by more than 0.02 and by more than a tenth. The pinned call code of activity 16 is used as it is.

**Clearance stays at 64 nodes for every call.** The rule's clearance test was written at 64 nodes, and it stays there for every arm, the 128-node one included. That keeps the cavity rule matched across schedules, as the coordinator and W7 both require. An endpoint fitted at 128 nodes whose curves are too close for 64 nodes gets a NO.

The fit itself uses its own resolution to decide which steps are safe to solve. As a secondary number I also give the call that would follow from clearance at the fitted resolution, and I mark every observation where the two differ.

## Choosing the one revision

Scoring is against the open truth, as in activity 16: a scene succeeds when its ring is found by the hole rule on the selected map and its copy is kept solid.

1. An arm **beats the baseline** if it raises the number of scenes succeeding and gives no false hole on any copy.
2. If more than one arm beats the baseline, their changes are combined and the combination is run once, 24 fits. It then joins the candidates.
3. **One candidate is always frozen**, by this ranking: fewest false holes; then most scenes succeeding; then fewest changes; then the order of the table.
4. If the frozen candidate does not beat the baseline, it is labelled an experimental challenger and the report says that development did not establish an improvement. Activity 18 tests it head to head all the same. That is validation, not adoption. The user approved one revision followed by its fresh blind comparison.

The frozen revision is then run once on the 10 open noisy observations of scenes 10 to 69, as a check and not as a selection step.

Six scenes can show that a change helps here. They cannot show that it will help elsewhere. That is what activity 18 is for.

## Numerical validity, reported for every arm

- Every fit's stop reason, moves, work and refusals. Failures are kept.
- The baseline is the saved evidence; it is not refitted. My caller runs the pinned code untouched for the `original` schedule and changes only the named settings for an arm. Each arm's settings hash is recorded.
- Each endpoint's held-back misfit from the boundary solver beside my pixel replay of its map.
- A refinement check: each selected endpoint replayed at twice its node count; the change in held-back misfit is listed.
- Clearance at 64 nodes, which decides the call, and at the fit's resolution.

## Run budget

At most 104 new fits: 60 for the three arms, at most 24 for a combination, at most 20 for the noisy check. One run each. No arm is added after results are seen.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -B -m experiments.revise_ring_schedule.schedule_fit --schedule nodes128 --input "$OBS" --input-sha256 "$SHA" \
    --hypothesis nested --output "$OUT/outer_plus_nested"        # one fit
$PY -B -m experiments.revise_ring_schedule.run_arm --arm nodes128  # all fits of an arm, four at a time
$PY -B -m experiments.revise_ring_schedule.evaluate --arms original nodes128 moves33 inner375   # calls, scores, validity
```

## Outputs

`results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/`: `arms/<arm>/<observation>/<topology>/`, `scores/`, and `frozen_revision.json` with the schedule, its settings hashes and the code hashes. The report is `results.md` here, with one figure.

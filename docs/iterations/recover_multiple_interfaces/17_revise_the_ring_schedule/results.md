# Revising the ring-fit schedule on the open scenes

Run on 1 December 2026 by `investigator-claude`, who wrote the code and ran every fit. W7 reviewed read-only and recounted the scores. [Plan](plan.md), pushed at `bf4588afb` before any new fit, with the primary rule and the fallback ranking already in it. A correction at `db5643841`, pushed while the arms were running, changed the wording of the saved-history diagnosis and the evaluation code, not any fit.

This is development on six open scenes. It is not blind evidence.

## Answer

- **No one-factor change beat the original schedule under the frozen cavity rule.** The original succeeds on 3 of 6 scenes. The longer schedule also gets 3, the 128-node fit 2, the larger inner start 1. No arm drew a false hole.
- **The frozen revision is the longer schedule, `moves33`, as an experimental challenger.** The plan's ranking picks it. Development did not show it to be better: it ties the original on the same three scenes.
- **A secondary result points elsewhere.** If clearance is tested at the resolution the fit used, the 128-node fit succeeds on 5 of 6 scenes. Under the frozen rule, which tests clearance at 64 nodes, the same endpoints are refused. This was not used for the choice. The coordinator has authorized a separately labelled check of it on the fresh cohort of activity 18.

![Scenes succeeding per arm, with the frozen rule and with clearance tested at the fitted resolution](figures/schedule_arms.png)

## What the saved histories showed, before any new fit

| Effect | Evidence from the fits of activities 15 and 16 |
|---|---|
| Curve separation | The solver refuses a step that brings the two curves closer than twice the node spacing, about 0.11 m at 64 nodes. Scene 10 reached that separation by move 5 with the inner radius at 0.31 m against a true 0.49 m; 58 and 40 proposals were refused in its two stages and it stopped after 9 moves. Scene 13 reached it by move 5 too; it accepted 20 short moves among 263 refusals with almost no gain |
| Move limit | 20 of 24 clean fits ended at the 11-move limit in both stages. Scene 69's nested fit was still improving |
| Start and step | A move changes a radius by about 0.012 m. No inner curve passed 0.37 m; the missed holes are 0.43 to 0.49 m |
| Work cap | Reached once in 24 fits, by a copy |

## The arms

Clean rows of scenes 3, 10, 13, 28, 55 and 69, each ring and its filled copy. 60 new fits, one run each, all returned a usable scene. The baseline is the saved evidence.

| Arm | Change | Scenes succeeding | Which | False holes | With clearance at the fitted resolution |
|---|---|---:|---|---:|---:|
| Original | — | 3 of 6 | 3, 28, 55 | 0 | 3 |
| `nodes128` | 128 nodes per curve | 2 of 6 | 3, 28 | 0 | 5: all but 69 |
| `moves33` | 33 moves per stage and a work cap of 480, together | 3 of 6 | 3, 28, 55 | 0 | 3 |
| `inner375` | Inner start circle of 0.375 m | 1 of 6 | 28 | 0 | 1 |

The cavity rule is the frozen one of activity 16, with the 1.15 ceiling and clearance at 64 nodes, applied by its pinned code. [Per-arm scores](../../../../results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/scores/summary_noise00.json)

**What each change did.**

- **128 nodes.** The fit could bring the curves closer, so the inner curve grew: to 0.39 m in scene 10 and 0.37 m in scene 13. Their held-back misfits fell from 0.81 to 0.67 and from 0.67 to 0.49, and the nested maps show the hole at the right place, overlap 0.64 and 0.73. But the two curves end 0.03 to 0.06 m closer than the 64-node check allows, so the frozen rule says NO. The same check turns scene 55 from found to missed. Where the curves were never close, the 128-node fit equals the 64-node one to four digits.
- **Longer schedule.** Scene 10 is unchanged: it stops after 9 moves either way. Scene 69's core ends at 1.22, still above 1.15, after 66 moves. Two limits changed together here, so nothing is credited to one of them. Of its 24 fits, 8 ended at the 33-move limit in both stages and none reached the 480-unit cap; the largest fit used 415 units.
- **Larger inner start.** The curves start close, and proposals are refused from the first moves: 1,564 refusals over 12 fits against 708 for the original. Five of six rings are missed.

**Scene 69 is missed by every arm.** Its core stays at 1.22 to 1.25 with the host at the upper bound.

## The frozen revision

`moves33`, by the plan's ranking: fewest false holes, then most scenes succeeding, then fewest changes, then table order. [Frozen record](../../../../results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/frozen_revision.json), SHA-256 `c0f227fb…7357668b`.

| | Original | Revision `moves33` |
|---|---|---|
| Nodes per curve | 64 | 64 |
| Accepted moves per stage | 11 | 33 |
| Work cap | 160 | 480 |
| Start | Box centre, circles of 0.50 and 0.25 m | The same |
| Settings hash, outer only | `78c2d66e…6843a9` | `02212e7b…c0fb065` |
| Settings hash, nested | `fb1033ae…7b84e2e` | `3a766caf…aad50de` |

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.revise_ring_schedule.schedule_fit --schedule moves33 --input "$OBS" --input-sha256 "$SHA" \
    --hypothesis nested --output "$OUT/outer_plus_nested"
```

**Noisy check, not a selection step.** On the ten open noisy rows of scenes 10 to 69, the original and the revision both succeed on 2 of 5 scenes, 28 and 55, with no false hole. 20 more fits, all usable.

## Actual work

| Arm | Nested fits: mean and largest work | Nested fit time, total | Outer fits: mean work | Nested proposals refused for closeness |
|---|---|---:|---:|---:|
| Original | 116 and 158 of 160 | 50 s | 99 | 708 |
| `nodes128` | 127 and 159 of 160 | 179 s | 99 | 115, and 1 for touching |
| `moves33` | 253 and 415 of 480 | 116 s | 226 | 1,901 nested |
| `inner375` | 61 and 128 of 160 | 32 s | 99, reused | 1,564 |

One CPU thread per fit, twelve fits per row. The outer-only fits of `moves33` also had 393 proposals refused, for leaving the allowed box, not for closeness. [Fit statistics](../../../../results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/scores/fit_statistics_noise00.json)

## Numerical validity

- **My evaluation reproduces the saved baseline.** All ten activity 16 calls come out the same, and my held-back misfits equal W7's frozen ones exactly.
- **Refinement.** Replaying each selected endpoint at twice its node count changes the held-back misfit by at most 2e-9 in any arm.
- **Two forward models agree.** The boundary solver's held-back misfit and my pixel replay of the same map differ by at most 0.011 in any arm.
- **Clearance.** For every endpoint the separation, the requirement and the slack are saved at 64 nodes and at the fitted resolution.

## Failures and departures

- No fit failed. Three fits ended at a work cap on a valid last accepted scene.
- The first plan said the 128-node arm would be judged with clearance at 128 nodes, and that no revision would be frozen if no arm won. The coordinator and W7 corrected both before any fit: clearance stays at 64 nodes for every call, and one challenger is always frozen.
- After the arms I added the outcome at the fitted resolution to the evaluation. The plan had promised the call at that resolution; the outcome needs the same maps and no new fit.
- Budget: 80 of at most 104 fits. No combination was run, because no arm beat the baseline.

## Limits

- Six open scenes chose the revision. That cannot show it will do better elsewhere, and here it did not do better at all.
- The 5 of 6 for the 128-node fit is a secondary reading, seen after the fact on open scenes. It is a lead, not a result.
- One centred start, one release, centred digits, clean rows for the choice.
- Nothing here changes activities 12, 14, 15 or 16.

## Evidence

- Code: [schedule wrapper](../../../../experiments/revise_ring_schedule/schedule_fit.py), [arm runner](../../../../experiments/revise_ring_schedule/run_arm.py), [evaluation](../../../../experiments/revise_ring_schedule/evaluate.py), [figure](../../../../experiments/revise_ring_schedule/plot_arms.py).
- Fits: `results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/arms/`. Receipts, accepted moves and settings are committed. Each receipt holds the fitted scene, from which its map is rebuilt exactly by the solver's rasteriser. The original map files, whose bytes also carry the run time and commit, are committed as `maps.tar.gz`, and the full trial histories as `trial_histories.tar.gz`. The [evidence manifest](../../../../results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/evidence_manifest.json) holds every file's hash.

# Test the fine mesh on ten fresh rings, blind

Written 1 December 2026 by `investigator-claude`, before the cohort was drawn and before any fit on it.
It follows the [schedule validation](../18_validate_the_revised_schedule/results.md). There, a separately labelled check found that the 128-node fit, with clearance tested at its own resolution, did as well as the original on clean rows and better under noise. This activity tests that as its one primary question.

## Question

On ten fresh zeros and their filled copies: does the 128-node fit with clearance at 128 nodes succeed on more scenes than the original 64-node fit with clearance at 64 nodes, without drawing holes that are not there, and at what cost?

## Who chose what

| Choice | Who |
|---|---|
| One independent primary test of the fine-mesh result, same roles as activity 18. Only two arms: the original schedule with clearance at 64 nodes, and the existing 128-node schedule with clearance at 128. The same 11-move limit, starts, 1.15 ceiling and every other criterion | The user, through the coordinator, 1 December 2026 |
| The next ten fresh qualifying zeros after scene 157 with matched filled copies, clean and paired stored 5% noise. Check that they are disjoint from earlier cohorts and disclose any known exposure before release. Forty anonymous inputs, at most 160 fits. No sweep, no retry for a scientific failure, no CYLINDER reserve | The coordinator |
| Freeze before release: the rule for the primary paired clean comparison, the noisy confirmation, no spurious holes, the counts of gains and losses, and the costs. Give case-level or exact paired evidence. Tell an observed improvement on ten scenes apart from evidence for a wider advantage. If the fine mesh ties at much higher cost, keep the original | The coordinator |
| I own every fit, the code, reports, archives, pushes and the fresh-checkout check. W7 reviews the lock before release, all endpoints and calls before labels, and the final arithmetic | The coordinator |
| The exact verdict rule and the reported numbers below | Me, fixed here |

## Cohort

Scan the MNIST test archive (SHA-256 `b9ce188b…fbfca8`) in its own order from index 158. Take the first ten scenes that pass the [activity 14 tests](../14_reconstruct_a_released_ring/plan.md). Zeros that fail are passed over and counted.

Each scene gives four observations, built as in activities 16 and 18: the ring from its released fields and its filled copy from the pixel forward model, each clean and with stored 5% noise. The same forward checks apply. Forty files, `v1901` to `v1940`, in a random order, one identical provenance line, the sealed cohort file outside the checkout.

**Disjointness and exposure.**

- The builder refuses to release unless every chosen index is above 157 and none is among the earlier cohorts or their passed-over zeros: 3, 10, 13, 25, 28, 55, 69, 71, 101, 126, 136, 148, 157. The manifest records that the check passed, without the indices.
- Known exposure of scenes above 157: none by case. No truth map, field or label above index 157 has been read one by one in this investigation. In activity 14 I computed four numbers over all 1,200 truth maps together: the global minimum and maximum, the per-scene peak range, and pixel fractions; and the count of each label. The 2D-MOM-ESI field test uses scene 8.

## Arms

| Arm | Nodes per curve | Clearance test in the cavity rule | Moves per stage | Work cap | Fits |
|---|---:|---|---:|---:|---:|
| `original` | 64 | At 64 nodes, the rule as frozen in activity 16 | 11 | 160 | 80 |
| `nodes128`, the fine mesh | 128 | At 128 nodes | 11 | 160 | 80 |

Both use the pinned centred start, the same 24 fit receivers and 8 held-back ones, and the pinned call code. For each arm the clearance test is at the resolution of its own fit. Everything else in the cavity rule is identical: core at most 1.15 and below half the host contrast, host above background, valid enclosure, inner radius at least 0.10 m, held-back gain above 0.02 and above a tenth.

The call file of the fine mesh also holds its call with clearance at 64 nodes. That is listed for context and decides nothing here.

160 fits, one run each. No retry for a scientific failure.

## Custody

As in activity 18, in this order: method lock committed and pushed and reviewed by W7; cohort built and sealed; 160 blind fits; endpoint hashes pushed before any held-back replay; calls, receipts and my freeze pushed and checked by W7; only then the sealed file is opened. Scoring stops if the freeze lists a problem or any hash or input has changed. A missing or invalid selected endpoint is a failed selection and stays in the count.

## Scoring and the verdict, fixed now

Per observation, as in activity 16: a ring is found, misplaced or missed; a copy is kept solid or gets a false hole. **A scene succeeds** in a condition when its ring is found and its copy is kept solid. A copy that is called a cavity, or whose selected map has a hole, is a **spurious hole**.

**Paired counts over the ten scenes, per condition.**

- A **gain**: the fine mesh succeeds and the original does not.
- A **loss**: the original succeeds and the fine mesh does not.
- The rest are ties, both or neither.

**Exact paired evidence.** For the clean rows, the two-sided exact sign test on the gains and losses. With ten scenes it can fall below 0.05 only with at least six discordant scenes all in one direction, or a split such as eight to one.

The ten scenes are the next ten qualifying zeros in archive order. They are not a random draw. A small exact value is evidence against equal success of the two arms on this pairing, and reads as a probability only if the scenes are taken as exchangeable. It is not proof of an advantage across the archive or in use.

**Verdict. The rows are tried in order; the first that holds applies.**

| # | Condition | Verdict |
|---|---|---|
| 1 | The fine mesh has more spurious holes than the original, over both conditions | Not supported: it draws holes that are not there. Keep the original |
| 2 | The fine mesh has at least one spurious hole, and no more than the original | The zero-spurious-hole target is not met. No improvement is claimed; gains and losses are still reported. Keep the original |
| 3 | Clean: fewer gains than losses | The fine mesh is worse on this cohort. Keep the original |
| 4 | Clean: gains equal losses | A tie. Keep the original, which costs less |
| 5 | Clean: more gains than losses; noisy: fewer gains than losses | Mixed: the noisy rows do not confirm it. Keep the original |
| 6 | Clean: more gains than losses; noisy: gains at least equal losses; exact test above 0.05 | An observed improvement on these ten scenes. Not evidence for a wider advantage |
| 7 | As row 6, with the exact test at or below 0.05 | An improvement on these ten scenes, with exact paired evidence against equal success of the two arms on this pairing |

Support for the fine mesh needs zero spurious holes of its own, not merely no more than the original. Every spurious hole of either arm is listed by observation, whatever the row; if a safety row applies, the gains and losses are given as description only.

In rows 6 and 7 a noisy tie counts as no deterioration. It is not evidence of a gain under noise. With no discordant scene the exact test is reported as 1. Rows 6 and 7 report an outcome. Whether to adopt the fine mesh at its cost stays the user's decision.

**Reported with the verdict.**

- The 2 × 2 table of scene successes per condition, every gain and loss by scene, and every miss, misplaced hole, spurious hole and failed selection.
- Hole overlap, air and wall values, and the contrast error of the selected map, paired by observation, with the always-outer map of each arm.
- **Costs, beside each result and whatever the verdict:** summed fit time and work units per arm, fits ending at a cap, the held-back replay time, the training replays, and the ratio between arms. One CPU thread per fit.
- The frozen margins of every call, and my pixel replay of both endpoints.
- For the fine mesh: every call that differs between clearance at 128 and at 64 nodes, with the gap and both requirements.

## What may be claimed

- One of the seven verdicts, on ten source scenes seen four ways each. Not forty independent specimens, and not a random sample of the archive.
- Ten centred digits of one release, one supplied topology, one start. An off-centre or multi-hole object is not tested.
- Nothing here changes activities 12 to 18.

## Run budget

160 fits, one run each; one held-back replay per endpoint; one pixel replay per map in scoring. A rerun needs a recorded infrastructure failure before an output is written.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_fine_mesh.fine_mesh
$PY -B -m $M lock                         # method lock; commit, push, W7 reviews
$PY -B -m $M build --sealed "$SEALED"     # custodian: cohort, 40 files, manifest; push
$PY -B -m $M fit --schedule original      # blind: 80 fits; then --schedule nodes128
$PY -B -m $M endpoints                    # hashes of 160 maps and receipts; commit and push
$PY -B -m $M call                         # blind: held-back replays, signed calls, receipts
$PY -B -m $M freeze                       # every frozen hash; commit, push, W7 checks
$PY -B -m $M score --freeze-sha256 ... --sealed "$SEALED"
```

## Outputs

`results/multiple_interfaces/2026-12-01_test_the_fine_mesh/`: `method_lock.json`, `release_manifest.json`, `inputs/`, `cases/<arm>/<file>/<topology>/`, `endpoint_freeze.json`, `calls_<arm>.json`, `method_receipts.json`, `freeze.json`, `cohort_source.json` after the freeze, `scores/`, and the three archives. The report is `results.md` here, with one figure.

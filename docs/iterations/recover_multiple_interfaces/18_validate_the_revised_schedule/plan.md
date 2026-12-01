# Validate the revised schedule on fresh rings, blind

Written 1 December 2026 by `investigator-claude`, before the cohort was drawn and before any fit on it.
It follows the [schedule revision](../17_revise_the_ring_schedule/results.md), which froze `moves33` as an experimental challenger that tied the original in development.

## Questions

**Primary.** On five fresh zeros and their filled copies, does the revised schedule `moves33` succeed on more scenes than the original, under the unchanged cavity rule?

**Secondary, separately labelled.** For fits at 128 nodes per curve on the same rows: does the 64-node clearance test refuse holes that the fit resolved? The same endpoints are scored twice, with clearance at 64 nodes and at 128 nodes. This does not replace the primary challenger or the primary verdict.

## Who chose what

| Choice | Who |
|---|---|
| I lead: plan, code, every fit, freeze, scoring, figures, results, commits. W7 reviews read-only, runs no fit, and may verify seals, code, receipts and paired arithmetic | The user, through the coordinator, 1 December 2026 |
| The next five qualifying zeros after scene 69 with matched filled copies, clean and paired stored 5% noise. The same bar and metrics as activity 16. Revised against original on the same unseen rows, reusing any identical outer fit. No CYLINDER reserve | The coordinator |
| Hash the method and preregister the decision before release. Keep the blind fit process apart from scoring and custody. Keep files anonymous. Freeze signed calls and maps on origin before any label is opened | The coordinator |
| `moves33` is the single primary challenger, with its 64-node call. One prospective secondary on the same sealed cohort: `nodes128`, the same endpoints scored with clearance at 64 nodes and at the fitted resolution, every other cavity condition fixed, with false calls, actual wall gaps and the 128-to-256 replay change where a call changes. At most two more 128-node fits per observation. No new cohort, no tuning, no switch on fresh scores | The coordinator |
| A missing or invalid selected endpoint is a failed selection and stays in the count. A hash that changes after the freeze stops the scoring | W7's review, adopted |
| The decision rule, the limits and the reported numbers below | Me, fixed here |

## Cohort

Scan the MNIST test archive (SHA-256 `b9ce188b…fbfca8`) in its own order from index 70. Take the first five scenes that pass the [activity 14 tests](../14_reconstruct_a_released_ring/plan.md). Zeros that fail are passed over and counted.

Each scene gives four observations, built exactly as in [activity 16](../16_replicate_ring_recovery/plan.md): the ring from its released fields and its filled copy from the pixel forward model, each clean and with stored 5% noise by the release's rule. The same forward checks apply: 1e-4 for the true scene against the release, 1e-5 for the copy against a dense solve.

Twenty files, `v1801` to `v1820`, in a random order, with one identical provenance line and the digest of the sealed cohort file. The sealed file stays outside the checkout until the freeze is pushed.

## Schedules

One centred start for all. The same 24 fit receivers; receivers 3, 7, …, 31 held back.

| Schedule | Role | Nodes | Moves per stage | Work cap | Fits |
|---|---|---:|---:|---:|---:|
| `original` | Matched baseline | 64 | 11 | 160 | 40 |
| `moves33` | Primary challenger | 64 | 33 | 480 | 40 |
| `nodes128` | Secondary mesh diagnostic | 128 | 11 | 160 | 40 |

No two schedules share an identical fit: the outer-only fit also depends on the moves and on the nodes. So nothing is reused, and the budget is exactly 120 fits, one run each. No retry for a scientific failure.

## The method lock

Before the cohort is built, one file is committed and pushed with: the three schedules and all six settings hashes, outer and nested for each; the SHA-256 of the fit caller, the schedule wrapper, the call code and the blind batch code; the cavity rule; the secondary call rule; the 128-to-256 replay protocol; the verdict rule; and the failure policy. Its own hash goes into the release message. The frozen revision of activity 17 has SHA-256 `c0f227fb…7357668b`.

## The cavity rule, unchanged

YES only if the fitted core is at most 1.15 and its contrast is below half the host's, with the host above background; the inner curve is validly enclosed with positive clearance **at 64 nodes** and an equal-area radius of at least 0.10 m; and the nested fit lowers the held-back misfit by more than 0.02 and by more than a tenth. Selected map: nested on YES, outer-only on NO. This is the pinned code of activity 16.

- **Primary calls**, for `original` and `moves33`: this rule as it stands.
- **Secondary calls**, for `nodes128`: this rule as it stands, and the same rule with the clearance test at 128 nodes. Nothing else differs between the two.

## Blind process and custody

1. **Build**, mine as custodian: the cohort and the sealed file. I do not look at which scenes were drawn.
2. **Fit**, the blind process: it reads the manifest and the twenty files only. It never opens the archive, the sealed file or any truth. It writes the 120 maps and fit receipts.
3. **Endpoint freeze on origin:** the hashes of all 120 maps and fit receipts are committed and pushed before any held-back receiver is replayed.
4. **Call**, the blind process: one held-back replay per endpoint, then three signed call files with every margin. For `nodes128` the two replays at 256 nodes come after its calls and cannot change them. A failed endpoint or replay is kept as its own record and does not stop the others. The time and the number of forward solves of this stage are recorded.
5. **Call freeze on origin:** receipts, calls and my freeze of every hash are committed and pushed. W7 can check them.
6. **Score:** only then is the sealed file copied in. If any frozen hash has changed, scoring stops.

The clean ring rows are the released rows. I do not match rows against the archive.

## Scoring

As in activity 16, per observation: a ring is **found** (YES and the selected map's hole passes the activity 14 hole rule), **misplaced** (YES, no hole passes) or **missed** (NO); a copy is **kept solid** (NO and no hole in the selected map) or gets a **false hole**. A missing or invalid selected endpoint is a **failed selection**. A scene succeeds when its ring is found and its copy is kept solid.

**Primary verdict, fixed now.** Two counts for `original` and `moves33`: false holes over both conditions, and scenes succeeding on the clean rows. False holes are compared first. Exactly one row applies.

| False holes, both conditions | Clean scenes succeeding | Verdict |
|---|---|---|
| `moves33` has more than the original | Any | The revision is worse on this cohort |
| Both have none | `moves33` more | The revision is better on this cohort |
| Both have none | The same | A tie: the longer schedule is not shown to help |
| Both have none | `moves33` fewer | The revision is worse on this cohort |
| The same number, not zero | The same | A tie, with false holes in both |
| The same number, not zero | Different | Mixed: no verdict |
| `moves33` has fewer, and none | `moves33` the same or more | The revision is better on this cohort |
| `moves33` has fewer | Any other case | Mixed: no verdict |

The paired counts are shown whatever the verdict.

The bar of activity 16 is also applied to each schedule: at least four of five scenes clean and no false hole in either condition.

**Reported for both primary schedules:** every miss, misplaced hole, false hole and failed selection; the frozen margins; my pixel replay of both endpoints; hole overlap, air and wall values; contrast error of the selected map against the always-outer map of the same schedule; paired differences per observation; actual work, moves, cap hits and time.

**Secondary, `nodes128`.** The same counts under each clearance reading, and for every observation where the two calls differ: the actual gap between the fitted curves beside each requirement, whether the hole rule finds the hole in the nested map, and the held-back misfits replayed at 256 nodes beside those at 128. A copy called YES under either reading is a false call. Invalid solves are kept and listed. The extra fits, work and time of this arm are reported once.

## What may be claimed

- Primary: one of the three verdicts above, on five source scenes seen four ways each. Not twenty independent specimens.
- Secondary: whether, on these rows, the 64-node clearance test refused holes that the 128-node fit placed correctly, and at what cost in false calls. It supports no change of the rule by itself.
- No tuning and no switch of challenger after fresh scores.
- Nothing here changes activities 12 to 17.

## Run budget

120 fits, one run each; one boundary replay per endpoint for the calls; one 256-node replay per `nodes128` endpoint; one pixel replay per map in scoring. A rerun needs a recorded infrastructure failure before an output is written.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.validate_ring_schedule
$PY -B -m $M.blind_batch lock                                    # method lock; commit and push it first
$PY -B -m $M.validation build --sealed "$SEALED"                 # custodian: cohort, 20 files, manifest; push the manifest
$PY -B -m $M.blind_batch fit --schedule original                 # blind: 40 fits; then moves33, nodes128
$PY -B -m $M.blind_batch endpoints                               # hashes of 120 maps and receipts; commit and push
$PY -B -m $M.blind_batch call                                    # blind: held-back replays, signed calls, receipts
$PY -B -m $M.validation freeze                                   # every frozen hash; commit and push
# push the freeze, then
$PY -B -m $M.validation score --freeze-sha256 ... --sealed "$SEALED"
```

## Outputs

`results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/`: `release_manifest.json`, `inputs/`, `method_lock.json`, `cases/<schedule>/<file>/<topology>/`, `calls_<schedule>.json`, `method_receipts.json`, `freeze.json`, `cohort_source.json` after the freeze, `scores/`. The report is `results.md` here, with one figure.

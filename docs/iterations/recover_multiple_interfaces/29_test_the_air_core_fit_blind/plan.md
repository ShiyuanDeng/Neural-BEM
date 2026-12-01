# Test the air-core fit blind against the comparators

Written 1 December 2026 by `investigator-claude`, before any fresh scene is drawn. Revised the same day after the review by `investigator-codex`, still before any scene is drawn; the changes are listed at the end.
It follows activities [27](../27_test_the_air_core_fit/results.md) and [28](../28_compare_cavity_methods/results.md). On the 40 open rows the air-core fit had more scenes succeeding than every comparator, which is the trigger fixed in the activity 28 plan.

**Hold.** By the coordinator's order no fresh zero is released until the coordinator says so. The plan, the code and the method lock are pushed first.

## Question

On fresh, sealed MNIST zeros, each with a filled copy, does the air-core fit decide "cavity or solid" better than the named comparators?

## Who chose what

| Choice | Who |
|---|---|
| A blind test of the frozen version on fresh qualifying zeros from index 306, each with a filled copy, clean and with 5% noise, against the same comparators; pass rule and budget fixed before release; ask before going beyond about 400 fits in all | The user, through the coordinator, 1 December 2026 |
| Each comparator's reading locked now from activity 28, the other readings as sensitivity; the external verdict judged against both the learned model and BIM, the two-fit rule reported apart as the internal comparison, the verdict over all three kept beside them | The coordinator, after the review |
| Twenty scenes; the measure, the custody steps and the rehearsal | Me, fixed here |

## Scenes

The next 20 zeros from index 306 of the released MNIST test archive that pass the ring rule of [activity 14](../14_reconstruct_a_released_ring/plan.md). Each gives four rows: the ring and its filled copy, clean and with stored 5% noise. That is 80 anonymous files in shuffled order. Every index up to 305 is excluded. If fewer than 20 qualify, nothing is released.

Twenty scenes, not ten, so that an exact paired test can reach 0.05: it needs at least six one-sided scenes.

**What an input file says.** The 32 receiver samples, the acquisition and the noise level. The noise seed and scale are kept in the sealed file: with them a noisy row could be turned back into its clean row and the files paired. The seed is not derivable from the file name.

## Methods, locked before release

| Method | What is frozen | Reading of its map |
|---|---|---|
| **Air-core fit** | Activity 27 as run: centred circles of 0.50 and 0.25 m, core held at 1, host refitted alone between the two curve stages, 160 work units, the pinned cavity rule | truth level |
| Free two-fit rule | Activity 19 original: the free nested fit and the same pinned rule | truth level |
| Learned model | October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe | truth level, only a ring-sized hole counts in a copy: its best in activity 28 |
| Born iterative method | `eispy2d`, 30 updates, cutoff 0.1, contrast 0 to 1.5: its best showing of eight settings in activity 28 | truth level, any hole: its best in activity 28 |

The method lock pins the hashes of all code, including the comparator adapters, the frozen comparator manifests, the `eispy2d` modules outside the repository, both settings hashes, the BIM setting, each reading and the verdict rule.

**Both thresholds of the cavity rule stay fixed**: a held-back gain above 0.02 and above a tenth of the solid's held-back misfit. On the open rows the margins were thin in places: scene 305 passed the relative test by 0.000382, and the copy of scene 192 failed it by 0.012172. The signed margins of every fresh row are reported.

**BIM is kept but is weak evidence.** In activity 28 it found no ring at any of eight settings and its data misfit stayed above 0.6.

## Measure and verdict, fixed now

A scene **succeeds** when its ring is found and its filled copy has no hole, by the activity 19 scorer. Each method is read as the table above says.

Against each comparator, on the 20 clean scenes, a **gain** is a scene where only the air-core fit succeeds and a **loss** the reverse. Rows tried in order:

1. clean gains ≤ clean losses: **no advantage**;
2. noisy gains < noisy losses: **mixed**;
3. the exact two-sided sign test on the clean gains and losses is above 0.05: **an observed advantage on these scenes**;
4. that test is at or below 0.05: **an advantage on these scenes, with exact paired evidence**.

Three verdicts are reported:

- **External:** the lower row of the learned model and BIM. This is the one that answers the user's question. BIM's part of it is weak evidence.
- **Internal:** the row against our own free two-fit rule, with its own sign test.
- **All three:** the lowest row of the three, as first planned.

**Sensitivity.** Each pixel comparator is also scored under all four readings: truth level or half its own peak, any hole or only a ring-sized one. The report says whether the verdict holds under every one.

**Holes in copies.** The air-core fit's copy holes are reported on their own. "No false hole" is claimed only if none is observed in the 40 copy rows.

Rings found, copy holes, image contrast error and time are reported for every method, including where a comparator is better.

## Custody

| Step | Who | Truth read |
|---|---|---|
| 1. Method lock, pushed | me | no |
| 2. Rehearsal of the whole pipeline on two open activity 19 scenes, in a separate folder: a code test | me | open scenes only |
| 3. **Wait for the coordinator's word** | | |
| 4. Draw and seal the cohort outside the checkout; push the 80 inputs and the manifest | me | yes, custodian |
| 5. Solid and free nested fits, air-core fits, comparator maps | `opus-diagnostic` | no |
| 6. Endpoint freeze, pushed before any held-back receiver is replayed | `opus-diagnostic` | no |
| 7. Calls for both of our methods, pushed. The call step refuses to run unless the endpoint freeze is on origin | `opus-diagnostic` | no |
| 8. Freeze of every output hash, pushed | me | no |
| 9. Score; it refuses to run unless the freeze is on origin, and stops if any frozen hash changed | me | yes |

`opus-diagnostic` never opens the archive or the sealed file. I run no fit.

**Failures and missing outputs.**

- A fit that failed, or whose settings hash differs from the lock, is unusable. A failed nested or air-core fit gives "no cavity" with the solid map.
- A failed solid fit gives a failed selection: the ring counts as missed and the copy as not kept solid. Only the map named by the signed call is scored, and its hash must match the call; a map left on disk by a failed fit is never scored.
- A missing comparator output is counted separately. In the verdict its scene counts as a comparator success, so no gain can come from a missing output.
- No retry for a scientific failure.

## What may be claimed

- A result on 20 fresh, centred zeros of one simulated release, one transmitter, one frequency.
- The claim is about the cavity decision. It is not about image quality, where the learned model was far better on the open rows (contrast error 0.30 against 0.66).
- The learned model was trained on MNIST digits. A filled zero is outside that training set, and that is the point of the control: it shows what each method does when the object is not what a prior expects.

## Limits

- **Consecutive scenes.** The cohort is the next qualifying zeros in archive order, not a random draw.
- **Repeated looks.** This is the fourth fresh cohort drawn from the same archive, after activities 16, 18 and 19, and the method was changed between looks. Each look is blind for its own version only.
- **Priority is not established.** The [prior-art memo](../28_compare_cavity_methods/prior_art.md) found no source with the decision step, but a search is not proof. The decision step is a candidate contribution only.

## Budget

240 fits: 80 solid, 80 free nested and 80 air-core, one start each. 160 comparator runs. The two rehearsals added 48 fits on open scenes. With activities 24 and 27 that is 368 fits in all, under the 400 agreed.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_air_core_fit_blind.blind
SEALED=/home/drdeng/.cache/neural_sdf_bem_ad/activity29_sealed/cohort_source.json
$PY -B -m $M lock                         # 1, custodian
$PY -B -m $M build --sealed $SEALED       # 4, custodian, only after the coordinator's word
$PY -B -m $M fit-original                 # 5, blind
$PY -B -m $M fit-air-core --workers 4     # 5, blind, after fit-original
$PY -B -m $M comparators --workers 4      # 5, blind
$PY -B -m $M endpoints                    # 6, blind; push
$PY -B -m $M call                         # 7, blind; push
$PY -B -m $M freeze                       # 8, custodian; push
$PY -B -m $M score --freeze-sha256 SHA --sealed $SEALED   # 9, custodian
```

The rehearsal runs the same commands with `CAVITY_BLIND_REHEARSAL=1`. It draws the two open scenes 183 and 188 into a folder ending in `_rehearsal`. Its numbers are never evidence.

## Outputs

Code: [`experiments/test_air_core_fit_blind/blind.py`](../../../../experiments/test_air_core_fit_blind/blind.py), reusing the code of activities 18, 26, 27 and 28. Evidence: `results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/`. The report is `results.md` here, with one figure.

## Changes after the review

Made on 1 December 2026 after `investigator-codex` reviewed the first plan and code. No scene had been drawn. The first method lock is replaced.

1. The score now uses the signed selection of each call and checks the selected map's hash. A failed solid fit can no longer be credited through a map left on disk.
2. A missing comparator output is counted separately, and its scene counts as a comparator success.
3. Each comparator's reading is locked from activity 28. The other readings are sensitivity only. Before, the best reading was chosen on the fresh rows.
4. Three verdicts: external against the learned model and BIM, internal against the two-fit rule, and all three.
5. Copy holes of the air-core fit are reported on their own; "no false hole" needs zero observed.
6. The noise seed and scale are sealed. Before, each input carried them.
7. The call step checks that the endpoint freeze is on origin.
8. The lock pins the comparator adapters, their manifests and the outside `eispy2d` modules.
9. The signed rule margins of every fresh row are reported; both thresholds stay fixed.
10. The limits above are stated.

The rehearsal was run again on the two open scenes after these changes and passed, including a check with one comparator map withheld.

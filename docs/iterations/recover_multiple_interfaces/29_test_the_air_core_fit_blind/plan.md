# Test the air-core fit blind against the comparators

Written 1 December 2026 by `investigator-claude`, before any fresh scene is drawn.
It follows activities [27](../27_test_the_air_core_fit/results.md) and [28](../28_compare_cavity_methods/plan.md). On the 40 open rows the air-core fit had more scenes succeeding than every comparator, which is the trigger fixed in the activity 28 plan.

**Hold.** By the coordinator's order no fresh zero is released until the coordinator says so. The plan, the code and the method lock are pushed first.

## Question

On fresh, sealed MNIST zeros, each with a filled copy, does the air-core fit decide "cavity or solid" better than the named comparators?

## Who chose what

| Choice | Who |
|---|---|
| A blind test of the frozen version on fresh qualifying zeros from index 306, each with a filled copy, clean and with 5% noise, against the same comparators; pass rule and budget fixed before release; ask before going beyond about 400 fits in all | The user, through the coordinator, 1 December 2026 |
| Twenty scenes; the measure, the verdict rule, the custody steps and the rehearsal | Me, fixed here |

## Scenes

The next 20 zeros from index 306 of the released MNIST test archive that pass the ring rule of [activity 14](../14_reconstruct_a_released_ring/plan.md). Each gives four rows: the ring and its filled copy, clean and with stored 5% noise. That is 80 anonymous files in shuffled order. Every index up to 305 is excluded. If fewer than 20 qualify, nothing is released.

Twenty scenes, not ten, so that an exact paired test can reach 0.05: it needs at least six one-sided scenes.

## Methods, locked before release

| Method | What is frozen |
|---|---|
| **Air-core fit** | Activity 27 as run: centred circles of 0.50 and 0.25 m, core held at 1, host refitted alone between the two curve stages, 160 work units, the pinned cavity rule |
| Free two-fit rule | Activity 19 original: the free nested fit and the same pinned rule |
| Born iterative method | `eispy2d`, 30 updates, cutoff 0.1, contrast 0 to 1.5: its best showing of eight settings in activity 28 |
| Learned model | October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe |

The method lock pins the code hashes, both settings hashes, the BIM setting and the verdict rule.

**BIM is kept but is not a competent comparator here.** In activity 28 it found no ring at any of eight settings and its data misfit stayed above 0.6. No advantage is claimed on the strength of BIM.

## Measure and verdict, fixed now

A scene **succeeds** when its ring is found and its filled copy has no hole, by the activity 19 scorer.

- The air-core fit is read at the truth's wall level, the rule our maps have been held to.
- Each pixel comparator is read in whichever way gives it the most scenes succeeding over both conditions of this cohort: truth level or half its own peak, any enclosed hole or only a ring-sized one. This choice is made after unsealing, in the comparator's favour.

Against each comparator, on the 20 clean scenes, a **gain** is a scene where only the air-core fit succeeds and a **loss** the reverse. Rows tried in order:

1. clean gains ≤ clean losses: **no advantage**;
2. noisy gains < noisy losses: **mixed**;
3. the exact two-sided sign test on the clean gains and losses is above 0.05: **an observed advantage on these scenes**;
4. that test is at or below 0.05: **an advantage on these scenes, with exact paired evidence**.

**Overall:** an advantage is shown only if row 4 holds against every named comparator. Rings found, copy holes, image contrast error and time are reported for every method beside this, including where a comparator is better.

## Custody

| Step | Who | Truth read |
|---|---|---|
| 1. Method lock, pushed | me | no |
| 2. Rehearsal of the whole pipeline on two open activity 19 scenes, in a separate folder | `opus-diagnostic` | open scenes only |
| 3. **Wait for the coordinator's word** | | |
| 4. Draw and seal the cohort outside the checkout; push the 80 inputs and the manifest | me | yes, custodian |
| 5. Solid and free nested fits, air-core fits, comparator maps | `opus-diagnostic` | no |
| 6. Endpoint freeze, pushed before any held-back receiver is replayed | `opus-diagnostic` | no |
| 7. Calls for both of our methods, pushed | `opus-diagnostic` | no |
| 8. Freeze of every output hash, pushed | me | no |
| 9. Score; it stops if any frozen hash changed | me | yes |

`opus-diagnostic` never opens the archive or the sealed file. I run no fit.

**Failures.** A fit that failed, or whose settings hash differs from the lock, is unusable. A failed nested or air-core fit gives "no cavity" with the solid map. A failed solid fit gives a failed selection: the ring counts as missed and the copy as not kept solid. A missing comparator map counts as no hole shown. No retry for a scientific failure.

## What may be claimed

- A result on 20 fresh, centred zeros of one simulated release, one transmitter, one frequency. The scenes are the next qualifying ones, not a random draw.
- The claim is about the cavity decision. It is not about image quality, where the learned model was far better on the open rows (contrast error 0.30 against 0.66).
- The learned model was trained on MNIST digits. A filled zero is outside that training set, and that is the point of the control: it shows what each method does when the object is not what a prior expects.

## Budget

240 fits: 80 solid, 80 free nested and 80 air-core, one start each. 160 comparator runs. The rehearsal adds 24 fits on open scenes. With activities 24 and 27 that is 344 fits in all, under the 400 agreed.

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

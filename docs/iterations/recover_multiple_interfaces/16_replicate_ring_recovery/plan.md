# Replicate the ring recovery, blind

Written 1 December 2026 by `investigator-claude`, before the cohort was drawn and before any fit.
It follows the [ring diagnostic](../15_diagnose_ring_recovery/results.md), which was run on one open scene. The coordinator approved this blind replication.

## Question

On five more released zeros and their filled copies, with identities hidden from the fits:

1. Does a fit with one supplied nested interface, read through a fixed rule that uses no truth, call a cavity on the rings and place it correctly?
2. Does it call none on the filled copies, and draw no hole there?
3. Does that hold with 5% stored noise?

## Who chose what

| Choice | Who |
|---|---|
| The next five eligible zeros after scene 3 by the activity 14 rule. Each with the filled copy of activity 15. Clean and paired stored 5% noise on transmitter 0. No CYLINDER reserve | The coordinator, 1 December 2026 |
| Anonymous shuffled files. Identities, pairing, masks and truth sealed until W7's maps and cavity calls are frozen | The coordinator |
| An inference-only cavity rule, agreed with W7 and pushed before any fit. Success and failure at the source-scene level, with misses, false holes and localization, by noise. Continuous margins and the always-outer baseline | The coordinator |
| Exactly 40 fits. No retry for a scientific failure. Five paired scenes, not twenty independent specimens | The coordinator |
| W7 owns inference, its frozen calls and its method report. I own the cohort, the release, the noise, the freeze, the scoring and the report | The coordinator |
| The cavity rule below | W7 and I together; W7's [method plan](plan_method.md) is its source |
| The scoring and the success rule below | Me, fixed here |

## Cohort

**Rule.** Scan the MNIST test archive (SHA-256 `b9ce188b…fbfca8`) in its own order from index 4. Take the first five scenes that pass the [activity 14 tests](../14_reconstruct_a_released_ring/plan.md): label 0, one object, one enclosed region of exact background with at least 50 pixels and room for a 3-pixel disc, and a wall that still closes at half its peak. Zeros that fail a test are passed over and counted.

**Per scene, four observations.**

| Object | Field |
|---|---|
| The ring | The released clean fields of the scene |
| Its filled copy | The hole enclosed by the half-peak wall filled with the wall's mean permittivity, as in activity 15; fields from the release's pixel forward model |

Each object is given once clean and once with stored 5% noise. The noise follows the release's rule: per component, 0.05 times the root mean square of the object's clean 32 × 16 fields, divided by √2, with a fixed seed pair per observation. Only transmitter 0's row goes into a file.

**Checks before release, per scene.** The true scene replays the released fields to 1e-4. The copy's field agrees with a dense solve to 1e-5. The copy is one object with no hole at any level and equals the truth outside the filled region.

## Release

- Twenty files, `q1601` to `q1620`, in an order drawn at random from the operating system.
- Every file has the `singletx-observation/1` fields, the native range 1.0 to 2.5 and the same acquisition. Every file carries the same provenance line: a released scene or a manufactured filled copy, identity sealed. `release_sha256` is the digest of the sealed cohort file. The noise level, 0.0 or 0.05, is in the file.
- Nothing in a file or in the manifest tells the scene, the pairing, or ring from copy.
- The sealed cohort file holds the indices, the order, the seeds, the copies and a random salt. It stays outside the checkout until my freeze is pushed.
- A clean ring row is the released row unchanged. W7 states it does not match rows against the archive or open any sealed file.

## Fits and calls, by W7

Forty fits, one run each: `outer_only` and `outer_plus_nested` on each file, with the pinned caller and settings of activity 15, unchanged. The same 24 fit receivers; receivers 3, 7, …, 31 held back.

**The cavity rule, inference only.** For a file, the call is YES only if all of these hold:

1. Both fits ended in a usable scene, and both held-back replays ran.
2. **Air.** The fitted core permittivity is at most 1.15, and the core contrast is below half the host contrast, with the host above background.
3. **Geometry.** The inner curve is a valid simple curve enclosed by the outer one, with positive clearance at 64 nodes, and its equal-area radius is at least 0.10 m, three pixels.
4. **Held-back gain.** The nested fit lowers W7's held-back misfit by more than 0.02 and by more than a tenth of the outer-only value.

Otherwise the call is NO, with its reason. A failed nested fit gives NO and the outer map. A failed outer fit gives NO with a failed selection and no substitute. A capped fit counts only with a valid last accepted scene.

**Selected map:** the nested map on a YES, the outer-only map on a NO. **Baseline:** the outer-only map always.

These thresholds were set on open scene 3 alone. W7 freezes the calls, every margin and all 40 maps before I open anything.

## Scoring, by me

After my freeze is pushed, the cohort file is copied in and the truth read.

**Per observation.**

| Truth | Outcome | Meaning |
|---|---|---|
| Ring | Found | Call YES, and the selected map's hole passes the activity 14 hole rule at the truth level |
| Ring | Misplaced | Call YES, and no map hole passes that rule |
| Ring | Missed | Call NO |
| Filled copy | Kept solid | Call NO, and the selected map has no hole at the truth level |
| Filled copy | False hole | Call YES, or the selected map has a hole |

The hole rule: a map hole counts when at least half of it lies in the true hole at the wall level, it covers at least a quarter of that hole, and its centroid is within half the hole's equivalent radius of its centroid.

**Per source scene and noise level.** A scene succeeds when its ring is found and its copy is kept solid. Otherwise it fails, with the reason named. The headline is the number of scenes that succeed out of five, clean and noisy, apart.

**Also reported, for every observation.**

- The margins W7 froze: core, host, their contrast ratio, inner radius, clearance, both held-back misfits and the gain.
- My own replay of each map with the release's pixel forward model: held-back misfit and gain, and the other 15 transmitters.
- Hole overlap, air and wall values, and the contrast error of the selected map, the nested map and the always-outer baseline.
- Any failed or capped fit.

**The recommendation I will make** is fixed now. The inner-region step is supported for building if at least four of five scenes succeed clean and no copy gets a false hole in either condition. Otherwise I report what failed and do not recommend it.

## What may be claimed

- Counts over five source scenes, each seen four ways. The four observations of a scene share its outer digit, so they are not independent.
- These are centred digits from one release, with one supplied topology and one start. An off-centre or multi-hole object is not tested.
- The rule's thresholds came from one open scene. This cohort tests them; it does not tune them.
- Nothing here changes activities 12, 14 or 15.

## Run budget

| Who | What | Count |
|---|---|---|
| I | One scan by the rule; forward and dense checks for five scenes; one replay per frozen map | No fit |
| W7 | Fits | Exactly 40, one run each |

No retry for a scientific failure. A rerun needs a recorded infrastructure failure before an output is written.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/replicate_ring_recovery
$PY -m pytest -q $E/test_replication.py
$PY $E/replication.py build --sealed "$SEALED"      # SEALED is outside the checkout
# push the manifest; W7 runs 40 fits and freezes its calls; then
$PY $E/replication.py freeze --release-sha256 ... --receipts ... --calls ...
# push the freeze, then
$PY $E/replication.py score --freeze-sha256 ... --sealed "$SEALED"
$PY $E/plot_replication.py --figure docs/iterations/recover_multiple_interfaces/16_replicate_ring_recovery/figures/ring_replication.png
```

## Outputs

`results/multiple_interfaces/2026-12-01_replicate_ring_recovery/`: `release_manifest.json`, `inputs/`, `cases/<file>/<topology>/`, W7's `method_receipts.json` and `cavity_calls.json`, `freeze.json`, `cohort_source.json` after the freeze, `scores/`. The report is `results.md` here, with one figure.

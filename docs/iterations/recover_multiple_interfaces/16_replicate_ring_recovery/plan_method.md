# Test a fixed cavity call on 20 anonymous observations

The coordinator authorized five fresh released zero scenes and their matched filled copies, each clean and with stored 5% noise. W6 owns selection, anonymization, the independent pixel replay, localization and the final verdict. W7 receives only the 20 released observations, their public noise level and input digests. W6 and W7 agreed the following rule before release.

## Question and comparisons

Can the supplied nested model distinguish an air-like cavity from a filled core by its fitted materials, geometry and eight held-back receiver predictions? For each anonymous input the fixed rule selects either the outer-only or the nested map. W6 compares this selection with using outer only on every input. Results are paired by original scene and reported separately at the two noise levels after the blind freeze.

W7's completion criteria are one attempt per input and family, an endpoint record for every attempt, and 20 signed calls with component margins bound by digest to the submitted maps. Scientific failures and work stops remain in the denominator. W6 sets and reports the scene-level replication verdict in its [scoring plan](plan.md).

## Four conditions applied to every call

For each anonymous file, take the outer-only and nested endpoints and compute one native nodal forward on transmitter 0 receivers 3, 7, 11, 15, 19, 23, 27 and 31 per usable scene. Each residual is the pooled complex error norm divided by the measured norm of those same eight rows. The signed gain is the outer residual minus the nested residual.

1. **Endpoint evidence.** Both endpoints and held-back forwards must be usable. A completed fit qualifies. A fit stopped by the work cap qualifies only with a valid last accepted scene. A failed fit, absent map or missing forward yields NO with the reason. A failed outer endpoint gives a failed selection with no replacement.
2. **Materials.** Background is 1. The nested core must be at most 1.15, background plus 10% of the public material span. The host must exceed 1. Core contrast above background must be strictly below half the host contrast. Record host, core, contrast ratio and the three signed margins: 1.15 minus core, host minus 1, and half the host contrast minus core contrast.
3. **Geometry.** The supplied inner curve must be simple, inside the host’s outer curve, with positive Fourier area and equal-area radius at least 0.10 m. At 64 nodes the curves must be separated by more than the solver’s required clearance. Record enclosure, area, radius minus 0.10 m and actual minus required clearance.
4. **Held-back gain.** The gain must exceed both 0.02 absolute and 10% of the outer residual. Record both residuals, gain, gain minus 0.02 and gain minus 0.10 times the outer residual.

YES selects the nested map only if every condition passes. Otherwise NO selects the outer map when usable. Equality passes only the core ceiling and minimum radius. Test the full-precision values. Record missing evidence as unavailable. Apply one rule at both noise levels. These thresholds were agreed using the public material range and the open Activity 15 diagnostic.

## Fixed fits and budget

Use the [Activity 15 caller](../../../../experiments/diagnose_ring_recovery/fit_hypothesis.py) at `e9138ee1263642de7f76342045d8da839a65beb0`, file SHA-256 `c6a32b70468ed2b6c0fde394127f471481d69904d1d7fef927d143c291fcf1c3`. The same outer interface starts at the sampling-box centre with radius 0.50 m. Host starts at 1.75. The nested family adds a concentric inner curve, radius 0.25 m, with free core starting at 1.375. Background is 1 and the free-material interval is [1, 2.5]. [Activity 15 settings](../15_diagnose_ring_recovery/plan_method.md)

Both models use the native 400 MHz clean or released noisy complex row, 24 fit receivers, nodal Kress, slider updates, 64 nodes per curve, one thread, 11 accepted moves maximum in each of bands 1 and 2, 160 fit work units maximum and no wall-time cap. The held-back rows enter only the post-fit comparison. Both families use the same starts for all inputs. Exactly 20 outer and 20 nested fits, one try each. No tuning, retries, extra scenes or reserve.

| Output family | Caller argument | Required settings SHA-256 |
|---|---|---|
| outer_only | outer_only | `78c2d66e7f21a8a65e801ca783c2d71c18e0fd7eb8e16e47f2674c5bdf6843a9` |
| outer_plus_nested | nested | `fb1033aeca96dffb3f8989f017f5c31fbe11a372913414ecaa89b153a7b84e2e` |

## Commands and outputs

Run from the checkout after W6 gives the release path and digest. Up to four callers run at once. The batch records the command, PID, exit and log per attempt. Each returned map has an exact scene, training replay, stop reason and work record where available.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
RUN=results/multiple_interfaces/2026-12-01_replicate_ring_recovery
"$PY" -B -m experiments.replicate_ring_recovery.fit_batch --release "$RUN/release_manifest.json" --release-sha256 "$RELEASE_SHA"
# Publish the endpoint freeze first, then use its SHA-256 below.
"$PY" -B -m experiments.replicate_ring_recovery.freeze_calls --run-root "$RUN" --freeze-sha256 "$ENDPOINT_SHA"
```

The [run directory](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery) holds `cases/<ID>/<family>/prediction.npz`, original fit histories and receipts, dispatch records and `method_endpoint_freeze.json`. Freeze every available map and exact scene before any eight-row replay. Rebuild the maps from their saved Fourier curves and check the receiver groups from the original observations. Archive held-back complex predictions and costs per endpoint.

Push `cavity_calls.json` with a top-level `calls` object keyed by all 20 anonymous IDs. Push `method_receipts.json` binding all 40 attempts, maps, scene records, work, input and settings hashes, and the call-file hash. W7 sends W6 the commit, paths and SHA-256 digests before W6 opens the sealed labels.

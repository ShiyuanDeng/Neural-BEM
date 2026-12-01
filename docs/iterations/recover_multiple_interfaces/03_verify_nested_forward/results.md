# Nested regions: the forward solver matches the independent series

**The step passes.** For a concentric coating, an offset core and an air cavity, the nodal Kress solver and an independent series agree to 8 × 10⁻¹⁴ on the masked rows at all nine frequencies. The limit set before the run was 10⁻⁸. Both transparent limits and both two-rod cases pass too. No fit ran and no measured field was used.

Run on 1 December 2026 at 02:08 UTC by `investigator-claude`, following the [plan](plan.md). One run, no failures.

![Scenes, agreement, transparent limits and the effect of the inner wall](figures/nested_forward_check.png)

## What ran

- **Rows.** The layout of the measured `FoamDielIntTM` table, SHA-256 `fc12518b…9b3a6b`: 8 sources × 241 receivers × 9 frequencies, 2 to 10 GHz. Only its label columns were read.
- **Solver.** The public entry `make_backend("nodal_kress", Execution(device="cpu"))` with a `RegionScene` and a masked `PointSourceAcquisition`. Checkout commit `eb97e442d`. The last change to `solvers/` is Codex's commit `e96d21966`, and `solvers/` had no uncommitted edits.
- **Solver tests.** Codex reports 14 new checks and 17 separated-scene tests passing. I reuse that report and did not rerun them.
- **Reference.** A new series for one circular core inside one circular host, written for this activity from the mathematics. It imports only `numpy` and `scipy.special`. Its 90 own tests pass. [Series](../../../../experiments/verify_nested_forward/nested_cylinder_series.py) · [Series tests](../../../../experiments/verify_nested_forward/test_nested_cylinder_series.py)
- **Scenes.** Five nested scenes and the two two-rod scenes of the plan. [Frozen scenes](../../../../experiments/verify_nested_forward/scenes.json)
- **Cases.** 61: 45 nested and 16 two-rod. 209 solver calls at 64, 128 and 256 nodes per curve.
- **Cost.** The whole run took 40 s on one CPU thread and 0.13 GiB. One nested solve takes 0.04 s, 0.13 s and 0.51 s at the three resolutions. At 256 nodes, assembly is 0.46 s of that and the factorization 0.04 s. One series table takes about 10 ms.

Before the run I made smoke calls at 64 nodes to check the driver. They are not part of the results.

## One change before the run

The plan first put the off-centre core at (−5, 0) mm. The series tests then showed a blind spot. With the core on the x axis, flipping the sign of the phase in the addition theorem changed nothing: all tests still passed. A mirror error in the solver would hide the same way.

I moved the core to (−3, 4) mm, still 5 mm off centre, and added a test that turns the whole scene. With that, the flipped sign fails 19 of 90 tests. The plan records the change. No result existed yet.

## Checks set before the run

Each number is a relative norm over the measured rows of one frequency, and the worst of its cases.

| # | Check | Cases | Limit | Measured | Result |
|---|---|---|---|---|---|
| 1 | Row layout holds on every row | 17,352 rows | all true | all true | **Pass** |
| 2 | Series: order *N* against *N* + 8 | 61 | ≤ 1e-12 | 2.6e-16 | **Pass** |
| 3 | Kress: 128 against 256 nodes per curve | 61 | ≤ 1e-9 | 2.9e-14 | **Pass** |
| 4 | **Kress at 128 nodes against the nested series** | 27 | **≤ 1e-8** | **7.5e-14** | **Pass** |
| 5a | A core made of its host: against the lone-disk series, and the lone-curve solver | 9 + 9 | ≤ 1e-8 | 7.4e-14 and 6.2e-15 | **Pass** |
| 5b | A host made of air: against the lone-rod series, and the lone-curve solver | 9 + 9 | ≤ 1e-8 | 1.0e-13 and 4.6e-14 | **Pass** |
| 6 | The inner wall changes the field | 27 | ≥ 1e-3 somewhere | 19% to 121%; the 5 mm offset alone, 9% to 33% | **Pass** |
| 7a | Two equal rods as a `RegionScene`: against `SeparatedCurves`, and the two-rod series | 8 + 8 | ≤ 1e-10 and ≤ 1e-8 | exactly 0 and 2.8e-14 | **Pass** |
| 7b | Two rods of permittivity 3 and 1.45: against the two-rod series | 8 | ≤ 1e-8 | 2.7e-14 | **Pass** |

Per scene, check 4 gives 7.5e-14 for the coating, 7.3e-14 for the offset core and 7.3e-14 for the air cavity. The numbers grow slowly with frequency, from about 1e-14 at 2 GHz. [Per-case numbers](../../../../results/multiple_interfaces/2026-12-01_verify_nested_forward/agreement.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_verify_nested_forward/summary.json)

## What the checks mean

- **Check 4 tests the inner wall.** Removing the core changes the field by 19% to 121%. Moving it 5 mm changes it by 9% to 33%. An error in the coupling through the host could not hide at 1e-13.
- **The cavity works as designed.** An enclosed region made of the exterior's material, with its own region ID, gives the right field. Its wall has the opposite jump to the host wall.
- **A wall with no jump disappears.** A core made of its host gives the lone disk. A host made of air gives the lone rod. Both hold against a series and against the single-curve solver call.
- **The new scene type keeps the old result.** Two equal rods give bit-identical fields through `RegionScene` and `SeparatedCurves`. Two rods of different materials now work as well.
- **Row selection on a shared ring is safe.** Eight receiver slots sit on a source. None is measured, and no direct field is formed there.

## Resolution

At 128 nodes per curve every case is converged to 3e-14. At 64 nodes all cases stay below 6e-14 except the air cavity, which reaches 3.8e-9 at the top frequencies. Its plastic host is the largest object in wavelengths: about 2.3 wavelengths in radius at 10 GHz. So 64 nodes is enough for the foam host and marginal for a dense host at 10 GHz. A fit should take its node count from the densest region.

## What this does not show

- Curves that are not circles. The independent series needs circles.
- Walls that are close. The smallest gap here is 19.5 mm between core and host wall. Near-touching walls need their own accuracy check.
- More than one level of nesting, or several cores in one host.
- Derivatives, fitting, or any measured field. Those are steps 3 and 4.
- The GPU or damped paths. This entry is CPU and real frequencies only.

One note on the reference: its default order ignores the offset. A core close to the host wall needs a larger order than the default.

## Conclusion

Step 2 of the [build order](../01_design_pipeline_extensions/results.md) is verified for one core in one host and for separate objects with their own materials. The forward solve is ready to carry the derivative checks of step 3.

## Evidence

- Outputs: [`results/multiple_interfaces/2026-12-01_verify_nested_forward/`](../../../../results/multiple_interfaces/2026-12-01_verify_nested_forward/): `summary.json`, `agreement.csv`, `run.log`. The complex fields are in `predictions.npz` on disk; Git ignores it and the run command rebuilds it in 40 s.
- Code: [driver](../../../../experiments/verify_nested_forward/run_nested_forward.py) · [figure](../../../../experiments/verify_nested_forward/plot_nested_forward.py)
- Commands: as in the [plan](plan.md#commands).

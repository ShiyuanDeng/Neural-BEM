"""Run the original single-boundary modal Müller/slider fit on one frozen clean TX0 row.

Use PYTHONPATH=solvers:. python -m experiments.reconstruct_single_view.run_modal_reference
with --input OBS --input-sha256 SHA --output OUT/modal_muller_slider.

The TG-002 comparison uses a centred 65 mm circle, 50 mm length unit, one weak
contrast solve, real-only band-1 warm-up and free log contrast. The sole native
frequency replaces the TG-002 continuation prefix, with its first 1000-unit quota.
The usual release bands, measured frontier and slider settings follow. The TG-002
benchmark contract caps the fit ledger at 13,412 units and 120 s between batches.
The weak solve, input handling and native-grid output are outside that ledger.
The result's endpoint holds the real and imaginary Fourier coefficients in
mode order -K through K. Multiply the curve by length_unit_m and add origin_m
([x, y] in metres) to recover the exact interface used for the raster.
"""
import argparse
from dataclasses import asdict, replace
from functools import partial
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import resource
import subprocess
from time import perf_counter
import traceback

if __name__ == "__main__":
    for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"

import numpy as np

from bem_inverse.continuation.geometry import FourierCurve, grid_size
from bem_inverse.errors import TrialSolveCap, TrialWallLimit
from bem_inverse.forward_solvers.modal_muller import ModalMuller, ModalSettings, forward_solve
from bem_inverse.io import curve_from, digest, write
from bem_inverse.material import MaterialUnknown
from bem_inverse.physics import Execution
from bem_inverse.policies import BENCHMARK_CONTRACT
from bem_inverse.problem import Problem
from bem_inverse.real_only_policy import RealOnlyPolicy
from bem_inverse.runner import fit
from experiments.reconstruct_single_view.run import ROOT, label, read_observation
from gpr_bem_kress.multicomponent import _inside_closed_polygon


METHOD = "modal_muller_slider"
LENGTH_M, RADIUS_M = .05, .065       # experiments/benchmark/scenes.py
WEAK_STEP, START_FLOOR = .001, .05   # experiments/comparison/bem.py::weak_start
EXECUTION = Execution(device="cpu", frequency_threads=1)
MODAL = ModalSettings(table_mode=True)


def solver_observation(native, centre):
    """Use the solver length unit and C-order measured rows at A4, B7 and C12."""
    acq = native.acquisition
    measured = replace(acq, sources=(acq.sources-centre)/LENGTH_M,
                       receivers=(acq.receivers-centre)/LENGTH_M,
                       mask=np.ones(native.scattered.shape, dtype=bool))
    return replace(native, acquisition=measured, wavenumber=native.wavenumber*LENGTH_M,
                   scattered=native.scattered.ravel())


def weak_start(circle, obs, receipt):
    """TG-002 real least-squares susceptibility, using the native table and source strength."""
    physics = ModalMuller(EXECUTION, MODAL)
    nodes = physics.resolution_profile(circle.band)["production"]
    started = perf_counter()
    try:
        field = forward_solve(circle, obs, 1.+WEAK_STEP, nodes, context=physics).prediction
        energy = float(np.vdot(field, field).real)
        if not np.isfinite(energy) or energy <= 0:
            raise ValueError("Weak reference has no finite positive field energy.")
        chi = WEAK_STEP * float(np.vdot(field, obs.scattered).real) / energy
        if not np.isfinite(chi):
            raise ValueError("Nonfinite initial susceptibility.")
        contrast = max(1.+chi, START_FLOOR)
        receipt.update(estimated_susceptibility=chi, initial_contrast=contrast,
                       start_floor_used=1.+chi < START_FLOOR)
        return contrast
    finally:
        receipt.update(nodes=nodes, wall_seconds=perf_counter()-started, **physics.counters.snapshot())


def native_image(curve, contrast, origin, x_grid, y_grid):
    """Use the same pixel-centre crossing rule as the native region rasterizer."""
    if not np.isfinite(contrast) or contrast <= 0:
        raise ValueError("The fitted relative permittivity must be positive and finite.")
    z = origin + LENGTH_M*curve.values(grid_size(curve.band))
    polygon = np.column_stack((z.real, z.imag))
    points = np.column_stack((x_grid.ravel(), y_grid.ravel()))
    image = np.ones(len(points))
    chunk = max(1, 131072 // len(polygon))
    for start in range(0, len(points), chunk):
        rows = slice(start, start+chunk)
        image[rows] = np.where(_inside_closed_polygon(points[rows], polygon), contrast, 1.)
    return image.reshape(x_grid.shape)


def run(input_path, expected_sha256, output):
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    receipt = dict(method=METHOD, input_file=input_path.name, expected_input_sha256=expected_sha256)
    try:
        content = input_path.read_bytes()
        receipt["input_sha256"] = sha256(content).hexdigest()
        if receipt["input_sha256"] != expected_sha256.lower():
            raise ValueError("Observation SHA-256 differs from the frozen input.")
        with np.load(BytesIO(content), allow_pickle=False) as archive:
            case, native, box, background, x, y = read_observation(archive)
            noise = json.loads(label(archive, "noise"))
        if noise.get("kind") != "none" or noise.get("level") != 0:
            raise ValueError("Expected a clean native observation.")
        if background != 1. or native.frequency_hz != .4e9:
            raise ValueError("Expected unit background and the native 0.4 GHz observation.")
        centre = box.mean(axis=0)
        origin = complex(*centre)
        obs = solver_observation(native, centre)
        circle = FourierCurve.circle(RADIUS_M/LENGTH_M)
        material = MaterialUnknown()
        policy = RealOnlyPolicy(prefix_frequencies_hz=(obs.frequency_hz,), prefix_quotas=(1000,),
                                fit_units=BENCHMARK_CONTRACT["fit_units"], fit_seconds=BENCHMARK_CONTRACT["fit_seconds"])
        settings = dict(policy=asdict(policy), execution=asdict(EXECUTION), modal=asdict(MODAL),
                        geometry_update="slider", localization="none", material=material.settings(),
                        length_unit_m=LENGTH_M, radius_m=RADIUS_M, centre="sampling box midpoint",
                        weak_step=WEAK_STEP, start_floor=START_FLOOR, measurement="all 32 TX0 scattered rows",
                        endpoint="completed schedule or last accepted stage state at a work/wall limit")
        receipt.update(case_id=case, settings=settings, settings_sha256=sha256(
            json.dumps(settings, sort_keys=True, allow_nan=False).encode()).hexdigest(),
            source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            bounds_m=box, origin_m=centre, length_unit_m=LENGTH_M,
            frequency_hz=obs.frequency_hz, wavenumber_per_m=native.wavenumber,
            incident_strength=obs.acquisition.strength, receiver_count=obs.scattered.size,
            tx0_rx0_distance_m=float(np.linalg.norm(native.acquisition.sources[0]-native.acquisition.receivers[0])),
            contrast_start={})
        contrast = weak_start(circle, obs, receipt["contrast_start"])
        problem = Problem(circle, (obs,), None, contrast, length_unit_m=LENGTH_M, origin_m=origin, bounds_m=box)
        physics = ModalMuller(EXECUTION, MODAL)
        try:
            result = fit(problem, physics=physics, forward_solve=partial(forward_solve, context=physics),
                         policy=policy, material=material, geometry_update="slider", output=output/"trajectory")
        finally:
            receipt["fit_physics"] = physics.counters.snapshot()
        outcome = result["outcome"]
        stages = result["stages"]
        receipt.update(outcome=outcome, detail=result["detail"], fit_work=result["fit_work"],
                       fit_seconds=result["fit_and_localization_seconds"], fit_units=result["fit_and_localization_units"],
                       accepted_steps=sum(stage["accepted_steps"] for stage in stages))
        if outcome == "COMPLETED_SCHEDULE":
            endpoint, contrast = result["final_curve"], result["final_contrast"]
            receipt.update(status="completed")
        elif outcome in (TrialSolveCap.code, TrialWallLimit.code) and receipt["accepted_steps"]:
            last = next(stage for stage in reversed(stages) if stage["accepted_steps"])
            endpoint, contrast = last["curve"], last["contrast"]
            receipt.update(status="budget_stopped_last_accepted", endpoint_stage=last["stage"])
        else:
            raise RuntimeError(f"Fit ended with {outcome}: {result['detail']}")
        receipt.update(endpoint=endpoint, final_contrast=contrast)
        image = native_image(curve_from(endpoint), contrast, origin, x, y)
        receipt["wall_seconds"] = perf_counter()-started
        work = receipt["fit_units"] + receipt["contrast_start"]["counts"]["evaluation_attempts"]
        metadata = dict(input_sha256=receipt["input_sha256"], settings_sha256=receipt["settings_sha256"],
                        stop_reason=outcome, work=work, cpu_threads=1, gpu=False,
                        peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
                        notes="Work includes the weak-start forward and fit ledger units. See result.json for both.")
        temporary = output/"prediction.tmp.npz"
        np.savez_compressed(temporary, schema="singletx-reconstruction/1", method=METHOD, case_id=case,
                            method_commit=receipt["source_commit"], relative_permittivity=image,
                            wall_seconds=receipt["wall_seconds"], receipts_json=json.dumps(metadata, allow_nan=False))
        temporary.replace(output/"prediction.npz")
        receipt["prediction_sha256"] = digest(output/"prediction.npz")
    except Exception:
        receipt.update(status="failed", error=traceback.format_exc())
        raise
    finally:
        receipt["elapsed_seconds"] = perf_counter()-started
        write(output/"result.json", receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.input, args.input_sha256, args.output)

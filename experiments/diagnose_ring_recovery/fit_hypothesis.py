"""Fit one prescribed topology to the 24 training receivers of a pinned native TX0 export."""
import argparse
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
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"

import numpy as np

from bem_inverse import FourierCurve, RegionInterface, RegionScene, fit_regions, make_backend
from bem_inverse.errors import TrialSolveCap
from bem_inverse.io import digest, portable, read, write
from bem_inverse.single_view import BAND, EXECUTION, NODES, _native_data, _subset, rasterize_scene
from experiments.reconstruct_single_view.run import RANGE_FIELD, ROOT, read_observation, validate_material_bounds


HYPOTHESES = ("outer_only", "nested")
MATERIAL_BOUNDS = (1., 2.5)
MAX_WORK = 160
MOVES_PER_STAGE = 11  # one band-1 warm-up and one band-2 stage, at most 22 moves in total


def initial_scene(hypothesis, box, background, interval):
    centre = complex(*box.mean(axis=0))
    radius = float(min(box[1]-box[0]))/4
    host = sum(interval)/2
    walls = [RegionInterface("outer", FourierCurve.circle(radius, centre), "host", "exterior")]
    materials = {"background": background, "host": host}
    regions = {"exterior": "background", "host": "host"}
    if hypothesis == "nested":
        walls.append(RegionInterface("inner", FourierCurve.circle(radius/2, centre), "core", "host"))
        materials["core"] = (background+host)/2
        regions["core"] = "core"
    return RegionScene(tuple(walls), regions, materials, exterior="exterior")


def training_replay(scene, train):
    """A separate, training-only endpoint forward. It cannot affect the fitted scene."""
    context, forward = make_backend("nodal_kress", EXECUTION)
    started = perf_counter()
    try:
        field = forward(scene, train, contrast=None, resolution=NODES).prediction
        if field.shape != train.scattered.shape or not np.isfinite(field).all():
            raise ValueError("Invalid endpoint training prediction.")
        pred = field.ravel()
        record = dict(status="completed", real=pred.real, imag=pred.imag,
                      relative_residual=float(np.linalg.norm(field-train.scattered)/np.linalg.norm(train.scattered)))
    except Exception:
        record = dict(status="failed", error=traceback.format_exc())
    finally:
        context.close()
    return dict(**record, wall_seconds=perf_counter()-started, **context.counters.snapshot())


def run(input_path, expected_sha256, hypothesis, output):
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    trajectory = output/"trajectory"
    receipt = dict(hypothesis=hypothesis, input_file=input_path.name, expected_input_sha256=expected_sha256,
                   solver="nodal_kress", geometry_update="slider", status="failed")
    try:
        if hypothesis not in HYPOTHESES:
            raise ValueError(f"Unknown hypothesis {hypothesis!r}.")
        data = input_path.read_bytes()
        receipt["input_sha256"] = sha256(data).hexdigest()
        if receipt["input_sha256"] != expected_sha256.lower():
            raise ValueError("Observation does not match its frozen SHA-256.")
        with np.load(BytesIO(data), allow_pickle=False) as archive:
            case, native, box, background, x, y = read_observation(archive)
            interval = validate_material_bounds(archive[RANGE_FIELD], background)
        if interval != MATERIAL_BOUNDS or background != 1.:
            raise ValueError("Expected native material bounds [1, 2.5] and background 1.")
        rows = np.flatnonzero(np.arange(native.scattered.size) % 4 != 3)
        train = _subset(native, *_native_data(native), rows)
        initial = initial_scene(hypothesis, box, background, interval)
        free = tuple(key for key in initial.materials if key != initial.regions[initial.exterior])
        settings = dict(update_modes=BAND, resolution=NODES, material_bounds=interval, free_materials=free,
                        free_interfaces=tuple(i.id for i in initial.interfaces), max_work=MAX_WORK,
                        max_iterations=MOVES_PER_STAGE, max_seconds=None, length_unit_m=1., origin_m=0j, bounds_m=box)
        receipt.update(case_id=case, training_rows=rows, initial_scene=initial.to_record(), settings=settings,
                       max_total_accepted_moves=2*MOVES_PER_STAGE, cpu_threads=1, fit_work=None,
                       source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
        recipe = dict(initial=initial.to_record(), training_rows=rows, settings=settings, cpu_threads=1)
        receipt["settings_sha256"] = sha256(json.dumps(portable(recipe), sort_keys=True).encode()).hexdigest()
        try:
            fit = fit_regions(initial=initial, observations=(train,), execution=EXECUTION, output=trajectory, **settings)
        except Exception:
            # fit_regions saves each accepted scene before rebuilding its tangent.
            receipt.update(stop_reason="fit_exception", fit_error=traceback.format_exc())
            accepted = read(trajectory/"accepted.json") if (trajectory/"accepted.json").is_file() else []
            moves = [row for row in accepted if row["status"] == "accepted"]
            if not moves:
                raise
            scene = RegionScene.from_record(moves[-1]["scene"])
            receipt.update(endpoint_kind="last_accepted", last_accepted_work=moves[-1]["work"])
        else:
            scene = fit.scene
            moves = [row for row in fit.accepted if row["status"] == "accepted"]
            receipt.update(stop_reason=fit.stop_reason, detail=fit.detail, fit_work=fit.work,
                           geometry_refusals=sum(row["status"] == "rejected" and row["residual_status"] == "not_evaluated"
                                                 for row in fit.trials),
                           trial_evidence="trajectory/result.json", stages=fit.stages,
                           endpoint_kind="last_accepted" if moves else "returned_start")
            if fit.stop_reason == "completed":
                receipt["status"] = "completed"
            elif fit.stop_reason == TrialSolveCap.code:
                receipt["status"] = "budget_stopped"
        receipt.update(accepted_moves=len(moves), scene=scene.to_record(),
                       endpoint_at_material_bound={key: scene.materials[key] in interval for key in free})
        image = rasterize_scene(scene, x, y, background)
        work = receipt["fit_work"] or receipt["last_accepted_work"]
        metadata = dict(input_sha256=receipt["input_sha256"], stop_reason=receipt["stop_reason"],
                        settings_sha256=receipt["settings_sha256"], endpoint_kind=receipt["endpoint_kind"],
                        work=work["work_units"], work_is_lower_bound=receipt["fit_work"] is None,
                        cpu_threads=1, gpu=False, peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
                        notes="Fit ledger only. The separate endpoint training replay is recorded in result.json.")
        temporary = output/"prediction.tmp.npz"
        np.savez_compressed(temporary, schema="singletx-reconstruction/1", method="fit_regions_"+hypothesis,
                            method_commit=receipt["source_commit"], case_id=case, relative_permittivity=image,
                            wall_seconds=perf_counter()-started, receipts_json=json.dumps(metadata, allow_nan=False))
        temporary.replace(output/"prediction.npz")
        receipt["prediction_sha256"] = digest(output/"prediction.npz")
        receipt["training_replay"] = training_replay(scene, train)
    except Exception:
        receipt.update(status="failed", error=traceback.format_exc())
        raise
    finally:
        receipt["elapsed_seconds"] = perf_counter()-started
        write(output/"result.json", receipt)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--hypothesis", required=True, choices=HYPOTHESES)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run(args.input, args.input_sha256, args.hypothesis, args.output)
    raise SystemExit(int(result["status"] == "failed" or result["training_replay"]["status"] == "failed"))

"""Reconstruct one observation-only export on its native pixel grid."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from numbers import Real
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

from bem_inverse import Observation, PointSourceAcquisition, RegionScene
from bem_inverse.io import write
from bem_inverse.single_view import rasterize_scene, reconstruct_single_view


ROOT = Path(__file__).resolve().parents[2]
BOUNDED_ARMS = ("bounded_raw", "feasible_point", "feasible_disk")
ARMS = ("one", "raw", "projected", *BOUNDED_ARMS)
RANGE_FIELD = "dataset_relative_permittivity_range"
INPUT_KEYS = {
    "schema", "case_id", "scattered", "sources_m", "receivers_m",
    "frequency_hz", "wavenumber_per_m", "incident_strength", "sampling_box_m",
    "background_relative_permittivity", "noise", "grid_x_m", "grid_y_m", "grid_axis_order",
    "dataset", "release_sha256", "transmitter_index", "time_convention", "incident_convention",
    RANGE_FIELD, "wave_speed_m_per_s",
}
GRID_ORDER = ("relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); "
              "grid_x_m ascends, grid_y_m descends")
INCIDENT = "incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)"
METHOD_MODULES = (
    "experiments/reconstruct_single_view/run.py", "solvers/bem_inverse/single_view.py",
    "solvers/bem_inverse/inclusion_score.py", "solvers/bem_inverse/inclusion_geometry.py",
    "solvers/bem_inverse/region_fit.py",
)


def method_modules(arm):
    if arm in BOUNDED_ARMS:
        return (*METHOD_MODULES, "solvers/bem_inverse/bounded_inclusion.py", "solvers/bem_inverse/region_update.py")
    return METHOD_MODULES


def validate_material_bounds(bounds, background):
    if (np.shape(bounds) != (2,) or any(isinstance(v, bool) or not isinstance(v, Real)
                                        for v in (*bounds, background))):
        raise ValueError("Expected two real material bounds and a real background.")
    low, high = map(float, bounds)
    if not (0 < low < high < np.inf and low <= background <= high):
        raise ValueError("Expected finite positive ordered material bounds containing the homogeneous background.")
    return low, high


def numeric(archive, name, *, complex_values=False):
    array = archive[name]
    allowed = "fiuc" if complex_values else "fiu"
    if array.dtype.kind not in allowed or not np.isfinite(array).all():
        raise ValueError(f"{name} must contain finite numeric values.")
    return array


def label(archive, name):
    value = archive[name]
    if value.shape != () or value.dtype.kind not in "US":
        raise ValueError(f"{name} must be scalar text.")
    text = value.item()
    return text.decode("utf8") if isinstance(text, bytes) else text


def scalar(archive, name, *, complex_values=False):
    value = numeric(archive, name, complex_values=complex_values)
    if value.shape != ():
        raise ValueError(f"{name} must be a scalar.")
    return value.item()


def read_observation(archive):
    keys = set(archive.files)
    if keys != INPUT_KEYS or len(keys) != len(archive.files):
        raise ValueError(f"Unexpected observation schema. Missing {sorted(INPUT_KEYS - keys)}, "
                         f"extra {sorted(keys - INPUT_KEYS)}.")
    if label(archive, "schema") != "singletx-observation/1":
        raise ValueError("Unsupported observation schema.")
    if (label(archive, "time_convention") != "exp(-i w t)"
            or label(archive, "incident_convention") != INCIDENT):
        raise ValueError("Unexpected time or point-source convention.")
    if label(archive, "grid_axis_order") != GRID_ORDER:
        raise ValueError("Unexpected output grid axis convention.")
    if scalar(archive, "transmitter_index") != 0:
        raise ValueError("Expected the released native transmitter 0.")
    case_id = label(archive, "case_id")
    if not case_id.strip():
        raise ValueError("Expected a nonempty case_id.")
    sources = numeric(archive, "sources_m")
    receivers = numeric(archive, "receivers_m")
    values = numeric(archive, "scattered", complex_values=True)
    if (sources.shape != (1, 2) or receivers.shape != (32, 2)
            or values.shape != (len(receivers),) or values.dtype.kind != "c"):
        raise ValueError("Expected one transmitter, 32 receiver positions and 32 native complex values.")
    strength = scalar(archive, "incident_strength", complex_values=True)
    if not abs(strength):
        raise ValueError("Expected a nonzero incident line-source strength.")
    acq = PointSourceAcquisition(sources, receivers, paired=False, strength=strength,
                                 allow_coincident_scattered=True)
    obs = Observation(scalar(archive, "wavenumber_per_m"), acq, values[None, :],
                      scalar(archive, "frequency_hz"))

    background = scalar(archive, "background_relative_permittivity")
    bounds = numeric(archive, "sampling_box_m")
    if background <= 0 or bounds.shape != (2, 2) or np.any(bounds[1] <= bounds[0]):
        raise ValueError("Expected a positive background and ordered (xmin,ymin), (xmax,ymax) bounds.")
    axes = [numeric(archive, name) for name in ("grid_x_m", "grid_y_m")]
    for axis, sign, low, high in zip(axes, (1, -1), bounds[0], bounds[1]):
        if (axis.shape != (64,) or not np.all(sign * np.diff(axis.astype(float)) > 0)
                or axis.min() < low or axis.max() > high):
            raise ValueError("Expected ascending x and descending y within the sampling box.")
    x_grid, y_grid = np.meshgrid(*axes, indexing="xy")
    return case_id, obs, bounds, background, x_grid, y_grid


def run(input_path, output, arm, *, budget_endpoint="completed_only"):
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    receipt = dict(arm=arm, budget_endpoint=budget_endpoint, input_file=input_path.name, case_id=input_path.stem)
    try:
        receipt["source_commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        content = input_path.read_bytes()
        receipt["input_sha256"] = sha256(content).hexdigest()
        bounded = arm in BOUNDED_ARMS
        if bounded and budget_endpoint != "last_accepted":
            raise ValueError(f"{arm} requires last_accepted.")
        solver_options = {}
        material_settings = {}
        with np.load(BytesIO(content), allow_pickle=False) as archive:
            case_id, obs, bounds, background, x_grid, y_grid = read_observation(archive)
            if bounded:
                material_bounds = validate_material_bounds(archive[RANGE_FIELD], background)
                solver_options["material_bounds"] = material_bounds
                material_settings.update(material_bounds=material_bounds, background=background)
        settings = dict(arm=arm, budget_endpoint=budget_endpoint, **material_settings,
                        source_sha256={name: sha256((ROOT / name).read_bytes()).hexdigest()
                                       for name in method_modules(arm)})
        receipt["settings"] = settings
        receipt["settings_sha256"] = sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
        receipt.update(case_id=case_id, frequency_hz=obs.frequency_hz, wavenumber_per_m=obs.wavenumber,
                       n_receivers=len(obs.acquisition.receivers), bounds_m=bounds,
                       prediction_shape=x_grid.shape)
        result = reconstruct_single_view(obs, bounds_m=bounds, background=background, arm=arm,
                                         budget_endpoint=budget_endpoint, output=output / "trajectory", **solver_options)
        receipt.update(result)
        scene = None if result["scene"] is None else RegionScene.from_record(result["scene"])
        image = np.asarray(rasterize_scene(scene, x_grid, y_grid, background))
        if (image.shape != x_grid.shape or image.dtype.kind not in "fiu"
                or not np.all(np.isfinite(image) & (image > 0))):
            raise ValueError("Reconstruction must return a positive finite permittivity at every pixel.")
        temporary = output / "prediction.tmp.npz"
        method = f"single_view_{arm}"
        if budget_endpoint == "last_accepted":
            method += "_last_accepted"
        receipt.update(method=method, wall_seconds=perf_counter()-started)
        notes = (f"Budget endpoint policy is {budget_endpoint}. Work counts charged nonlinear fit units. "
                 "Wall time includes maps and rasterization.")
        if result.get("work_is_lower_bound"):
            notes += " A failed fit makes the charged-unit total a lower bound."
        metadata = dict(input_sha256=receipt["input_sha256"], settings_sha256=receipt["settings_sha256"],
                        budget_endpoint=budget_endpoint, **material_settings,
                        stop_reason=result["status"], work=result["work_units"], cpu_threads=1,
                        gpu=False, peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
                        notes=notes)
        receipt["reconstruction_receipts"] = metadata
        np.savez_compressed(temporary, schema="singletx-reconstruction/1", case_id=case_id,
                            relative_permittivity=image, wall_seconds=receipt["wall_seconds"],
                            method=receipt["method"], method_commit=receipt["source_commit"],
                            receipts_json=json.dumps(metadata, allow_nan=False))
        temporary.replace(output / "prediction.npz")
    except Exception:
        receipt.update(status="failed", error=traceback.format_exc())
        raise
    finally:
        receipt["elapsed_seconds"] = perf_counter() - started
        write(output / "result.json", receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--arm", choices=ARMS, required=True)
    parser.add_argument("--budget-endpoint", choices=("completed_only", "last_accepted"), default="completed_only")
    args = parser.parse_args()
    run(args.input, args.output, args.arm, budget_endpoint=args.budget_endpoint)


if __name__ == "__main__":
    main()

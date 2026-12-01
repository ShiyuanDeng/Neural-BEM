"""Run the released April SingleTX model on one frozen development observation."""
import argparse
import ast
import hashlib
import importlib.util
import io
import json
import os
import platform
import resource
import subprocess
import sys
from pathlib import Path
from time import perf_counter

STARTED = perf_counter()
sys.dont_write_bytecode = True
for pool in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[pool] = "1"

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
METHOD = "singletx_april_cylinder_noise05_tx0"
SETTINGS = Path(__file__).with_name("april_settings.json")
BASE = ROOT / "results/multiple_interfaces"
INPUTS = BASE / "2026-12-01_reconstruct_single_view/inputs"
OUTPUTS = BASE / "2026-12-01_single_view_development_baselines/april"
CONDITIONS = {"development": 0.0, "development_noise05": 0.05}
CASE_IDS = tuple(f"c{n:04d}" for n in (2, 3, 8, 81, 353, 448, 542, 543, 864, 887, 1008, 691, 471, 859, 925, 923))
N = 64


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_bytes(path, expected):
    content = path.read_bytes()
    if sha(content) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return content


def release_functions(source, names, namespace):
    """Load exactly the pinned, self-contained release routines, skipping dataset/plotting imports."""
    tree = ast.parse(source.read_bytes())
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in nodes} != set(names):
        raise ValueError(f"Missing release function in {source}")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"), namespace)


def load_model(settings):
    release = Path(settings["release_directory"])
    for name, expected in settings["source_sha256"].items():
        checked_bytes(release / name, expected)
    spec = importlib.util.spec_from_file_location("april_release_model", release / "model.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model_conf = settings["model"]
    advanced = settings["advanced"]
    channels = 2 * 32 + 4 * advanced["dimesions"]
    model = module.NeRF(model_conf["D"], model_conf["W"], channels, 2, model_conf["skips"], settings)
    state = torch.load(release / settings["checkpoint"], map_location="cpu", weights_only=True)
    model.load_state_dict(state, strict=True)
    model.eval()
    funcs = {"torch": torch}
    release_functions(release / "util.py", {"get_coords_and_pixels", "position_encoding", "get_images"}, funcs)
    release_functions(release / "main.py", {"current2dielectric"}, funcs)
    return model, funcs


def read_observation(settings, condition, case):
    path = INPUTS / condition / f"{case}.npz"
    manifest = json.loads(checked_bytes(INPUTS / f"{condition}_manifest.json", settings["input_manifest_sha256"][condition]))
    if set(manifest["cases"]) != set(CASE_IDS) or case not in CASE_IDS:
        raise ValueError("Observation is outside the locked development set")
    expected = manifest["cases"][case]["sha256"]
    with np.load(io.BytesIO(checked_bytes(path, expected)), allow_pickle=False) as obs:
        if (str(obs["case_id"]) != case or str(obs["schema"]) != "singletx-observation/1"
                or int(obs["transmitter_index"]) != 0 or obs["sources_m"].shape != (1, 2)
                or not np.array_equal(obs["sources_m"][0], [3., 0.])
                or json.loads(str(obs["noise"]))["level"] != CONDITIONS[condition]):
            raise ValueError("Unexpected observation identity, source or noise condition")
        field = obs["scattered"]
        if field.shape != (32,) or not np.iscomplexobj(field) or not np.isfinite(field).all():
            raise ValueError("Expected 32 finite complex receiver values for transmitter zero")
        x, y = obs["grid_x_m"], obs["grid_y_m"]
        k, c = float(obs["wavenumber_per_m"]), float(obs["wave_speed_m_per_s"])
        if (not np.allclose(x, np.linspace(-1, 1, N)) or not np.allclose(y, np.linspace(1, -1, N))
                or not np.isclose(k, 2*np.pi / 0.75) or c != 3e8):
            raise ValueError("Unexpected grid or frequency")
    return field, np.meshgrid(x, y), k*c, ((x[-1]-x[0]) / (N-1))**2, expected


def load_operators(settings):
    """Expand the verified unscaled Green kernel in the release's column-major pixel order."""
    data = checked_bytes(ROOT / settings["operator_asset"], settings["operator_asset_sha256"])
    with np.load(io.BytesIO(data), allow_pickle=False) as ops:
        if set(ops.files) != {"phi_offset", "E_inc_tx0"}:
            raise ValueError("The static asset must contain exactly the kernel and TX0 incident field")
        kernel = np.asarray(ops["phi_offset"], dtype=np.complex64)
        incident = np.asarray(ops["E_inc_tx0"], dtype=np.complex64)
    if kernel.shape != (2*N-1, 2*N-1) or incident.shape != (N*N,):
        raise ValueError("Unexpected static operator shape")
    if not np.isfinite(kernel).all() or not np.isfinite(incident).all():
        raise ValueError("Nonfinite static operator")
    # i = N * x_column + y_row. One target column per block keeps scratch memory bounded.
    columns, rows = np.divmod(np.arange(N*N), N)
    delta_y = N - 1 + np.arange(N)[:, None] - rows
    phi = np.empty((N*N, N*N), dtype=np.complex64)
    for column in range(N):
        phi[column*N:(column+1)*N] = kernel[N - 1 + column - columns, delta_y]
    return torch.from_numpy(incident[:, None]), torch.from_numpy(phi)


def predict(model, funcs, settings, observation, incident, phi):
    field, grid, omega, area, _ = observation
    receivers = torch.tensor(np.r_[field.real, field.imag], dtype=torch.float32)[None, :]
    x, y = (torch.tensor(axis, dtype=torch.float32) for axis in grid)
    cfg = settings["advanced"]
    # The release helper constructs labels too. Zeros set their shape; the network sees only features.
    features, _ = funcs["get_coords_and_pixels"](receivers, torch.zeros(1, 2*N*N), x, y, N,
                                                  cfg["pos_encoding"], cfg["dimesions"])
    with torch.inference_mode():
        current = funcs["get_images"](model(features), N)
        epsilon = funcs["current2dielectric"](current, N, incident, phi, omega, settings["eps_0"], area,
                                               cfg["limit_output_range"], cfg["output_upper_limit"],
                                               cfg["output_lower_limit"])
    image = epsilon.reshape(N, N).T.contiguous().numpy()
    if not np.isfinite(current.numpy()).all() or not np.isfinite(image).all():
        raise FloatingPointError("The release returned a non-finite current or permittivity")
    return image


def run_case(condition, case):
    out = OUTPUTS / condition
    out.mkdir(parents=True, exist_ok=True)
    prediction = out / f"{case}.npz"
    receipt_path = out / f"{case}.json"
    if prediction.exists() or receipt_path.exists():
        raise FileExistsError(f"An April result already exists for {condition} {case}")
    settings_bytes = SETTINGS.read_bytes()
    settings = json.loads(settings_bytes)
    if np.__version__ != settings["numpy"] or torch.__version__ != settings["torch"]:
        raise RuntimeError("The inference environment differs from the pinned versions")
    torch.set_num_threads(settings["cpu_threads"])
    torch.set_num_interop_threads(1)
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", __file__, str(SETTINGS)], cwd=ROOT)
    if dirty:
        raise RuntimeError("Commit the April adapter and settings before inference")
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", __file__, str(SETTINGS)],
                                     cwd=ROOT, text=True).strip()
    start = perf_counter()
    model, funcs = load_model(settings)
    incident, phi = load_operators(settings)
    setup_time = perf_counter() - start
    reading = perf_counter()
    observation = read_observation(settings, condition, case)
    forward = perf_counter()
    image = predict(model, funcs, settings, observation, incident, phi)
    done = perf_counter()
    receipt = {
        "input_sha256": observation[-1], "settings_sha256": sha(settings_bytes),
        "runner_sha256": sha(Path(__file__).read_bytes()), "method_commit": commit,
        "checkpoint_sha256": settings["source_sha256"][settings["checkpoint"]],
        "operator_asset_sha256": settings["operator_asset_sha256"],
        "stop_reason": "complete", "work": {"network_passes": 1, "pixels": N*N, "phi_matvecs": 1},
        "cpu_threads": torch.get_num_threads(), "gpu": None,
        "peak_memory_gib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
        "device": "cpu", "python": platform.python_version(), "numpy": np.__version__,
        "torch": torch.__version__, "cpu_model": next((line.split(":", 1)[1].strip() for line in
            Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), platform.machine()),
        "setup_seconds": setup_time, "observation_to_image_seconds": done - reading,
        "model_and_conversion_seconds": done - forward,
        "process_start_to_image_seconds": done - STARTED,
        "notes": "Fresh process per case. wall_seconds includes model and operator setup, input and prediction. CPU peak RSS includes imported runtime. File serialization and Git publication are outside wall_seconds.",
    }
    with prediction.open("xb") as handle:
        np.savez_compressed(handle, schema="singletx-reconstruction/1", case_id=case, method=METHOD,
                            method_commit=commit, relative_permittivity=image, wall_seconds=done-start,
                            receipts_json=json.dumps(receipt, sort_keys=True, allow_nan=False))
    with np.load(prediction, allow_pickle=False) as saved:
        if str(saved["case_id"]) != case or not np.array_equal(saved["relative_permittivity"], image):
            raise ValueError("Saved reconstruction differs from the computed map")
    receipt.update(case_id=case, condition=condition, wall_seconds=done-start,
                   map_sha256=sha(image.tobytes()), output_sha256=sha(prediction.read_bytes()))
    receipt_path.write_text(json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(f"{condition} {case} {receipt['output_sha256']} {done-start:.4f} s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("condition", choices=CONDITIONS)
    parser.add_argument("case", choices=CASE_IDS)
    args = parser.parse_args()
    run_case(args.condition, args.case)

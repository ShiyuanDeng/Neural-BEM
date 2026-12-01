"""Supply one authentic April TX0 image or verify its frozen cache for a boundary correction."""
import argparse
import hashlib
import io
import json
import os
import platform
import resource
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path
from time import perf_counter

STARTED = perf_counter()
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OLD = ROOT / "results/multiple_interfaces/2026-12-01_single_view_development_baselines/april"
CORE = HERE / "april_run.py"
SETTINGS = HERE / "april_settings.json"
CORE_SHA = "ae2de10ced0ee82b0b2ea8561f20a76eb70541af34835648f36a3f238993e0f4"
SETTINGS_SHA = "f033f6f4b1f58b282d3e780f63bbfe41430934b8bf226d786389d605d2f8ae32"
CORE_COMMIT = "10f91d7f1efd15688b1bd0bba6ce7fb780125a4e"
METHOD = "singletx_april_cylinder_noise05_tx0"
ORIGINAL = {
    "development": "7ae7d1005e337e2a1a2f411849488a36ae9f07c1497af74ae2ee47de9a6dbbeb",
    "development_noise05": "2b910df106dd7f866ad00d3b91be13a3498c077daba997368473e8bdcfb9787f",
}
INPUT_KEYS = set("""schema case_id dataset release_sha256 transmitter_index scattered sources_m receivers_m
wavenumber_per_m frequency_hz wave_speed_m_per_s incident_strength incident_convention time_convention
background_relative_permittivity sampling_box_m grid_x_m grid_y_m grid_axis_order
dataset_relative_permittivity_range noise""".split())
OUTPUT_KEYS = set("schema case_id method method_commit relative_permittivity wall_seconds receipts_json".split())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, expected):
    data = Path(path).read_bytes()
    if sha(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data


def settings():
    return json.loads(checked(SETTINGS, SETTINGS_SHA))


@lru_cache(maxsize=1)
def wrapper_pin():
    path = Path(__file__).resolve()
    rel = str(path.relative_to(ROOT))
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", rel], cwd=ROOT, text=True).strip()
    if not commit:
        raise ValueError("April wrapper needs a committed source")
    pinned = subprocess.check_output(["git", "show", f"{commit}:{rel}"], cwd=ROOT)
    return {"wrapper_commit": commit, "wrapper_sha256": sha(checked(path, sha(pinned)))}


def core_pins(conf):
    return {"method_commit": CORE_COMMIT, "runner_sha256": CORE_SHA, "settings_sha256": SETTINGS_SHA,
            "checkpoint_sha256": conf["source_sha256"][conf["checkpoint"]],
            "operator_asset_sha256": conf["operator_asset_sha256"]}


def load_operator_asset():
    """Return the unscaled 127² offset kernel and 4096-vector TX0 incident field, without Torch."""
    conf = settings()
    payload = checked(ROOT / conf["operator_asset"], conf["operator_asset_sha256"])
    with np.load(io.BytesIO(payload), allow_pickle=False) as data:
        if set(data.files) != {"phi_offset", "E_inc_tx0"}:
            raise ValueError("Unexpected static geometry contents")
        kernel, incident = data["phi_offset"], data["E_inc_tx0"]
    if (kernel.shape != (127, 127) or incident.shape != (4096,)
            or kernel.dtype != np.complex128 or incident.dtype != np.complex128):
        raise ValueError("Unexpected native offset kernel or incident vector")
    return kernel, incident


def observation(path, digest):
    with np.load(io.BytesIO(checked(path, digest)), allow_pickle=False) as data:
        if set(data.files) != INPUT_KEYS or len(data.files) != len(INPUT_KEYS):
            raise ValueError("Expected exactly the singletx-observation/1 fields")
        case = str(data["case_id"])
        level = float(json.loads(str(data["noise"]))["level"])
        if (str(data["schema"]) != "singletx-observation/1" or not case or int(data["transmitter_index"]) != 0
                or level not in (0., 0.05) or str(data["time_convention"]) != "exp(-i w t)"
                or str(data["incident_convention"]) != "incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)"
                or str(data["grid_axis_order"]) != "relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); grid_x_m ascends, grid_y_m descends"):
            raise ValueError("Unexpected measurement schema, convention, level or transmitter")
        field = data["scattered"]
        if field.shape != (32,) or not np.iscomplexobj(field) or not np.isfinite(field).all():
            raise ValueError("Expected 32 finite complex transmitter-0 observations")
        x, y = data["grid_x_m"], data["grid_y_m"]
        k, c = float(data["wavenumber_per_m"]), float(data["wave_speed_m_per_s"])
        angles = 2*np.pi*np.arange(32)/32
        receivers = 3*np.column_stack([np.cos(angles), np.sin(angles)])
        if (x.shape != (64,) or y.shape != (64,) or not np.allclose(x, np.linspace(-1, 1, 64))
                or not np.allclose(y, np.linspace(1, -1, 64))
                or not np.array_equal(data["sources_m"], [[3., 0.]]) or data["receivers_m"].shape != (32, 2)
                or not np.allclose(data["receivers_m"], receivers, atol=1e-7) or not np.isclose(k, 2*np.pi/.75)
                or not np.isclose(complex(data["incident_strength"]), 1j*k*120*np.pi)
                or c != 3e8 or float(data["frequency_hz"]) != 4e8
                or float(data["background_relative_permittivity"]) != 1.0):
            raise ValueError("Acquisition and April's frozen operators differ")
    return case, level, (field, np.meshgrid(x, y), k*c, ((x[-1]-x[0])/63)**2, digest)


def predict_observation(input_path, *, expected_input_sha256):
    """Run a TX0 prediction. Return the original unclipped-by-activity-09 image and its full cost."""
    enter = perf_counter()
    conf = settings()
    checked(CORE, CORE_SHA)
    wrapper = wrapper_pin()
    from experiments.single_view_development_baselines import april_run as core
    torch = core.torch
    if (torch.__version__ != conf["torch"] or np.__version__ != conf["numpy"]
            or platform.python_version() != "3.9.25"):
        raise ValueError("Use the pinned EMNerf numerical environment")
    torch.set_num_threads(1)
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    start = perf_counter()
    model, funcs = core.load_model(conf)
    incident, phi = core.load_operators(conf)
    ready = perf_counter()
    case, level, obs = observation(input_path, expected_input_sha256)
    forward = perf_counter()
    image = core.predict(model, funcs, conf, obs, incident, phi)
    done = perf_counter()
    receipt = {**core_pins(conf), **wrapper, "case_id": case, "noise_level": level,
               "input_sha256": expected_input_sha256, "map_sha256": sha(image.tobytes()),
               "work": {"network_passes": 1, "pixels": 4096, "phi_matvecs": 1},
               "cpu_threads": torch.get_num_threads(), "gpu": None, "device": "cpu",
               "cpu_model": next((v.split(":", 1)[1].strip() for v in Path("/proc/cpuinfo").read_text().splitlines()
                                  if v.startswith("model name")), platform.machine()),
               "peak_memory_gib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
               "python": platform.python_version(), "torch": torch.__version__, "numpy": np.__version__,
               "wall_seconds": done-start, "setup_seconds": ready-start,
               "observation_to_image_seconds": done-ready, "model_and_conversion_seconds": done-forward,
               "wrapper_startup_seconds": start-enter, "direct_call_seconds": done-enter,
               "process_start_to_image_seconds": done-STARTED, "stop_reason": "complete",
               "notes": "wall_seconds includes loading and hashing the release, building Phi, reading the observation and prediction. Direct-call time also includes wrapper verification and lazy Torch import. For a fresh CLI process process_start_to_image_seconds also includes wrapper module startup. All clocks end at the computed image."}
    return image, receipt


def verified_cache(input_path, prediction_path, *, expected_input_sha256, expected_prediction_sha256):
    """Use a manifest-pinned native map, preserving its real original inference cost."""
    case, level, _ = observation(input_path, expected_input_sha256)
    payload = checked(prediction_path, expected_prediction_sha256)
    with np.load(io.BytesIO(payload), allow_pickle=False) as cache:
        if (set(cache.files) != OUTPUT_KEYS or str(cache["schema"]) != "singletx-reconstruction/1"
                or str(cache["method"]) != METHOD or str(cache["case_id"]) != case
                or str(cache["method_commit"]) != CORE_COMMIT):
            raise ValueError("Cached image has a different schema, case or method")
        image = cache["relative_permittivity"]
        seconds = float(cache["wall_seconds"])
        receipt = json.loads(str(cache["receipts_json"]))
    if (image.shape != (64, 64) or image.dtype != np.float32 or not np.isfinite(image).all()
            or image.min() < np.float32(1.) or image.max() > np.float32(1.6)
            or not np.isfinite(seconds) or seconds <= 0):
        raise ValueError("Invalid frozen April image or time")
    pins = {**core_pins(settings()), "input_sha256": expected_input_sha256, "stop_reason": "complete",
            "cpu_threads": 1, "device": "cpu", "gpu": None, "python": "3.9.25",
            "numpy": "2.0.2", "torch": "2.8.0+cu128",
            "work": {"network_passes": 1, "pixels": 4096, "phi_matvecs": 1}}
    map_sha = sha(image.tobytes())
    if "wrapper_sha256" in receipt:
        pins.update(wrapper_pin(), case_id=case, noise_level=level, map_sha256=map_sha, wall_seconds=seconds)
    else:
        condition = "development_noise05" if level else "development"
        original = json.loads(checked(OLD / condition / "manifest.json", ORIGINAL[condition]))["cases"].get(case, {})
        if (original.get("sha256") != expected_prediction_sha256 or original.get("input_sha256") != expected_input_sha256
                or original.get("map_sha256") != map_sha or original.get("wall_seconds") != seconds):
            raise ValueError("Cache lacks a fresh wrapper pin or a matching activity 07 freeze")
    if any(key not in receipt or receipt[key] != val for key, val in pins.items()):
        raise ValueError("April dependency, receipt or observation mismatch")
    return image, {**receipt, "case_id": case, "noise_level": level, "map_sha256": map_sha,
                   "wall_seconds": seconds, "output_sha256": expected_prediction_sha256}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        raise FileExistsError(args.output)
    image, receipt = predict_observation(args.input, expected_input_sha256=args.input_sha256)
    with tempfile.NamedTemporaryFile(dir=args.output.parent) as tmp:
        np.savez_compressed(tmp, schema="singletx-reconstruction/1", case_id=receipt["case_id"], method=METHOD,
                            method_commit=CORE_COMMIT, relative_permittivity=image, wall_seconds=receipt["wall_seconds"],
                            receipts_json=json.dumps(receipt, sort_keys=True, allow_nan=False))
        tmp.flush()
        os.link(tmp.name, args.output)
    print(json.dumps({"file": str(args.output), "sha256": sha(args.output.read_bytes()),
                      "map_sha256": receipt["map_sha256"], "input_sha256": args.input_sha256,
                      "wall_seconds": receipt["wall_seconds"]}), flush=True)


if __name__ == "__main__":
    main()

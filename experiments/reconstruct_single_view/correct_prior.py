"""Apply one prior-assisted arm or the full suite to one neutral TX0 observation."""
import argparse
from hashlib import sha1
from importlib.metadata import version
from io import BytesIO
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
from time import perf_counter
import traceback

THREAD_VARS = ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS")
if __name__ == "__main__":
    for key in THREAD_VARS:
        os.environ[key] = "1"

import numpy as np
from bem_inverse.io import write
from . import prior_constituents as pc
from . import run as bem

ARMS = ("april", "april_clipped", "bem", "fixed", "selector", "scalar", "regional", "regional_april")
ENVIRONMENT = {"python": "3.9.25", "numpy": "2.0.2", "scipy": "1.13.1", "torch": "2.8.0+cu128"}
LOCAL_FILES = (
    "experiments/reconstruct_single_view/correct_prior.py", "experiments/reconstruct_single_view/prior_constituents.py",
    "experiments/reconstruct_single_view/prior_correction.py", "experiments/reconstruct_single_view/freeze_predictions.py",
    "experiments/single_view_development_baselines/classical_geometry.py",
    "experiments/single_view_development_baselines/april_prior.py",
    "experiments/single_view_development_baselines/april_run.py",
    "experiments/single_view_development_baselines/april_settings.json",
    "2D-MOM-ESI/src/mom_esi/__init__.py", "2D-MOM-ESI/src/mom_esi/io.py", "2D-MOM-ESI/src/mom_esi/solver.py",
    "solvers/bem_inverse/region_scene.py", *bem.method_modules("bounded_raw"),
)


def required(arm):
    if arm in ("april", "april_clipped"):
        return ("april",)
    if arm == "bem":
        return ("bem",)
    return ("april", "bem")


def settings_digest(settings):
    return pc.digest(json.dumps(settings, sort_keys=True, allow_nan=False).encode())


def get_method(commit, math):
    from experiments.single_view_development_baselines import april_prior

    environment = {k: platform.python_version() if k == "python" else version(k) for k in ENVIRONMENT}
    if environment != ENVIRONMENT or any(os.environ.get(k) != "1" for k in THREAD_VARS[:3]):
        raise ValueError("Expected the pinned EMNerf versions and one numerical thread.")
    if set(math.ARMS) != set(ARMS):
        raise ValueError("Numerical module and CLI disagree on the supported arms.")
    tree = subprocess.check_output(["git", "ls-tree", "-r", commit, "--", *LOCAL_FILES], cwd=pc.ROOT, text=True)
    blobs = {line.split("\t")[1]: line.split()[2] for line in tree.splitlines()}
    sources = {}
    for name in LOCAL_FILES:
        content = (pc.ROOT / name).read_bytes()
        git_hash = sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        if blobs.get(name) != git_hash:
            raise ValueError(f"Method source differs from commit {commit}: {name}")
        sources[name] = pc.digest(content)
    pc.check_bem_source()
    april = dict(april_prior.core_pins(april_prior.settings()), **april_prior.wrapper_pin())
    if april["wrapper_sha256"] != "9fe82187332e844b568f7c605478fd0981b342e1f0e45417b973bd7f45f20c81":
        raise ValueError("April adapter differs from the pinned activity 09 release.")
    return dict(source_sha256=sources, material_bounds=[1., 1.5], numerical_settings=math.SETTINGS,
                environment=dict(environment, cpu_threads=1, device="cpu"), constituent_pins=dict(
                    april=april, bem=dict(reference_commit=pc.BEM_REFERENCE, settings_sha256=pc.BEM_SETTINGS)))


def read_input(path, expected):
    content = pc.checked(path, expected)
    with np.load(BytesIO(content), allow_pickle=False) as archive:
        case, _, _, background, _, _ = bem.read_observation(archive)
        limits = bem.validate_material_bounds(archive[bem.RANGE_FIELD], background)
        if limits != (1., 1.5) or background != 1. or Path(case).name != case or case in (".", ".."):
            raise ValueError("Expected the native [1, 1.5] material range, unit background and a case identifier.")
        return case, dict(archive)


def portable_components(components, directory):
    entries = {}
    for name, obj in components.items():
        entries[name] = {key: os.path.relpath(value, directory) if key.endswith("_file") else value
                         for key, value in obj.receipt.items()}
    return entries


def save_prediction(directory, receipt, image, correction, suite):
    arm = receipt["arm"]
    image = np.asarray(image)
    upper = float(np.float32(1.6)) if arm == "april" else 1.5
    if image.shape != (64, 64) or image.dtype.kind != "f" or not np.all((1 <= image) & (image <= upper)):
        raise ValueError(f"Invalid native permittivity image for {arm}.")
    entries = receipt["constituents"]
    seconds = {name + "_seconds": value["wall_seconds"] for name, value in entries.items()}
    correction_seconds = correction["wall_seconds"]
    total = sum(seconds.values()) + correction_seconds
    if not all(np.isfinite(x) and x >= 0 for x in [*seconds.values(), correction_seconds, total]):
        raise ValueError("Invalid component timing.")
    process_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    peak = max(process_peak, *(entry["peak_memory_gib"] for entry in entries.values()))
    work = {name: entries[name]["work"] if name in entries else None for name in ("april", "bem")}
    work["correction"] = correction["work"]
    costs = dict(april_seconds=seconds.get("april_seconds", 0.), bem_seconds=seconds.get("bem_seconds", 0.),
                 correction_seconds=correction_seconds, total_seconds=total, work=work, peak_memory_gib=peak,
                 correction_process_peak_memory_gib=process_peak, cpu_threads=1, device="cpu", gpu=False,
                 memory_scope="suite process high-water mark" if suite else "single-arm process high-water mark")
    meta = dict(input_sha256=receipt["input_sha256"], settings_sha256=receipt["settings_sha256"],
                stop_reason=correction.get("stop_reason", "complete"), work=work, cpu_threads=1, gpu=False,
                peak_memory_gib=peak, notes="Charged standalone constituent and correction costs; work units by method.")
    receipt.update(status="complete", correction=correction, costs=costs, wall_seconds=total,
                   map_sha256=pc.digest(image.tobytes(order="C")), reconstruction_receipts=meta)
    temporary = directory / "prediction.tmp.npz"
    np.savez_compressed(temporary, schema="singletx-reconstruction/1", case_id=receipt["case_id"],
                        relative_permittivity=image, method=receipt["method"], method_commit=receipt["source_commit"],
                        wall_seconds=total, receipts_json=json.dumps(meta, sort_keys=True, allow_nan=False))
    receipt["prediction_sha256"] = pc.digest(temporary.read_bytes())
    write(directory / "result.json", receipt)
    temporary.replace(directory / "prediction.npz")


def run(input_path, output, arm, *, input_sha256=None, april_freeze=None, bem_freeze=None):
    """Each optional freeze is (manifest Path, trusted SHA-256); inputs and outputs are create-once."""
    input_path, output = Path(input_path).resolve(), Path(output).resolve()
    arm = "bem" if arm == "bounded_raw" else arm
    suite = arm == "suite"
    if not suite and arm not in ARMS:
        raise ValueError(f"Unknown correction arm {arm!r}.")
    arms = ARMS if suite else (arm,)
    start = perf_counter()
    output.mkdir(parents=True, exist_ok=False)
    dirs = {a: output / a if suite else output for a in arms}
    if suite:
        for directory in dirs.values():
            directory.mkdir()
    receipts = {a: dict(case_id=input_path.stem, arm=a, method=f"prior_correction_{a}",
                        input_sha256=input_sha256, constituents={}) for a in arms}
    errors = {}
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=pc.ROOT, text=True).strip()
        for receipt in receipts.values():
            receipt["source_commit"] = commit
        input_sha = input_sha256 if input_sha256 is not None else pc.digest(input_path.read_bytes())
        case, obs = read_input(input_path, input_sha)
        for receipt in receipts.values():
            receipt.update(case_id=case, input_sha256=input_sha)
        from . import prior_correction as math
        method = get_method(commit, math)
        for a, receipt in receipts.items():
            settings = dict(method, arm=a)
            receipt.update(settings=settings, settings_sha256=settings_digest(settings))
        components = {}
        failures = {}
        direct_root = output / "_constituents"
        for name in required(arm):
            try:
                if name == "april":
                    components[name] = pc.get_april(input_path, input_sha, case, direct_root, april_freeze)
                else:
                    components[name] = pc.get_bem(input_path, input_sha, case, direct_root, bem_freeze, obs)
            except Exception:
                failures[name] = traceback.format_exc()
        for a in arms:
            receipts[a]["constituents"] = portable_components({n: components[n] for n in required(a)
                                                               if n in components}, dirs[a])
            missing = [failures[n] for n in required(a) if n in failures]
            if missing:
                errors[a] = "\n".join(missing)
        april = components["april"].image if "april" in components else None
        boundary = components.get("bem")
        image = boundary.image if boundary else None
        scene = boundary.receipt["scene"] if boundary else None
        shared = {}
        if suite and not failures:
            try:
                shared = math.correct_suite(obs, april, image, scene_record=scene)
                if set(shared) != set(arms):
                    raise ValueError("Numerical suite omitted a requested arm.")
            except Exception:
                # Preserve the measured failure; do not repeat any nonlinear solves.
                detail = traceback.format_exc()
                errors.update({a: detail for a in ("selector", "scalar", "regional", "regional_april")})
                shared = {}
        for a in arms:
            if a in errors:
                continue
            try:
                result, correction = (shared[a] if a in shared else
                                      math.correct_prior(obs, april, image, a, scene_record=scene))
                if a in ("april", "bem"):
                    original = components[a].image
                    if not np.array_equal(original, result):
                        raise ValueError(f"{a} control differs from its original prediction.")
                    result = original  # Preserve the released map's exact dtype and pixel digest.
                save_prediction(dirs[a], receipts[a], result, correction, suite=suite)
            except Exception:
                errors[a] = traceback.format_exc()
    except Exception:
        detail = traceback.format_exc()
        errors.update({a: detail for a in arms if not (dirs[a] / "prediction.npz").exists()})
    for a, error in errors.items():
        receipts[a].update(status="failed", error=error)
        write(dirs[a] / "result.json", receipts[a])
    if suite:
        write(output / "suite.json", dict(case_id=receipts[arms[0]]["case_id"], arms=list(arms),
                                          failed_arms=list(errors), elapsed_seconds=perf_counter() - start,
                                          process_peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20))
    if errors:
        raise RuntimeError(f"Failed prior-correction arm(s): {', '.join(errors)}. See result.json.\n{next(iter(errors.values()))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", help="Expected SHA-256 of the neutral observation")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--arm", required=True, choices=(*ARMS, "bounded_raw", "suite"))
    for name in ("april", "bem"):
        parser.add_argument(f"--{name}-freeze", type=Path)
        parser.add_argument(f"--{name}-freeze-sha256")
    args = parser.parse_args()
    pins = {}
    for name in ("april", "bem"):
        path, expected = getattr(args, name + "_freeze"), getattr(args, name + "_freeze_sha256")
        if (path is None) != (expected is None):
            parser.error(f"Supply --{name}-freeze and --{name}-freeze-sha256 together.")
        pins[name + "_freeze"] = (path.resolve(), expected) if path else None
    run(args.input, args.output, args.arm, input_sha256=args.input_sha256, **pins)


if __name__ == "__main__":
    main()

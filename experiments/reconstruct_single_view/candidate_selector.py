"""Select among pinned, precomputed native TX0 reconstructions by their full-wave residual."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
from time import perf_counter
from zipfile import BadZipFile

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "solvers"))

import numpy as np
import scipy
from bem_inverse.io import write
from . import correct_prior as prior_cli
from . import prior_correction as physics
from .prior_constituents import APRIL_METHOD, APRIL_SETTINGS, ROOT, checked, digest


ORDER = ("april_clipped", "bim", "october_clipped")
CLIP_RECIPE = "np.clip(np.asarray(raw, dtype=np.float64), 1.0, 1.5), native [y,x], no transpose"
# The 09 April controls have case-run commits and a single frozen settings digest.
METHODS = {
    "april_clipped": {
        APRIL_METHOD: (APRIL_SETTINGS, "10f91d7f1efd15688b1bd0bba6ce7fb780125a4e"),
        "prior_correction_april_clipped": ("63c949c566a64cde757e56cd7c3ffc65127e15231d3369a51e718abe31345821", None),
        "prior_correction_april": ("9dd4e14abf8f82f24803401184addf98541b740977f4236dcf1e3288b64e6563", None),
    },
    "bim": {"eispy2d_bim": ("51411b63d5e01a01a596bfdc0963d457d3d63237ef292ec510bc2c24bc6b7397",
                             "c63cb9255a88331e5ecb4216ac021ae6f6d900cd")},
    "october_clipped": {"singletx_october_2026_cylinder_noise05_N1":
                       ("0a57f5bde738b0dfa1a5763ab64ef398256fcf65b71af22d9899a432a8d8f069",
                        "a37bb61efc6636496dfb58af05a3430938e4ffa0")},
}
REPLAY_SOURCES = {
    "experiments/reconstruct_single_view/prior_correction.py": "18f5b609b93f3c7105ac1a55ff4446bc33dc78b5cd76064378d9baa009cdc17d",
    "experiments/single_view_development_baselines/classical_geometry.py": "8a415aba73242e396bb7207cce34996e00ff261a12ead1661884b3ebff21eb9d",
    "2D-MOM-ESI/src/mom_esi/solver.py": "f2af816e149a07369d5e1a42504c7616ee892ef297a5ba2f944025fa4c81c197",
}


class PoolFailure(ValueError):
    """An invalid comparison. The receipt retains verified costs and attempted work."""
    def __init__(self, receipt):
        super().__init__(receipt["error"])
        self.receipt = receipt


def source_commit():
    path = Path(__file__).resolve().relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(path)], cwd=ROOT, text=True).strip()
    published = subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)
    checked(ROOT / path, digest(published))
    return commit


def load_candidate(name, pin, case, input_sha):
    path, sha = pin
    with np.load(BytesIO(checked(path, sha)), allow_pickle=False) as z:
        keys = {"schema", "case_id", "method", "method_commit", "relative_permittivity", "wall_seconds", "receipts_json"}
        if set(z.files) != keys or len(z.files) != len(keys) or z["schema"].item() != "singletx-reconstruction/1":
            raise ValueError(f"Invalid {name} prediction schema.")
        method, commit = z["method"].item(), z["method_commit"].item()
        if z["case_id"].item() != case or method not in METHODS[name]:
            raise ValueError(f"Wrong case or candidate method for {name}.")
        rec = json.loads(z["receipts_json"].item())
        image, seconds = z["relative_permittivity"], z["wall_seconds"].item()
    settings, required_commit = METHODS[name][method]
    if (not re.fullmatch("[0-9a-f]{40}", commit) or required_commit is not None and commit != required_commit
            or rec["settings_sha256"] != settings or rec["input_sha256"] != input_sha):
        raise ValueError(f"Wrong input, source or settings for {name}.")
    if image.dtype.kind != "f" or image.shape != (64, 64) or not np.all(np.isfinite(image)):
        raise ValueError(f"Invalid {name} permittivity map.")
    if not isinstance(seconds, (float, int)) or isinstance(seconds, bool) or not np.isfinite(seconds) or seconds < 0:
        raise ValueError(f"Invalid {name} endpoint time.")
    native_sha = digest(image.tobytes(order="C"))
    labels = dict(case_id=case, method=method, method_commit=commit, source_commit=commit,
                  map_sha256=native_sha, wall_seconds=seconds)
    if any(key in rec and rec[key] != value for key, value in labels.items()):
        raise ValueError(f"Inconsistent embedded receipt for {name}.")
    if rec.get("status") == "failed" or rec.get("error") or rec.get("stop_reason") in ("failed", "exception"):
        raise ValueError(f"Failed endpoint supplied for {name}.")
    work = rec["work"]
    if work is None:
        raise ValueError(f"Missing {name} endpoint work.")
    peak = rec.get("peak_memory_gib", 0.)
    if not isinstance(peak, (int, float)) or not np.isfinite(peak) or peak < 0:
        raise ValueError(f"Invalid {name} endpoint peak memory.")
    original_dtype = str(image.dtype)
    before = perf_counter()
    image = np.asarray(image, dtype=np.float64)
    if name != "bim":
        image = np.clip(image, 1., 1.5)
    elif np.any((image < 1.) | (image > 1.5)):
        raise ValueError("BIM image is outside its native material bounds.")
    preparation = perf_counter() - before
    return image, dict(file=str(Path(path).resolve()), prediction_sha256=sha, raw_map_sha256=native_sha,
                       raw_dtype=original_dtype, map_sha256=digest(image.tobytes(order="C")),
                       method=method, method_commit=commit, settings_sha256=settings, input_sha256=input_sha,
                       preparation_recipe=CLIP_RECIPE if name != "bim" else "native BIM values as float64",
                       preparation_seconds=preparation, standalone_seconds=seconds + preparation,
                       endpoint_seconds=seconds, endpoint_work=work, endpoint_receipt=rec)


def _evaluate(input_path, expected_input_sha256, april, bim, october):
    start = perf_counter()
    names = ORDER[:2] if october is None else ORDER
    method = "candidate_selector_april_bim" + ("_october" if october is not None else "")
    settings = dict(order=list(names), material_bounds=[1., 1.5], metric="NativeTX0.replay.errors.all",
                    fallback="lowest_successful_or_first_when_all_replays_fail", replay_source_sha256=REPLAY_SOURCES,
                    selector_sha256=digest(Path(__file__).read_bytes()), candidate_methods={n: METHODS[n] for n in names},
                    numpy="2.0.2", scipy="1.13.1", cpu_threads=1)
    rec = dict(method=method, case_id=Path(input_path).stem, input_sha256=expected_input_sha256, candidates={},
               settings=settings, settings_sha256=prior_cli.settings_digest(settings))
    images = {}
    try:
        rec["source_commit"] = source_commit()
        for path, expected in REPLAY_SOURCES.items():
            checked(ROOT / path, expected)
        if ((np.__version__, scipy.__version__) != (settings["numpy"], settings["scipy"])
                or any(os.environ.get(key) != "1" for key in prior_cli.THREAD_VARS[:3])):
            raise ValueError("Use the activity 09 EMNerf environment and one BLAS/OMP thread.")
        case, obs = prior_cli.read_input(input_path, expected_input_sha256)
        rec["case_id"] = case
        invalid = []
        for name, pin in zip(names, (april, bim, october)):
            try:
                images[name], rec["candidates"][name] = load_candidate(name, pin, case, expected_input_sha256)
            except (OSError, ValueError, TypeError, KeyError, EOFError, BadZipFile) as exc:
                rec["candidates"][name] = dict(file=str(pin[0]), prediction_sha256=pin[1], error=str(exc))
                invalid.append(name)
        if invalid:
            raise ValueError("Invalid candidate(s): " + ", ".join(invalid))
        before = perf_counter()
        native = physics.NativeTX0(obs)
        rec["operator_setup_seconds"] = perf_counter() - before
        eligible = {}
        for name in names:
            d = rec["candidates"][name]
            counts = native.work.copy()
            before = perf_counter()
            d["errors"] = None
            try:
                d["errors"] = native.replay(images[name]).errors
                eligible[name] = d["errors"]["all"]
            except physics._SOLVE_ERRORS as exc:
                d["error"] = f"{type(exc).__name__}: {exc}"
            finally:
                d["replay_seconds"] = perf_counter() - before
                d["replay_work"] = {k: v - counts.get(k, 0) for k, v in native.work.items()}
        chosen = min(eligible, key=eligible.get, default=names[0])
        complete = len(eligible) == len(names)
        rec.update(status="complete", chosen=chosen, fallback=None if complete else chosen,
                   stop_reason="lower_replay_or_tie" if complete else "replay_failure",
                   row_errors=rec["candidates"][chosen]["errors"], map_sha256=rec["candidates"][chosen]["map_sha256"])
    except Exception as exc:
        rec.update(status="failed", error=f"{type(exc).__name__}: {exc}", stop_reason="invalid_comparison")
    details = rec["candidates"]
    elapsed = perf_counter() - start
    endpoint_seconds = {n: d["endpoint_seconds"] for n, d in details.items() if "endpoint_seconds" in d}
    replay_work = {}
    for d in details.values():
        for k, count in d.get("replay_work", {}).items():
            replay_work[k] = replay_work.get(k, 0) + count
    total = sum(endpoint_seconds.values()) + elapsed
    peaks = [resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20]
    peaks.extend(d.get("endpoint_receipt", {}).get("peak_memory_gib", 0.) for d in details.values())
    rec.update(wall_seconds=total, peak_memory_gib=max(peaks),
               notes="Endpoint NPZ clocks plus elapsed selection through the decision, including checks, map preparation, "
                     "operator setup and all attempted replays. Peak RSS is the maximum across the selector and endpoints.",
               cpu_threads=1, gpu=False, work=dict(endpoints={n: details[n]["endpoint_work"] for n in endpoint_seconds},
                                                   replay=replay_work),
               costs=dict(endpoint_seconds=endpoint_seconds, selector_seconds=elapsed, total_seconds=total,
                          replay_seconds=sum(d.get("replay_seconds", 0.) for d in details.values())))
    if rec["status"] == "failed":
        raise PoolFailure(rec)
    return images, rec


def select_pool(input_path, *, expected_input_sha256, april, bim, october=None):
    """Return the float64 selected map and receipt. A candidate is (native NPZ path, trusted SHA-256)."""
    images, rec = _evaluate(input_path, expected_input_sha256, april, bim, october)
    return images[rec["chosen"]], rec


def save_map(path, image, receipt):
    temp = path.with_suffix(".tmp.npz")
    np.savez_compressed(temp, schema="singletx-reconstruction/1", method=receipt["method"], case_id=receipt["case_id"],
                        method_commit=receipt["source_commit"], relative_permittivity=image,
                        wall_seconds=receipt["wall_seconds"], receipts_json=json.dumps(receipt, sort_keys=True, allow_nan=False))
    sha = digest(temp.read_bytes())
    temp.replace(path)
    return sha


def october_individual(pool):
    d = pool["candidates"]["october_clipped"]
    settings = dict(raw_method=d["method"], raw_settings_sha256=d["settings_sha256"], recipe=CLIP_RECIPE)
    return dict(method="candidate_selector_october_clipped", case_id=pool["case_id"], source_commit=pool["source_commit"],
                input_sha256=pool["input_sha256"], settings=settings, settings_sha256=prior_cli.settings_digest(settings),
                raw_prediction_sha256=d["prediction_sha256"], raw_map_sha256=d["raw_map_sha256"], map_sha256=d["map_sha256"],
                endpoint_receipt=d["endpoint_receipt"], raw_method_commit=d["method_commit"], stop_reason="clipped_map",
                cpu_threads=1, gpu=False, peak_memory_gib=pool["peak_memory_gib"], memory_scope="pool high-water mark",
                work=dict(endpoint=d["endpoint_work"], clip_pixels=4096), endpoint_seconds=d["endpoint_seconds"],
                preparation_seconds=d["preparation_seconds"], wall_seconds=d["standalone_seconds"],
                notes="Original October clock plus float64 conversion and clipping, before any replay.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--input-sha256", required=True)
    for name in ("april", "bim", "october"):
        p.add_argument("--" + name, nargs=2, metavar=("NPZ", "SHA256"), required=name != "october")
    p.add_argument("--output", required=True, type=Path, help="New directory for result.json and prediction.npz")
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        images, rec = _evaluate(args.input, args.input_sha256, args.april, args.bim, args.october)
    except PoolFailure as exc:
        write(args.output / "result.json", exc.receipt)
        p.exit(1, f"{exc}\n")
    if args.october:
        out = args.output / "october_clipped.npz"
        sha = save_map(out, images["october_clipped"], october_individual(rec))
        rec["clipped_october_file"] = dict(file=out.name, sha256=sha)
    rec["prediction_sha256"] = save_map(args.output / "prediction.npz", images[rec["chosen"]], rec)
    write(args.output / "result.json", rec)


if __name__ == "__main__":
    main()

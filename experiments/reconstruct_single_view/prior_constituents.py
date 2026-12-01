"""Load single-TX constituents from their published method or an explicitly pinned freeze."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from bem_inverse import RegionScene
from . import freeze_predictions, run as bem

ROOT = bem.ROOT
BEM_REFERENCE = "033aedb520d57775bc8550f3871614b8c73eaede"
BEM_SETTINGS = "21324e2d0cc29c51f904947f8d3666720f7aa550225c8fec751db5a25a797428"
BEM_PATHS = (*freeze_predictions.METHOD_PATHS, "solvers/periodic_kress")
APRIL_SETTINGS = "f033f6f4b1f58b282d3e780f63bbfe41430934b8bf226d786389d605d2f8ae32"
APRIL_METHOD = "singletx_april_cylinder_noise05_tx0"
APRIL_MODULE = "experiments.single_view_development_baselines.april_prior"


def digest(content):
    return sha256(content).hexdigest()


def checked(path, expected):
    content = Path(path).read_bytes()
    if digest(content) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return content


def check_bem_source(commit=None):
    # The historical case commits contain other agents' intervening publications.
    revisions = [BEM_REFERENCE] if commit is None else [BEM_REFERENCE, commit]
    if subprocess.run(["git", "diff", "--quiet", *revisions, "--", *BEM_PATHS], cwd=ROOT).returncode:
        raise ValueError("BEM implementation differs from the frozen activity 08 method.")


@dataclass
class Constituent:
    image: np.ndarray
    receipt: dict


def _manifest(pin):
    path, expected = pin
    return json.loads(checked(path, expected)), dict(freeze_file=str(path.resolve()), freeze_sha256=expected)


def get_april(input_path, input_sha, case, direct_root, pin):
    from experiments.single_view_development_baselines import april_prior

    if pin:
        manifest, provenance = _manifest(pin)
        row = manifest["cases"][case]
        if (row["file"] != f"{case}.npz" or manifest["method"] != APRIL_METHOD
                or manifest["settings_sha256"] != APRIL_SETTINGS or row["input_sha256"] != input_sha):
            raise ValueError("April manifest disagrees with the case, input or method.")
        if "settings" in manifest and manifest["settings"] != april_prior.settings():
            raise ValueError("April freeze contains different model settings.")
        prediction = pin[0].parent / row["file"]
        prediction_sha = row["sha256"]
    else:
        provenance = {}
        prediction = direct_root / "april" / "prediction.npz"
        prediction.parent.mkdir(parents=True, exist_ok=False)
        subprocess.run([sys.executable, "-B", "-m", APRIL_MODULE, "--input", str(input_path),
                        "--input-sha256", input_sha, "--output", str(prediction)], cwd=ROOT, check=True)
        prediction_sha = digest(prediction.read_bytes())
    image, receipt = april_prior.verified_cache(input_path, prediction, expected_input_sha256=input_sha,
                                               expected_prediction_sha256=prediction_sha)
    if (receipt["input_sha256"] != input_sha or receipt["settings_sha256"] != APRIL_SETTINGS
            or receipt["output_sha256"] != prediction_sha):
        raise ValueError("April prediction disagrees with its method, observation or frozen bytes.")
    map_sha = digest(image.tobytes(order="C"))
    if pin:
        # Every overlapping original cost, model and asset field is evidence from the freeze.
        for key in row.keys() & receipt.keys():
            if row[key] != receipt[key]:
                raise ValueError(f"April receipt disagrees with its freeze on {key}.")
        if row.get("map_sha256", map_sha) != map_sha:
            raise ValueError("April frozen map digest disagrees with the decoded image.")
        for key in ("wrapper_sha256", "wrapper_commit"):
            if key in manifest and manifest[key] != receipt.get(key):
                raise ValueError(f"April wrapper disagrees with its freeze on {key}.")
    details = dict(receipt, **provenance, prediction_file=str(prediction.resolve()), prediction_sha256=prediction_sha,
                   map_sha256=map_sha, method=APRIL_METHOD, origin="cache" if pin else "direct")
    return Constituent(image, details)


def get_bem(input_path, input_sha, case, direct_root, pin, obs):
    arm = "bounded_raw"
    if pin:
        manifest, provenance = _manifest(pin)
        candidates = [r for r in manifest["endpoints"] if r["case_id"] == case and r["arm"] == arm]
        if (len(candidates) != 1 or case not in manifest["cases"] or arm not in manifest["arms"]
                or manifest["budget_endpoint"] != "last_accepted"):
            raise ValueError("Missing or ambiguous bounded_raw endpoint in the BEM freeze.")
        expected = candidates[0]
        if expected["input_sha256"] != input_sha or not expected["prediction_available"]:
            raise ValueError("BEM freeze has no prediction for this observation.")
        directory = pin[0].parent / manifest["run_root"] / case / arm
    else:
        provenance = {}
        check_bem_source()
        directory = direct_root / arm
        subprocess.run([sys.executable, "-B", "-m", "experiments.reconstruct_single_view.run",
                        "--input", str(input_path), "--output", str(directory),
                        "--arm", arm, "--budget-endpoint", "last_accepted"], cwd=ROOT, check=True)

    endpoint = freeze_predictions._endpoint(directory, case, arm)
    if pin and endpoint != expected:
        raise ValueError("BEM receipt or prediction disagrees with its freeze.")
    if (not endpoint["prediction_available"] or endpoint["input_sha256"] != input_sha
            or endpoint["settings_sha256"] != BEM_SETTINGS):
        raise ValueError("BEM endpoint disagrees with the pinned settings or observation.")
    check_bem_source(endpoint["source_commit"])
    dr = directory / "result.json"
    dp = directory / "prediction.npz"
    result_sha = endpoint["files"][f"{case}/{arm}/result.json"]
    prediction_sha = endpoint["files"][f"{case}/{arm}/prediction.npz"]
    result = json.loads(checked(dr, result_sha))
    with np.load(BytesIO(checked(dp, prediction_sha)), allow_pickle=False) as archive:
        image = archive["relative_permittivity"]
    scene = None if result["scene"] is None else RegionScene.from_record(result["scene"])
    raster = bem.rasterize_scene(scene, obs["grid_x_m"], obs["grid_y_m"], float(obs["background_relative_permittivity"]))
    if not np.array_equal(raster, image):
        raise ValueError("BEM scene does not reproduce its frozen native image.")
    receipt = dict(result["reconstruction_receipts"], **provenance, prediction_file=str(dp.resolve()),
                   prediction_sha256=prediction_sha, map_sha256=digest(image.tobytes(order="C")),
                   result_file=str(dr.resolve()), result_sha256=result_sha, scene=result["scene"],
                   method=result["method"], method_commit=result["source_commit"], settings=result["settings"],
                   reference_commit=BEM_REFERENCE, wall_seconds=result["wall_seconds"], device="cpu",
                   work_is_lower_bound=result["work_is_lower_bound"], origin="cache" if pin else "direct")
    return Constituent(image, receipt)

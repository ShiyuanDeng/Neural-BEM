"""Shared development identities and immutable inputs for activity 07."""
import hashlib
from io import BytesIO
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "results/multiple_interfaces"
OLD = RUNS / "2026-12-01_reconstruct_single_view"
NEW = RUNS / "2026-12-01_single_view_development_baselines"
CLASSICAL = NEW / "classical"
CONDITIONS = ("development", "development_noise05")
CASES = tuple(f"c{i:04d}" for i in (2, 3, 8, 81, 353, 448, 542, 543, 864, 887, 1008, 691, 471, 859, 925, 923))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(path.read_bytes())


def write_json(path, obj):
    with path.open("x") as stream:
        json.dump(obj, stream, indent=2, allow_nan=False)
        stream.write("\n")


def observation(condition, case):
    if condition not in CONDITIONS or case not in CASES:
        raise ValueError("Only the 16 named development inputs may be opened")
    root = OLD / "inputs"
    manifest = json.loads((root / f"{condition}_manifest.json").read_bytes())
    data = (root / condition / f"{case}.npz").read_bytes()
    digest = sha(data)
    if digest != manifest["cases"][case]["sha256"]:
        raise ValueError("Stored input differs from its neutral release receipt")
    with np.load(BytesIO(data), allow_pickle=False) as z:
        keys = ("case_id", "schema", "transmitter_index", "scattered", "grid_x_m", "grid_y_m",
                "sources_m", "receivers_m", "wavenumber_per_m", "frequency_hz", "incident_strength",
                "dataset_relative_permittivity_range", "release_sha256")
        obs = {k:z[k] for k in keys}
    assert str(obs["case_id"]) == case and str(obs["schema"]) == "singletx-observation/1"
    assert obs["transmitter_index"] == 0 and obs["scattered"].shape == (32,)
    assert obs["sources_m"].shape == (1,2) and obs["receivers_m"].shape == (32,2)
    assert np.array_equal(obs["dataset_relative_permittivity_range"], (1,1.5))
    return obs, digest

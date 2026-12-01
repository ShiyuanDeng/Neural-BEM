"""Apply the released October N=1 model to a frozen development cohort."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
from types import SimpleNamespace

import numpy as np
import torch


ROOT = Path(__file__).resolve().parents[2]
CACHE = Path.home() / "neural_bem_external/SingleTX-EISP-release-2026-10"
RESULTS = ROOT / "results/multiple_interfaces"
INPUTS = RESULTS / "2026-12-01_reconstruct_single_view/inputs"
OUTPUT = RESULTS / "2026-12-01_single_view_development_baselines/october"
METHOD = "singletx_october_2026_cylinder_noise05_N1"
MANIFESTS = {
    "development": "6dcc5ddb3f07c911dbe910ab2e137174b82683fa951ca177d031060215414bfb",
    "development_noise05": "1ac69c516859f0038fe04b4214b01b973805892fc22a8b122500d93f8c2cfa54",
}


def verified_bytes(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data


def adapter_commit():
    relative = Path(__file__).resolve().relative_to(ROOT).as_posix()
    git = ["git", "-C", str(ROOT)]
    commit = subprocess.check_output([*git, "log", "-1", "--format=%H", "--", relative], text=True).strip()
    if subprocess.check_output([*git, "show", f"{commit}:{relative}"]) != Path(__file__).read_bytes():
        raise ValueError("Commit the frozen adapter before inference")
    return commit


def load_model():
    receipt = json.loads((OUTPUT / "retrieval.json").read_text())
    code = CACHE / "code"
    for filename, digest in receipt["source_files_sha256"].items():
        verified_bytes(code / filename, digest)
    recipe = code / "config/cylinder_noise05_N1.yaml"
    checkpoint = receipt["checkpoint"]
    weights_path = CACHE / checkpoint["zip_member_and_extracted_path"]
    verified_bytes(weights_path, checkpoint["sha256"])

    # Use the authors' test configuration and prediction code. The stock test
    # loader also requires labels, so construct only the observation features.
    sys.path.insert(0, str(code))
    from config import configuration, parser
    from engine import load_weights, read_checkpoint, set_seed
    from model import NeRF

    args = parser(training=False).parse_args(["--config", str(recipe), "--test-noise", "0"])
    if (code / args.checkpoint).resolve() != weights_path.resolve():
        raise ValueError("The cylinder recipe selected a different checkpoint")
    payload = read_checkpoint(weights_path)
    conf = configuration(args, payload.get("evaluation_config", payload["config"]))
    set_seed(conf.seed)
    model = NeRF(**payload["model_spec"]).eval()
    load_weights(model, payload)
    settings = dict(method=METHOD, adapter_commit=adapter_commit(), release_commit=receipt["source_commit"],
                    config=conf.to_dict(), checkpoint_sha256=checkpoint["sha256"],
                    model_spec=payload["model_spec"], data_signature=payload["data_signature"],
                    device="cpu", dtype="float32", cpu_threads=1, interop_threads=1, batch_size_inference=1)
    return model, conf, settings


def reconstruct(model, conf, settings, data, case):
    from dataset import spatial_flatten
    from engine import Runner
    from model import model_spec

    with np.load(BytesIO(data), allow_pickle=False) as obs:
        if (obs["schema"].item(), obs["case_id"].item(), obs["transmitter_index"].item()) != (
                "singletx-observation/1", case, 0):
            raise ValueError("Unexpected observation identity")
        field = obs["scattered"]
        x, y = obs["grid_x_m"], obs["grid_y_m"]
    if field.shape != (32,) or not np.iscomplexobj(field) or x.shape != (64,) or y.shape != (64,):
        raise ValueError("Expected a 32-receiver complex row and two 64-node grid axes")
    if not (np.all(np.diff(x) > 0) and np.all(np.diff(y) < 0) and np.isfinite(field).all()):
        raise ValueError("Invalid field values or grid axes")
    xx, yy = np.meshgrid(x, y, indexing="xy")
    coords = np.stack([spatial_flatten(xx), spatial_flatten(yy)], axis=1).astype(np.float32)
    features = np.concatenate((field.real, field.imag)).astype(np.float32)
    grid = SimpleNamespace(coords=torch.from_numpy(coords), grid_shape=xx.shape, pixel_count=xx.size,
                           incidence_count=1, components=1, feature_count=features.size)
    signature = dict(dimensions=2, grid_shape=list(xx.shape), receivers=field.size,
                     incidence_count=1, feature_count=features.size, components=1)
    if signature != settings["data_signature"] or model_spec(grid, conf) != settings["model_spec"]:
        raise ValueError("Observation layout differs from the release checkpoint")
    runner = Runner(model, grid, conf, torch.device("cpu"))
    with torch.inference_mode():
        flat = runner.predict(torch.from_numpy(features[None, :])).numpy()
    permittivity = flat.reshape(xx.shape, order="F").copy(order="C")
    if not np.isfinite(permittivity).all():
        raise FloatingPointError("Model produced nonfinite permittivity")
    return permittivity


def main(condition):
    start = time.perf_counter()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    manifest_path = INPUTS / f"{condition}_manifest.json"
    cases = json.loads(verified_bytes(manifest_path, MANIFESTS[condition]))["cases"]
    model, conf, settings = load_model()
    frozen = sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
    folder = OUTPUT / condition
    folder.mkdir()  # One owner per condition. Preserve any earlier attempt.
    manifest = dict(condition=condition, input_manifest_sha256=MANIFESTS[condition], settings=settings,
                    settings_sha256=frozen, python=platform.python_version(), torch=str(torch.__version__),
                    numpy=np.__version__, shared_setup_seconds=time.perf_counter() - start, cases={})
    for case, expected in cases.items():
        before = time.perf_counter()
        try:
            data = verified_bytes(INPUTS / condition / f"{case}.npz", expected["sha256"])
            image = reconstruct(model, conf, settings, data, case)
            seconds = time.perf_counter() - before
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
            receipt = dict(input_sha256=expected["sha256"], settings_sha256=frozen, stop_reason="completed",
                           work={"forward_passes": 1, "pixel_queries": image.size}, cpu_threads=1,
                           gpu=None, peak_memory_gib=peak, checkpoint_sha256=settings["checkpoint_sha256"],
                           notes="CPU process high-water RSS through this case. Elapsed time includes input read, "
                                 "hash check, feature construction and prediction. Shared setup is timed separately.")
            buffer = BytesIO()
            np.savez_compressed(buffer, schema="singletx-reconstruction/1", case_id=case, method=METHOD,
                                method_commit=settings["adapter_commit"], wall_seconds=seconds,
                                relative_permittivity=image, receipts_json=json.dumps(receipt, allow_nan=False))
            encoded = buffer.getvalue()
            output = folder / f"{case}.npz"
            temporary = output.with_suffix(".tmp")
            temporary.write_bytes(encoded)
            temporary.replace(output)
            entry = dict(file=output.name, sha256=sha256(encoded).hexdigest(),
                         map_sha256=sha256(image.tobytes()).hexdigest(), wall_seconds=seconds, **receipt)
        except Exception as exc:
            entry = dict(input_sha256=expected["sha256"], settings_sha256=frozen, stop_reason="failed",
                         error=f"{type(exc).__name__}: {exc}", wall_seconds=time.perf_counter() - before)
        manifest["cases"][case] = entry
        print(case, entry["stop_reason"], flush=True)
        temp_manifest = folder / "manifest.tmp"
        temp_manifest.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        temp_manifest.replace(folder / "manifest.json")
    return int(any(entry["stop_reason"] == "failed" for entry in manifest["cases"].values()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("condition", choices=MANIFESTS)
    sys.exit(main(cli.parse_args().condition))

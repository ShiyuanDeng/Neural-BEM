"""Package native April, clipped April, bounded_raw and the frozen direct selector for one TX0 input."""
import argparse
import json
import os
from pathlib import Path
import sys
from time import perf_counter
import traceback

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"
    solvers = str(Path(__file__).resolve().parents[2] / "solvers")
    sys.path.insert(0, solvers)
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, (solvers, os.environ.get("PYTHONPATH"))))

import numpy as np
from bem_inverse.io import write
from . import local_prior as local


SELECTOR_REFERENCE = "c962b9853ca805cbfd1977a5118b597e4212c69e"
SELECTOR_SETTINGS = "ffcb9b732d717531a5bbcb0f3dfb8e8c24126ed6b455e504ae4979808ae53f1f"
PRIOR_SELECTOR_SETTINGS = "41f9e7b15481d2c8a8433294489072b73ec75f5ba9c9c48744be67a43ca13bf1"
ENDPOINTS = {
    "april": ("april", local.pc.APRIL_METHOD, local.pc.APRIL_SETTINGS),
    "april_clipped": ("prior09/april_clipped", "prior_correction_april_clipped",
                      "63c949c566a64cde757e56cd7c3ffc65127e15231d3369a51e718abe31345821"),
    "bounded_raw": ("bounded_raw", "single_view_bounded_raw_last_accepted", local.pc.BEM_SETTINGS),
    "selector": ("selector", "local_prior_selector", SELECTOR_SETTINGS),
}


def save_april(directory, prior, pins):
    # The 09 raw arm promotes the model's float32 values exactly to float64.
    image = np.ascontiguousarray(prior.image, dtype=np.float32)
    receipt = prior.receipt["constituents"]["april"].copy()
    receipt.pop("origin")
    if (local.pc.digest(image.tobytes()) != receipt["map_sha256"]
            or receipt["observation_adapter_sha256"] != pins["wrapper_sha256"]):
        raise ValueError("Raw April bytes or observation adapter differ from the direct inference receipt.")
    # The native cache reader checks the observation adapter by both commit and digest.
    # Keep portable_runner_sha256 to identify the actual direct caller.
    receipt.update(wrapper_commit=pins["wrapper_commit"], wrapper_sha256=pins["wrapper_sha256"])
    directory.mkdir()
    temporary = directory / "prediction.tmp.npz"
    np.savez_compressed(temporary, schema="singletx-reconstruction/1", case_id=receipt["case_id"],
                        method=receipt["method"], method_commit=receipt["method_commit"],
                        relative_permittivity=image, wall_seconds=receipt["wall_seconds"],
                        receipts_json=json.dumps(receipt, sort_keys=True, allow_nan=False))
    temporary.replace(directory / "prediction.npz")
    write(directory / "result.json", receipt)


def save_selector(directory, prior, path, release, settings):
    base = prior.receipt
    if base["settings_sha256"] != PRIOR_SELECTOR_SETTINGS:
        raise ValueError("Direct replay used different selector settings.")
    fields = ("origin", "method", "source_commit", "input_sha256", "settings_sha256", "map_sha256",
              "result_file", "result_sha256", "prediction_file", "prediction_sha256", "constituents", "costs")
    entry = {k: os.path.relpath(base[k], directory) if k.endswith("_file") else base[k] for k in fields}
    rec = dict(arm="selector", method="local_prior_selector", base_arm="selector", case_id=base["case_id"],
               input_sha256=base["input_sha256"], source_commit=SELECTOR_REFERENCE,
               input_file=str(path), release_directory_override=release, prior_freeze=None, prior_freeze_sha256=None,
               settings=settings, settings_sha256=SELECTOR_SETTINGS, priors={"selector": entry})
    directory.mkdir()
    local.save(directory, rec, prior.image, base["correction"], {"selector": prior}, suite=False)


def endpoint_record(root, name, case, input_sha):
    folder, method, settings_sha = ENDPOINTS[name]
    directory = root / folder
    prediction, result = directory / "prediction.npz", directory / "result.json"
    with np.load(prediction, allow_pickle=False) as archive:
        receipt = json.loads(archive["receipts_json"].item())
        image = archive["relative_permittivity"]
        if (archive["schema"].item() != "singletx-reconstruction/1" or archive["case_id"].item() != case
                or archive["method"].item() != method or receipt["settings_sha256"] != settings_sha
                or receipt["input_sha256"] != input_sha):
            raise ValueError(f"Incorrect packaged identity for {name}.")
        return dict(status="complete", file=str(prediction.relative_to(root)), sha256=local.pc.digest(prediction.read_bytes()),
                    result_file=str(result.relative_to(root)), result_sha256=local.pc.digest(result.read_bytes()),
                    method=method, method_commit=archive["method_commit"].item(), settings_sha256=settings_sha,
                    input_sha256=input_sha, map_sha256=local.pc.digest(image.tobytes(order="C")), dtype=str(image.dtype),
                    wall_seconds=archive["wall_seconds"].item(), work=receipt["work"], stop_reason=receipt["stop_reason"])


def run(input_path, output, *, input_sha256, release_dir=None):
    start = perf_counter()
    path, root = Path(input_path).resolve(), Path(output).resolve()
    release = str(Path(release_dir).expanduser().resolve()) if release_dir is not None else None
    root.mkdir(parents=True, exist_ok=False)
    failures, records = {}, {}
    manifest = dict(schema="singletx-direct-selector-package/1", status="running", input_sha256=input_sha256,
                    release_directory_override=release, package_source_sha256=local.pc.digest(Path(__file__).read_bytes()),
                    selector_reference_commit=SELECTOR_REFERENCE, selector_settings_sha256=SELECTOR_SETTINGS,
                    prior_reference_commit=local.REFERENCE, prior_manifest_sha256=local.METHOD_SHA,
                    prior_selector_settings_sha256=PRIOR_SELECTOR_SETTINGS, portable_april_sha256=local.PORTABLE_SHA,
                    endpoints=records, failures=failures)
    write(root / "manifest.json", manifest)
    try:
        manifest["checkout_commit"] = local.git("rev-parse", "HEAD").decode().strip()
        case, obs = local.old.read_input(path, input_sha256)
        manifest["case_id"] = case
        settings = local.settings_for_arm("selector", SELECTOR_REFERENCE)
        if (local.old.settings_digest(settings) != SELECTOR_SETTINGS
                or settings["prior_settings_by_arm_sha256"]["selector"] != PRIOR_SELECTOR_SETTINGS):
            raise ValueError("Frozen final selector settings mismatch.")
        method = json.loads(local.pc.checked(local.PRIOR_ROOT / "method.json", local.METHOD_SHA))
        manifest["constituent_pins"] = method["settings"]["constituent_pins"]
        priors, errors = local.direct_priors(("april", "april_clipped", "selector"), path, input_sha256, case, obs,
                                             root, release, local.REFERENCE, method["settings"])
        failures.update(errors)
        for name in ENDPOINTS:
            upstream = "bem_constituent" if name == "bounded_raw" else name
            if upstream in failures:
                continue
            try:
                if name == "april":
                    save_april(root / "april", priors[name], manifest["constituent_pins"]["april"])
                elif name == "selector":
                    save_selector(root / "selector", priors[name], path, release, settings)
                    manifest["selection"] = priors[name].receipt["correction"]
                records[name] = endpoint_record(root, name, case, input_sha256)
            except Exception:
                failures[name] = traceback.format_exc()
    except (Exception, KeyboardInterrupt):
        failures["package"] = traceback.format_exc()
    for name, (folder, _, _) in ENDPOINTS.items():
        if name in records:
            continue
        cause = "bem_constituent" if name == "bounded_raw" and "bem_constituent" in failures else name
        records[name] = dict(status="failed", failure=cause if cause in failures else "package")
        result = root / folder / "result.json"
        if result.is_file():
            records[name].update(result_file=str(result.relative_to(root)), result_sha256=local.pc.digest(result.read_bytes()))
    manifest.update(status="failed" if failures else "complete", elapsed_seconds=perf_counter() - start)
    write(root / "manifest.json", manifest)
    if failures:
        raise RuntimeError(f"Direct package failed. See {root / 'manifest.json'}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--release-dir", type=Path)
    args = parser.parse_args()
    run(args.input, args.output, input_sha256=args.input_sha256, release_dir=args.release_dir)


if __name__ == "__main__":
    main()

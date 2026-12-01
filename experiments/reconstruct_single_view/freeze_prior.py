"""Freeze published prior-correction endpoints against their neutral observation manifest."""
import argparse
import hashlib
import io
import json
import os
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ARMS = ("april", "april_clipped", "bem", "fixed", "selector", "scalar", "regional", "regional_april")
ACTIVITY = "docs/iterations/recover_multiple_interfaces/09_correct_learned_images_with_boundary_fits"
METHOD_PATHS = (
    "solvers", "2D-MOM-ESI/src/mom_esi", "experiments/reconstruct_single_view/run.py",
    "experiments/reconstruct_single_view/correct_prior.py", "experiments/reconstruct_single_view/prior_correction.py",
    "experiments/reconstruct_single_view/prior_constituents.py", "experiments/reconstruct_single_view/freeze_predictions.py",
    "experiments/single_view_development_baselines/april_prior.py",
    "experiments/single_view_development_baselines/april_settings.json",
    "experiments/single_view_development_baselines/april_run.py",
    "experiments/single_view_development_baselines/classical_geometry.py",
    "experiments/single_view_development_baselines/classical_io.py",
    f"{ACTIVITY}/plan_numerics.md",
)


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def method_tree(commit):
    return git("ls-tree", "-r", "-z", commit, "--", *METHOD_PATHS)


@lru_cache(None)
def method_digest(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Expected full source commit, received {commit}")
    return digest(method_tree(commit))


def published_blobs(commit, paths):
    """Compare exact local input and output bytes to blobs on the remote-tracking branch."""
    listing = git("ls-tree", "-r", "-z", commit, "--", *paths)
    entries = {}
    for entry in listing.split(b"\0"):
        if entry:
            info, path = entry.split(b"\t", 1)
            entries[path.decode()] = info.split()[2].decode()
    return entries


def published_bytes(path, blobs):
    data = path.read_bytes()
    git_id = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if blobs.get(str(path)) != git_id:
        raise ValueError(f"Unpublished or changed bytes at {path}")
    return data


def endpoint(run_root, case, arm, input_sha, reference, blobs):
    directory = run_root / case / arm
    receipt_path = directory / "result.json"
    raw = published_bytes(receipt_path, blobs)
    receipt = json.loads(raw)
    if (receipt["case_id"], receipt["arm"], receipt["input_sha256"]) != (case, arm, input_sha):
        raise ValueError(f"Case, arm or observation mismatch at {directory}")
    commit = receipt["source_commit"]
    if method_digest(commit) != method_digest(reference):
        raise ValueError(f"Method {commit} differs from freeze {reference} at {directory}")
    record = dict(case_id=case, arm=arm, status=receipt["status"], source_commit=commit,
                  input_sha256=input_sha, settings_sha256=receipt.get("settings_sha256"),
                  prediction_available=receipt["status"] != "failed",
                  files={str(receipt_path.relative_to(run_root)): digest(raw)})
    prediction = directory / "prediction.npz"
    if not record["prediction_available"]:
        if prediction.exists() or str(prediction) in blobs or not receipt.get("error"):
            raise ValueError(f"Invalid failure record at {directory}")
        return record

    content = published_bytes(prediction, blobs)
    with np.load(io.BytesIO(content), allow_pickle=False) as pred:
        labels = dict(schema="singletx-reconstruction/1", case_id=case, method=receipt["method"],
                      method_commit=commit, wall_seconds=receipt["wall_seconds"])
        if any(pred[key].item() != value for key, value in labels.items()):
            raise ValueError(f"Reconstruction metadata mismatch at {directory}")
        embedded = json.loads(pred["receipts_json"].item())
        if (embedded != receipt["reconstruction_receipts"] or embedded["input_sha256"] != input_sha
                or embedded["settings_sha256"] != record["settings_sha256"]):
            raise ValueError(f"Reconstruction receipt mismatch at {directory}")
        eps = pred["relative_permittivity"]
        if eps.shape != (64, 64) or eps.dtype.kind != "f" or not np.isfinite(eps).all():
            raise ValueError(f"Invalid native image at {directory}")
    if not np.isfinite(labels["wall_seconds"]) or labels["wall_seconds"] < 0:
        raise ValueError(f"Invalid charged cost at {directory}")
    settings = receipt["settings"]
    hashes = {digest(json.dumps(settings, sort_keys=True, separators=s).encode()) for s in
              ((", ", ": "), (",", ":"))}
    if record["settings_sha256"] not in hashes:
        raise ValueError(f"Settings hash mismatch at {directory}")
    costs = receipt["costs"]
    components = [costs[key] for key in ("april_seconds", "bem_seconds", "correction_seconds")]
    if (costs["total_seconds"] != labels["wall_seconds"]
            or not np.isclose(sum(v for v in components if v is not None), costs["total_seconds"],
                              rtol=1e-10, atol=1e-12)):
        raise ValueError(f"Inconsistent constituent and correction costs at {directory}")
    record["files"][str(prediction.relative_to(run_root))] = digest(content)
    return record


def freeze(run_root, manifest_path, case_ids, method_commit, cohort, condition, pins):
    if run_root.is_absolute() or manifest_path.is_absolute():
        raise ValueError("Use repository-relative paths")
    published = git("rev-parse", "origin/organised").decode().strip()
    method_path = run_root.parent.parent / "method.json"
    blobs = published_blobs(published, [run_root, manifest_path, method_path, *pins])
    method_raw = published_bytes(method_path, blobs)
    method = json.loads(method_raw)
    if (method["method_reference_commit"] != method_commit
            or method["method_tree_sha256"] != method_digest(method_commit)):
        raise ValueError("Requested freeze differs from the pre-run method")
    manifest_raw = published_bytes(manifest_path, blobs)
    inputs = json.loads(manifest_raw)["cases"]
    expected_count = {"original16": 16, "fresh24": 24}[cohort]
    if len(case_ids) != expected_count or len(set(case_ids)) != len(case_ids) or set(case_ids) != set(inputs):
        raise ValueError("Ordered case list must match the complete neutral manifest")
    records = [endpoint(run_root, case, arm, inputs[case]["sha256"], method_commit, blobs)
               for case in case_ids for arm in ARMS]
    for record in records:
        actual = record["settings_sha256"]
        if (actual or record["prediction_available"]) and actual != method["settings_by_arm_sha256"][record["arm"]]:
            raise ValueError(f"Endpoint settings differ from the pre-run method for {record['case_id']}/{record['arm']}")
    bundle = dict(schema="singletx-prior-correction-freeze/1", cohort=cohort, condition=condition,
                  cases=case_ids, arms=list(ARMS), run_root=".", method_reference_commit=method_commit,
                  method_tree_paths=METHOD_PATHS, method_tree_sha256=method_digest(method_commit),
                  method_manifest=str(method_path), method_manifest_sha256=digest(method_raw),
                  neutral_manifest=str(manifest_path), neutral_manifest_sha256=digest(manifest_raw),
                  constituent_manifests={str(path): digest(published_bytes(path, blobs)) for path in pins},
                  suite_receipts={case: digest(published_bytes(run_root / case / "suite.json", blobs))
                                  for case in case_ids},
                  published_outputs_commit=published, endpoints=records,
                  failed_count=sum(not r["prediction_available"] for r in records))
    with tempfile.NamedTemporaryFile("w", dir=run_root, delete=False) as tmp:
        json.dump(bundle, tmp, indent=2, allow_nan=False)
        tmp.write("\n")
    try:
        os.link(tmp.name, run_root / "frozen.json")
    finally:
        os.unlink(tmp.name)
    print(f"{run_root}: {len(records)} endpoints, {bundle['failed_count']} failures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True, type=Path)
    parser.add_argument("--input-manifest", required=True, type=Path)
    parser.add_argument("--constituent-manifests", required=True, nargs=2, type=Path)
    parser.add_argument("--cases", required=True, nargs="+")
    parser.add_argument("--method-commit", required=True)
    parser.add_argument("--cohort", required=True, choices=("original16", "fresh24"))
    parser.add_argument("--condition", required=True, choices=("clean", "noise05"))
    args = parser.parse_args()
    freeze(args.run_root, args.input_manifest, args.cases, args.method_commit, args.cohort,
           args.condition, args.constituent_manifests)

"""Freeze the original image and receipt for every explicitly named case and arm."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

import numpy as np

from bem_inverse import RegionScene
from experiments.reconstruct_single_view.run import ARMS, BOUNDED_ARMS, method_modules, validate_material_bounds


ROOT = Path(__file__).resolve().parents[2]
BUDGET_ENDPOINTS = ("completed_only", "last_accepted")
METHOD_PATHS = ("experiments/reconstruct_single_view/run.py", "solvers/bem_inverse",
                "solvers/gpr_bem_kress", "solvers/ordered_boundary")


def _commit(commit):
    if not isinstance(commit, str) or not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError(f"Expected a full Git commit ID, got {commit!r}.")
    kind = subprocess.run(["git", "cat-file", "-t", commit], cwd=ROOT, capture_output=True, text=True)
    if kind.returncode or kind.stdout.strip() != "commit":
        raise ValueError(f"Unknown source commit {commit}.")
    return commit


def _declared_policy(receipt):
    """The original completed-only protocol omitted this field."""
    if "budget_endpoint" not in receipt:
        return None
    policy = receipt["budget_endpoint"]
    if policy not in BUDGET_ENDPOINTS:
        raise ValueError(f"Unknown budget endpoint policy {policy!r}.")
    return policy


def _endpoint(run, case, arm):
    receipt_bytes = (run / "result.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    if receipt["case_id"] != case or receipt["arm"] != arm:
        raise ValueError("Case or arm disagrees with run path.")
    if not re.fullmatch("[0-9a-f]{64}", receipt["input_sha256"]):
        raise ValueError("Invalid input SHA-256.")
    record = dict(case_id=case, arm=arm, status=receipt["status"], source_commit=_commit(receipt["source_commit"]),
                  input_sha256=receipt["input_sha256"], prediction_available=False,
                  files={f"{case}/{arm}/result.json": sha256(receipt_bytes).hexdigest()})
    policy = _declared_policy(receipt)
    bounded = arm in BOUNDED_ARMS
    if bounded and policy != "last_accepted":
        raise ValueError(f"{arm} requires last_accepted.")
    if policy is not None:
        record["budget_endpoint"] = policy
    method = f"single_view_{arm}"
    if policy == "last_accepted":
        method += "_last_accepted"
    if "method" in receipt and receipt["method"] != method:
        raise ValueError("Method disagrees with arm or budget endpoint policy.")
    if bounded or receipt["status"] != "failed" or "settings" in receipt:
        settings = receipt["settings"]
        encoded = json.dumps(settings, sort_keys=True).encode()
        if (settings["arm"] != arm or _declared_policy(settings) != policy
                or set(settings["source_sha256"]) != set(method_modules(arm))
                or sha256(encoded).hexdigest() != receipt["settings_sha256"]):
            raise ValueError("Invalid method settings or source list.")
        if bounded:
            material_bounds = validate_material_bounds(settings["material_bounds"], settings["background"])
            record.update(material_bounds=list(material_bounds), background=settings["background"])
        for path, expected_hash in settings["source_sha256"].items():
            source = subprocess.check_output(["git", "show", f"{record['source_commit']}:{path}"], cwd=ROOT)
            if sha256(source).hexdigest() != expected_hash:
                raise ValueError(f"Run-time source differs from the recorded Git commit: {path}.")
        record["settings_sha256"] = receipt["settings_sha256"]
    prediction = run / "prediction.npz"
    if receipt["status"] == "failed":
        if ("Traceback (most recent call last):" not in receipt.get("error", "")
                or prediction.exists()):
            raise ValueError("Failed run needs an explicit traceback and an absent prediction.")
        return record
    if not receipt["status"] or "error" in receipt:
        raise ValueError("Missing or conflicting reconstruction status.")
    bounds = np.asarray(receipt["bounds_m"], float)
    if bounds.shape != (2, 2) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError("Invalid reconstruction box.")
    seconds = receipt["wall_seconds"]
    if type(seconds) not in (float, int) or not np.isfinite(seconds) or seconds < 0:
        raise ValueError("Invalid wall time.")
    image_bytes = prediction.read_bytes()
    shape = receipt["prediction_shape"]
    labels = dict(schema="singletx-reconstruction/1", case_id=case, method=receipt["method"],
                  method_commit=receipt["source_commit"], wall_seconds=seconds)
    with np.load(BytesIO(image_bytes), allow_pickle=False) as archive:
        expected = set(labels) | {"relative_permittivity", "receipts_json"}
        if set(archive.files) != expected or len(archive.files) != len(expected):
            raise ValueError("Unexpected prediction archive fields.")
        for field, value in labels.items():
            stored = archive[field]
            if stored.shape != () or stored.item() != value:
                raise ValueError(f"Prediction metadata disagrees with receipt: {field}.")
        image = archive["relative_permittivity"]
        summary = archive["receipts_json"]
        if summary.shape != () or summary.dtype.kind != "U":
            raise ValueError("Expected receipts_json as scalar text.")
        summary = json.loads(summary.item())
    if (not isinstance(summary, dict) or not {"input_sha256", "settings_sha256", "stop_reason", "work",
            "cpu_threads", "gpu", "peak_memory_gib", "notes"}.issubset(summary)
            or summary["input_sha256"] != receipt["input_sha256"]
            or _declared_policy(summary) != policy
            or summary != receipt["reconstruction_receipts"]
            or summary["settings_sha256"] != receipt["settings_sha256"]
            or summary["stop_reason"] != receipt["status"] or summary["work"] != receipt["work_units"]):
        raise ValueError("Invalid or inconsistent embedded reconstruction receipt.")
    if (shape != [64, 64] or any(type(n) is not int for n in shape)
            or tuple(shape) != image.shape or image.dtype.kind not in "fiu"
            or not np.all(np.isfinite(image) & (image > 0))):
        raise ValueError("Invalid native prediction shape or permittivity values.")
    scene = None if receipt["scene"] is None else RegionScene.from_record(receipt["scene"])
    if bounded:
        for reported in (receipt, summary):
            limits = validate_material_bounds(reported["material_bounds"], reported["background"])
            if limits != material_bounds or reported["background"] != record["background"]:
                raise ValueError("Reported material bounds or background disagree with the input settings.")
        materials = [record["background"]] if scene is None else list(scene.materials.values())
        if scene is not None and scene.materials[scene.regions[scene.exterior]] != record["background"]:
            raise ValueError("Returned exterior material disagrees with the homogeneous background.")
        low, high = material_bounds
        if any(not low <= value <= high for value in materials):
            raise ValueError("Returned scene material is outside the input bounds.")
        if not np.isin(image, materials).all():
            raise ValueError("Prediction contains a permittivity absent from the returned materials.")
    record.update(prediction_available=True, prediction_shape=shape, bounds_m=bounds.tolist(),
                  interface_count=0 if scene is None else len(scene.interfaces))
    record["files"][f"{case}/{arm}/prediction.npz"] = sha256(image_bytes).hexdigest()
    return record


def freeze(run_root, output, cases, arms, *, source_commit=None, input_hashes=None, budget_endpoint=None):
    """Pin a cohort in the supplied order. Every hash and path is portable with the run tree."""
    run_root, output = Path(run_root), Path(output)
    cases, arms = list(cases), list(arms)
    if (not cases or len(set(cases)) != len(cases)
            or any(not c or Path(c).name != c or c in (".", "..") or "\\" in c for c in cases)):
        raise ValueError("Supply distinct case IDs that each name one directory.")
    if not arms or len(set(arms)) != len(arms) or set(arms) - set(ARMS):
        raise ValueError("Supply distinct known method arms.")
    if input_hashes is not None and set(input_hashes) != set(cases):
        raise ValueError("Supply a trusted input SHA-256 for each requested case.")
    if budget_endpoint is not None and budget_endpoint not in BUDGET_ENDPOINTS:
        raise ValueError(f"Unknown budget endpoint policy {budget_endpoint!r}.")
    reference = None if source_commit is None else _commit(source_commit)
    commits = set()
    records = []
    for case in cases:
        expected_input = None if input_hashes is None else input_hashes[case]
        geometry = None
        material_settings = None
        for arm in arms:
            run = run_root / case / arm
            try:
                record = _endpoint(run, case, arm)
            except (KeyError, OSError, TypeError, ValueError) as exc:
                raise ValueError(f"Cannot freeze {case}/{arm}: {exc}") from exc
            policy = record.get("budget_endpoint", "completed_only")
            if budget_endpoint is None:
                budget_endpoint = policy
            if policy != budget_endpoint:
                raise ValueError(f"Budget endpoint policy disagrees for {case}/{arm}.")
            if expected_input is None:
                expected_input = record["input_sha256"]
            if expected_input != record["input_sha256"]:
                raise ValueError(f"Input digest disagrees for {case}/{arm}.")
            if arm in BOUNDED_ARMS:
                received = (record["material_bounds"], record["background"])
                if material_settings is not None and material_settings != received:
                    raise ValueError(f"Input material settings disagree for {case}/{arm}.")
                material_settings = received
            if record["prediction_available"]:
                native = (record["prediction_shape"], record["bounds_m"])
                if geometry is not None and geometry != native:
                    raise ValueError(f"Native grid disagrees for {case}/{arm}.")
                geometry = native
            commit = record["source_commit"]
            if reference is None:
                reference = commit
            if commit != reference and commit not in commits:
                changed = subprocess.run(["git", "diff", "--quiet", reference, commit, "--", *METHOD_PATHS],
                                         cwd=ROOT)
                if changed.returncode:
                    raise ValueError(f"Method sources at {commit} differ from {reference}.")
            commits.add(commit)
            records.append(record)
    bundle = dict(version=1, run_root=os.path.relpath(run_root, output.parent),
                  method_reference_commit=reference, cases=cases, arms=arms,
                  failed_count=sum(not r["prediction_available"] for r in records), endpoints=records)
    if any("budget_endpoint" in record for record in records):
        bundle["budget_endpoint"] = budget_endpoint
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=output.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        json.dump(bundle, tmp, indent=2, allow_nan=False)
        tmp.write("\n")
    try:
        # Create once, even if two callers concurrently try to publish a freeze.
        os.link(temporary, output)
    except FileExistsError:
        if json.loads(output.read_bytes()) != bundle:
            raise ValueError(f"Existing freeze differs at {output}.")
    finally:
        temporary.unlink()
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--cases", required=True, nargs="+")
    parser.add_argument("--arms", required=True, nargs="+", choices=ARMS)
    parser.add_argument("--source-commit", help="Full commit of the expected reconstruction code")
    parser.add_argument("--budget-endpoint", choices=BUDGET_ENDPOINTS,
                        help="Expected budget endpoint policy for every case and arm")
    pins = parser.add_mutually_exclusive_group()
    pins.add_argument("--input-manifest", type=Path, help="The released observation-only set manifest")
    pins.add_argument("--input-sha256", nargs="+", metavar="CASE=SHA256",
                      help="Trusted hashes from the observation-only release, one per case")
    args = parser.parse_args()
    hashes = None
    if args.input_manifest:
        released = json.loads(args.input_manifest.read_bytes())
        hashes = {case: released["cases"][case]["sha256"] for case in args.cases}
    elif args.input_sha256:
        hashes = {}
        for pin in args.input_sha256:
            case, sep, digest = pin.rpartition("=")
            if not sep or case in hashes or not re.fullmatch("[0-9a-f]{64}", digest):
                parser.error(f"Invalid or duplicate input hash: {pin}")
            hashes[case] = digest
    freeze(args.run_root, args.output, args.cases, args.arms, source_commit=args.source_commit,
           input_hashes=hashes, budget_endpoint=args.budget_endpoint)


if __name__ == "__main__":
    main()

"""Publishable freeze for each complete local-correction development condition."""
import argparse
import io
import json
import os
from pathlib import Path
import tempfile

import numpy as np

from . import freeze_prior as old

ROOT09 = Path("results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits")
ROOT10 = Path("results/multiple_interfaces/2026-12-01_test_local_contrast_updates")
ARMS = ("local_projected", "local_raw", "april_local", "april_gain_local")
METHOD_PATHS = (*old.METHOD_PATHS, "experiments/reconstruct_single_view/local_prior.py",
                "experiments/reconstruct_single_view/local_correction.py",
                "experiments/single_view_development_baselines/portable_april.py",
                "docs/iterations/recover_multiple_interfaces/10_test_local_contrast_updates/plan_numerics.md")


def freeze(cohort, condition):
    run = ROOT10 / cohort / condition
    prior_path = ROOT09 / cohort / condition / "frozen.json"
    method_path = ROOT10 / "method.json"
    published = old.git("rev-parse", "origin/organised").decode().strip()
    prior_commit = old.git("log", "-1", "--format=%H", published, "--", prior_path).decode().strip()
    blobs = old.published_blobs(published, [run, prior_path, method_path])
    method_bytes = old.published_bytes(method_path, blobs)
    method = json.loads(method_bytes)
    prior_bytes = old.published_bytes(prior_path, blobs)
    prior = json.loads(prior_bytes)
    if old.digest(prior_bytes) != method["prior_freezes"][f"{cohort}/{condition}"]["sha256"]:
        raise ValueError("Prior freeze differs from the pre-run method manifest")
    if (prior["cohort"], prior["condition"]) != (cohort, condition):
        raise ValueError("Wrong neutral cohort or condition")
    neutral = Path(prior["neutral_manifest"])
    neutral_bytes = old.published_bytes(neutral, old.published_blobs(published, [neutral]))
    if old.digest(neutral_bytes) != prior["neutral_manifest_sha256"]:
        raise ValueError("Neutral manifest differs from activity 09")
    inputs = json.loads(neutral_bytes)["cases"]
    records, suites, seen = [], {}, {}
    for case in prior["cases"]:
        suite = old.published_bytes(run / case / "suite.json", blobs)
        suites[case] = old.digest(suite)
        failed = []
        for arm in ARMS:
            folder = Path(case, arm)
            raw = old.published_bytes(run / folder / "result.json", blobs)
            receipt = json.loads(raw)
            sha = inputs[case]["sha256"]
            if (receipt["case_id"], receipt["arm"], receipt["input_sha256"]) != (case, arm, sha):
                raise ValueError(f"Incorrect identity at {folder}")
            source = receipt["source_commit"]
            if source not in seen:
                seen[source] = old.digest(old.git("ls-tree", "-r", "-z", source, "--", *METHOD_PATHS))
            if seen[source] != method["method_tree_sha256"]:
                raise ValueError(f"Different source tree at {folder}")
            available = receipt["status"] != "failed"
            setting = receipt.get("settings_sha256")
            files = {str(folder / "result.json"): old.digest(raw)}
            filename = folder / "prediction.npz"
            if available:
                if (setting != method["settings_by_arm_sha256"][arm]
                        or setting != old.digest(json.dumps(receipt["settings"], sort_keys=True).encode())):
                    raise ValueError(f"Different arm settings at {folder}")
                data = old.published_bytes(run / filename, blobs)
                files[str(filename)] = old.digest(data)
                with np.load(io.BytesIO(data), allow_pickle=False) as archive:
                    image = archive["relative_permittivity"]
                    if (image.shape != (64, 64) or not np.all((image >= 1.) & (image <= 1.5))
                            or archive["schema"].item() != "singletx-reconstruction/1"
                            or archive["case_id"].item() != case or archive["method_commit"].item() != source
                            or archive["method"].item() != receipt["method"]
                            or archive["wall_seconds"].item() != receipt["costs"]["total_seconds"]
                            or json.loads(archive["receipts_json"].item()) != receipt["reconstruction_receipts"]):
                        raise ValueError(f"Invalid prediction or cost at {folder}")
            else:
                failed.append(arm)
                if not receipt["error"] or (run / filename).exists() or str(run / filename) in blobs:
                    raise ValueError(f"Invalid failed endpoint at {folder}")
            records.append(dict(case_id=case, arm=arm, status=receipt["status"], input_sha256=sha,
                                source_commit=source, settings_sha256=setting, prediction_available=available, files=files))
        if set(failed) != set(json.loads(suite)["failed_arms"]):
            raise ValueError(f"Suite failure count differs at {case}")
    bundle = dict(schema="singletx-local-correction-freeze/1", cohort=cohort, condition=condition, run_root=".",
                  cases=prior["cases"], arms=ARMS, endpoints=records, published_outputs_commit=published,
                  failed_count=sum(not r["prediction_available"] for r in records), suite_receipts=suites,
                  neutral_manifest=str(neutral), neutral_manifest_sha256=old.digest(neutral_bytes),
                  prior_freeze=str(prior_path), prior_freeze_commit=prior_commit, prior_freeze_sha256=old.digest(prior_bytes),
                  method_reference_commit=method["method_reference_commit"], method_manifest=str(method_path),
                  method_manifest_sha256=old.digest(method_bytes),method_tree_paths=METHOD_PATHS,
                  method_tree_sha256=method["method_tree_sha256"])
    with tempfile.NamedTemporaryFile("w", dir=run, delete=False) as handle:
        json.dump(bundle, handle, indent=2, allow_nan=False)
        handle.write("\n")
    try:
        os.link(handle.name, run / "frozen.json")
    finally:
        os.unlink(handle.name)
    print(f"{run} froze {len(records)} endpoints, {bundle['failed_count']} failures")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cohort", choices=("original16","fresh24"), required=True)
    p.add_argument("--condition", choices=("clean","noise05"), required=True)
    args = p.parse_args()
    freeze(args.cohort,args.condition)

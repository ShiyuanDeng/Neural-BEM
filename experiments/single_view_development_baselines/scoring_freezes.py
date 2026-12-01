"""Verify published method freezes without opening any truth files."""
from io import BytesIO
import json
from pathlib import Path
import subprocess

import numpy as np

from classical_io import CASES, CLASSICAL, CONDITIONS, NEW, OLD, ROOT, RUNS, file_sha, sha, write_json

V2 = RUNS/"2026-12-01_compare_budgeted_endpoints"
ARMS = ("one","raw","projected")
ARM_SETS = {"v1": ARMS, "v2": ARMS, "v3": ("bounded_raw","feasible_point","feasible_disk")}
METHOD_ROOTS = {"v1": OLD, "v2": V2, "v3": RUNS/"2026-12-01_bound_material_and_inclusion_updates"}


def published(path, commit):
    data = subprocess.check_output(["git","show",f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if data != path.read_bytes():
        raise ValueError(f"Working file differs from {commit}: {path}")
    return data


def revision(ref):
    full = subprocess.check_output(["git","rev-parse","--verify",ref+"^{commit}"], cwd=ROOT,text=True).strip()
    subprocess.run(["git","merge-base","--is-ancestor",full,"origin/organised"], cwd=ROOT, check=True)
    return full


def freeze_classical():
    ref = revision("origin/organised")
    settings_sha = sha(published(CLASSICAL/"settings.json", ref))
    for condition in CONDITIONS:
        folder = CLASSICAL/condition
        cases = {}
        for case in CASES:
            result = json.loads(published(folder/case/"result.json", ref))
            if result["case_id"] != case or result["condition"] != condition or result["settings_sha256"] != settings_sha:
                raise ValueError("Classical case receipt mismatch")
            if result["status"] != "failed":
                assert sha(published(folder/case/"prediction.npz", ref)) == result["prediction_sha256"]
            cases[case] = dict(**result, file=f"{case}/prediction.npz", sha256=result.get("prediction_sha256"))
        write_json(folder/"manifest.json", dict(condition=condition, cases=cases, source_tree=ref,
            settings_sha256=settings_sha,input_manifest_sha256=file_sha(OLD/"inputs"/f"{condition}_manifest.json")))


def endpoints(method, condition, ref):
    """Load both baseline and method manifests in their original formats and check every receipt hash."""
    if method in ARM_SETS:
        arms = ARM_SETS[method]
        folder = METHOD_ROOTS[method]/f"{condition}_{method}"
        path = folder/"frozen.json"
        contents = published(path, ref)
        manifest = json.loads(contents)
        assert tuple(manifest["cases"]) == CASES and set(manifest["arms"]) == set(arms) and len(manifest["arms"]) == len(arms)
        records = {}
        for row in manifest["endpoints"]:
            case, arm = row["case_id"], row["arm"]
            assert case in CASES and arm in arms
            base = f"{case}/{arm}"
            result = folder/base/"result.json"
            assert file_sha(result) == row["files"][base+"/result.json"]
            receipt = json.loads(result.read_bytes())
            assert (receipt["case_id"],receipt["arm"],receipt["input_sha256"]) == (case,arm,row["input_sha256"])
            assert (case,arm) not in records
            records[case,arm] = dict(path=folder/base/"prediction.npz", sha256=row["files"].get(base+"/prediction.npz"),
                failed=not row["prediction_available"], input_sha256=row["input_sha256"],
                settings_sha256=row.get("settings_sha256"),
                wall_seconds=receipt["wall_seconds"] if row["prediction_available"] else receipt["elapsed_seconds"],
                status=row["status"], interface_count=row.get("interface_count"), extra={})
        assert set(records)=={(c,a) for c in CASES for a in arms}
    else:
        folder = NEW/method/condition
        path = folder/"manifest.json"
        contents = published(path, ref)
        manifest = json.loads(contents)
        assert set(manifest["cases"])==set(CASES) and manifest["condition"]==condition
        assert manifest["input_manifest_sha256"]==file_sha(OLD/"inputs"/f"{condition}_manifest.json")
        records = {}
        for case,row in manifest["cases"].items():
            expected = f"{case}/prediction.npz" if method=="classical" else f"{case}.npz"
            failed = row["stop_reason"] in ("failed","exception")
            if not failed and (row["file"]!=expected or row["settings_sha256"]!=manifest["settings_sha256"]):
                raise ValueError("Baseline freeze does not match its expected case file or settings")
            records[case,method] = dict(path=folder/expected, sha256=row.get("sha256"), failed=failed,
                input_sha256=row["input_sha256"], settings_sha256=row["settings_sha256"],
                wall_seconds=row.get("wall_seconds"), status=row["stop_reason"], interface_count=None, extra={})
    return records, dict(path=str(path.relative_to(ROOT)), sha256=sha(contents), published_commit=ref,
                         shared_setup_seconds=manifest.get("shared_setup_seconds"))


def image_for(case, record, input_hash):
    if record["input_sha256"] != input_hash:
        raise ValueError("Frozen endpoint used a different NPZ")
    if record["failed"]:
        if record["sha256"] or record["path"].exists():
            raise ValueError("Inconsistent failure receipt")
        return np.ones((64,64)), {}
    data = record["path"].read_bytes()
    if sha(data) != record["sha256"]:
        raise ValueError(f"Frozen prediction changed: {record['path']}")
    with np.load(BytesIO(data),allow_pickle=False) as pred:
        assert str(pred["case_id"])==case and str(pred["schema"])=="singletx-reconstruction/1"
        embedded = json.loads(str(pred["receipts_json"]))
        assert embedded["input_sha256"]==input_hash and embedded["settings_sha256"]==record["settings_sha256"]
        assert float(pred["wall_seconds"])==record["wall_seconds"]
        image = pred["relative_permittivity"]
        assert image.shape==(64,64) and image.dtype.kind in "fiu" and np.isfinite(image).all()
    return image.astype(float), {k:embedded[k] for k in ("peak_memory_gib","work","cpu_threads","gpu")}


if __name__ == "__main__":
    freeze_classical()

"""Verify the published April map bytes and write the two manifests for independent scoring."""
import json
import subprocess

import april_run as april

import numpy as np


def freeze(condition):
    folder = april.OUTPUTS / condition
    dest = folder / "manifest.json"
    if dest.exists():
        raise FileExistsError(dest)
    settings_bytes = april.SETTINGS.read_bytes()
    settings = json.loads(settings_bytes)
    inputs = json.loads(april.checked_bytes(april.INPUTS / f"{condition}_manifest.json",
                                            settings["input_manifest_sha256"][condition]))["cases"]
    cases = {}
    for case in april.CASE_IDS:
        path = folder / f"{case}.npz"
        receipt_path = folder / f"{case}.json"
        receipt = json.loads(receipt_path.read_text())
        if receipt["input_sha256"] != inputs[case]["sha256"] or receipt["settings_sha256"] != april.sha(settings_bytes):
            raise ValueError(f"Receipt mismatch for {path}")
        content = april.checked_bytes(path, receipt["output_sha256"])
        relative = path.relative_to(april.ROOT).as_posix()
        if content != subprocess.check_output(["git", "show", f"origin/organised:{relative}"], cwd=april.ROOT):
            raise ValueError(f"Published bytes differ for {relative}")
        with np.load(path, allow_pickle=False) as pred:
            image = pred["relative_permittivity"]
            if (str(pred["schema"]) != "singletx-reconstruction/1" or str(pred["case_id"]) != case
                    or str(pred["method"]) != april.METHOD or image.shape != (64, 64)
                    or not np.isfinite(image).all() or april.sha(image.tobytes()) != receipt["map_sha256"]):
                raise ValueError(f"Invalid map for {case}")
        cases[case] = {**receipt, "file": path.name, "sha256": receipt["output_sha256"]}
    manifest = {"condition": condition, "method": april.METHOD, "settings": settings,
                "settings_sha256": april.sha(settings_bytes),
                "input_manifest_sha256": settings["input_manifest_sha256"][condition], "cases": cases}
    with dest.open("x") as handle:
        handle.write(json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False)+"\n")
    print(dest, april.sha(dest.read_bytes()))


if __name__ == "__main__":
    for name in april.CONDITIONS:
        freeze(name)

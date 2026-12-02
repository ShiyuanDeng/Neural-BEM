"""Activity 37: export the 34 measured one-transmitter rows, after the freeze and the coordinator's go.

This is the first step of the activity that parses a measured scattered value. It refuses to run unless the
freeze file is committed, unchanged, says ``"frozen": true`` and its code hashes match the files on disk.
It also compares each release row (the networks' input) with our row for the same transmitter.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import pickle
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models.measured_rows import pair, write_json
from experiments.test_measured_fresnel_targets import fresnel_rows as R

ROOT = Path(__file__).resolve().parents[2]
RELEASE = Path("/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/IF")
RELEASE_ROWS = {  # the release's processed 5 GHz rows, read only
    "FoamDielInt": ("FDI_test.pkl", "376a2fced265ef15fe85f76577d1037095615688af11c80f6da831987e79504f"),
    "FoamDielExt": ("FDE_test.pkl", "e743cf318b3f5a4d70c7531967e0e184a09c2630c62454b5738d42df7a0094b6"),
    "FoamTwinDiel": ("FTD_test.pkl", "c97403a2a6bcef0c7c29de5d826ca045befb950cc4ff303fbf88c2b22c7bee41"),
}
SAME_DATA = .05                                  # relative misfit under which a release row is the same data


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_freeze(path):
    """The freeze must be committed, unchanged and match the code on disk."""
    freeze = json.loads(Path(path).read_text())
    if freeze.get("frozen") is not True:
        raise SystemExit("The freeze file does not say frozen.")
    relative = str(Path(path).resolve().relative_to(ROOT))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", relative], cwd=ROOT, capture_output=True)
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", relative], cwd=ROOT, text=True).strip()
    if tracked.returncode or dirty:
        raise SystemExit("Commit the freeze file before the measured rows are opened.")
    changed = [name for name, digest in freeze["code_sha256"].items() if sha(ROOT/name) != digest]
    if changed:
        raise SystemExit(f"Code changed since the freeze: {changed}")
    return freeze, sha(path)


def release_check(target, rows):
    """Our rows against the release's processed rows of one target: one complex factor, then the misfit.

    ``rows`` is our scattered rows by transmitter, each by ascending receiver angle from the transmitter.
    A different order or time convention is the same data, so four conventions are tried and all reported."""
    name, digest = RELEASE_ROWS[target]
    path = RELEASE/name
    if sha(path) != digest:
        raise SystemExit(f"{path}: not the pinned release file.")
    with path.open("rb") as handle:                # a pickle; opened only after its hash is checked
        data = pickle.load(handle)["data"]
    theirs = (np.asarray(data["E_s_real"], float)+1j*np.asarray(data["E_s_imag"], float))[0]   # (receivers, transmitters)
    ours = np.stack(rows, axis=1)
    if theirs.shape != ours.shape:
        return dict(file=str(path), sha256=digest, shapes=[list(theirs.shape), list(ours.shape)], same_data=False,
                    note="the release row has another shape")
    out = dict(file=str(path), sha256=digest, conventions={})
    for label, candidate in (("as_stored", theirs), ("reversed_receivers", theirs[::-1]),
                             ("conjugated", theirs.conj()), ("reversed_and_conjugated", theirs[::-1].conj())):
        factor = np.vdot(ours, candidate)/np.vdot(ours, ours)                     # least squares: candidate = factor * ours
        misfit = np.linalg.norm(candidate-factor*ours, axis=0)/np.linalg.norm(candidate, axis=0)
        out["conventions"][label] = dict(factor=pair(factor), misfit_per_transmitter=misfit.tolist(),
                                         misfit_all=float(np.linalg.norm(candidate-factor*ours)/np.linalg.norm(candidate)))
    best = min(out["conventions"], key=lambda key: out["conventions"][key]["misfit_all"])
    out.update(best_convention=best, misfit=out["conventions"][best]["misfit_all"],
               same_data=bool(out["conventions"][best]["misfit_all"] < SAME_DATA))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--go", required=True, help="the coordinator's go, in its words")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    freeze, freeze_sha = check_freeze(args.freeze)
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = dict(schema=R.SCHEMA, frequency_ghz=R.GHZ, freeze_sha256=freeze_sha, coordinator_go=args.go,
                    utc=datetime.now(timezone.utc).isoformat(), targets={}, rows={}, release_rows={})
    for target, spec in R.TARGETS.items():
        table = R.FoamTable(R.FOLDER/spec["file"], spec["views"], scattered_open=True)
        if table.sha256 != spec["sha256"] or table.sha256 != freeze["tables_sha256"][target]:
            raise SystemExit(f"{target}: the table is not the frozen one.")
        checks = table.check()
        if not checks["passes"]:
            raise SystemExit(f"{target}: the label checks fail: {checks}")
        calibration = R.calibrate(table)
        scattered = []
        for view in range(1, spec["views"]+1):
            case = f"{target}_tx{view:02d}"
            digest = R.write_row(args.output/f"{case}.npz", case, target, view, table, calibration)
            manifest["rows"][case] = dict(target=target, group=spec["group"], transmitter_label=view, sha256=digest)
            scattered.append(R.read_row(args.output/f"{case}.npz")["scattered"])
        manifest["targets"][target] = dict(
            table_sha256=table.sha256, checks=checks, rule=calibration["chosen"], tie=calibration["tie"],
            incident_misfit=calibration["misfit"], factor=pair(calibration["factor"]),
            scattered_values_parsed=table.totals_parsed)
        manifest["release_rows"][target] = release_check(target, scattered)
    write_json(args.output/"manifest.json", manifest)
    print(json.dumps({t: (m["rule"], r["best_convention"], round(r["misfit"], 4), r["same_data"])
                      for (t, m), r in zip(manifest["targets"].items(), manifest["release_rows"].values())}))


if __name__ == "__main__":
    main()

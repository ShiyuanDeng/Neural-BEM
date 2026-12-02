"""Activity 37: the freeze addendum asked for by the review of 2 December 2026 (finding F2).

It leaves freeze.json as it is. It adds the hashes the freeze did not hold: the reading rule and its guard, the
frame check, the figure script, the shared reader and the BIM operator. It records the external code of the frozen
synthetic comparator runs, which the measured records must match, and the size of each table's incident-only factor.
It parses no measured scattered value: the tables are opened closed, for labels and the incident column only.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import subprocess
import tarfile
from datetime import datetime, timezone
from pathlib import Path

from experiments.compare_measured_circular_models.measured_rows import write_json
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets.check_before_report import EXTERNAL

ROOT = Path(__file__).resolve().parents[2]
HERE = "experiments/test_measured_fresnel_targets"
CODE = (f"{HERE}/report.py", f"{HERE}/check_before_report.py", f"{HERE}/check_release_frame.py", f"{HERE}/plot_results.py",
        f"{HERE}/freeze_addendum.py", "experiments/compare_measured_circular_models/measured_rows.py",
        "experiments/single_view_development_baselines/classical_geometry.py", "2D-MOM-ESI/src/mom_esi/solver.py")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def synthetic_external(run, freeze):
    """The external code named by the six synthetic records of each frozen comparator setting. They must agree."""
    folders = dict(bim=freeze["comparators"]["bim"]["chosen"], mrcsi=freeze["comparators"]["mrcsi"]["chosen"], gaugal="gaugal")
    out = {}
    with tarfile.open(run/"synthetic/comparator_records.tar.gz") as archive:
        for method, folder in folders.items():
            members = [m for m in archive.getmembers() if m.name.startswith(f"maps/{folder}/") and m.name.endswith("record.json")]
            seen = [EXTERNAL[method](json.load(archive.extractfile(m))) for m in members]
            if len(seen) != 6 or any(item != seen[0] for item in seen):
                raise SystemExit(f"{method}: the six synthetic records do not name one and the same external code.")
            out[method] = seen[0]
    return out, folders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="the run folder holding freeze.json")
    args = parser.parse_args()
    freeze = json.loads((args.run/"freeze.json").read_text())
    external, folders = synthetic_external(args.run, freeze)
    factors, parsed = {}, 0
    for target, spec in R.TARGETS.items():
        table = R.FoamTable(R.FOLDER/spec["file"], spec["views"])          # closed: labels and the incident column only
        calibration = R.calibrate(table)
        factors[target] = dict(chosen_rule=calibration["chosen"], incident_misfit=calibration["misfit"],
                               size={rule: abs(value) for rule, value in calibration["factors"].items()})
        parsed += table.totals_parsed
    write_json(args.run/"freeze_addendum.json", dict(
        addendum_to=dict(file="freeze.json", sha256=sha(args.run/"freeze.json")),
        utc=datetime.now(timezone.utc).isoformat(),
        commit_before=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        reason="review_reviewer_claude.md, findings F1 to F5; accepted by the coordinator on 2 December 2026",
        unchanged="freeze.json, the frozen method, every comparator setting and every frozen runner",
        code_sha256={name: sha(ROOT/name) for name in CODE},
        comparator_external=external, comparator_external_from=dict(archive="synthetic/comparator_records.tar.gz", folders=folders),
        incident_factor_5ghz=factors, measured_scattered_values_parsed=parsed))
    print(json.dumps({target: f["size"] for target, f in factors.items()}), "scattered values parsed:", parsed)


if __name__ == "__main__":
    main()

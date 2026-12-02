"""Activity 37: the guard the results step must pass before the reading rule runs on measured scores.

1. The freeze addendum is committed and unchanged, and every file it hashes is unchanged on disk. That covers
   the reading rule itself, the figure script, the shared reader and the BIM operator, which the freeze did not hash.
2. Every measured BIM, MR-CSI and GauGal record names the same external code as the frozen synthetic runs:
   the eispy2d files, the CC-CSI commit, local edits and files, GauGal's commit and core files.
It reads records and hashes only: no map, no score, no truth.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXTERNAL = {  # what a record says about code outside this repository, by method folder
    "bim": lambda r: dict(eispy2d=r["settings"]["external_source_sha256"], operator=r["settings"]["source_sha256"]),
    "mrcsi": lambda r: {key: r["settings"]["package"][key] for key in ("commit", "changed_files", "diff_sha256", "file_sha256")},
    "gaugal": lambda r: dict(commit=r["settings"]["gaugal_commit"], tracked_changes=r["settings"]["gaugal_tracked_changes"],
                             core=r["settings"]["gaugal_core_sha256"]),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def committed(path):
    relative = str(Path(path).resolve().relative_to(ROOT))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", relative], cwd=ROOT, capture_output=True)
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", relative], cwd=ROOT, text=True).strip()
    return not tracked.returncode and not dirty


def check(addendum_path, maps):
    """Stop with the reason if the guard fails. Returns what was checked."""
    addendum = json.loads(Path(addendum_path).read_text())
    if not committed(addendum_path):
        raise SystemExit("Commit the freeze addendum before the reading rule runs.")
    changed = [name for name, digest in addendum["code_sha256"].items() if sha(ROOT/name) != digest]
    if changed:
        raise SystemExit(f"Changed since the addendum: {changed}")
    counted, problems = {}, []
    for method, extract in EXTERNAL.items():
        counted[method] = dict(records=0, failed_records=0)
        for path in sorted((Path(maps)/method).glob("*/record.json")):
            record = json.loads(path.read_text())
            counted[method]["records"] += 1
            if record.get("status") != "ok":
                counted[method]["failed_records"] += 1       # a failed run may hold no hashes; it is scored as background
                continue
            if extract(record) != addendum["comparator_external"][method]:
                problems.append(str(path))
    if problems:
        raise SystemExit(f"External code differs from the frozen synthetic runs in: {problems}")
    return dict(addendum_sha256=sha(addendum_path), code_files_checked=len(addendum["code_sha256"]), comparator_records=counted)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--addendum", type=Path, required=True)
    parser.add_argument("--maps", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.addendum, args.maps)))


if __name__ == "__main__":
    main()

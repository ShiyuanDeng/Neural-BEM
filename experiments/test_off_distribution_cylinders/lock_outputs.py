"""Activity 38: lock every method's outputs before any score, and pack the maps and records.

It lists every expected map with its hash, or as missing, and each record's status, into
outputs_manifest.json. The main run's scorer refuses to start until that file is committed and every
map still has the listed hash. It reads no truth.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/lock_outputs.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import subprocess
import tarfile

from experiments.test_off_distribution_cylinders import scenes as SC

RECORDS = ("record.json", "result.json", "trajectory/inference.json")      # small; the fit's checkpoints stay out
GROUPS_OF = {"fit": SC.FIT_GROUPS, "bim": SC.FIT_GROUPS, "selector": SC.FIT_GROUPS,
             "april": SC.NETWORK_GROUPS, "october": SC.NETWORK_GROUPS}


def expected(run_root):
    """Every (method, group, scene) that must have a map."""
    for method, groups in GROUPS_OF.items():
        for group in groups:
            for path in SC.input_files(run_root, group):
                yield method, group, path.stem


def status_of(run_root, method, group, scene):
    folder = SC.map_folder(run_root, method, group, scene)
    name = "result.json" if method == "fit" else "record.json"
    if not (folder/name).exists():
        return "no record"
    record = SC.read_json(folder/name)
    return str(record.get("status"))


def listing(run_root):
    rows = {}
    for method, group, scene in expected(run_root):
        path = SC.map_file(run_root, method, group, scene)
        rows[f"{method}/{group}/{scene}"] = dict(sha256=SC.file_sha(path) if path.exists() else None,
                                                 status=status_of(run_root, method, group, scene))
    return rows


def require_lock(run_root):
    """The main run scores only maps whose hashes are committed. The throwaway run needs no lock."""
    if run_root != SC.RUN:
        return None
    path = SC.RUN/"outputs_manifest.json"
    name = str(path.relative_to(SC.ROOT))
    if (not path.exists() or subprocess.run(["git", "ls-files", "--error-unmatch", name], cwd=SC.ROOT, capture_output=True).returncode
            or subprocess.check_output(["git", "status", "--porcelain", "--", name], cwd=SC.ROOT, text=True).strip()):
        raise SystemExit("outputs_manifest.json is not committed: lock the outputs first.")
    locked = SC.read_json(path)
    if locked["maps"] != listing(run_root):
        raise SystemExit("A map or a status differs from the committed outputs manifest.")
    return locked


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    rows = listing(run_root)
    missing = sorted(key for key, row in rows.items() if row["sha256"] is None)
    not_ok = sorted(key for key, row in rows.items() if row["sha256"] is not None and row["status"] in ("failed", "no record"))
    SC.write_json(run_root/"outputs_manifest.json", dict(
        schema="outputs-manifest/1", plan=SC.PLAN, maps_expected=len(rows), maps_present=len(rows)-len(missing),
        missing=missing, present_with_a_failed_record=not_ok, input_manifest_sha256=SC.file_sha(run_root/"inputs/manifest.json"), maps=rows))
    with tarfile.open(run_root/"inputs.tar.gz", "w:gz") as inputs:  # the very files the methods read; a rebuild has other zip dates
        for group in (*SC.GROUPS, *SC.VARIANTS):
            for path in SC.input_files(run_root, group):
                inputs.add(path, arcname=str(path.relative_to(run_root)))
    with tarfile.open(run_root/"maps.tar.gz", "w:gz") as maps, tarfile.open(run_root/"records.tar.gz", "w:gz") as records:
        for method, group, scene in expected(run_root):
            folder, path = SC.map_folder(run_root, method, group, scene), SC.map_file(run_root, method, group, scene)
            if path.exists():
                maps.add(path, arcname=str(path.relative_to(run_root)))
            for name in RECORDS:
                if (folder/name).exists():
                    records.add(folder/name, arcname=str((folder/name).relative_to(run_root)))
    print(f"{len(rows)} maps expected, {len(missing)} missing, {len(not_ok)} present with a failed record")
    for key in missing:
        print("   missing:", key)


if __name__ == "__main__":
    main()

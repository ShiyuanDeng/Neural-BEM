"""Activity 44: run a named activity 38 script on this activity's run folder, for one set of scenes.

No file of activity 38, 40, 42 or 43 is edited. The disc generator, the format check, the network, BIM
and committed-fit runners, the lock and the scorer are activity 38's code, byte for byte. This entry
drives them as activity 40's did, with one thing added: a second set of scenes, the ellipses.

1. One process handles one set. The set (discs or ellipses) is read from the command line (--set) before
   any module of activity 38 is imported.
2. Activity 38's network and BIM runners re-execute their own file in another python, which would lose
   everything set here. So this entry re-executes ITSELF in that python first, with its own arguments.
   (To read that python it imports run_networks or run_bim, which load the standard library only.)
3. configure() then sets, on activity 38's `scenes`: RUN, SEED, THROWAWAY_SEED, PLAN and FIT_GROUPS, and
   replaces the contents of lock_outputs.GROUPS_OF, in place, with the seven arms; `score` holds that dict.
   For the ellipse set RUN is the sub-folder ellipses/, and GROUPS, FIT_GROUPS and NETWORK_GROUPS are the
   two ellipse groups. They keep activity 38's names (control, eps_plus_1.0), so that its reading code
   finds its control group. `report` must be imported after this: it fixes its shifted groups at import.
   Both sets get one data set label, true of both, so that no input file names its set.
4. It sets sys.argv to the script's own options and calls the script's main().

make_scenes and check_format are activity 38's and are never called for the ellipse set; make_ellipses.py
writes that set. hash_truth writes the truth manifest of both sets, for the input commit; the score step
checks every truth file against it first.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/pipeline.py [--set discs|ellipses] SCRIPT [the script's options]
    SCRIPT: prepare | hash_truth | make_scenes | run_networks | check_format | run_bim | run_fit | lock_outputs | score
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import gzip
import importlib
import io
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
HERE = "experiments/test_repaired_birth_blind"
PACKAGE_38 = "experiments.test_off_distribution_cylinders"
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_test_the_repaired_birth_blind"
RUN_38 = RESULTS/"2026-12-02_test_off_distribution_cylinders"
RUN_40 = RESULTS/"2026-12-02_retest_look_ahead_fit_blind"
RUN_42 = RESULTS/"2026-12-02_start_bodies_inside_dense_discs"
RUN_43 = RESULTS/"2026-12-02_repair_the_weak_disc_birth"
OTHERS = {"38": RUN_38, "40": RUN_40, "42": RUN_42, "43": RUN_43}      # run folders this activity must leave as they are
PLAN = "docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md"
SEED, THROWAWAY_SEED, FALLBACK_SEED = 2026120244, 44000001, 2026120245
RESAMPLING_SEED = 20261202                      # every rule resamples geometries with the seed activities 38 to 43 wrote
SETS = ("discs", "ellipses")
ELLIPSES = "ellipses"                           # the sub-folder of the ellipse set, with the layout of a run folder
ELLIPSE_GROUPS = {"control": (0.0, 0.05), "eps_plus_1.0": (1.0, 0.05)}   # group -> permittivity shift, noise level
DATASET, NO_RELEASE = "simulated separated bodies, activity 44", "none: simulated, no archive"   # one label for both sets: true of both, naming neither
ELLIPSE_STREAM = 44                             # the ellipse draws are default_rng([seed, 44, geometry]); the discs keep 38
FITS = {"fit": "selector", "repaired": "selector_repaired"}             # each fit, and the selector on its map
NETWORKS = ("april", "october")
METHODS = (*FITS, *FITS.values(), *NETWORKS, "bim")
SCRIPTS = ("make_scenes", "run_networks", "check_format", "run_bim", "run_fit", "lock_outputs", "score")
DISCS_ONLY = ("make_scenes", "check_format")
# activity 38's files this run reads unchanged: step 0's ranges and acquisition, and the hand-made worst cases
FIXED = {"control_ranges.json": ("scenes", "control_ranges_sha256"), "acquisition.json": ("scenes", "acquisition_sha256"),
         "worst_cases/worst_cases.json": ("pixel_solver", "worst_cases_sha256")}
IGNORE = ("maps/\nthrowaway/maps/\nellipses/maps/\nellipses/throwaway/maps/\ntests/repaired_runner/\ntests/development_selector/\n"
          "tests/fine_solver/\n")
SNAPSHOT = RUN/"tests/run_folders_before.txt.gz"                 # every path of the four other run folders, with its time and size
TRUTH_MANIFEST = "inputs/truth_manifest.json"


def chosen_set(argv=None):
    """The set named on the command line, before anything of activity 38 is imported. Default: discs."""
    argv = sys.argv if argv is None else argv
    if "--set" not in argv:
        return "discs"
    which = argv[argv.index("--set")+1] if argv.index("--set")+1 < len(argv) else None
    if which not in SETS:
        raise SystemExit(f"--set takes one of {SETS}.")
    return which


def without_set(argv):
    """The arguments with `--set X` taken out."""
    if "--set" not in argv:
        return list(argv)
    at = argv.index("--set")
    return [*argv[:at], *argv[at+2:]]


def run_root_of(which, throwaway=False):
    base = RUN if which == "discs" else RUN/ELLIPSES
    return base/"throwaway" if throwaway else base


def configure(which=None):
    """Point activity 38's modules at one set of this activity, and return its scenes module."""
    which = which or chosen_set()
    SC = importlib.import_module(f"{PACKAGE_38}.scenes")
    LO = importlib.import_module(f"{PACKAGE_38}.lock_outputs")
    if getattr(SC, "set_of_activity_44", which) != which:
        raise SystemExit("One process handles one set of scenes.")
    SC.set_of_activity_44 = which
    SC.RUN, SC.SEED, SC.THROWAWAY_SEED, SC.PLAN = run_root_of(which), SEED, THROWAWAY_SEED, PLAN
    SC.DATASET, SC.NO_RELEASE = DATASET, NO_RELEASE              # write_observation reads both when it writes; no runner reads either
    if which == "ellipses":
        SC.GROUPS = dict(ELLIPSE_GROUPS)
        SC.NETWORK_GROUPS = tuple(SC.GROUPS)                       # no twin rows
    groups = tuple(SC.GROUPS)
    SC.FIT_GROUPS = groups                                         # no method runs on the locked-range rows
    methods = {**{m: groups for m in (*FITS, *FITS.values(), "bim")}, **{m: SC.NETWORK_GROUPS for m in NETWORKS}}
    LO.GROUPS_OF.clear()                                           # in place: the scorer holds the same dict
    LO.GROUPS_OF.update(methods)
    report = sys.modules.get(f"{PACKAGE_38}.report")               # it fixes its shifted groups when imported
    if report is not None and report.SHIFTED != tuple(g for g in SC.GROUPS if g != "control"):
        raise SystemExit("activity 38's report was imported before the set was chosen.")
    return SC


def members(archive):
    """Every file of a committed tarball: name -> bytes."""
    with tarfile.open(archive) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}


def saved_map(data):
    """The map of a saved prediction or map file, from its bytes, as stored."""
    import numpy as np
    with np.load(io.BytesIO(data), allow_pickle=False) as z:
        return z["relative_permittivity"]


def sha(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


def listing(folder):
    """Every file and folder under a run folder: path, modification time in ns, size."""
    return "".join(f"{p.relative_to(folder)}\t{p.stat().st_mtime_ns}\t{p.stat().st_size if p.is_file() else 0}\n" for p in sorted(folder.rglob("*")))


def listings():
    return "".join(f"{name}\t{line}\n" for name, folder in OTHERS.items() for line in listing(folder).splitlines())


def changed_in_other_run_folders():
    """What was created, removed or changed under the run folders of activities 38, 40, 42 and 43 since `prepare`: lines, and git's view."""
    before, now = set(gzip.decompress(SNAPSHOT.read_bytes()).decode().splitlines()), set(listings().splitlines())
    status = subprocess.check_output(["git", "status", "--porcelain", "--", *[str(f.relative_to(ROOT)) for f in OTHERS.values()]], cwd=ROOT, text=True).strip()
    return sorted(before ^ now), status


def prepare():
    """Copy activity 38's fixed files into both run roots, each checked against activity 38's freeze.

    Before that, once: list the four other run folders, so that a later test can show nothing in them changed."""
    SC = configure("discs")
    if not SNAPSHOT.exists():
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_bytes(gzip.compress(listings().encode(), mtime=0))
        print("listed the run folders of activities 38, 40, 42 and 43:", len(listings().splitlines()), "paths")
    freeze = SC.read_json(RUN_38/"freeze.json")
    for which in SETS:
        root = run_root_of(which)
        for name, (block, key) in FIXED.items():
            if SC.file_sha(RUN_38/name) != freeze[block][key]:
                raise SystemExit(f"{name} of activity 38 is not the file its freeze hashed.")
            (root/name).parent.mkdir(parents=True, exist_ok=True)
            if not (root/name).exists():
                shutil.copyfile(RUN_38/name, root/name)
            if SC.file_sha(root/name) != freeze[block][key]:
                raise SystemExit(f"{root/name} differs from activity 38's.")
            print(f"as in activity 38's freeze: {which}/{name}")
    if not (RUN/".gitignore").exists():
        (RUN/".gitignore").write_text(IGNORE)


def truth_files(root):
    """The scoring-only files of a run root: the drawn scenes and every truth array."""
    folder = root/"truth_scoring_only"
    return [folder/"scenes.json", *sorted(folder.glob("*/g*.npz"))]


def hash_truth(throwaway):
    """The truth manifest of both sets: the hash of each scenes.json and of every truth array. For the input commit."""
    import json
    for which in SETS:
        root = run_root_of(which, throwaway)
        files = truth_files(root)
        if not files[0].exists():
            raise SystemExit(f"{which}: no scenes yet.")
        out = root/TRUTH_MANIFEST
        if out.exists() and not throwaway:
            raise SystemExit(f"{out} exists: the truth of the main run is hashed once.")
        record = dict(schema="truth-manifest/1", plan=PLAN, set=which, note="hashes only: no method reads truth_scoring_only/",
                      files={str(p.relative_to(root)): sha(p.read_bytes()) for p in files})
        out.write_text(json.dumps(record, indent=1)+"\n")
        print(f"{which}: {len(files)} truth files hashed into {out}")


def check_truth(root, committed):
    """Refuse a set whose truth differs from its manifest. For the main run the manifest must be committed."""
    import json
    path = root/TRUTH_MANIFEST
    if not path.exists():
        raise SystemExit(f"{path}: no truth manifest; hash the truth before any run.")
    if committed:
        try:
            name = str(path.relative_to(ROOT))
        except ValueError:
            raise SystemExit("The truth manifest is not committed.")
        if (subprocess.run(["git", "ls-files", "--error-unmatch", name], cwd=ROOT, capture_output=True).returncode
                or subprocess.check_output(["git", "status", "--porcelain", "--", name], cwd=ROOT, text=True).strip()):
            raise SystemExit("The truth manifest is not committed.")
    listed = json.loads(path.read_text())["files"]
    now = {str(p.relative_to(root)): sha(p.read_bytes()) for p in truth_files(root) if p.exists()}
    if now != listed:
        different = sorted(n for n in set(now) | set(listed) if now.get(n) != listed.get(n))
        raise SystemExit(f"Truth files differ from the truth manifest: {different[:5]}")
    return len(listed)


def interpreter(script, options):
    """The python activity 38's script would re-execute itself in, or None. Nothing is configured yet."""
    if script not in ("run_bim", "run_networks"):
        return None
    module = importlib.import_module(f"{PACKAGE_38}.{script}")    # standard library only at import
    if script == "run_bim":
        return module.PYTHON
    if "--release" not in options[:-1]:
        raise SystemExit("run_networks needs --release april|october")
    return module.PYTHON[options[options.index("--release")+1]]


def main():
    which, args = chosen_set(), without_set(sys.argv[1:])
    if not args or args[0] not in (*SCRIPTS, "prepare", "hash_truth"):
        raise SystemExit(__doc__)
    script, options = args[0], args[1:]
    if script == "prepare":
        return prepare()
    if script == "hash_truth":
        return hash_truth("--throwaway" in options)
    if which == "ellipses" and script in DISCS_ONLY:
        raise SystemExit(f"{script} is activity 38's and makes or checks discs: it is never called for the ellipse set.")
    wanted = interpreter(script, options)
    if wanted and sys.executable != wanted:
        os.execv(wanted, [wanted, "-B", __file__, *sys.argv[1:]])
    SC = configure(which)
    if script == "score":
        throwaway = "--throwaway" in options
        print(f"{which}: {check_truth(SC.root(throwaway), committed=not throwaway)} truth files equal the truth manifest")
    module = importlib.import_module(f"{PACKAGE_38}.{script}")
    sys.argv = [module.__file__, *options]
    return module.main()


if __name__ == "__main__":
    sys.exit(main())

"""Activity 40: run a named activity 38 script on this activity's run folder, seeds and methods.

No file of activity 38 is edited. The generator, the format check, the network, BIM and committed-fit
runners, the lock and the scorer are activity 38's code, byte for byte. This entry drives them in a
fixed order:

1. It reads which python the named script asks for. Activity 38's network and BIM runners re-execute
   their own file in another python, which would lose everything set here. So this entry re-executes
   ITSELF in that python first, with its own arguments, before `scenes` is imported or anything is set.
   (To read that python it imports run_networks or run_bim, which load the standard library only.)
2. In that python, configure() imports activity 38's `scenes` and `lock_outputs` and sets, on `scenes`:
   RUN (this activity's folder), SEED, THROWAWAY_SEED, PLAN, and FIT_GROUPS = the five groups, so that
   no method runs on the locked-range rows. In `lock_outputs` it replaces the contents of GROUPS_OF, in
   place, with this activity's seven arms; `score` holds that same dict.
3. It sets sys.argv to the script's own options and calls the script's main(). The script's own check
   of the interpreter now passes, so it does not re-execute.

The generator still writes the locked-range input files; nothing reads them. `report.SEED` is set where
`report` is used (read.py, freeze.py), after configure(): see read.py.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/retest_look_ahead_fit_blind/pipeline.py SCRIPT [the script's options]
    SCRIPT: prepare | make_scenes | run_networks | check_format | run_bim | run_fit | lock_outputs | score
Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import importlib
import io
import os
import shutil
import sys
import tarfile
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
HERE = "experiments/retest_look_ahead_fit_blind"
PACKAGE_38 = "experiments.test_off_distribution_cylinders"
RUN = ROOT/"results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind"
RUN_38 = ROOT/"results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders"
RUN_39 = ROOT/"results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs"
PLAN = "docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md"
SEED, THROWAWAY_SEED, FALLBACK_SEED = 20261240, 40000001, 20261241
RESAMPLING_SEED = 20261202                      # both rules resample geometries with the seed activities 38 and 39 wrote
FITS = {"fit": "selector", "look_ahead": "selector_look_ahead"}     # each fit, and the selector on its map
NETWORKS = ("april", "october")
METHODS = (*FITS, *FITS.values(), *NETWORKS, "bim")
SCRIPTS = ("make_scenes", "run_networks", "check_format", "run_bim", "run_fit", "lock_outputs", "score")
# activity 38's files this run reads unchanged: step 0's ranges and acquisition, and the hand-made worst cases
FIXED = {"control_ranges.json": ("scenes", "control_ranges_sha256"), "acquisition.json": ("scenes", "acquisition_sha256"),
         "worst_cases/worst_cases.json": ("pixel_solver", "worst_cases_sha256")}
IGNORE = "maps/\nthrowaway/maps/\ntests/look_ahead_runner/\ntests/development_selector/\n"
SNAPSHOT_38 = RUN/"tests/activity_38_run_folder_before.txt.gz"   # every path of activity 38's run folder, with its time and size


def configure(run=RUN, seed=SEED, throwaway_seed=THROWAWAY_SEED, plan=PLAN):
    """Point activity 38's modules at this activity, and return its scenes module."""
    SC = importlib.import_module(f"{PACKAGE_38}.scenes")
    LO = importlib.import_module(f"{PACKAGE_38}.lock_outputs")
    SC.RUN, SC.SEED, SC.THROWAWAY_SEED, SC.PLAN = Path(run), seed, throwaway_seed, plan
    groups = tuple(SC.GROUPS)
    SC.FIT_GROUPS = groups                                         # no method runs on the locked-range rows
    methods = {**{m: groups for m in (*FITS, *FITS.values(), "bim")}, **{m: SC.NETWORK_GROUPS for m in NETWORKS}}
    LO.GROUPS_OF.clear()                                           # in place: the scorer holds the same dict
    LO.GROUPS_OF.update(methods)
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


def listing_38():
    """Every file and folder under activity 38's run folder: path, modification time in ns, size."""
    paths = sorted(RUN_38.rglob("*"))
    return "".join(f"{p.relative_to(RUN_38)}\t{p.stat().st_mtime_ns}\t{p.stat().st_size if p.is_file() else 0}\n" for p in paths)


def changed_in_activity_38():
    """What was created, removed or changed under activity 38's run folder since `prepare`: lines, and git's view."""
    import gzip
    import subprocess
    before, now = set(gzip.decompress(SNAPSHOT_38.read_bytes()).decode().splitlines()), set(listing_38().splitlines())
    status = subprocess.check_output(["git", "status", "--porcelain", "--", str(RUN_38.relative_to(ROOT))], cwd=ROOT, text=True).strip()
    return sorted(before ^ now), status


def prepare():
    """Copy activity 38's fixed files into the run folder, each checked against activity 38's freeze.

    Before that, once: list activity 38's run folder, so that a later test can show nothing in it changed."""
    import gzip
    SC = configure()
    if not SNAPSHOT_38.exists():
        SNAPSHOT_38.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT_38.write_bytes(gzip.compress(listing_38().encode(), mtime=0))
        print("listed activity 38's run folder:", len(listing_38().splitlines()), "paths")
    freeze = SC.read_json(RUN_38/"freeze.json")
    for name, (block, key) in FIXED.items():
        if SC.file_sha(RUN_38/name) != freeze[block][key]:
            raise SystemExit(f"{name} of activity 38 is not the file its freeze hashed.")
        (RUN/name).parent.mkdir(parents=True, exist_ok=True)
        if not (RUN/name).exists():
            shutil.copyfile(RUN_38/name, RUN/name)
        if SC.file_sha(RUN/name) != freeze[block][key]:
            raise SystemExit(f"{RUN/name} differs from activity 38's.")
        print("as in activity 38's freeze:", name)
    if not (RUN/".gitignore").exists():
        (RUN/".gitignore").write_text(IGNORE)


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
    if len(sys.argv) < 2 or sys.argv[1] not in (*SCRIPTS, "prepare"):
        raise SystemExit(__doc__)
    script, options = sys.argv[1], sys.argv[2:]
    if script == "prepare":
        return prepare()
    wanted = interpreter(script, options)
    if wanted and sys.executable != wanted:
        os.execv(wanted, [wanted, "-B", __file__, *sys.argv[1:]])
    configure()
    module = importlib.import_module(f"{PACKAGE_38}.{script}")
    sys.argv = [module.__file__, *options]
    return module.main()


if __name__ == "__main__":
    sys.exit(main())

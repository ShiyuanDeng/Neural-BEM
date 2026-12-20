"""Plan 05 of assess_shape_tracking_ideas: the frozen joined fit on unopened frequencies of the foam targets.

A block is one target at one frequency, all its views. For each block, in the plan's order:
  1. export its rows (the only step that opens scattered values; it needs a committed freeze and a go);
  2. one scene per row by activity 37's single-view fit, unchanged;
  3. the six candidate starts of activity 04 from each scene, and the joined fit of all views.
Steps 2 and 3 call activity 37's and activity 04's code as it is. This module only names the folders of the
new rows and scenes, and keeps the count of fits inside the budget. It reads no truth and no scoring code;
the choice by misfit and the scores are in a separate step after the freeze of the maps.
Plan: docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.unopened freeze --run-date 2026-12-20
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.unopened run --run-date 2026-12-20 --go "<the go, in its words>" --workers 4
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.unopened list --run-date 2026-12-20
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import run_fit as S  # noqa: E402

# The plan's blocks, in its order: target, GHz. 5 GHz is never a block: those rows were scored before.
BLOCKS = (("FoamDielInt", 4.), ("FoamDielInt", 6.), ("FoamDielExt", 4.), ("FoamDielExt", 6.), ("FoamTwinDiel", 4.))
BUDGET = 150                                            # our fits: single-view fits and joined fits
OPENED_BEFORE = 5.                                      # GHz
MODULE = "experiments/join_measured_views/unopened.py"
SOLVERS_AT = "20c1257fb"                                # the last commit under solvers/, before activity 37
FROZEN = (MODULE, "experiments/join_measured_views/comparators.py", "experiments/join_measured_views/run_mrcsi_views.m",
          "experiments/join_measured_views/score_unopened.py", "experiments/test_measured_fresnel_targets/run_mrcsi.py",
          "experiments/test_measured_fresnel_targets/run_mrcsi.m", "experiments/test_measured_fresnel_targets/run_bim.py",
          "experiments/test_measured_fresnel_targets/run_gaugal.py", "experiments/test_measured_fresnel_targets/truth.py",
          "experiments/join_measured_views/candidates.py", "experiments/join_measured_views/run.py",
          "experiments/test_measured_fresnel_targets/run_fit.py", "experiments/test_measured_fresnel_targets/fresnel_rows.py",
          "solvers/bem_inverse/region_fit.py", "solvers/bem_inverse/region_update.py", "solvers/bem_inverse/region_scene.py",
          "solvers/bem_inverse/inclusion_geometry.py", "solvers/bem_inverse/single_view.py", "solvers/bem_inverse/c9_lm.py",
          "solvers/bem_inverse/inclusion_score.py", "solvers/bem_inverse/bounded_inclusion.py")
ACTIVITY_04 = J.OUT/"2026-12-20_test_start_topologies"
GAUGAL = Path.home()/"Gau-Gal"
_context = dict(rows=None, scenes=None)                 # where the block in hand keeps its rows and its single-view scenes
_cache = {}


def band(ghz):
    return f"{ghz:g}GHz"


def block_name(target, ghz):
    return f"{target}_{band(ghz)}"


def folders(run, ghz):
    """The rows, the single-view fits and the joined fits of one frequency, under the run folder."""
    run = Path(run)
    return dict(rows=run/"inputs"/band(ghz), single=run/"single_view"/band(ghz), joined=run/"joined"/band(ghz))


def _scene(target, view):
    """As ``candidates.saved_scene``, from the folder of the block in hand."""
    from bem_inverse.region_scene import RegionScene
    path = Path(_context["scenes"])/C.case(target, view)/"receipts/inference.json"
    key = ("scene", str(path))
    if key not in _cache:
        record = json.loads(path.read_text())["scene"]
        _cache[key] = (None if record is None else RegionScene.from_record(record)), J.sha256(path)
    return _cache[key]


def _row(target, view):
    """As ``candidates._rows``, from the folder of the block in hand."""
    path = Path(_context["rows"])/f"{C.case(target, view)}.npz"
    key = ("row", str(path))
    if key not in _cache:
        row = R.read_row(path)
        _cache[key] = (row, R.observation(row))
    return _cache[key]


def use(rows, scenes):
    """Point activity 04's builders and fit at a block's rows and scenes. Nothing else of that module changes."""
    _context.update(rows=str(rows), scenes=str(scenes))
    C.saved_scene, C._rows = _scene, _row


def slots(target, ghz=None):
    """Activity 04's Part B slots of one target, from the scenes in hand; no fit of another run is reused."""
    out, seen = [], {}
    for candidate, needs in C.CANDIDATES.items():
        for view in range(1, C.TARGETS[target]+1):
            saved, _ = C.saved_scene(target, view)
            if saved is None or len(saved.interfaces) < needs:
                continue
            slot = dict(part="part_b", target=target, name=candidate, view=view, start=candidate, views=C.views(target, view))
            if ghz is not None:
                slot["ghz"] = ghz
            try:
                start = C.build(saved, candidate)
            except ValueError as error:
                out.append(dict(slot, kind="no_valid_start", reason=str(error)))
                continue
            record = start.to_record()
            same = next((where for other, where in seen.setdefault(view, []) if other == record), None)
            if same is not None:
                out.append(dict(slot, kind="pointer", same_as=same, points_to=None))
                continue
            reason = C.refusal(start, C.observations(target, slot["views"])[1])
            out.append(dict(slot, kind="fit" if reason is None else "no_valid_start", reason=reason))
            if reason is None:
                seen[view].append((record, candidate))
    return out


def gaugal_config(target, ghz):
    """The plan's rule, fixed before any row is opened: GauGal's config file for a block, and its label."""
    short = dict(FoamDielInt="int", FoamDielExt="ext", FoamTwinDiel="twin")[target]
    if ghz == 4.:
        return f"configs/fresnel_{short}_4ghz.json", "its authors' 4 GHz config, tuned by them on these rows"
    return f"configs/fresnel_{short}_5ghz.json", f"our transfer: its authors' 5 GHz config with the frequency set to {ghz:g} GHz"


def fits_whole(spent, needed, budget=BUDGET):
    """The plan's budget rule: a block's joined fits run only if all of them fit into what is left."""
    return spent+needed <= budget


def joined(job):
    """One slot of a block through activity 04's ``run``, with the block's frequency added to its record."""
    slot, output, rows, scenes = dict(job[0]), Path(job[1]), job[2], job[3]
    use(rows, scenes)
    if slot["kind"] == "pointer" and slot.get("points_to") is None:
        same = output.parents[1]/slot["same_as"]/C.slot_name(slot["same_as"], slot["view"])
        slot["points_to"] = str(same.relative_to(J.OUT)) if J.OUT in same.parents else str(same)
    overrides = job[4] if len(job) > 4 else {}
    done = C.run((slot, str(output), overrides))
    path = output/"record.json"
    record = json.loads(path.read_text())
    record.update(frequency_ghz=slot.get("ghz"), block=None if slot.get("ghz") is None else block_name(slot["target"], slot["ghz"]))
    record.setdefault("source_sha256", {})[MODULE] = J.sha256(J.ROOT/MODULE)
    path.write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return done


def code_hashes():
    return {path: J.sha256(J.ROOT/path) for path in FROZEN}


def unchanged_since_activity_04():
    """The modules a joined fit runs through, against the hashes in one of activity 04's fit records."""
    record = json.loads((ACTIVITY_04/"part_b/FoamDielExt/own/own_tx01/record.json").read_text())
    return [path for path, digest in record["source_sha256"].items() if J.sha256(J.ROOT/path) != digest]


def freeze(run):
    """Write the freeze: the code and the tables as they must be when the first row is opened."""
    run = Path(run)
    run.mkdir(parents=True, exist_ok=True)
    changed = unchanged_since_activity_04()
    if changed:
        raise SystemExit(f"These modules changed since activity 04's fits: {changed}")
    if not solvers_unchanged():
        raise SystemExit(f"Something under solvers/ changed since {SOLVERS_AT}.")
    content = dict(frozen=True, plan="docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md",
                   blocks=[list(block) for block in BLOCKS], budget=BUDGET, code_sha256=code_hashes(), solvers_unchanged_since=SOLVERS_AT,
                   gaugal_configs={block_name(t, g): dict(zip(("config", "label"), gaugal_config(t, g))) for t, g in BLOCKS},
                   comparator_settings=dict(mrcsi=dict(iterations=2048, threads=4), bim=dict(updates=10, cutoff=.02)),
                   tables_sha256={target: R.TARGETS[target]["sha256"] for target in C.TARGETS},
                   utc=datetime.now(timezone.utc).isoformat())
    (run/"freeze.json").write_text(json.dumps(content, indent=2)+"\n")
    return run/"freeze.json"


def pushed(relative):
    """True when the file is tracked, unchanged, and its last commit is on the remote branch."""
    def git(*words, check=True):
        return subprocess.run(["git", *words], cwd=J.ROOT, capture_output=True, text=True, check=check)
    if git("ls-files", "--error-unmatch", relative, check=False).returncode or git("status", "--porcelain", "--", relative).stdout.strip():
        return False
    commit = git("log", "-1", "--format=%H", "--", relative).stdout.strip()
    git("fetch", "-q", "origin", "organised", check=False)
    return bool(commit) and git("merge-base", "--is-ancestor", commit, "origin/organised", check=False).returncode == 0


def solvers_unchanged():
    return subprocess.run(["git", "diff", "--quiet", SOLVERS_AT, "--", "solvers/"], cwd=J.ROOT).returncode == 0


def check_freeze(path):
    """The freeze must be committed, pushed, unchanged, and match the code on disk. Returns it and its hash."""
    path = Path(path)
    content = json.loads(path.read_text())
    if content.get("frozen") is not True:
        raise SystemExit("The freeze file does not say frozen.")
    if not pushed(str(path.resolve().relative_to(J.ROOT))):
        raise SystemExit("Commit and push the freeze file before any row is opened.")
    changed = [name for name, digest in content["code_sha256"].items() if J.sha256(J.ROOT/name) != digest]
    if changed:
        raise SystemExit(f"Code changed since the freeze: {changed}")
    if not solvers_unchanged():
        raise SystemExit(f"Something under solvers/ changed since {SOLVERS_AT}.")
    return content, hashlib.sha256(path.read_bytes()).hexdigest()


def export(run, target, ghz, go, frozen):
    """Open one table at one frequency and write its rows. The only place a scattered value is parsed."""
    if not go or not go.strip():
        raise SystemExit("No row is opened without the coordinator's go, in its words.")
    if ghz == OPENED_BEFORE or (target, ghz) not in BLOCKS:
        raise SystemExit(f"{block_name(target, ghz)} is not a block of the plan.")
    spec = R.TARGETS[target]
    folder = folders(run, ghz)["rows"]
    folder.mkdir(parents=True, exist_ok=True)
    table = R.FoamTable(R.FOLDER/spec["file"], spec["views"], scattered_open=True)
    if table.sha256 != spec["sha256"] or table.sha256 != frozen["tables_sha256"][target]:
        raise SystemExit(f"{target}: the table is not the frozen one.")
    checks = table.check(ghz)
    if not checks["passes"]:
        raise SystemExit(f"{block_name(target, ghz)}: the label checks fail: {checks}")
    calibration = R.calibrate(table, ghz)
    rows = {}
    for view in range(1, spec["views"]+1):
        case = C.case(target, view)
        rows[case] = R.write_row(folder/f"{case}.npz", case, target, view, table, calibration, ghz)
    if table.totals_parsed != R.RECEIVERS*spec["views"]:
        raise SystemExit(f"{block_name(target, ghz)}: {table.totals_parsed} values were parsed, not {R.RECEIVERS*spec['views']}.")
    manifest = dict(schema=R.SCHEMA, block=block_name(target, ghz), frequency_ghz=ghz, coordinator_go=go,
                    utc=datetime.now(timezone.utc).isoformat(), table_sha256=table.sha256, checks=checks,
                    rule=calibration["chosen"], tie=calibration["tie"], incident_misfit=calibration["misfit"],
                    factor=[calibration["factor"].real, calibration["factor"].imag],
                    scattered_values_parsed=table.totals_parsed, rows=rows)
    (folder/f"manifest_{target}.json").write_text(json.dumps(manifest, indent=2)+"\n")
    return manifest


def run_all(run, go, workers):
    """Every block in order, inside the budget. A block already done is skipped; nothing is repeated."""
    run = Path(run)
    frozen, digest = check_freeze(run/"freeze.json")
    state_path = run/"blocks.json"
    state = json.loads(state_path.read_text()) if state_path.is_file() else dict(freeze_sha256=digest, spent=0, blocks={})

    def save():
        state_path.write_text(json.dumps(state, indent=2)+"\n")

    for target, ghz in BLOCKS:
        name, where = block_name(target, ghz), folders(run, ghz)
        row = state["blocks"].setdefault(name, dict(status="waiting"))
        if row["status"] in ("done", "left out"):
            continue
        views = R.TARGETS[target]["views"]
        if row["status"] == "waiting":
            if not fits_whole(state["spent"], views+1):
                row.update(status="left out", reason=f"{views} single-view fits and one joined fit do not fit into {BUDGET-state['spent']}")
                save()
                continue
            row["export"] = {k: v for k, v in export(run, target, ghz, go, frozen).items() if k != "rows"}
            row["status"] = "exported"
            save()
        if row["status"] == "exported":
            jobs = [(str(where["rows"]/f"{C.case(target, view)}.npz"), str(where["single"]/"boundary_fit"/C.case(target, view)), "plain")
                    for view in range(1, views+1) if not (where["single"]/"boundary_fit"/C.case(target, view)).exists()]
            (where["single"]/"boundary_fit").mkdir(parents=True, exist_ok=True)
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for done in pool.map(S.run, jobs):
                    print(name, "single view", *done, flush=True)
            state["spent"] += views
            row.update(status="single views fitted", single_view_fits=views)
            save()
        use(where["rows"], where["single"]/"boundary_fit")
        listed = slots(target, ghz)
        needed = sum(slot["kind"] == "fit" for slot in listed)
        row.update(slots={kind: sum(slot["kind"] == kind for slot in listed) for kind in ("fit", "pointer", "no_valid_start")})
        if row["status"] == "single views fitted":
            if not fits_whole(state["spent"], needed):
                row.update(status="left out", reason=f"{needed} joined fits do not fit into {BUDGET-state['spent']}")
                save()
                continue
            state["spent"] += needed
            row["status"] = "joined fits running"
            save()
        jobs = []
        for slot in listed:
            output = where["joined"]/C.folder_of(slot)
            if output.exists():
                continue
            output.parent.mkdir(parents=True, exist_ok=True)
            jobs.append((slot, str(output), str(where["rows"]), str(where["single"]/"boundary_fit")))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for done in pool.map(joined, jobs):
                print(name, *done, flush=True)
        row.update(status="done", joined_fits=needed)
        save()
    return state


def run_comparators(run):
    """MR-CSI, BIM and GauGal on all views of every block that ran, one after another. A run that exists is not repeated."""
    run = Path(run)
    check_freeze(run/"freeze.json")
    state = json.loads((run/"blocks.json").read_text())
    quiet = {key: value for key, value in os.environ.items() if not key.endswith("_NUM_THREADS")}   # each runner sets its own threads
    env = dict(quiet, PYTHONPATH=f"solvers:.:{GAUGAL/'src'}")
    for target, ghz in BLOCKS:
        name = block_name(target, ghz)
        if state["blocks"].get(name, {}).get("status") != "done":
            continue
        rows = [str(folders(run, ghz)["rows"]/f"{C.case(target, view)}.npz") for view in range(1, R.TARGETS[target]["views"]+1)]
        config, label = gaugal_config(target, ghz)
        for method, extra in (("mrcsi", ["--iterations", "2048", "--threads", "4"]), ("bim", ["--updates", "10", "--cutoff", "0.02"]),
                              ("gaugal", ["--config", config, "--label", label])):
            output = run/"comparators"/band(ghz)/method/target
            if output.exists():
                continue
            output.parent.mkdir(parents=True, exist_ok=True)
            done = subprocess.run([sys.executable, "-m", "experiments.join_measured_views.comparators", method, "--rows", *rows,
                                   "--output", str(output), *extra], cwd=J.ROOT, env=env, capture_output=True, text=True)
            print(name, method, done.stdout.strip().splitlines()[-1:] or done.stderr.strip().splitlines()[-3:], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("freeze", "run", "comparators", "list"))
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--go", help="the coordinator's go, in its words; needed to open any row")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    run = J.OUT/f"{args.run_date}_test_unopened_frequencies"
    if args.step == "freeze":
        print(freeze(run))
    elif args.step == "run":
        if not args.go:
            parser.error("--go is required to open rows")
        state = run_all(run, args.go, args.workers)
        print(json.dumps({name: row["status"] for name, row in state["blocks"].items()}), "spent", state["spent"])
    elif args.step == "comparators":
        run_comparators(run)
    else:
        for target, ghz in BLOCKS:
            where = folders(run, ghz)
            if not (where["single"]/"boundary_fit"/C.case(target, 1)/"record.json").is_file():
                print(block_name(target, ghz), "no single-view fits yet")
                continue
            use(where["rows"], where["single"]/"boundary_fit")
            for slot in slots(target, ghz):
                print(block_name(target, ghz), C.slot_name(slot["name"], slot["view"]), slot["kind"], slot.get("reason") or "")


if __name__ == "__main__":
    main()

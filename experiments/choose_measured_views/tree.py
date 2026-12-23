"""E1 of choose_measurements_actively: every way to add one, two and three measured views of FoamDielInt.

One fit is (start kind, first view j, row set S): activity 04's fit, through its own call
(``experiments.join_measured_views.candidates.run``): the start built from view j's saved single-view
scene, the band-1 warm-up on row j, then band 2 on all rows of S. Rows are ordered j first, then the
others going up in view number from j, so ``host_2views`` is (hosted, j, {j, j+2}).

The tree: hosted starts on every set of one to four views, lone starts on every set of one to three,
from every view of the set. 32 of the 744 fits are activity 04's saved Part A fits; they run first and
must repeat the saved records exactly (the base check), or nothing else runs. The maps are compared
as arrays, not by file hash: map.npz also stores the fit's name, and this tree names its fits its own way.

It reads row files and saved scenes and nothing else: no truth, no scoring code.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.tree --list
    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.tree --run-date 2026-12-23 --base-check --workers 8
    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.tree --run-date 2026-12-23 --all --workers 8
    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.tree --run-date 2026-12-23 --collect
"""
import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"results/active_sensing"
TARGET, VIEWS = "FoamDielInt", 8
LARGEST = dict(hosted=4, lone=3)                       # start kind -> the largest row set fitted
SAVED = J.OUT/"2026-12-20_test_start_topologies/part_a"/TARGET       # activity 04, Part A: read only
# Activity 04's arm -> (start kind, offsets of its rows from the first view).
ARMS = dict(host_1view=("hosted", (0,)), host_2views=("hosted", (0, 2)), host_4views=("hosted", (0, 2, 4, 6)),
            lone_2views=("lone", (0, 2)))
SAME = ("scene", "fit_scene", "stop_reason", "work_units", "accepted_states", "kept", "relative_misfit_by_view")
MAP_IMAGE, MAP_FIT_NAME = "relative_permittivity", "case_id"        # entries of map.npz
MODULE = "experiments/choose_measured_views/tree.py"


def run_folder(run_date, throwaway=False):
    return OUT/f"{run_date}_choose_measured_views{'_throwaway' if throwaway else ''}"


def ordered(first, members):
    """The rows of a fit: the start's own view first, then the others going up in view number from it."""
    members = set(members)
    if first not in members:
        raise ValueError("The first view must be one of the rows.")
    return [view for view in ((first-1+step) % VIEWS+1 for step in range(VIEWS)) if view in members]


def label(kind, first, members):
    return f"{kind}_tx{first:02d}_rows{''.join(str(view) for view in ordered(first, members))}"


def slot(kind, first, members):
    """The slot ``candidates.run`` takes: activity 04's record fields, with this tree's name."""
    rows = ordered(first, members)
    return dict(part="tree", target=TARGET, name=kind, view=first, start=kind, views=rows, kind="fit",
                label=label(kind, first, members))


def slots():
    """Every fit of the tree: smaller row sets first, hosted before lone."""
    out = []
    for size in range(1, max(LARGEST.values())+1):
        for kind, largest in LARGEST.items():
            if size > largest:
                continue
            for members in combinations(range(1, VIEWS+1), size):
                out.extend(slot(kind, first, members) for first in members)
    return out


def saved_fits():
    """Activity 04's 32 Part A fits as (slot, path of the saved record)."""
    out = []
    for arm, (kind, offsets) in ARMS.items():
        for first in range(1, VIEWS+1):
            members = [(first-1+offset) % VIEWS+1 for offset in offsets]
            out.append((slot(kind, first, members), SAVED/arm/f"{arm}_tx{first:02d}"/"record.json"))
    return out


def folder_of(item):
    return Path("tree")/item["name"]/item["label"]


def without_seconds(stages):
    return [{key: ({k: v for k, v in value.items() if k != "seconds"} if key == "work" else value)
             for key, value in stage.items()} for stage in stages]


def same_map(new, old):
    """Do two map files hold the same image? Every entry but the fit's name: same shape, type and every value.

    The file hash cannot say: ``case_id`` holds the fit's name (``hosted`` here, ``host_1view`` in activity 04),
    so two files with the same image hash differently. A missing file or a missing image is not the same.
    """
    new, old = Path(new), Path(old)
    if not (new.is_file() and old.is_file()):
        return False
    with np.load(new, allow_pickle=False) as a, np.load(old, allow_pickle=False) as b:
        entries = set(a.files)-{MAP_FIT_NAME}
        if entries != set(b.files)-{MAP_FIT_NAME} or MAP_IMAGE not in entries:
            return False
        return all(a[key].shape == b[key].shape and a[key].dtype == b[key].dtype and np.array_equal(a[key], b[key])
                   for key in entries)


def same_as_saved(new, old, new_map, old_map):
    """Field by field: does a fit of this run repeat a saved record, and its map the saved map? Wall time is left out."""
    same = {key: new.get(key) == old.get(key) for key in SAME}
    same["map"] = same_map(new_map, old_map)
    same["stages"] = without_seconds(new.get("stages") or []) == without_seconds(old.get("stages") or [])
    same["views"] = new.get("views") == old.get("views")
    same["start"] = (new.get("start") or {}).get("scene") == (old.get("start") or {}).get("scene")
    return same


def fit(job):
    """One fit in its folder; a fit whose record exists is skipped; nothing starts once the stop file exists."""
    item, folder = job
    folder = Path(folder)
    target = folder/folder_of(item)
    if (target/"record.json").is_file():
        return item["label"], "kept", None
    if (folder/"stop").exists():
        return item["label"], "not started: stop file", None
    if target.exists():
        return item["label"], "has a folder and no record: left alone", None
    target.parent.mkdir(parents=True, exist_ok=True)
    done = C.run((item, str(target)))
    return item["label"], done[3], done[6]


def base_check(folder):
    """Each of activity 04's 32 saved fits against this run's fit of the same slot. None where not yet run."""
    rows = []
    for item, saved in saved_fits():
        mine = folder/folder_of(item)/"record.json"
        if not mine.is_file():
            rows.append(dict(label=item["label"], saved=str(saved.relative_to(ROOT)), exact=None))
            continue
        same = same_as_saved(json.loads(mine.read_text()), json.loads(saved.read_text()),
                             mine.with_name("map.npz"), saved.with_name("map.npz"))
        rows.append(dict(label=item["label"], saved=str(saved.relative_to(ROOT)), exact=all(same.values()), same=same))
    return rows


def final_work(folder, item):
    """The work of a whole fit, from its receipt. A stage that the work limit cut short is in no stage record."""
    return json.loads((folder/folder_of(item)/"receipts/result.json").read_text())["work"]


def compact(record, item, work):
    """What the scores and the report need of one fit, without receipts or maps. ``work``: its ``final_work``."""
    out = dict(label=item["label"], kind=item["name"], first=item["view"], rows=item["views"], status=record["status"])
    if record["status"] != "ok":
        return dict(out, reason=record.get("reason") or (record.get("error") or "")[-400:])
    misfit = record["relative_misfit_by_view"]
    return dict(out, stop_reason=record["stop_reason"], last_stage=record["stages"][-1]["reason"] if record["stages"] else None,
                kept=record["kept"], kept_reason=record["kept_reason"], work_units=record["work_units"],
                solves=sum(work["solves"].values()), reciprocal_batches=sum(work["reciprocal_batches"].values()),
                wall_seconds=record["wall_seconds"], peak_memory_gib=record["peak_memory_gib"],
                scene=record["scene"], start_scene=record["start"]["scene"],
                misfit_by_view=misfit["start"] if record["kept"] == "start" else misfit["offered"],
                bodies=record["bodies"], map_sha256=record["map_sha256"])


def warmup_scene(folder, item):
    """Where the band-1 warm-up on the first row ended: the last accepted state of that stage. None if no stage."""
    accepted = json.loads((folder/folder_of(item)/"receipts/accepted.json").read_text())
    states = [row for row in accepted if row["stage"] == "warmup_real"]
    return states[-1]["scene"] if states else None


def collect(folder):
    """One compact record per fit of the tree, plus each one-row hosted fit's warm-up end, in one file."""
    fits, missing = [], []
    for item in slots():
        path = folder/folder_of(item)/"record.json"
        if not path.is_file():
            missing.append(item["label"])
            continue
        record = json.loads(path.read_text())
        row = compact(record, item, final_work(folder, item) if record["status"] == "ok" else None)
        if item["name"] == "hosted" and len(item["views"]) == 1 and row["status"] == "ok":
            row["warmup_scene"] = warmup_scene(folder, item)
        fits.append(row)
    out = dict(run=folder.name, module_sha256=hashlib.sha256((ROOT/MODULE).read_bytes()).hexdigest(),
               source=C.provenance(), fits=fits, missing=missing, base_check=base_check(folder))
    (folder/"tree_fits.json").write_text(json.dumps(out, allow_nan=False)+"\n")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print every fit of the tree and the counts, and stop")
    parser.add_argument("--run-date", help="the run folder's date, so that a run crossing midnight keeps one folder")
    parser.add_argument("--base-check", action="store_true", help="run activity 04's 32 saved fits again; exits 1 unless all repeat")
    parser.add_argument("--all", action="store_true", help="every fit that has no record yet; needs the base check")
    parser.add_argument("--collect", action="store_true", help="write tree_fits.json from the records; no fit")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true", help="write under the throwaway folder")
    args = parser.parse_args()
    if args.list:
        listed = slots()
        for item in listed:
            print(item["label"])
        for kind in LARGEST:
            sizes = [sum(1 for item in listed if item["name"] == kind and len(item["views"]) == size) for size in range(1, 5)]
            print(f"{kind}: {sizes} = {sum(sizes)}")
        print(f"all: {len(listed)} fits; {len(saved_fits())} of them repeat activity 04's saved fits")
        return
    if not args.run_date:
        parser.error("--run-date is required")
    folder = run_folder(args.run_date, args.throwaway)
    folder.mkdir(parents=True, exist_ok=True)
    if args.collect:
        out = collect(folder)
        print(f"{len(out['fits'])} fits collected, {len(out['missing'])} missing; wrote {folder.name}/tree_fits.json")
        return
    if args.base_check:
        chosen = [item for item, _ in saved_fits()]
    elif args.all:
        if not all(row["exact"] for row in base_check(folder)):
            raise SystemExit("The base check has not passed in this run folder: run --base-check first.")
        chosen = slots()
    else:
        parser.error("choose --list, --base-check, --all or --collect")
    tasks = {item["label"]: (item, str(folder)) for item in chosen}
    run_tasks(fit, tasks, args.workers, on_done=lambda name, done: print(*done, flush=True), log=lambda text: print(text, flush=True))
    if args.base_check:
        rows = base_check(folder)
        for row in rows:
            if not row["exact"]:
                print("DIFFERS", row["label"], row.get("same"), flush=True)
        print(f"base check: {sum(bool(row['exact']) for row in rows)} of {len(rows)} repeat the saved records exactly", flush=True)
        raise SystemExit(0 if all(row["exact"] for row in rows) else 1)


if __name__ == "__main__":
    main()

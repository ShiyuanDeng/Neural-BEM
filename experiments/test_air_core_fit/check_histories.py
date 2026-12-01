"""Checks of activity 27 by opus-diagnostic. No solve and no truth.

histories  From the saved step histories of every fit: the core stays 1 in every accepted and trial scene; the host is unchanged
           during curve stages; the curves are unchanged during host refits; each step starts where the last ended; the work is
           within 160; the curve moves are within 22; each host refit is within 3 moves and 12 units; each step frees only its block.
compare    Compare calls.json and scores/ of a fresh copy with the committed ones.
Rules: docs/iterations/recover_multiple_interfaces/27_test_the_air_core_fit/plan.md.
"""
import argparse
import csv
import json
from pathlib import Path

from experiments.test_air_core_fit.air_core_fit import RUN
from experiments.test_seeded_hole import seeded_hole as S


def curves(scene):
    return [(i["id"], i["coefficients"]) for i in scene["interfaces"]]


def histories():
    rows, problems = {}, []
    for case in S.observations():
        receipt = json.loads((RUN/"cases"/case/"result.json").read_text())
        steps, used, previous, found, checked, moved = receipt["steps"], 0, receipt["initial_scene"], [], 0, dict(host=0, curves=0)
        names = [s["step"] for s in steps]
        if names != list(S.STEPS):
            found.append(f"steps {names}")
        for record in steps:
            name, host = record["step"], record["step"].startswith("host")
            if record.get("stop_reason") == "not_run":
                continue
            folder = RUN/"cases"/case/name
            settings = json.loads((folder/"configuration.json").read_text())
            history = json.loads((folder/"result.json").read_text())
            start = record["start"]
            if start != previous:
                found.append(f"{name}: does not start where the last step ended")
            if (settings["free_materials"], settings["free_interfaces"]) != ((["host"], []) if host else ([], ["outer", "inner"])):
                found.append(f"{name}: frees {settings['free_materials']} and {settings['free_interfaces']}")
            scenes = [row["scene"] for row in history["accepted"]+history["trials"] if row.get("scene")]
            checked += len(scenes)
            moved["host" if host else "curves"] += any((s["materials"]["host"] != start["materials"]["host"]) if host else (curves(s) != curves(start))
                                                       for s in scenes)               # the free block does move: the checks are not vacuous
            if any(s["materials"]["core"] != S.AIR for s in scenes):
                found.append(f"{name}: a scene with the core away from 1")
            if host and any(curves(s) != curves(start) for s in scenes):
                found.append(f"{name}: a curve moved during a host refit")
            if not host and any(s["materials"]["host"] != start["materials"]["host"] for s in scenes):
                found.append(f"{name}: the host moved during a curve stage")
            if not host:
                band = int(name[-1])
                if [s["stage"] for s in record["stages"]] != [("warmup_real", "full_real")[band-1]] or set(record["stages"][0]["update_modes"].values()) != {band}:
                    found.append(f"{name}: not the band-{band} stage alone")
            moves = sum(row["status"] == "accepted" for row in history["accepted"])
            if moves != record["accepted_moves"] or history["work"]["work_units"] != record["work_units"]:
                found.append(f"{name}: the receipt and the history disagree")
            limit_moves, limit_work = (S.HOST_MOVES, S.HOST_WORK) if host else (S.MOVES, S.MAX_WORK-used)
            if moves > limit_moves or record["work_units"] > limit_work:
                found.append(f"{name}: {moves} moves and {record['work_units']} units, over {limit_moves} and {limit_work}")
            used += record["work_units"]
            previous = record["scene"]
        curve_moves = sum(s.get("accepted_moves", 0) for s in steps if s["step"].startswith("stage"))
        if receipt["scene"] != previous or receipt["scene"]["materials"]["core"] != S.AIR:
            found.append("the endpoint is not the last step's scene with an air core")
        if used != receipt["fit_work"]["work_units"] or used > S.MAX_WORK or curve_moves > 2*S.MOVES:
            found.append(f"work {used}, curve moves {curve_moves}")
        rows[case] = dict(work_units=used, curve_moves=curve_moves, host_moves=[s.get("accepted_moves") for s in steps if s["step"].startswith("host")],
                          host_work=[s.get("work_units") for s in steps if s["step"].startswith("host")],
                          scenes_checked=checked, steps_where_the_free_block_moved=moved, problems=found)
        problems += [f"{case}: {p}" for p in found]
    record = dict(schema="air-core-history-check/1", fits=len(rows), problems=problems, passed=not problems,
                  largest_work=max(r["work_units"] for r in rows.values()), largest_curve_moves=max(r["curve_moves"] for r in rows.values()),
                  largest_host_moves=max(max(r["host_moves"]) for r in rows.values()), largest_host_work=max(max(r["host_work"]) for r in rows.values()),
                  scenes_checked=sum(r["scenes_checked"] for r in rows.values()),
                  steps_where_the_free_block_moved={k: sum(r["steps_where_the_free_block_moved"][k] for r in rows.values()) for k in ("host", "curves")},
                  rows=rows)
    (RUN/"history_check.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"{len(rows)} fits; problems {len(problems)}; largest work {record['largest_work']}, curve moves {record['largest_curve_moves']}, "
          f"host moves {record['largest_host_moves']}, host work {record['largest_host_work']}; scenes checked {record['scenes_checked']}; "
          f"steps where the free block moved {record['steps_where_the_free_block_moved']} of 80 each")
    for p in problems:
        print(" ", p)


def compare(copy):
    """The fresh copy's calls and scores against the committed ones. The copy's source commit may differ, and the absolute map
    paths in the calls name the copy's folder; those paths are mapped back to the checkout before comparing."""
    differences = []
    mine = json.loads((RUN/"calls.json").read_text())
    text = (copy/RUN.relative_to(S.ROOT)/"calls.json").read_text()
    paths_mapped = text.count(str(copy.resolve()))
    theirs = json.loads(text.replace(str(copy.resolve()), str(S.ROOT)))
    if mine["calls"] != theirs["calls"]:
        differences += [case for case in mine["calls"] if mine["calls"][case] != theirs["calls"].get(case)]
    for name in ("summary.json", "per_observation.csv"):
        a, b = (RUN/"scores"/name).read_text(), (copy/RUN.relative_to(S.ROOT)/"scores"/name).read_text()
        if a != b:
            differences.append(f"scores/{name}")
    with (RUN/"scores/per_observation.csv").open() as handle:
        decisions = sum(1 for _ in csv.DictReader(handle))
    record = dict(schema="air-core-fresh-copy-check/1", copy=str(copy), calls_same=mine["calls"] == theirs["calls"],
                  source_commit_committed=mine["source_commit"], source_commit_copy=theirs["source_commit"], rows=decisions,
                  absolute_paths_mapped_from_the_copy=paths_mapped,
                  differences=differences, passed=not differences)
    (RUN/"fresh_copy_check.json").write_text(json.dumps(record, indent=1)+"\n")
    print(json.dumps({k: v for k, v in record.items() if k != "copy"}, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("histories", "compare"))
    parser.add_argument("--copy", type=Path)
    args = parser.parse_args()
    histories() if args.check == "histories" else compare(args.copy)

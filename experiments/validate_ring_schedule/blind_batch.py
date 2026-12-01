"""The blind side of activity 18: lock the method, fit the anonymous files, sign the cavity calls.

This process reads the release manifest and the twenty anonymous inputs only. It never opens the archive,
the sealed cohort file or any truth. Rules:
docs/iterations/recover_multiple_interfaces/18_validate_the_revised_schedule/plan.md.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-01_validate_the_revised_schedule"
SCHEDULES = ("original", "moves33", "nodes128")
TOPOLOGIES = dict(outer_only="outer_only", outer_plus_nested="nested")
SETTINGS = dict(                                             # settings hashes of the pinned starts and schedules, from activities 16 and 17
    original=dict(outer_only="78c2d66e7f21a8a65e801ca783c2d71c18e0fd7eb8e16e47f2674c5bdf6843a9",
                  outer_plus_nested="fb1033aeca96dffb3f8989f017f5c31fbe11a372913414ecaa89b153a7b84e2e"),
    moves33=dict(outer_only="02212e7be0ff322d27e45517d82a0f50ebdcf2cb68ba5218c3d59db57c0fb065",
                 outer_plus_nested="3a766caf473ca9a45909216507da2fce2d147b32cc149059933f12680aad50de"),
    nodes128=dict(outer_only=None, outer_plus_nested="b738e7722d83c1d3196ff039861d4966b398150c4e3f98c16cb57072e66ff540"))
CODE = ("experiments/diagnose_ring_recovery/fit_hypothesis.py", "experiments/revise_ring_schedule/schedule_fit.py",
        "experiments/replicate_ring_recovery/cavity_call.py", "experiments/revise_ring_schedule/evaluate.py",
        "experiments/validate_ring_schedule/blind_batch.py")
SECONDARY_RULE = ("For nodes128 only: the same two endpoints and held-back replays give two calls. One uses the rule as it stands. "
                  "The other differs only in testing enclosure and clearance at 128 nodes. Nothing else changes.")
REFINEMENT = ("For nodes128 only: after both calls are made, each usable endpoint is replayed once on the held-back receivers at 256 nodes. "
              "The result is reported and changes no call. A failed replay is recorded and leaves the call as it was.")
VERDICT = ("Compare false holes over both conditions first, then scenes succeeding on the clean rows, original against moves33; "
           "the eight-row table of the activity 18 plan gives exactly one verdict.")
RULE = ("YES only if both endpoints and their held-back replays are usable; core <= 1.15 and (core-1) < 0.5*(host-1) with host > 1; "
        "inner curve validly enclosed with positive clearance slack at 64 nodes and equal-area radius >= 0.10 m; "
        "held-back gain > 0.02 and > 0.10 of the outer-only misfit. Selected map: nested on YES, outer-only on NO.")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def release():
    return json.loads((RUN/"release_manifest.json").read_text())


def lock():
    from experiments.revise_ring_schedule.schedule_fit import schedule
    settings = json.loads(json.dumps(SETTINGS))
    reference = ROOT/"results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/arms/nodes128/r1401/outer_only/result.json"
    settings["nodes128"]["outer_only"] = json.loads(reference.read_text())["settings_sha256"]
    record = dict(schema="ring-validation-method-lock/1", written_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  roles=dict(original="matched baseline", moves33="primary challenger, frozen in activity 17",
                             nodes128="secondary mesh diagnostic; the same endpoints called with clearance at 64 and at 128 nodes"),
                  schedules={name: schedule(name) for name in SCHEDULES}, settings_sha256=settings, cavity_rule=RULE,
                  secondary_call_rule=SECONDARY_RULE, refinement_protocol=REFINEMENT, primary_verdict_rule=VERDICT,
                  frozen_revision_sha256=sha(ROOT/"results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/frozen_revision.json"),
                  failure_policy="A fit whose settings hash differs, or that failed, is unusable. A failed nested fit gives NO with the outer map. "
                                 "A failed outer fit gives NO with a failed selection and no substitute. No retry for a scientific failure.",
                  code_sha256={path: sha(ROOT/path) for path in CODE},
                  invocation="python -B -m experiments.revise_ring_schedule.schedule_fit --schedule NAME --input OBS --input-sha256 SHA "
                             "--hypothesis outer_only|nested --output OUT")
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method_lock.json").write_text(json.dumps(record, indent=1)+"\n")
    print("method lock sha256", sha(RUN/"method_lock.json"))


def launch(job):
    name, case, topology, entry = job
    output = RUN/"cases"/name/case/topology
    if output.exists():
        return dict(schedule=name, case=case, topology=topology, returncode=None, note="exists; not rerun")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-B", "-m", "experiments.revise_ring_schedule.schedule_fit", "--schedule", name, "--input", str(ROOT/entry["file"]),
               "--input-sha256", entry["sha256"], "--hypothesis", TOPOLOGIES[topology], "--output", str(output)]
    env = dict(os.environ, PYTHONPATH="solvers:.", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    return dict(schedule=name, case=case, topology=topology, returncode=done.returncode, started_utc=started,
                finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), stderr=done.stderr[-1500:])


def fit(name):
    locked = json.loads((RUN/"method_lock.json").read_text())
    if any(sha(ROOT/path) != digest for path, digest in locked["code_sha256"].items()):
        raise SystemExit("The code differs from the method lock.")
    jobs = [(name, case, topology, entry) for case, entry in release()["files"].items() for topology in TOPOLOGIES]
    with ThreadPoolExecutor(4) as pool:
        records = list(pool.map(launch, jobs))
    (RUN/"cases"/name/"launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"{name}: {len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def endpoints():
    """Hashes of every map and fit receipt, to be pushed before any held-back receiver is replayed."""
    files = {}
    for name in SCHEDULES:
        for case in release()["files"]:
            for topology in TOPOLOGIES:
                folder = RUN/"cases"/name/case/topology
                files[f"{name}/{case}/{topology}"] = {k: (sha(folder/k) if (folder/k).is_file() else None) for k in ("prediction.npz", "result.json")}
    record = dict(schema="ring-validation-endpoint-freeze/1", method_lock_sha256=sha(RUN/"method_lock.json"),
                  release_manifest_sha256=sha(RUN/"release_manifest.json"), held_back_replayed=False, files=files)
    (RUN/"endpoint_freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    missing = sum(v["prediction.npz"] is None for v in files.values())
    print(f"endpoint freeze: {len(files)} fits, {missing} without a map\nsha256 {sha(RUN/'endpoint_freeze.json')}")


def plain(record):
    """A call or endpoint record without solver objects, ready for JSON."""
    return json.loads(json.dumps({k: v for k, v in record.items() if k != "scene"}, default=float))


def call():
    import numpy as np
    from experiments.reconstruct_single_view.run import read_observation
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint, held_back
    from experiments.revise_ring_schedule.schedule_fit import schedule
    from time import perf_counter
    locked = json.loads((RUN/"method_lock.json").read_text())
    frozen = json.loads((RUN/"endpoint_freeze.json").read_text())["files"]
    receipts = dict(schema="ring-validation-method-receipts/1", method_lock_sha256=sha(RUN/"method_lock.json"),
                    release_manifest_sha256=sha(RUN/"release_manifest.json"), endpoint_freeze_sha256=sha(RUN/"endpoint_freeze.json"),
                    maps={}, calls_sha256={}, call_stage={})
    for name in SCHEDULES:
        nodes, calls = schedule(name)["nodes"], {}
        cost = dict(held_back_forwards=0, call_seconds=0., refinement_forwards=0, refinement_failures=0, refinement_seconds=0.)
        for case, entry in release()["files"].items():
            with np.load(ROOT/entry["file"], allow_pickle=False) as archive:
                _, native, _, _, _, _ = read_observation(archive)
            ends = {}
            for topology in TOPOLOGIES:
                folder = RUN/"cases"/name/case/topology
                started = perf_counter()
                try:                                                  # one failed endpoint or replay must not stop the others
                    if {k: (sha(folder/k) if (folder/k).is_file() else None) for k in ("prediction.npz", "result.json")} != frozen[f"{name}/{case}/{topology}"]:
                        raise ValueError("the map or receipt differs from the endpoint freeze")
                    end = endpoint(folder, native, nodes)
                    cost["held_back_forwards"] += int(bool(end.get("usable")))
                except Exception as error:
                    end = dict(usable=False, reason=f"{type(error).__name__}: {error}")
                cost["call_seconds"] += perf_counter()-started
                if end.get("usable") and end.get("settings_sha256") != locked["settings_sha256"][name][topology]:
                    end.update(usable=False, reason="settings hash differs from the method lock")
                ends[topology] = end
                receipts["maps"][f"{name}/{case}/{topology}"] = dict(
                    map_sha256=end.get("map_sha256"), result_sha256=sha(folder/"result.json") if (folder/"result.json").is_file() else None,
                    usable=end.get("usable"), reason=end.get("reason"), status=end.get("status"), stop_reason=end.get("stop_reason"),
                    accepted_moves=end.get("accepted_moves"), work_units=end.get("work_units"), fit_seconds=end.get("fit_seconds"),
                    geometry_refusals=end.get("geometry_refusals"), stage_reasons=end.get("stage_reasons"), settings_sha256=end.get("settings_sha256"))
            outer, nested = ends["outer_only"], ends["outer_plus_nested"]
            record = dict(primary=plain(make_call(outer, nested)), clearance_at_64=nested.get("clearance"),
                          clearance_at_fit_nodes=nested.get("clearance_at_fit_nodes"))
            if name == "nodes128":                                    # the secondary reading, and the replay at twice the nodes
                record["at_fit_resolution"] = plain(make_call(outer, dict(nested, clearance=nested.get("clearance_at_fit_nodes"),
                                                                          valid_enclosure=nested.get("valid_enclosure_at_fit_nodes", False))))
                record["held_back_at_256_nodes"], record["refinement_errors"] = {}, {}
                for t, e in ends.items():                             # after both calls; a failure here leaves them as they are
                    started = perf_counter()
                    try:
                        record["held_back_at_256_nodes"][t] = held_back(e["scene"], native, 2*nodes) if e.get("usable") else None
                        cost["refinement_forwards"] += int(bool(e.get("usable")))
                    except Exception as error:
                        record["held_back_at_256_nodes"][t], record["refinement_errors"][t] = None, f"{type(error).__name__}: {error}"
                        cost["refinement_failures"] += 1
                    cost["refinement_seconds"] += perf_counter()-started
            calls[case] = plain(record)
        path = RUN/f"calls_{name}.json"
        path.write_text(json.dumps(dict(schema="ring-validation-cavity-calls/1", schedule=name, rule=RULE, calls=calls), indent=1)+"\n")
        receipts["calls_sha256"][name] = sha(path)
        receipts["call_stage"][name] = cost
        print(name, "YES calls:", sum(c["primary"]["cavity"] for c in calls.values()), "of", len(calls),
              "" if name != "nodes128" else f"; at fitted resolution: {sum(c['at_fit_resolution']['cavity'] for c in calls.values())}")
    (RUN/"method_receipts.json").write_text(json.dumps(receipts, indent=1)+"\n")
    print("receipts sha256", sha(RUN/"method_receipts.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("lock")
    commands.add_parser("fit").add_argument("--schedule", required=True, choices=SCHEDULES)
    commands.add_parser("endpoints")
    commands.add_parser("call")
    args = parser.parse_args()
    if args.command == "lock":
        lock()
    elif args.command == "endpoints":
        endpoints()
    elif args.command == "fit":
        fit(args.schedule)
    else:
        call()

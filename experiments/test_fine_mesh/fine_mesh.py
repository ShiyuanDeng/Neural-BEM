"""The blind side of activity 19: lock the two arms, fit the anonymous files, sign the cavity calls.

It reuses the blind pipeline of activity 18 unchanged, with this activity's run folder and two arms.
It never opens the archive, the sealed cohort file or any truth. Rules:
docs/iterations/recover_multiple_interfaces/19_test_the_fine_mesh/plan.md.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from experiments.validate_ring_schedule import blind_batch as B

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-01_test_the_fine_mesh"
ARMS = ("original", "nodes128")
DECISION = dict(original="primary", nodes128="at_fit_resolution")      # which call of the call file decides, per arm
CODE = B.CODE+("experiments/validate_ring_schedule/validation.py", "experiments/test_fine_mesh/fine_mesh.py")
VERDICT = ("Rows tried in order, first that holds: (1) fine mesh has more spurious holes over both conditions: not supported; "
           "(2) fine mesh has at least one spurious hole and no more than the original: zero-spurious-hole target not met, no improvement claimed; "
           "(3) clean gains < losses: worse; (4) clean gains == losses: tie, keep the original; (5) clean gains > losses and noisy gains < losses: mixed; "
           "(6) clean gains > losses, noisy gains >= losses, two-sided exact sign test on clean gains and losses > 0.05: observed improvement on these ten scenes; "
           "(7) as (6) with the exact test <= 0.05: improvement on these ten scenes with exact paired evidence against equal success on this pairing. "
           "A scene succeeds when its ring is found and its copy is kept solid. The scenes are the next ten qualifying zeros, not a random draw.")


def configure():
    B.RUN, B.SCHEDULES = RUN, ARMS


def lock():
    from experiments.revise_ring_schedule.schedule_fit import schedule
    settings = {arm: dict(B.SETTINGS[arm]) for arm in ARMS}
    reference = ROOT/"results/multiple_interfaces/2026-12-01_revise_the_ring_schedule/arms/nodes128/r1401/outer_only/result.json"
    settings["nodes128"]["outer_only"] = json.loads(reference.read_text())["settings_sha256"]
    record = dict(schema="fine-mesh-method-lock/1", written_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  arms=dict(original="64 nodes per curve; the cavity rule as frozen in activity 16, clearance at 64 nodes",
                            nodes128="128 nodes per curve; the same cavity rule with enclosure and clearance tested at 128 nodes"),
                  schedules={arm: schedule(arm) for arm in ARMS}, settings_sha256=settings, deciding_call=DECISION,
                  cavity_rule=B.RULE, fine_mesh_rule=B.SECONDARY_RULE.replace("For nodes128 only: ", "")
                  + " In this activity the call with clearance at 128 nodes decides for the fine mesh; its 64-node call is context only.",
                  refinement_protocol=B.REFINEMENT, verdict_rule=VERDICT,
                  failure_policy="A fit whose settings hash differs, or that failed, is unusable. A failed nested fit gives NO with the outer map. "
                                 "A failed outer fit gives NO with a failed selection and no substitute. No retry for a scientific failure.",
                  code_sha256={path: B.sha(ROOT/path) for path in CODE},
                  invocation="python -B -m experiments.revise_ring_schedule.schedule_fit --schedule original|nodes128 --input OBS --input-sha256 SHA "
                             "--hypothesis outer_only|nested --output OUT")
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method_lock.json").write_text(json.dumps(record, indent=1)+"\n")
    print("method lock sha256", B.sha(RUN/"method_lock.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("lock")
    commands.add_parser("fit").add_argument("--schedule", required=True, choices=ARMS)
    commands.add_parser("endpoints")
    commands.add_parser("call")
    args = parser.parse_args()
    configure()
    if args.command == "lock":
        lock()
    elif args.command == "fit":
        B.fit(args.schedule)
    elif args.command == "endpoints":
        B.endpoints()
    else:
        B.call()

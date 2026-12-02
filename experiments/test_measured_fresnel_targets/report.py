"""Activity 37: the plan's reading rule on the scored rows. Written before any measured row was scored.

Per target and comparator: the fit leads if its mean image error over the views is lower and it is lower on at
least 7 of 8 views (13 of 18). The comparator leads by the same rule the other way. Anything else is "no clear
difference". With another number of shared views the numbers are given and no call is made.
A measured advantage: the fit leads both BIM and MR-CSI on FoamDielInt, and on the registered reading neither
of them leads the fit. If a registered reading reverses a lead, that comparison is "unresolved".
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models.measured_rows import write_json

NEEDED = {8: 7, 18: 13}
REQUIRED = ("bim", "mrcsi")
GROUPS = {"FoamDielInt": "not_touching", "FoamDielExt": "touching", "FoamTwinDiel": "touching"}


def call(fit, other, key):
    """The rule on one metric: (verdict, numbers). ``fit`` and ``other`` map a view to its score row."""
    views = sorted(set(fit) & set(other))
    mine, theirs = np.array([float(fit[v][key]) for v in views]), np.array([float(other[v][key]) for v in views])
    numbers = dict(views=len(views), fit_mean=float(mine.mean()), comparator_mean=float(theirs.mean()),
                   fit_lower_on=int((mine < theirs).sum()), comparator_lower_on=int((theirs < mine).sum()))
    need = NEEDED.get(len(views))
    if need is None:
        return "numbers only", numbers
    if mine.mean() < theirs.mean() and numbers["fit_lower_on"] >= need:
        return "the fit leads", numbers
    if theirs.mean() < mine.mean() and numbers["comparator_lower_on"] >= need:
        return "the comparator leads", numbers
    return "no clear difference", numbers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", type=Path, required=True, help="folder with per_row.csv")
    parser.add_argument("--fit", default="boundary_fit", help="the frozen method's name")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with (args.scores/"per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    field = "target" if "target" in rows[0] else "scene"
    table = {}
    for row in rows:
        table.setdefault(row[field], {}).setdefault(row["method"], {})[int(row["transmitter"])] = row
    reading = {}
    for target, methods in table.items():
        fit = methods[args.fit]
        reading[target] = dict(group=GROUPS.get(target), comparisons={})
        for name, other in sorted(methods.items()):
            if name == args.fit:
                continue
            primary, numbers = call(fit, other, "image_error")
            registered, registered_numbers = call(fit, other, "image_error_registered")
            verdict = primary
            if (primary, registered) in (("the fit leads", "the comparator leads"), ("the comparator leads", "the fit leads")):
                verdict = "unresolved"
            reading[target]["comparisons"][name] = dict(
                verdict=verdict, primary=primary, registered=registered, image_error=numbers,
                image_error_registered=registered_numbers,
                area_error_strongest=call(fit, other, "area_error_strongest")[1],
                area_error_whole=call(fit, other, "area_error_whole")[1],
                failed=dict(fit=sum(r["failed"] == "True" for r in fit.values()),
                            comparator=sum(r["failed"] == "True" for r in other.values())))
    advantage = None
    if "FoamDielInt" in reading and all(name in reading["FoamDielInt"]["comparisons"] for name in REQUIRED):
        verdicts = [reading["FoamDielInt"]["comparisons"][name]["verdict"] for name in REQUIRED]
        advantage = dict(measured_advantage=all(v == "the fit leads" for v in verdicts), verdicts=dict(zip(REQUIRED, verdicts)))
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output/"reading.json", dict(fit=args.fit, rule=__doc__, reading=reading, measured_advantage=advantage))
    for target, entry in reading.items():
        for name, c in entry["comparisons"].items():
            n = c["image_error"]
            print(f"{target:13s} {name:18s} {c['verdict']:22s} fit {n['fit_mean']:.3f} against {n['comparator_mean']:.3f}; "
                  f"fit lower on {n['fit_lower_on']} of {n['views']}; registered {c['image_error_registered']['fit_mean']:.3f} "
                  f"against {c['image_error_registered']['comparator_mean']:.3f}")
    print(json.dumps(advantage))


if __name__ == "__main__":
    main()

"""Activity 37: the plan's reading rule on the scored rows. Fixed before any measured row was scored.

One metric, one target, one comparator: the fit leads if its mean over the shared views is lower and it is lower
on at least 7 of 8 views (13 of 18). The comparator leads by the same rule the other way. Anything else is
"no clear difference". With another number of shared views the numbers are given and no call is made.

Two readings are called this way: the image error, and the image error after registration. **A lead stands only
if both readings give it.** Both "no clear difference" stays that. Any other pair is "unresolved".
A measured advantage: the verdict is "the fit leads" against both BIM and MR-CSI on FoamDielInt.

Means are given per target and per group of the manifest. No mean over all measured rows is formed.
Before reading measured scores it runs the guard of check_before_report.py: the addendum's hashes, and the
external code of the measured comparator runs against the synthetic ones.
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
KEYS = ("image_error", "image_error_registered", "area_error_strongest", "area_error_whole")
GROUP_NAMES = {"not_touching": "nested, walls 19.5 mm apart (FoamDielInt)", "touching": "touching (FoamDielExt, FoamTwinDiel)"}
LEADS = ("the fit leads", "the comparator leads")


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
        return LEADS[0], numbers
    if theirs.mean() < mine.mean() and numbers["comparator_lower_on"] >= need:
        return LEADS[1], numbers
    return "no clear difference", numbers


def verdict(primary, registered):
    """Both readings must agree. A lead on one reading alone is unresolved."""
    if "numbers only" in (primary, registered):
        return "numbers only"
    return primary if primary == registered else "unresolved"


def means(rows, by):
    """Mean, lowest and highest of each score per method and per value of ``by`` (a function of a row)."""
    out = {}
    for row in rows:
        out.setdefault(by(row), {}).setdefault(row["method"], []).append(row)
    return {name: {method: dict(rows=len(group), failed=sum(r["failed"] == "True" for r in group), **{
        key: dict(mean=float(np.mean([float(r[key]) for r in group])), lowest=min(float(r[key]) for r in group),
                  highest=max(float(r[key]) for r in group)) for key in KEYS}) for method, group in sorted(methods.items())}
        for name, methods in sorted(out.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", type=Path, required=True, help="folder with per_row.csv")
    parser.add_argument("--fit", default="boundary_fit", help="the frozen method's name")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, help="the measured inputs manifest; gives each row's group")
    parser.add_argument("--addendum", type=Path, help="freeze_addendum.json; with --maps it runs the guard")
    parser.add_argument("--maps", type=Path, help="the measured maps folder, for the guard")
    parser.add_argument("--unchecked", action="store_true", help="skip the guard; only for manufactured or synthetic scores")
    args = parser.parse_args()
    guard = None
    if not args.unchecked:
        if not (args.addendum and args.maps and args.manifest):
            raise SystemExit("Measured scores need --addendum, --maps and --manifest. Use --unchecked only for other scores.")
        from experiments.test_measured_fresnel_targets.check_before_report import check
        guard = check(args.addendum, args.maps)
    with (args.scores/"per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    field = "target" if "target" in rows[0] else "scene"
    table = {}
    for row in rows:
        table.setdefault(row[field], {}).setdefault(row["method"], {})[int(row["transmitter"])] = row
    reading = {}
    for target, methods in table.items():
        fit = methods[args.fit]
        reading[target] = {}
        for name, other in sorted(methods.items()):
            if name == args.fit:
                continue
            primary, numbers = call(fit, other, "image_error")
            registered, registered_numbers = call(fit, other, "image_error_registered")
            reading[target][name] = dict(
                verdict=verdict(primary, registered), primary=primary, registered=registered, image_error=numbers,
                image_error_registered=registered_numbers,
                area_error_strongest=call(fit, other, "area_error_strongest")[1],
                area_error_whole=call(fit, other, "area_error_whole")[1])
    advantage = None
    if "FoamDielInt" in reading and all(name in reading["FoamDielInt"] for name in REQUIRED):
        verdicts = [reading["FoamDielInt"][name]["verdict"] for name in REQUIRED]
        advantage = dict(measured_advantage=all(v == LEADS[0] for v in verdicts), verdicts=dict(zip(REQUIRED, verdicts)))
    groups = None
    if args.manifest:
        group_of = {case: entry.get("group") for case, entry in json.loads(args.manifest.read_text())["rows"].items()}
        if all(group_of.get(row["case"]) for row in rows):
            groups = {GROUP_NAMES.get(name, name): value for name, value in means(rows, lambda r: group_of[r["case"]]).items()}
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output/"reading.json", dict(
        fit=args.fit, rule=__doc__, guard=guard if guard is not None else "not run: --unchecked",
        reading=reading, measured_advantage=advantage, target_means=means(rows, lambda r: r[field]),
        group_means=groups, note="No mean over all measured rows is formed; the two groups are never pooled."))
    for target, comparisons in reading.items():
        for name, c in comparisons.items():
            n = c["image_error"]
            print(f"{target:13s} {name:18s} {c['verdict']:22s} fit {n['fit_mean']:.3f} against {n['comparator_mean']:.3f}; "
                  f"fit lower on {n['fit_lower_on']} of {n['views']}; registered {c['image_error_registered']['fit_mean']:.3f} "
                  f"against {c['image_error_registered']['comparator_mean']:.3f} ({c['primary']} / {c['registered']})")
    for name, methods in (groups or {}).items():
        print(name, {method: round(m["image_error"]["mean"], 3) for method, m in methods.items()})
    print(json.dumps(advantage))


if __name__ == "__main__":
    main()

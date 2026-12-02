"""Activity 42: the selection rule on every change, from saved maps. No fit.

A change passes if all four hold on a set's 360 rows, image error, against the committed fit's saved maps:
  1. dense discs: the committed fit's error minus the change's, over the 144 rows of +1.0 and +2.0: lower end above zero;
  2. all rows: the same over the 360 rows: lower end above zero;
  3. one-disc guard: on the 120 one-disc rows the change's mean is not above the committed fit's by more than
     0.01, and not by more than 0.02 in any group;
  4. control guard: on the 72 control rows the change's mean is not above the committed fit's by more than 0.01.
Intervals: 95%, 10,000 resamples of the 72 geometries, each with all its rows, seed 20261202. Among those that
pass, the lowest mean over the 360 rows goes on; within 0.005, the one listed first. A combination replaces its
birth change only if the birth change's error minus the combination's also has a lower end above zero.
Area error is tabled beside points 1 and 2 and enters no rule.

Three changes need no fit and are replayed from saved maps: look_ahead and joint_gain (activity 39's runs on
the development rows; activity 40's look-ahead run on the check rows) and look_ahead_no_top, which is the
look-ahead map unless the kept pair's fitted scene had a material at the top of the bound, and then the
committed fit's map (where look-ahead keeps no pair, the two maps are identical).

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/start_bodies_inside_dense_discs/judge.py [--rows check]
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import argparse
import csv
import io
import json

import numpy as np

from experiments.start_bodies_inside_dense_discs import driver as D
from experiments.start_bodies_inside_dense_discs import rows as R
from experiments.test_off_distribution_cylinders.score import score_map

SC = R.SC
RUN_39 = R.RESULTS/"2026-12-02_find_why_the_fit_drops_discs"
BIRTHS, ACCEPTS = ("bounded_disc", "exact_disc", "exact_sizes", "three_starts"), ("look_ahead", "joint_gain", "look_ahead_no_top", "look_ahead_second_split")
REPLAYED = ("look_ahead", "joint_gain", "look_ahead_no_top")
GUARD_ALL, GUARD_GROUP, GUARD_CONTROL, TIE = .01, .02, .01, .005
RESAMPLES, SEED = 10000, 20261202
GROUPS = list(R.GROUPS)
DENSE = [GROUPS.index(g) for g in R.DENSE]


def listed(name):
    """The plan's order: births, then acceptance changes, then combinations."""
    parts = name.split("+")
    return (len(parts), *[(BIRTHS+ACCEPTS).index(p) for p in parts])


def replayed(which, name, group, sid):
    """The map and record of a change that needs no fit, or None where its source run does not exist."""
    if which == "development":
        source = "joint_gain" if name == "joint_gain" else "look_ahead"
        maps, records = R._members(RUN_39/"changes_maps.tar.gz"), R._members(RUN_39/"changes_records.tar.gz")
        image = SC.load_map(io.BytesIO(maps[f"changes/{source}/{group}/{sid}/prediction.npz"]))
        record = json.loads(records[f"changes/{source}/{group}/{sid}/record.json"])
    elif name == "joint_gain":
        return None
    else:
        image, record = R.saved_map(which, "look_ahead", group, sid), R.saved_record(which, "look_ahead", group, sid)
    if name == "look_ahead_no_top":
        attempts = record["attempts"]
        first = next((i for i, a in enumerate(attempts) if a.get("look_ahead") == "kept"), None)
        if first is not None:
            materials = [v for k, v in attempts[first+1]["fit"]["scene"]["materials"].items() if k != "background"]
            if max(materials) >= record["material_bounds"][1]-D.TOP:
                committed = R.saved_record(which, "fit", group, sid)
                return R.saved_map(which, "fit", group, sid), dict(attempts=committed["attempts"], work_units=committed["work_units"],
                                                                    bodies=len(committed["scene"]["interfaces"]) if committed.get("scene") else 0)
    return image, record


def run_map(which, name, group, sid):
    folder = R.RUN/"changes"/name/which/group/sid
    record = SC.read_json(folder/"record.json")
    return (SC.load_map(folder/"prediction.npz") if record["status"] == "ok" else None), record


def available(which):
    names = [n for n in REPLAYED if which == "development" or n != "joint_gain"]
    folder = R.RUN/"changes"
    for path in sorted(folder.glob(f"*/{which}")) if folder.exists() else []:
        done = len(list(path.glob("*/*/record.json")))
        if path.parent.name != "none" and done == 360:
            names.append(path.parent.name)
    return sorted(names, key=listed)


def interval(gain, index, columns=None):
    """Mean of a (geometries, groups) gain over the chosen groups, with the interval over resampled geometries."""
    part = gain if columns is None else gain[:, columns]
    means = part[index].mean(axis=(1, 2))
    return dict(mean=float(part.mean()), low=float(np.percentile(means, 2.5)), high=float(np.percentile(means, 97.5)))


def judge(which):
    scored, scenes = R.scored(which), sorted(R.scenes(which))
    discs = np.array([R.scenes(which)[s]["discs"] for s in scenes])
    index = np.random.default_rng(SEED).integers(0, len(scenes), (RESAMPLES, len(scenes)))

    def saved(method, key):
        return np.array([[float(scored[method, g, s][key]) for g in GROUPS] for s in scenes])
    committed = {key: saved("fit", key) for key in ("image_error", "area_error")}
    out = dict(schema="birth-judgement/1", plan=R.PLAN, rows=which,
               rule=dict(guard_all=GUARD_ALL, guard_group=GUARD_GROUP, guard_control=GUARD_CONTROL, tie=TIE, resamples=RESAMPLES, seed=SEED, dense_groups=list(R.DENSE)),
               reference=dict(committed={g: float(committed["image_error"][:, j].mean()) for j, g in enumerate(GROUPS)}, committed_all=float(committed["image_error"].mean()),
                              april_all=float(saved("april", "image_error").mean()), selector_all=float(saved("selector", "image_error").mean()),
                              april={g: float(saved("april", "image_error")[:, j].mean()) for j, g in enumerate(GROUPS)},
                              selector={g: float(saved("selector", "image_error")[:, j].mean()) for j, g in enumerate(GROUPS)}),
               changes={})
    grids, rows = {}, []
    for name in available(which):
        image, area = np.ones_like(committed["image_error"]), np.ones_like(committed["image_error"])
        facts = dict(failed=0, no_body=0, worse_than_empty=0, first_body_inside=0, work_units=0.)
        for i, sid in enumerate(scenes):
            for j, group in enumerate(GROUPS):
                picture, record = replayed(which, name, group, sid) if name in REPLAYED else run_map(which, name, group, sid)
                truth = R.truth(which, group, sid)
                if picture is None:
                    facts["failed"] += 1                           # scored as the empty map
                    picture = np.ones_like(truth)
                score = score_map(picture, truth)
                image[i, j], area[i, j] = score["image_error"], score["area_error"]
                attempts = record.get("attempts") or []
                born = attempts[0].get("proposal", {}).get("center_m") if attempts else None
                true = R.discs(which, group, sid)
                facts["no_body"] += record.get("bodies", 0) == 0
                facts["worse_than_empty"] += image[i, j] > 1+1e-9
                facts["first_body_inside"] += bool(born is not None and min(np.hypot(*(np.asarray(born)-c))-r for c, r, _ in true) < 0)
                facts["work_units"] += float(record.get("work_units") or 0)
                rows.append(dict(change=name, set=which, group=group, scene=sid, discs=int(discs[i]), image_error=image[i, j], area_error=area[i, j],
                                 committed=committed["image_error"][i, j], bodies=record.get("bodies"), work_units=record.get("work_units")))
        grids[name] = image
        gain, one = committed["image_error"]-image, discs == 1
        dense, everything = interval(gain, index, DENSE), interval(gain, index)
        guard_all = float(image[one].mean()-committed["image_error"][one].mean())
        guard_groups = {g: float(image[one, j].mean()-committed["image_error"][one, j].mean()) for j, g in enumerate(GROUPS)}
        control = float(image[:, 0].mean()-committed["image_error"][:, 0].mean())
        points = dict(dense_discs=bool(dense["low"] > 0), all_rows=bool(everything["low"] > 0),
                      one_disc_guard=bool(guard_all <= GUARD_ALL and max(guard_groups.values()) <= GUARD_GROUP), control_guard=bool(control <= GUARD_CONTROL))
        out["changes"][name] = dict(
            replayed_without_a_fit=name in REPLAYED, mean_image_error=float(image.mean()), mean_area_error=float(area.mean()),
            dense_gain=dense, all_rows_gain=everything, one_disc_change=guard_all, one_disc_change_by_group=guard_groups, control_change=control,
            points=points, passes=all(points.values()),
            area_error=dict(note="reported; it enters no rule", dense_gain=interval(committed["area_error"]-area, index, DENSE),
                            all_rows_gain=interval(committed["area_error"]-area, index)),
            by_group={g: dict(mean=float(image[:, j].mean()), gain=interval(gain, index, [j])) for j, g in enumerate(GROUPS)},
            by_discs={str(c): dict(mean=float(image[discs == c].mean()), committed=float(committed["image_error"][discs == c].mean())) for c in (1, 2, 3)},
            dense_by_discs={str(c): dict(mean=float(image[discs == c][:, DENSE].mean()), committed=float(committed["image_error"][discs == c][:, DENSE].mean())) for c in (1, 2, 3)},
            rows_better=int((gain > 1e-9).sum()), rows_worse=int((gain < -1e-9).sum()), **{k: (float(v) if k == "work_units" else int(v)) for k, v in facts.items()})
    # a combination replaces its birth change only if it also beats it
    for name, block in out["changes"].items():
        parts = name.split("+")
        if len(parts) == 2 and parts[0] in grids:
            over = interval(grids[parts[0]]-grids[name], index)
            block["over_its_birth_change"] = dict(birth=parts[0], gain=over, beats_it=bool(over["low"] > 0))
    passing = [n for n in out["changes"] if out["changes"][n]["passes"]]
    singles = [n for n in passing if "+" not in n or out["changes"][n].get("over_its_birth_change", {}).get("beats_it")]
    best = min((out["changes"][n]["mean_image_error"] for n in singles), default=None)
    out["passing"] = passing
    out["goes_on"] = next((n for n in singles if out["changes"][n]["mean_image_error"] <= best+TIE), None)
    return out, rows


def floors():
    """Step 2: the two floors on the 144 dense rows, beside the committed fit and activity 39's truth-start floor."""
    which, scored = "development", R.scored("development")
    with (RUN_39/"floors/per_row.csv").open() as handle:
        truth_start = {(r["group"], r["scene"]): float(r["floor_image_error"]) for r in csv.DictReader(handle)}
    out = dict(schema="birth-floors/1", plan=R.PLAN, note="they use the truth: what a birth could reach, not what a method does", floors={})
    for floor in D.FLOORS:
        block = {}
        for group in R.DENSE:
            errors, bodies, reasons, discs = [], [], {}, []
            for sid in sorted(R.scenes(which)):
                folder = R.RUN/"floors"/D.name_of(floor=floor)/which/group/sid
                record = SC.read_json(folder/"record.json")
                errors.append(score_map(SC.load_map(folder/"prediction.npz"), R.truth(which, group, sid))["image_error"])
                bodies.append(record["bodies"])
                reasons[record["fit_status"]] = reasons.get(record["fit_status"], 0)+1
                discs.append(R.scenes(which)[sid]["discs"])
            errors, bodies, discs = np.array(errors), np.array(bodies), np.array(discs)
            keys = [(group, s) for s in sorted(R.scenes(which))]
            block[group] = dict(mean=float(errors.mean()), median=float(np.median(errors)), by_discs={str(c): float(errors[discs == c].mean()) for c in (1, 2, 3)},
                                no_body=int((bodies == 0).sum()), how_the_runs_ended=reasons,
                                committed=float(np.mean([float(scored["fit", g, s]["image_error"]) for g, s in keys])),
                                committed_by_discs={str(c): float(np.mean([float(scored["fit", g, s]["image_error"]) for (g, s), d in zip(keys, discs) if d == c])) for c in (1, 2, 3)},
                                truth_start=float(np.mean([truth_start[k] for k in keys])),
                                truth_start_by_discs={str(c): float(np.mean([truth_start[k] for k, d in zip(keys, discs) if d == c])) for c in (1, 2, 3)})
        out["floors"][floor] = block
    SC.write_json(R.RUN/"floors.json", out)
    for floor, block in out["floors"].items():
        for group, b in block.items():
            print(f"{floor:14s} {group}: {b['mean']:.3f} (median {b['median']:.3f}) by discs { {c: round(v, 3) for c, v in b['by_discs'].items()} } | no body {b['no_body']} | {b['how_the_runs_ended']}"
                  f" | committed {b['committed']:.3f} { {c: round(v, 3) for c, v in b['committed_by_discs'].items()} } | truth start {b['truth_start']:.3f} { {c: round(v, 3) for c, v in b['truth_start_by_discs'].items()} }")


def ends(i):
    return f"{i['mean']:+.3f} [{i['low']:+.3f}, {i['high']:+.3f}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", choices=tuple(R.SETS), default="development")
    parser.add_argument("--floors", action="store_true", help="score the two floors of step 2 instead")
    args = parser.parse_args()
    if args.floors:
        return floors()
    out, rows = judge(args.rows)
    folder = R.RUN if args.rows == "development" else R.RUN/"check"
    folder.mkdir(parents=True, exist_ok=True)
    SC.write_json(folder/"judge.json", out)
    with (folder/"changes_per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    ref = out["reference"]
    print(f"{args.rows} rows: committed {ref['committed_all']:.3f} | April {ref['april_all']:.3f} | selector {ref['selector_all']:.3f}")
    print("   committed by group:", {g: round(v, 3) for g, v in ref["committed"].items()})
    for name, b in out["changes"].items():
        print(f"\n{name}{' (replayed, no fit)' if b['replayed_without_a_fit'] else ''}: mean {b['mean_image_error']:.3f} | dense {ends(b['dense_gain'])} | all {ends(b['all_rows_gain'])}"
              f" | one disc {b['one_disc_change']:+.4f} (worst group {max(b['one_disc_change_by_group'].values()):+.4f}) | control {b['control_change']:+.4f} | {b['points']} | PASSES {b['passes']}")
        print("   by group:", {g: round(v["mean"], 3) for g, v in b["by_group"].items()}, "| by discs:", {c: round(v["mean"], 3) for c, v in b["by_discs"].items()},
              "| dense by discs:", {c: round(v["mean"], 3) for c, v in b["dense_by_discs"].items()})
        print(f"   area: dense {ends(b['area_error']['dense_gain'])}, all {ends(b['area_error']['all_rows_gain'])} | better {b['rows_better']} worse {b['rows_worse']} | no body {b['no_body']}"
              f" | worse than empty {b['worse_than_empty']} | first body inside {b['first_body_inside']} | work {b['work_units']:.0f} | failed {b['failed']}"
              + (f" | over its birth change {ends(b['over_its_birth_change']['gain'])}" if "over_its_birth_change" in b else ""))
    print("\npassing:", out["passing"], "| goes on:", out["goes_on"])


if __name__ == "__main__":
    main()

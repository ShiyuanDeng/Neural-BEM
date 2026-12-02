"""Activity 44: the plan's reading rules as code, on the scored rows of one set. No fit, no solve.

Primary (discs) and the shape reading (ellipses): activity 42's four points on the committed fit against
the repaired fit (points.py). Then activity 38's readings, by activity 38's own report.reading: the
repaired fit and the selector on its map take the places of the fit and the selector, and every rule and
margin is that code's. On the ellipse groups the verdicts are that code's and the sentences are the
plan's. One secondary line compares the two selectors. Beside the rules, deciding nothing: the committed
fit and its selector read by the same code, what each fit drew, weak discs, and the gains by axis ratio.

How activity 38's import-time values are set, in order: configure() first (the set, the run folder, the
seeds, the groups, the seven arms: see pipeline.py); then `report` is imported, which fixes its shifted
groups and copies the scene seed into report.SEED; then report.SEED is set back to 20261202, the rules'
resampling seed. report.OURS and report.METHODS are never changed: reading() is given rows in which the
repaired fit is named "fit" and the selector on its map "selector", with the committed pair's rows left
out (views below).

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/read.py [--set discs|ellipses] [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse

import numpy as np

from experiments.test_repaired_birth_blind import pipeline as P
from experiments.test_repaired_birth_blind import points as PT

SC = P.configure()
WHICH = SC.set_of_activity_44
from experiments.test_off_distribution_cylinders import report as RP  # noqa: E402
from experiments.test_off_distribution_cylinders.lock_outputs import require_lock  # noqa: E402

RP.SEED = P.RESAMPLING_SEED                      # report.py takes its seed from the scene seed at import; the rules' is 20261202
if RP.SHIFTED != tuple(g for g in SC.GROUPS if g != "control"):
    raise SystemExit("activity 38's report was imported before the set was chosen.")
PLACES = {"repaired": "fit", "selector_repaired": "selector"}          # this activity's "ours", in activity 38's places
LABEL = {"repaired": {"fit": "repaired fit", "selector": "selector on the repaired fit"},
         "committed": {"fit": "committed fit", "selector": "selector on the committed fit"}}
# the plan's sentences for the ellipse groups: activity 38's speak of discs and of the training distribution
ELLIPSE_WORDS = {"control": "On separated ellipses under the wide bound, ours leads", "keeps": "On dense ellipses ours leads and keeps its error",
                 "rises": "On dense ellipses ours leads, but its own error rises"}
ELLIPSE_NOTE = "on ellipses; fields from the finer pixel solver; the networks were trained on cylinders"
FIRST_MATERIAL = float(np.geomspace(1.0, 5.0, 25)[1])                   # the exact scan's lowest material under the bound 1 to 5: 1.069
read_rows = RP.read_rows


def views(rows):
    """The scored rows as activity 38's report expects them, once per pair of ours."""
    repaired = [dict(r, method=PLACES.get(r["method"], r["method"])) for r in rows if r["method"] not in PLACES.values()]
    committed = [r for r in rows if r["method"] not in PLACES]
    return dict(repaired=repaired, committed=committed)


def ellipse_wording(verdict, group):
    """The plan's sentence for a verdict on an ellipse group; a comparator that failed numerically is named, as in activity 38."""
    if verdict["verdict"] == "advantage":
        text = ELLIPSE_WORDS["control" if group == "control" else "keeps" if verdict.get("keeps") == "keeps" else "rises"]
    else:
        text = RP.PLAIN[verdict["verdict"]]
    failed = [f"{RP.LABEL[c]} failed numerically on {r['numerical_failures']} rows" for c, r in verdict["against"].items()
              if r["reading"] == "the comparator failed numerically"]
    return text+("; "+"; ".join(failed) if failed else "")+f" ({ELLIPSE_NOTE})"


def summary_lines(reading, labels):
    """Both of ours in one line per group, under this activity's names."""
    return {group: "; ".join(f"{labels[ours]}: {verdicts[ours]['wording']}" for ours in RP.OURS)
            for group, verdicts in reading["verdicts"].items()}


def readings(rows, checks_passed, twin=None, which=None):
    """The four points, the secondary line, and activity 38's readings for each pair of ours."""
    which = which or WHICH
    if RP.SEED != P.RESAMPLING_SEED or PT.SEED != P.RESAMPLING_SEED:
        raise SystemExit("The resampling seed is not the rules' 20261202.")
    groups, out = list(SC.GROUPS), {}
    out["primary"] = PT.read(rows, groups, which)
    out["under_selector"] = PT.under_selector(rows, groups)
    for name, view in views(rows).items():
        out[name] = RP.reading(view, checks_passed, twin)
        if which == "ellipses":
            for group, verdicts in out[name]["verdicts"].items():
                for ours in RP.OURS:
                    verdicts[ours]["wording"] = ellipse_wording(verdicts[ours], group)
        out[name]["summary_lines"] = summary_lines(out[name], LABEL[name])
        out[name]["labels"] = LABEL[name]
    out["committed"]["repeat_of_activity_38"] = "the committed pair read by the same code; it enters no headline of this activity"
    return out


def inside_a_true_body(point, scene):
    from experiments.test_repaired_birth_blind import ellipses as EL
    return bool(point is not None and any(EL.inside(point[0], point[1], body) for body in EL.bodies(scene)))


def drawn(run_root, rows):
    """What each fit drew, from its own records, with the truth for one count only: first bodies inside a true body. Diagnostics."""
    scenes = {SC.scene_id(s["geometry"]): s for s in SC.read_json(run_root/"truth_scoring_only/scenes.json")["scenes"]}
    errors = {(r["method"], r["group"], r["scene"]): r["image_error"] for r in rows if r["variant"] == "main"}
    out = {m: dict(rows=0, failed=0, no_body=0, bodies={}, worse_than_an_empty_map=0, first_body_inside_a_true_body=0, work_units=0., seconds=0.) for m in P.FITS}
    births = dict(by_the_exact_scan=0, by_the_first_born_disc=0, first_body_by_the_first_born_disc=0)
    pairs = dict(tried=0, kept=0, refused_at_the_top=0, rows_with_a_kept_pair=0)
    for group in SC.GROUPS:
        for sid, scene in scenes.items():
            records = {"fit": SC.map_folder(run_root, "fit", group, sid)/"result.json", "repaired": SC.map_folder(run_root, "repaired", group, sid)/"record.json"}
            for method, path in records.items():
                block = out[method]
                block["rows"] += 1
                record = SC.read_json(path) if path.exists() else {}
                if record.get("status") in (None, "failed") or not SC.map_file(run_root, method, group, sid).exists():
                    block["failed"] += 1
                    continue
                count = record["bodies"] if method == "repaired" else (len(record["scene"]["interfaces"]) if record.get("scene") else 0)
                attempts = record.get("attempts") or []
                born = attempts[0].get("proposal", {}).get("center_m") if attempts else None
                block["no_body"] += count == 0
                block["bodies"][str(count)] = block["bodies"].get(str(count), 0)+1
                block["worse_than_an_empty_map"] += errors[method, group, sid] > 1+1e-9
                block["first_body_inside_a_true_body"] += inside_a_true_body(born, scene)
                block["work_units"] += float(record.get("work_units") or 0)
                block["seconds"] += float(record.get("seconds") or record.get("wall_seconds") or 0)
                if method == "repaired":
                    births["by_the_exact_scan"] += record["births_by_the_exact_scan"]
                    births["by_the_first_born_disc"] += record["births_by_the_first_born_disc"]
                    births["first_body_by_the_first_born_disc"] += bool(attempts) and attempts[0]["proposal"].get("took") == "bounded_disc"
                    pairs["tried"] += record["pairs_tried"]
                    pairs["kept"] += record["pairs_kept"]
                    pairs["refused_at_the_top"] += record["pairs_refused_at_the_top"]
                    pairs["rows_with_a_kept_pair"] += record["pairs_kept"] > 0
    return dict(note="from each fit's own records; diagnostics. First bodies inside a true body are counted here, at scoring time, and nowhere earlier",
                fits=out, births_of_the_repaired_fit=births, pairs_of_the_repaired_fit=pairs)


def report_items(run_root, rows, which):
    """Beside the rules, deciding nothing: weak discs (discs), and the gains by axis ratio (ellipses)."""
    scenes = {SC.scene_id(s["geometry"]): s for s in SC.read_json(run_root/"truth_scoring_only/scenes.json")["scenes"]}
    errors = {(r["method"], r["group"], r["scene"]): r["image_error"] for r in rows if r["variant"] == "main"}
    out = {}
    if which == "discs":
        weak = [dict(group=group, scene=sid, permittivity=scene["relative_permittivity"][0]+shift,
                     committed=errors["fit", group, sid], repaired=errors["repaired", group, sid])
                for group, (shift, _) in SC.GROUPS.items() for sid, scene in sorted(scenes.items())
                if scene["discs"] == 1 and scene["relative_permittivity"][0]+shift < FIRST_MATERIAL]
        out["weak_discs"] = dict(note=f"one-disc rows whose disc is below {FIRST_MATERIAL:.3f}, the exact scan's first material: the hole of activity 42, looked for on fresh rows",
                                 rows=weak, repaired_worse_by_more_than_0_1=[f"{r['group']}/{r['scene']}" for r in weak if r["repaired"] > r["committed"]+.1])
    else:
        ratio = {sid: float(np.mean(scene["axis_ratio"])) for sid, scene in scenes.items()}
        order = sorted(ratio, key=ratio.get)
        thirds = [order[:len(order)//3], order[len(order)//3:2*len(order)//3], order[2*len(order)//3:]]
        out["gain_by_axis_ratio"] = dict(
            note="geometries in thirds by their mean axis ratio; the committed fit's image error minus the repaired fit's over each third's rows; a description",
            thirds=[dict(geometries=len(part), mean_axis_ratio=float(np.mean([ratio[s] for s in part])) if part else None,
                         gain=float(np.mean([errors["fit", g, s]-errors["repaired", g, s] for s in part for g in SC.GROUPS])) if part else None) for part in thirds])
    return out


def checks_passed(which, format_check, refinement=None):
    """The first condition of an advantage. Discs: the data-format check. Ellipses: that check and the ellipse rows' refinement check, both."""
    if which == "discs":
        return bool(format_check["passed"])
    return bool(format_check["passed"]) and refinement is not None and bool(refinement["passed"])


def ends(i):
    return f"{i['mean']:+.3f} [{i['low']:+.3f}, {i['high']:+.3f}]"


def show(out, which=None):
    which = which or WHICH
    p, s = out["primary"], out["under_selector"]
    print(f"{'PRIMARY' if which == 'discs' else 'SHAPE READING'}: {p['wording']}. Committed {p['committed_mean']:.3f}, repaired {p['repaired_mean']:.3f} over {p['rows']} rows")
    print(f"   1 dense {ends(p['dense_gain'])} | 2 all rows {ends(p['all_rows_gain'])} | 3 one body {p['one_body_change']:+.4f}, by group "
          f"{ {g: round(v, 4) for g, v in p['one_body_change_by_group'].items()} } | 4 control {p['control_change']:+.4f}")
    print(f"   points {p['points']} | rows better {p['rows_better']}, worse {p['rows_worse']}, same {p['rows_same']} | area: dense {ends(p['area_error']['dense_gain'])}, all {ends(p['area_error']['all_rows_gain'])}")
    print("   by group:", {g: ends(v["gain"]) for g, v in p["by_group"].items()})
    print("   by bodies:", {c: (round(v["committed"], 3), round(v["repaired"], 3)) for c, v in p["by_bodies"].items()},
          "| dense, by bodies:", {c: (round(v["committed"], 3), round(v["repaired"], 3)) for c, v in p["dense_by_bodies"].items()})
    print(f"SECONDARY: {s['wording']}. {ends(s['gain'])}; selector on committed {s['selector_on_committed_mean']:.3f}, on repaired {s['selector_on_repaired_mean']:.3f}")
    for name in ("repaired", "committed"):
        block, labels = out[name], out[name]["labels"]
        print(f"\n===== activity 38's readings, {name} pair" + (" (the repeat; no headline)" if name == "committed" else ""))
        for group in SC.GROUPS:
            means = {(labels.get(m) or RP.LABEL[m]): round(block["groups"][group][m]["image_error"]["mean"], 3) for m in RP.METHODS}
            print(f"{group}: {means}")
            print("   SUMMARY:", block["summary_lines"][group])
            for ours in RP.OURS:
                v = block["verdicts"][group][ours]
                print(f"   {labels[ours]}, comparator minus ours:",
                      {RP.LABEL[c]: f"{ends(v['comparator_minus_ours'][c]['image_error'])} {v['against'][c]['reading']}" for c in RP.COMPARATORS})
            if group != "control":
                print("   change from control:", {(labels.get(m) or RP.LABEL[m]): f"{ends(c['image_error'])} {c['verdict']}"
                                                  for m, c in block["change_from_control"][group].items()})
            adds = block["selector_adds_to_fit"][group]
            print(f"   selector adds to its fit: {ends(adds['fit_minus_selector'])} {'yes' if adds['adds'] else 'not shown'}")
    if "drawn" in out:
        d = out["drawn"]
        print("\nwhat the fits drew:", {m: dict(no_body=b["no_body"], bodies=b["bodies"], failed=b["failed"], worse_than_empty=b["worse_than_an_empty_map"],
                                             first_inside=b["first_body_inside_a_true_body"], work=round(b["work_units"])) for m, b in d["fits"].items()})
        print("   births:", d["births_of_the_repaired_fit"], "| pairs:", d["pairs_of_the_repaired_fit"])
    if "report_items" in out:
        print("   report items:", {k: (v.get("rows") if k == "weak_discs" else v.get("thirds")) for k, v in out["report_items"].items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", choices=P.SETS, default="discs")
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    freeze = SC.require_freeze(run_root)
    require_lock(run_root)
    check = SC.read_json(P.run_root_of("discs", args.throwaway)/"format_check.json")
    twin, refinement = {name: block["twin"]["paired_difference"] for name, block in check["networks"].items()}, None
    if WHICH == "ellipses":                                        # both checks: the disc set's data format, and the ellipse rows' refinement
        from experiments.test_repaired_birth_blind.fine_solver import REFINEMENT
        refinement, twin = SC.read_json(run_root/REFINEMENT), None
    passed = checks_passed(WHICH, check, refinement)
    if not args.throwaway and not passed:
        raise SystemExit("A check before the fits failed: nothing is read.")
    rows = read_rows(run_root/"scores/per_row.csv")
    out = readings(rows, passed, twin)
    out["drawn"], out["report_items"] = drawn(run_root, rows), report_items(run_root, rows, WHICH)
    head = dict(plan=P.PLAN, set=WHICH, throwaway=bool(args.throwaway),
                note="three throwaway geometries: the code runs, the numbers are not results" if args.throwaway else None,
                freeze_sha256=SC.file_sha(P.RUN/"freeze.json") if freeze else None,
                checks=dict(passed=passed, format_check=dict(passed=check["passed"], field_control_median=check["field"]["control_median"]["as_stated"],
                                                             networks={k: dict(difference=v["difference"], passes=v["passes"]) for k, v in check["networks"].items()}),
                            refinement_check=None if refinement is None else dict(passed=refinement["passed"], by_group=refinement["by_group"])))
    rules = dict(recovery_line=RP.RECOVERY, keeps_margin=RP.KEEPS, resamples=RP.RESAMPLES, seed=RP.SEED, comparators=list(RP.COMPARATORS),
                 failed_rows_limit=SC.FAILED_ROWS, noise_group_note=RP.NOISE_NOTE, ellipse_note=ELLIPSE_NOTE if WHICH == "ellipses" else None)
    SC.write_json(run_root/"scores/primary.json", dict(
        schema="blind-primary/1", **head, rule=dict(resamples=PT.RESAMPLES, seed=PT.SEED, guard_all=PT.GUARD_ALL, guard_group=PT.GUARD_GROUP, guard_control=PT.GUARD_CONTROL),
        primary=out["primary"], under_selector=out["under_selector"], drawn=out["drawn"], report_items=out["report_items"]))
    SC.write_json(run_root/"scores/reading.json", dict(schema="blind-reading/1", **head, ours=out["repaired"]["labels"], rules=rules, **out["repaired"]))
    SC.write_json(run_root/"scores/reading_committed.json", dict(schema="blind-reading/1", **head, ours=out["committed"]["labels"], rules=rules, **out["committed"]))
    show(out)


if __name__ == "__main__":
    main()

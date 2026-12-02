"""Activity 39, step 1: the cause of each loss of the committed fit on the 360 rows of activity 38. No fit.

It reads the fit's saved records, the saved scores and the discs of those rows. A row is a loss if the
fit's image error is above the April network's. Each loss gets the first cause of the plan's list, and
causes 1 and 2 are split by how the run ended. Facts that can hold together are kept beside the cause.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/find_why_the_fit_drops_discs/causes.py
Rules: docs/iterations/recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/plan.md.
"""
import csv
from collections import Counter

import numpy as np

from experiments.test_off_distribution_cylinders import scenes as SC

RUN = SC.ROOT/"results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs"
PLAN = "docs/iterations/recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/plan.md"
CAUSES = ("nothing returned", "too few bodies", "start", "material at a bound", "local minimum or shape")
ENDINGS = ("held-out refusal after a finished fit", "held-out refusal at the work limit", "work limit, no usable endpoint",
           "collision", "no proposal", "other")
AT_BOUND, START_LIMIT, WORK_CAP = .005, 1.5, 160
WORK_LIMIT = "TRIAL_SOLVE_CAP"


def read_csv(path):
    with open(path) as handle:
        return list(csv.DictReader(handle))


def bodies(record):
    """Centre and material of each kept body."""
    from bem_inverse.region_scene import RegionScene
    if record["scene"] is None:
        return []
    scene = RegionScene.from_record(record["scene"])
    out = []
    for interface in scene.interfaces:
        c = interface.curve.coefficients
        centre = c[len(c)//2]
        out.append(dict(centre=(float(centre.real), float(centre.imag)), material=float(scene.materials[scene.regions[interface.inside]])))
    return out


def inside_a_disc(point, discs):
    return any(np.hypot(point[0]-cx, point[1]-cy) < r for (cx, cy), r in zip(discs["centres_m"], discs["radii_m"]))


def ending(record):
    """How a run that stopped on a refused body ended, and that body's attempt."""
    last = record["attempts"][-1] if record["attempts"] else None
    if last is None or last["accepted"]:
        return None, None
    fit = last.get("fit")
    if fit is None:
        return "no proposal", last
    if record["status"] == "insufficient_receiver_gain":
        return (ENDINGS[1] if fit["stop_reason"] == WORK_LIMIT else ENDINGS[0]), last
    if not (fit.get("bounds") or {}).get("ok", True):
        return "collision", last
    if fit["stop_reason"] == WORK_LIMIT:
        return ENDINGS[2], last
    return "other", last


def main():
    run38 = SC.RUN
    scenes = {SC.scene_id(s["geometry"]): s for s in SC.read_json(run38/"truth_scoring_only/scenes.json")["scenes"]}
    scores = {(r["group"], r["scene"], r["method"]): r for r in read_csv(run38/"scores/per_row.csv") if r["variant"] == "main"}
    low, high = SC.WIDE
    rows = []
    for group, (shift, _) in SC.GROUPS.items():
        for sid, discs in scenes.items():
            record = SC.read_json(SC.map_folder(run38, "fit", group, sid)/"result.json")
            kept, true_values = bodies(record), [v+shift for v in discs["relative_permittivity"]]
            fit_error, april = float(scores[group, sid, "fit"]["image_error"]), float(scores[group, sid, "april"]["image_error"])
            how, refused = ending(record)
            row = dict(group=group, scene=sid, discs=discs["discs"], bodies_kept=len(kept), status=record["status"], work_units=record["work_units"],
                       image_error=fit_error, april_image_error=april, selector_image_error=float(scores[group, sid, "selector"]["image_error"]),
                       loss=fit_error > april, true_values=" ".join(f"{v:.3f}" for v in true_values),
                       kept_values=" ".join(f"{b['material']:.3f}" for b in kept), truth_above_start_limit=max(true_values) > 1+START_LIMIT,
                       how_ended=how or "")
            if refused is not None and "fit" in refused:
                proposal, fit = refused["proposal"], refused["fit"]
                name = f"body{len(fit['scene']['interfaces'])}-material"
                host = 1.0 if proposal["parent"] == "exterior" else None
                jump = proposal["signed_amplitude_m2"]/(np.pi*proposal["radius_m"]**2)
                row.update(refused_update=refused["update"], refused_born_inside_a_true_disc=inside_a_disc(proposal["center_m"], discs),
                           refused_born_material=None if host is None else float(np.clip(host+np.clip(jump, .05*host, START_LIMIT*host), low, high)),
                           refused_reached_material=fit["scene"]["materials"].get(name), refused_fit_stop=fit["stop_reason"],
                           refused_work=fit["work_units"], refused_endpoint_offered=fit["capped_endpoint_offered"],
                           refused_bounds_reason=(fit.get("bounds") or {}).get("reason"),
                           held_out_gains=" ".join(f"{g:.3f}" for g in refused.get("gains", [])),
                           held_out_required=" ".join(f"{g:.3f}" for g in refused.get("required_gains", [])),
                           held_out_groups_passing=sum(g > need for g, need in zip(refused.get("gains", []), refused.get("required_gains", []))))
            first = record["attempts"][0]["proposal"] if record["attempts"] else {}
            if "center_m" in first:
                row["first_born_inside_a_true_disc"] = inside_a_disc(first["center_m"], discs)
            facts = []
            if not kept:
                facts.append(CAUSES[0])
            elif len(kept) < discs["discs"] and how is not None:
                facts.append(CAUSES[1])
            if any(not inside_a_disc(b["centre"], discs) for b in kept):
                facts.append(CAUSES[2])
            if any(min(abs(b["material"]-low), abs(b["material"]-high)) <= AT_BOUND for b in kept):
                facts.append(CAUSES[3])
            row.update(facts="; ".join(facts), main_cause=(facts or [CAUSES[4]])[0] if row["loss"] else "")
            rows.append(row)
    (RUN/"causes").mkdir(parents=True, exist_ok=True)
    with (RUN/"causes/per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

    def block(part):
        losses = [r for r in part if r["loss"]]
        out = dict(rows=len(part), fit_mean=float(np.mean([r["image_error"] for r in part])), april_mean=float(np.mean([r["april_image_error"] for r in part])),
                   losses=len(losses), no_body=sum(r["bodies_kept"] == 0 for r in part), fewer_bodies_than_discs=sum(r["bodies_kept"] < r["discs"] for r in part),
                   causes={}, how_ended={}, first_body_born_outside_every_disc=sum(r.get("first_born_inside_a_true_disc") is False for r in part))
        for cause in CAUSES:
            mine = [r for r in losses if r["main_cause"] == cause]
            out["causes"][cause] = dict(losses=len(mine), mean_if_these_rows_scored_as_april=float(np.mean(
                [r["april_image_error"] if r["loss"] and r["main_cause"] == cause else r["image_error"] for r in part])))
        for how, count in Counter(r["how_ended"] for r in losses if r["main_cause"] in CAUSES[:2]).items():
            mine = [r for r in losses if r["main_cause"] in CAUSES[:2] and r["how_ended"] == how]
            out["how_ended"][how] = dict(losses=count, nothing_returned=sum(r["main_cause"] == CAUSES[0] for r in mine),
                                         born_outside_every_disc=sum(r.get("refused_born_inside_a_true_disc") is False for r in mine),
                                         truth_above_start_limit=sum(r["truth_above_start_limit"] for r in mine),
                                         one_held_out_group_passed=sum(r.get("held_out_groups_passing") == 1 for r in mine),
                                         median_work=float(np.median([r["refused_work"] for r in mine if r.get("refused_work") is not None] or [0])))
        return out

    summary = dict(schema="disc-loss-causes/1", plan=PLAN, definitions=dict(loss="fit image error above the April network's on the row"),
                   all=block(rows), by_group={g: block([r for r in rows if r["group"] == g]) for g in SC.GROUPS},
                   by_discs={str(c): block([r for r in rows if r["discs"] == c]) for c in SC.COUNTS},
                   by_group_and_discs={g: {str(c): block([r for r in rows if r["group"] == g and r["discs"] == c]) for c in SC.COUNTS} for g in SC.GROUPS})
    SC.write_json(RUN/"causes/summary.json", summary)
    for name, b in [("all", summary["all"]), *summary["by_group"].items(), *((f"{c} discs", v) for c, v in summary["by_discs"].items())]:
        print(f"\n{name}: rows {b['rows']} fit {b['fit_mean']:.3f} April {b['april_mean']:.3f} | losses {b['losses']} | no body {b['no_body']} | fewer bodies than discs {b['fewer_bodies_than_discs']} "
              f"| first body born outside every disc {b['first_body_born_outside_every_disc']}")
        print("   causes:", {c: (v["losses"], round(v["mean_if_these_rows_scored_as_april"], 3)) for c, v in b["causes"].items() if v["losses"]})
        for how, v in b["how_ended"].items():
            print(f"   {how}: {v}")


if __name__ == "__main__":
    main()

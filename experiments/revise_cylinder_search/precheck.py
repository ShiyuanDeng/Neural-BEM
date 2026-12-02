"""Activity 35, step 0: a check of change A from saved files. No fit, no forward solve.

For each open row whose run ended because the next body came too close to another, take the last accepted step of
that saved fit that still clears the neighbour, draw it with the solver's `rasterize_scene`, and score it. This says
whether such a body would be a better map than the one returned. It cannot say whether the held-out rule would keep it.
Rules: docs/iterations/recover_multiple_interfaces/35_revise_the_cylinder_search/plan.md.
"""
import csv
import json

import numpy as np

from experiments.diagnose_cylinder_misses import diagnose as D

RUN = D.RESULTS/"2026-12-02_revise_the_cylinder_search"
NODES = 64                                                     # the fit's resolution, as in single_view.py


def main():
    from bem_inverse import RegionScene
    from bem_inverse.inclusion_geometry import endpoint_bounds
    from bem_inverse.single_view import rasterize_scene
    from experiments.reconstruct_single_view.run import read_observation
    import neutral_inputs as N
    groups, cohort = D.sets()
    index = {case: int(case[1:]) for g in groups.values() for case in g["cases"]}
    if set(cohort["final"]["reserve"]) & set(index.values()):
        raise SystemExit("A reserve case is among the open cases.")
    data = N.load_archive()["data"]                            # truth of the 64 open scenes only
    truths = {case: np.asarray(data["epsilon_gt"][i], float) for case, i in index.items()}
    del data
    one = groups["final24"]["cases"][0]
    with np.load(D.FINAL/"inputs/evaluation"/f"{one}.npz", allow_pickle=False) as z:
        _, _, _, background, grid_x, grid_y = read_observation(z)
    rows = []
    for name, group in groups.items():
        for condition in D.CONDITIONS:
            for case in group["cases"]:
                folder = group["fit"](condition, case)
                record = D.read_json(folder/"result.json")
                last = record["attempts"][-1]
                if last["accepted"] or (last.get("fit", {}).get("bounds") or {}).get("reason") != "insufficient_pair_clearance":
                    continue
                truth, bounds, wavelength = truths[case], np.asarray(record["bounds_m"], float), 2*np.pi/record["wavenumber_per_m"]
                steps = D.read_json(folder/"trajectory"/f"update_{last['update']}"/"accepted.json")
                moves = [s for s in steps if s.get("scene") is not None]
                chosen = None
                for position in range(len(moves)-1, -1, -1):     # the last accepted step that still clears the neighbour
                    scene = RegionScene.from_record(moves[position]["scene"])
                    geometry = endpoint_bounds(scene, bounds_m=bounds, wavelength_m=wavelength, resolution=NODES)
                    if geometry["ok"]:
                        chosen = position, scene, geometry
                        break
                returned = D.scores(D.load_map(folder/"prediction.npz"), truth)
                april = D.scores(D.load_map(group["april"](condition, case)), truth)
                row = dict(set=name, condition=condition, case=case, update=last["update"], accepted_steps=len(moves),
                           first_loss=moves[0].get("loss"), last_loss=moves[-1].get("loss"),
                           returned_image_error=returned["image_error"], returned_area_error=returned["area_error"],
                           april_image_error=april["image_error"], april_area_error=april["area_error"], clearing_step=None)
                if chosen is not None:
                    position, scene, geometry = chosen
                    mine = D.scores(np.asarray(rasterize_scene(scene, grid_x, grid_y, background), float), truth)
                    row.update(clearing_step=position, clearing_step_loss=moves[position].get("loss"), pair_slack_m=geometry["pair_slack_m"],
                               step_image_error=mine["image_error"], step_area_error=mine["area_error"],
                               step_better_than_returned=mine["image_error"] < returned["image_error"],
                               step_better_than_april=mine["image_error"] < april["image_error"])
                rows.append(row)
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"precheck.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for condition in D.CONDITIONS:
        part = [r for r in rows if r["condition"] == condition]
        found = [r for r in part if r["clearing_step"] is not None]
        later = [r for r in found if r["clearing_step"] > 0]
        mean = lambda key, group: float(np.mean([r[key] for r in group])) if group else None  # noqa: E731
        summary[condition] = dict(rows_ended_too_close=len(part), with_a_clearing_step=len(found), clearing_step_is_past_the_birth=len(later),
                                  step_better_than_returned=sum(r["step_better_than_returned"] for r in found),
                                  step_better_than_april=sum(r["step_better_than_april"] for r in found),
                                  mean_returned=mean("returned_image_error", found), mean_step=mean("step_image_error", found),
                                  mean_april=mean("april_image_error", found), mean_returned_area=mean("returned_area_error", found),
                                  mean_step_area=mean("step_area_error", found), mean_april_area=mean("april_area_error", found))
    (RUN/"precheck.json").write_text(json.dumps(dict(schema="cylinder-search-precheck/1", note="no fit; the held-out rule is not evaluated here",
                                                     summary=summary), indent=1)+"\n")
    print(json.dumps(summary, indent=1))
    for r in rows:
        if r["condition"] == "clean":
            step = "none" if r["clearing_step"] is None else f"{r['clearing_step']:2d}/{r['accepted_steps']-1:2d} error {r['step_image_error']:.2f}"
            print(f"  {r['set']:8s} {r['case']} update {r['update']} returned {r['returned_image_error']:.2f}  clearing step {step}  April {r['april_image_error']:.2f}")


if __name__ == "__main__":
    main()

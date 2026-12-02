"""Activity 42, step 1: what the pairs kept by look-ahead look like, from saved records. No fit.

Development rows: activity 39's look-ahead run on activity 38's rows. Check rows: activity 40's. For each
kept pair: did the map get better or worse than the committed fit's; were the pair's two bodies born
inside a true disc; how large were the two held-out gains against the rule's thresholds; did a material
end at the top of the bound; how much of the row does the returned scene leave unexplained on all 32
receivers (one forward solve). The check rows are tabled beside the development rows and choose nothing.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/start_bodies_inside_dense_discs/diagnose_pairs.py
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import csv
import json
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.start_bodies_inside_dense_discs import rows as R  # noqa: E402

SC = R.SC
RUN_39 = R.RESULTS/"2026-12-02_find_why_the_fit_drops_discs"
TOP = 0.005                                     # a material this close to the top of the bound has ended on it


def look_ahead_records(which):
    """(group, scene) -> the look-ahead record, and its image error against the committed fit's."""
    if which == "development":
        members = R._members(RUN_39/"changes_records.tar.gz")
        with (RUN_39/"changes_per_row.csv").open() as handle:
            errors = {(r["group"], r["scene"]): (float(r["image_error"]), float(r["committed"])) for r in csv.DictReader(handle) if r["switch"] == "look_ahead"}
        return {key: (json.loads(members[f"changes/look_ahead/{key[0]}/{key[1]}/record.json"]), *errors[key]) for key in errors}
    scored = R.scored(which)
    return {(g, s): (R.saved_record(which, "look_ahead", g, s), float(scored["look_ahead", g, s]["image_error"]), float(scored["fit", g, s]["image_error"]))
            for g, s in R.every_row(which)}


def inside(centre, discs):
    return bool(min(np.hypot(*(np.asarray(centre, float)-c))-r for c, r, _ in discs) < 0)


def main():
    from bem_inverse import single_view as SV
    from bem_inverse.region_scene import RegionScene
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)
    out, pairs = {}, []
    try:
        for which in R.SETS:
            for (group, sid), (record, error, committed) in look_ahead_records(which).items():
                attempts = record["attempts"]
                first = next((i for i, a in enumerate(attempts) if a.get("look_ahead") == "kept"), None)
                if first is None:
                    continue
                refused, partner = attempts[first], attempts[first+1]
                discs = R.discs(which, group, sid)
                obs, _, _, _, _, bound = R.observation(which, group, sid)
                data = obs.scattered.reshape(-1)
                scene = RegionScene.from_record(record["scene"])
                left = float(np.linalg.norm(forward(scene, obs, contrast=None, resolution=SV.NODES).prediction.reshape(-1)-data)/np.linalg.norm(data))
                materials = [v for k, v in partner["fit"]["scene"]["materials"].items() if k != "background"]
                previous = partner["previous_selection_errors"]
                share = [g/p for g, p in zip(partner["gains"], previous)]
                pairs.append(dict(
                    set=which, group=group, scene=sid, discs=len(discs), dense=group in R.DENSE,
                    image_error=error, committed=committed, better=bool(committed-error > 1e-9), worse_than_empty=bool(error > 1+1e-9),
                    bodies_before=sum(a["accepted"] for a in attempts[:first]), bodies_returned=record["bodies"],
                    first_born_inside=inside(refused["proposal"]["center_m"], discs), partner_born_inside=inside(partner["proposal"]["center_m"], discs),
                    refused_groups_passing=sum(g > need for g, need in zip(refused["gains"], refused["required_gains"])),
                    smaller_held_out_share=float(min(share)), larger_held_out_share=float(max(share)),
                    held_out_error_after=float(np.mean(partner["selection_errors"])),
                    material_at_the_top=bool(max(materials) >= bound[1]-TOP), largest_material=float(max(materials)),
                    pair_fit_at_the_work_limit=partner["fit"]["stop_reason"] == SV.TrialSolveCap.code,
                    residual_all_receivers=left, noise_level=R.GROUPS[group][1]))
    finally:
        context.close()
    folder = R.RUN/"pairs"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/"per_pair.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(pairs[0]))
        writer.writeheader()
        writer.writerows(pairs)

    def block(part):
        if not part:
            return dict(pairs=0)
        return dict(pairs=len(part), worse_than_empty=int(sum(p["worse_than_empty"] for p in part)),
                    first_born_inside=int(sum(p["first_born_inside"] for p in part)), partner_born_inside=int(sum(p["partner_born_inside"] for p in part)),
                    both_born_inside=int(sum(p["first_born_inside"] and p["partner_born_inside"] for p in part)),
                    neither_born_inside=int(sum(not p["first_born_inside"] and not p["partner_born_inside"] for p in part)),
                    kept_from_nothing=int(sum(p["bodies_before"] == 0 for p in part)),
                    material_at_the_top=int(sum(p["material_at_the_top"] for p in part)),
                    pair_fit_at_the_work_limit=int(sum(p["pair_fit_at_the_work_limit"] for p in part)),
                    refused_body_had_one_group=int(sum(p["refused_groups_passing"] == 1 for p in part)),
                    median_smaller_held_out_share=float(np.median([p["smaller_held_out_share"] for p in part])),
                    median_held_out_error_after=float(np.median([p["held_out_error_after"] for p in part])),
                    median_residual=float(np.median([p["residual_all_receivers"] for p in part])),
                    median_largest_material=float(np.median([p["largest_material"] for p in part])))

    for which in R.SETS:
        part = [p for p in pairs if p["set"] == which]
        out[which] = {name: dict(all=block([p for p in part if keep(p)]), dense=block([p for p in part if keep(p) and p["dense"]]),
                                 low=block([p for p in part if keep(p) and not p["dense"]]))
                      for name, keep in (("better", lambda p: p["better"]), ("worse", lambda p: not p["better"]))}
    SC.write_json(folder/"summary.json", dict(schema="kept-pairs/1", plan=R.PLAN,
                                              note="the check rows are tabled beside the development rows and choose nothing", **out))
    for which in R.SETS:
        print(f"\n{which} rows:")
        for name in ("better", "worse"):
            for scope in ("all", "low", "dense"):
                print(f"   {name:6s} {scope:5s}", out[which][name][scope])


if __name__ == "__main__":
    main()

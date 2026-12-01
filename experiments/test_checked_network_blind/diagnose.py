"""Activity 32, after unsealing: why the check added holes on sixes and nines and removed them on zeros. No fit, no new map.

From the frozen files only: each stratum's scores/per_observation.csv, verifier/calls.json, cohort_source.json, the frozen network
maps on the held-out inputs, and the truth now open. For every copy row where the checked network (held-out arm) added or removed a
ring-sized hole against the network alone, at the primary reading: the proposed holes, whether each map had a ring-sized hole at the
truth level, the gain and both margins, and the cause. Then per digit: hole size, hole position, how the copy was filled, map level.
Writes scores/transfer_diagnosis.json in the transfer run folder, covering both strata, never pooled.
"""
import csv
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

from experiments.test_checked_network_blind.recount import RESULTS, STRATA, yes
from experiments.test_seeded_hole import seeded_hole as S

OUT = RESULTS/STRATA["transfer"]/"scores/transfer_diagnosis.json"


def ring_sized(mask):
    import released_ring as RR
    return bool(mask.sum() >= RR.MIN_HOLE_PIXELS and ndimage.distance_transform_edt(mask).max() >= RR.MIN_DISC_RADIUS)


def stratum_rows(name):
    from experiments.verify_learned_holes import verify as V
    run = RESULTS/STRATA[name]
    with (run/"scores/per_observation.csv").open() as handle:
        table = list(csv.DictReader(handle))
    by = {(r["method"], r["reading"], r["case"]): r for r in table}
    calls = json.loads((run/"verifier/calls.json").read_text())["calls"]
    cohort = json.loads((run/"cohort_source.json").read_text())
    facts, observations = cohort["scenes"], cohort["observations"]
    truths, grid_x, grid_y = S.truth_of(sorted({o["scene"] for o in observations.values()}))
    x, y = S.axes(grid_x, grid_y)
    gx, gy = np.meshgrid(x, y)
    rows, per_scene = [], {}
    for case, o in observations.items():
        scene = o["scene"]
        t = truths[scene]
        material = t["truth"] > 1.
        centre = np.array([gx[material].mean(), gy[material].mean()])
        radius = float(np.sqrt(material.sum()/np.pi)*abs(x[1]-x[0]))
        air = t["air"]
        offset = (np.array([gx[air].mean(), gy[air].mean()])-centre)/radius
        f = facts[str(scene)]
        per_scene[scene] = dict(digit=by["network", "primary", case]["digit"], air_pixels=f["air_pixels"], level_hole_pixels=f["level_hole_pixels"],
                                peak=f["peak"], fill_value=f["fill_value"], fill_fraction_of_peak_contrast=(f["fill_value"]-1.)/(f["peak"]-1.),
                                air_offset_from_object_centre_in_radii=[float(v) for v in offset], air_offset_up=float(offset[1]))
        if o["object"] != "copy":
            continue
        net, interp, checked = (by[m, "primary", case] for m in ("network", "network_interpolated", "checked_held_out"))
        base_hole, mine_hole = yes(net["copy_hole"]), yes(checked["copy_hole"])
        if base_hole == mine_hole:
            continue
        call = calls[f"held_out/fresh/{case}"]
        with np.load(run/"verifier/maps_held_out/fresh"/f"{case}.npz", allow_pickle=False) as z:
            image = np.asarray(z["relative_permittivity"], float)
        holes, _ = V.proposal(image)
        filled = t["hole"]
        proposed = [dict(pixels=int(h.sum()), ring_sized_at_own_half_peak=ring_sized(h), share_inside_the_filled_region=float((h & filled).sum()/h.sum()),
                         offset_up_in_radii=float((gy[h].mean()-centre[1])/radius)) for h in holes]
        interp_ring_sized, interp_any = yes(interp["copy_hole"]), yes(by["network_interpolated", "strict", case]["copy_hole"])
        if mine_hole:
            cause = ("a cavity call on a hole smaller than ring-sized at the truth level" if call.get("cavity") and not interp_ring_sized else
                     "a cavity call on a ring-sized hole that the network drew only with the interpolated input" if call.get("cavity") else
                     "no cavity call, but the filled map still shows a ring-sized hole at the truth level")
        else:
            cause = ("the check refused a ring-sized hole of the interpolated-input map" if interp_ring_sized else
                     "the interpolated-input map had no ring-sized hole: a change of input, not the check")
        rows.append(dict(change="added" if mine_hole else "removed", case=case, scene=scene, digit=per_scene[scene]["digit"],
                         noise="noisy" if o["noise_level"] > 0 else "clean", proposed_holes=proposed,
                         network_alone_ring_sized_hole_at_truth_level=base_hole, interpolated_map_ring_sized_hole_at_truth_level=interp_ring_sized,
                         interpolated_map_any_hole_at_truth_level=interp_any, call=call.get("cavity"), gain=call.get("gain"),
                         margin_absolute=(call.get("margins") or {}).get("absolute_gain"), margin_relative=(call.get("margins") or {}).get("relative_gain"),
                         map_peak=float(image.max()), proposal_level=float(1+.5*(image.max()-1)), truth_wall_level=float(1+.5*(per_scene[scene]["peak"]-1)),
                         cause=cause))
    copies = {}
    for case, o in observations.items():                 # every copy row of the held-out arm: how often the check calls a cavity, and on what
        if o["object"] == "copy":
            call = calls[f"held_out/fresh/{case}"]
            copies[case] = dict(digit=per_scene[o["scene"]]["digit"], proposed=call.get("holes", 0) > 0, cavity=bool(call.get("cavity")),
                                gain=call.get("gain"), interpolated_ring_sized=yes(by["network_interpolated", "primary", case]["copy_hole"]))
    return rows, per_scene, copies


def summarise(rows, per_scene, copies):
    out = {}
    for d in sorted({s["digit"] for s in per_scene.values()}):
        scenes = [s for s in per_scene.values() if s["digit"] == d]
        mine = [c for c in copies.values() if c["digit"] == d]
        gains = [c["gain"] for c in mine if c["gain"] is not None]
        changed = [r for r in rows if r["digit"] == d]
        out[d] = dict(scenes=len(scenes),
                      median_air_pixels=float(np.median([s["air_pixels"] for s in scenes])),
                      median_level_hole_pixels=float(np.median([s["level_hole_pixels"] for s in scenes])),
                      median_air_offset_up_in_radii=float(np.median([s["air_offset_up"] for s in scenes])),
                      median_air_offset_in_radii=float(np.median([np.hypot(*s["air_offset_from_object_centre_in_radii"]) for s in scenes])),
                      median_fill_fraction_of_peak_contrast=float(np.median([s["fill_fraction_of_peak_contrast"] for s in scenes])),
                      copy_rows=len(mine), copy_rows_with_a_proposed_hole=sum(c["proposed"] for c in mine), copy_rows_called_cavity=sum(c["cavity"] for c in mine),
                      copy_rows_called_cavity_without_a_ring_sized_hole=sum(c["cavity"] and not c["interpolated_ring_sized"] for c in mine),
                      median_copy_gain=float(np.median(gains)) if gains else None,
                      added=sum(r["change"] == "added" for r in changed), removed=sum(r["change"] == "removed" for r in changed),
                      causes={c: sum(r["cause"] == c for r in changed) for c in sorted({r["cause"] for r in changed})})
    return out


def main():
    record = dict(schema="checked-network-hole-diagnosis/1", by="opus-diagnostic", reading="primary: a ring-sized hole at the truth's wall level",
                  arm="checked_held_out against the network alone", strata={})
    for name in ("transfer", "zeros"):
        rows, per_scene, copies = stratum_rows(name)
        record["strata"][name] = dict(rows=rows, by_digit=summarise(rows, per_scene, copies), scenes=per_scene)
        print(f"== {name}: added {sum(r['change'] == 'added' for r in rows)}, removed {sum(r['change'] == 'removed' for r in rows)}")
        for d, s in record["strata"][name]["by_digit"].items():
            print(f"   digit {d}: {json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})}")
    OUT.write_text(json.dumps(record, indent=1, default=float)+"\n")
    print("written", OUT.relative_to(RESULTS.parents[1]))


if __name__ == "__main__":
    main()

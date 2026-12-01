"""Checks A and B of activity 26, on study rows. Forward solves only: no fit, no seed change, no truth.

A  On three study endpoints (the first clean ring, the first clean copy and the first noisy ring in observations() order),
   compare the map's field change with direct solves of 2 cm and 1 cm air discs at three valid pixels each, as the
   made-up test does. The map's minimum pixel is added as a fourth point, beyond the brief.
B  Compute every map and seed a second time, in memory, and compare them with seeds.json and the archived maps.
A and B read no truth. `context` does, for the report only, after the map check: per row, the minimum's distance to the
true air region, how much of that region the map covers, and where the saved solid sits against the true object.
Rules: docs/iterations/recover_multiple_interfaces/26_test_the_seeded_hole/plan.md.
"""
import argparse
import json
import os
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

RADII = (.02, .01)


def predict(scene, given):
    from bem_inverse import make_backend
    from bem_inverse.single_view import EXECUTION
    context, forward = make_backend("nodal_kress", EXECUTION)
    try:
        return forward(scene, given, contrast=None, resolution=S.NODES).prediction.reshape(-1)
    finally:
        context.close()


def first(rows, kind, noisy):
    return next(case for case, o in rows.items() if o["object"] == kind and (o["noise_level"] > 0) == noisy)


def check_a():
    rows = S.observations()
    chosen = dict(clean_ring=first(rows, "ring", False), clean_copy=first(rows, "copy", False), noisy_ring=first(rows, "ring", True))
    started, solves, record = perf_counter(), 0, {}
    for label, case in chosen.items():
        given = S.load(case)
        scene, train = given["solid"], given["train"]
        result = S.sensitivity(scene, train, given["x"], given["y"])
        observed, base = train.scattered.reshape(-1), result["predicted"]
        values = result["values"][result["domain"]]
        allowed = [p for p, centre in enumerate(result["points"]) if S.valid(scene, centre, RADII[0])]
        minimum = int(np.argmin(values))
        picks = dict(first=allowed[0], middle=allowed[len(allowed)//2], last=allowed[-1])
        if minimum in allowed:
            picks["map_minimum"] = minimum
        points = {}
        for name, pixel in picks.items():
            centre, entry = result["points"][pixel], dict(centre_m=[float(v) for v in result["points"][pixel]], map_value=float(values[pixel]))
            for radius in RADII:
                area = np.pi*radius**2
                actual = predict(S.with_hole(scene, centre, radius), train)-base
                solves += 1
                misfit = (np.linalg.norm(base+actual-observed)**2-np.linalg.norm(base-observed)**2)/np.linalg.norm(observed)**2
                entry[f"r{int(radius*100)}cm"] = dict(field_error=float(np.linalg.norm(actual-area*result["field_change"][:, pixel])/np.linalg.norm(actual)),
                                                     misfit_slope=float(misfit/area))
            slope = entry["r1cm"]["misfit_slope"]
            entry["slope_gap_over_map_range"] = float(abs(slope-entry["map_value"])/np.nanmax(abs(values)))
            entry["slope_gap_relative"] = float(abs(slope-entry["map_value"])/abs(entry["map_value"]))
            entry["passes_test_limits"] = bool(entry["r2cm"]["field_error"] < .05 and entry["r1cm"]["field_error"] < entry["r2cm"]["field_error"]/2
                                               and entry["slope_gap_over_map_range"] < .02)
            points[name] = entry
        record[label] = dict(case=case, scene=rows[case]["scene"], object=rows[case]["object"], noise_level=rows[case]["noise_level"],
                             valid_pixels_for_2cm=len(allowed), map_pixels=int(result["domain"].sum()), points=points)
        for name, e in points.items():
            print(f"{label:10s} {case} {name:11s} field error 2 cm {e['r2cm']['field_error']:.4f}, 1 cm {e['r1cm']['field_error']:.4f}; "
                  f"slope map {e['map_value']:+.4f} direct {e['r1cm']['misfit_slope']:+.4f} gap/range {e['slope_gap_over_map_range']:.4f} "
                  f"pass {e['passes_test_limits']}")
    summary = dict(schema="seeded-hole-check-a/1", limits="as test_map_is_the_first_order_effect_of_a_small_air_disc: field error below 5% at 2 cm, "
                   "below half that at 1 cm; 1 cm misfit slope within 2% of the map's largest magnitude", forward_solves=solves,
                   seconds=perf_counter()-started, all_pass=all(e["passes_test_limits"] for r in record.values() for e in r["points"].values()),
                   endpoints=record)
    (S.RUN/"check_a.json").write_text(json.dumps(summary, indent=1)+"\n")
    print("all pass", summary["all_pass"], "| solves", solves, f"| {summary['seconds']:.1f} s")


def check_b():
    seeds = json.loads((S.RUN/"seeds.json").read_text())["rows"]
    started, rows = perf_counter(), {}
    for case in S.observations():
        given = S.load(case)
        result = S.sensitivity(given["solid"], given["train"], given["x"], given["y"])
        found = S.patch_circle(result["values"], result["domain"], given["x"], given["y"])
        seed = S.place(given["solid"], found, result["domain"], given["x"], given["y"])
        with np.load(S.RUN/"maps"/f"{case}.npz", allow_pickle=False) as z:
            saved, domain = z["values"], z["domain"]
        old = seeds[case]
        rows[case] = dict(same_domain=bool(np.array_equal(domain, result["domain"])),
                          largest_map_difference=float(np.nanmax(abs(saved-result["values"]))),
                          same_minimum_pixel=found["minimum_pixel"] == old["minimum_pixel"], minimum_difference=float(abs(found["minimum"]-old["minimum"])),
                          same_patch=found["patch_pixels"] == old["patch_pixels"], same_seed=seed == old["seed"])
    summary = dict(schema="seeded-hole-check-b/1", seconds=perf_counter()-started,
                   all_same=all(r["same_domain"] and r["same_minimum_pixel"] and r["same_patch"] and r["same_seed"] for r in rows.values()),
                   largest_map_difference=max(r["largest_map_difference"] for r in rows.values()),
                   largest_minimum_difference=max(r["minimum_difference"] for r in rows.values()), rows=rows)
    (S.RUN/"check_b.json").write_text(json.dumps(summary, indent=1)+"\n")
    print("all same", summary["all_same"], "| largest map difference", summary["largest_map_difference"],
          "| largest minimum difference", summary["largest_minimum_difference"], f"| {summary['seconds']:.1f} s")


def context():
    from bem_inverse import RegionScene
    seeds = json.loads((S.RUN/"seeds.json").read_text())["rows"]
    truths, grid_x, grid_y = S.truth_of(sorted({s["scene"] for s in seeds.values()}))
    x, y = S.axes(grid_x, grid_y)
    gx, gy = np.meshgrid(x, y)
    rows = {}
    for case, s in seeds.items():
        t = truths[s["scene"]]                       # for a copy, "air" is the ring's air region, filled in the copy
        air, material = t["air"], (t["truth"] if s["object"] == "ring" else t["control"]) > 1.
        with np.load(S.RUN/"maps"/f"{case}.npz", allow_pickle=False) as z:
            domain = z["domain"]
        curve = RegionScene.from_record(json.loads((S.SOURCE/"cases/original"/case/"outer_only/result.json").read_text())["scene"]).interfaces[0].curve
        centre = curve.values(256).mean()
        i, j = s["minimum_pixel"]
        rows[case] = dict(scene=s["scene"], object=s["object"], noise_level=s["noise_level"], minimum_pixel=[i, j], minimum_m=[float(x[j]), float(y[i])],
                          minimum=s["minimum"], minimum_distance_to_true_air_m=float(np.hypot(gx[air]-x[j], gy[air]-y[i]).min()),
                          minimum_in_true_air=bool(air[i, j]), seed_rule=s["seed"]["rule"], seed_centre_m=s["seed"]["centre_m"],
                          true_air_fraction_in_map=float(domain[air].mean()),
                          solid_centre_m=[float(centre.real), float(centre.imag)], true_object_centre_m=[float(gx[material].mean()), float(gy[material].mean())],
                          true_air_centre_m=[float(gx[air].mean()), float(gy[air].mean())])
        r = rows[case]
        r["solid_offset_m"] = [r["solid_centre_m"][k]-r["true_object_centre_m"][k] for k in (0, 1)]
        r["minimum_right_of_solid_centre_m"] = r["minimum_m"][0]-r["solid_centre_m"][0]
    (S.RUN/"map_context.json").write_text(json.dumps(dict(schema="seeded-hole-map-context/1", reads_truth=True, rows=rows), indent=1)+"\n")
    for case, r in sorted(rows.items(), key=lambda kv: (kv[1]["object"], kv[1]["noise_level"], kv[1]["scene"])):
        print(case, r["object"], r["scene"], r["noise_level"], r["minimum_pixel"], r["seed_rule"], "%.3f" % r["minimum"], "min (%.2f, %.2f)" % tuple(r["minimum_m"]), "to air %.3f" % r["minimum_distance_to_true_air_m"],
              "air in map %.2f" % r["true_air_fraction_in_map"], "solid offset (%+.2f, %+.2f)" % tuple(r["solid_offset_m"]),
              "min right of solid centre %+.2f" % r["minimum_right_of_solid_centre_m"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("a", "b", "context"))
    {"a": check_a, "b": check_b, "context": context}[parser.parse_args().check]()

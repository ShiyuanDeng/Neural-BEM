"""Activity 29: tables for the report, from the frozen score files. It changes no score and is not part of the method lock.

Added after the review: a copy whose selection failed is unsuccessful in the locked score, where it sits in the same
column as an observed hole. Here the two are separated: evaluable copies, failed copies, and holes actually drawn.
It also lists the signed rule margins of every fresh row.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind"
MARGINS = ("margin_absolute_held_back_gain", "margin_relative_held_back_gain", "margin_minimum_inner_radius_m", "margin_clearance_slack_m",
           "margin_host_above_background")


def number(value):
    return None if value in ("", None) else float(value)


def main():
    lock = json.loads((RUN/"method_lock.json").read_text())
    with (RUN/"scores/per_observation.csv").open() as handle:
        table = list(csv.DictReader(handle))
    out = dict(schema="air-core-blind-report-tables/1", copies={}, rings={}, margins=[])
    for method, reading in lock["primary_reading"].items():
        level, size = reading.split("/")
        mine = [r for r in table if (r["method"], r["reading"], r["size"]) == (method, level, size)]
        for tag, noisy in (("clean", False), ("noisy", True)):
            part = [r for r in mine if (float(r["noise_level"]) > 0) == noisy]
            copies, rings = [r for r in part if r["object"] == "copy"], [r for r in part if r["object"] == "ring"]
            failed = [r for r in copies if r.get("failed_selection") == "True"]
            missing = [r for r in copies if r.get("missing_output") == "True"]
            evaluable = [r for r in copies if r not in failed and r not in missing]
            out["copies"].setdefault(method, {})[tag] = dict(
                rows=len(copies), evaluable=len(evaluable), failed_selection=len(failed), missing_output=len(missing),
                holes_drawn=sum(r["copy_hole"] == "True" for r in evaluable), hole_scenes=sorted(int(r["scene"]) for r in evaluable if r["copy_hole"] == "True"))
            out["rings"].setdefault(method, {})[tag] = dict(
                rows=len(rings), found=sum(r["ring_found"] == "True" for r in rings),
                failed_selection=sum(r.get("failed_selection") == "True" for r in rings), missing_output=sum(r.get("missing_output") == "True" for r in rings),
                called_cavity=sum(r.get("call") == "True" for r in rings) if method in ("air_core", "two_fit") else None,
                missed_scenes=sorted(int(r["scene"]) for r in rings if r["ring_found"] != "True"))
    for r in table:
        if r["method"] in ("air_core", "two_fit") and r["reading"] == "truth_level":
            out["margins"].append(dict(method=r["method"], case=r["case"], scene=int(r["scene"]), object=r["object"], noise_level=float(r["noise_level"]),
                                       call=r["call"] == "True", selection_status=r["selection_status"], reason=r["reason"],
                                       outcome="found" if r["ring_found"] == "True" else "hole" if r["copy_hole"] == "True" else
                                       ("not found" if r["object"] == "ring" else "kept solid"),
                                       host=number(r.get("host")), outer_held=number(r.get("outer_held")), nested_held=number(r.get("nested_held")),
                                       **{k: number(r.get(k)) for k in MARGINS}))
    thin = [m for m in out["margins"] if m["method"] == "air_core" and m["margin_relative_held_back_gain"] is not None
            and abs(m["margin_relative_held_back_gain"]) < .02]
    out["air_core_rows_within_0.02_of_the_relative_gain_threshold"] = sorted(thin, key=lambda m: abs(m["margin_relative_held_back_gain"]))
    (RUN/"scores/report_tables.json").write_text(json.dumps(out, indent=1)+"\n")
    for method in lock["primary_reading"]:
        c, g = out["copies"][method], out["rings"][method]
        print(f"{method:9s} rings found {g['clean']['found']}/{g['noisy']['found']} of {g['clean']['rows']}; copies evaluable {c['clean']['evaluable']}/{c['noisy']['evaluable']}, "
              f"failed {c['clean']['failed_selection']}/{c['noisy']['failed_selection']}, missing {c['clean']['missing_output']}/{c['noisy']['missing_output']}, "
              f"holes drawn {c['clean']['holes_drawn']}/{c['noisy']['holes_drawn']}")
    print("air-core rows within 0.02 of the relative gain threshold:")
    for m in out["air_core_rows_within_0.02_of_the_relative_gain_threshold"]:
        print(f"  scene {m['scene']} {m['object']} noise {m['noise_level']}: margin {m['margin_relative_held_back_gain']:+.4f}, call {m['call']}, {m['outcome']}")


if __name__ == "__main__":
    main()

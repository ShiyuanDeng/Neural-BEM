"""Tests of the candidate-start driver of activity 04. The last three call the solver with no step allowed.

    PYTHONPATH=solvers:. python -m pytest experiments/join_measured_views/test_candidates.py -q
"""
import json
import os
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"                                      # as the driver, and before numpy loads: one thread a fit

import numpy as np  # noqa: E402

from bem_inverse import single_view as SV  # noqa: E402
from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402


def radius_mm(body):
    return 1e3*J.area_radius(body.curve)


def by(part, target=None, name=None, kind=None):
    return [slot for slot in C.slots() if slot["part"] == part and (target is None or slot["target"] == target)
            and (name is None or slot["name"] == name) and (kind is None or slot["kind"] == kind)]


def test_targets_views_and_the_order_of_the_fitted_rows():
    assert C.TARGETS == dict(FoamDielInt=8, FoamDielExt=8, FoamTwinDiel=18)
    assert C.views("FoamDielInt", 7, (0, 2)) == [7, 1] and C.views("FoamDielInt", 3, (0, 2, 4, 6)) == [3, 5, 7, 1]
    assert C.views("FoamDielExt", 5) == [5, 6, 7, 8, 1, 2, 3, 4]
    assert C.views("FoamTwinDiel", 15) == [15, 16, 17, 18, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    assert all(slot["views"][0] == slot["view"] for slot in C.slots())
    assert all(sorted(slot["views"]) == list(range(1, C.TARGETS[slot["target"]]+1)) for slot in by("part_b"))


def test_the_driver_reads_no_truth():
    source = (J.ROOT/C.MODULE).read_text()
    assert "truth" not in "".join(line for line in source.splitlines() if line.lstrip().startswith(("import ", "from ")))


def test_views_without_a_body_give_no_start():
    empty = [view for view in range(1, 19) if C.saved_scene("FoamTwinDiel", view)[0] is None]
    assert empty == [1, 5, 9, 10]
    assert all(C.build(None, candidate) is None for candidate in C.CANDIDATES)
    assert not [slot for slot in by("part_b", "FoamTwinDiel") if slot["view"] in empty]
    one_body, _ = C.saved_scene("FoamDielInt", 4)
    assert [candidate for candidate in C.CANDIDATES if C.build(one_body, candidate) is not None] == ["own", "lone", "hosted"]


def test_bodies_are_ranked_by_permittivity_then_area():
    """View 1 of FoamDielInt: 17.2 mm and 5.0 mm at the limit 3.2, then 19.0 mm at 1.53."""
    scene, _ = C.saved_scene("FoamDielInt", 1)
    order = C.ranked(scene)
    assert [round(radius_mm(body), 1) for body in order] == [17.2, 5.0, 19.0]
    for target, count in C.TARGETS.items():
        for view in range(1, count+1):
            scene, _ = C.saved_scene(target, view)
            if scene is not None:
                assert C.ranked(scene)[0] is J.densest_interface(scene) and len(C.ranked(scene)) == len(scene.interfaces)


def test_each_candidate_has_its_topology_and_its_host():
    scene, _ = C.saved_scene("FoamDielInt", 1)
    first, second, _ = C.ranked(scene)
    assert C.build(scene, "own") is scene
    assert C.build(scene, "lone").to_record() == J.densest(scene).to_record()
    assert C.build(scene, "hosted").to_record() == J.rod_in_host(scene).to_record()
    two = C.build(scene, "two")
    assert [i.id for i in two.interfaces] == [first.id, second.id] and all(i.outside == two.exterior for i in two.interfaces)
    assert set(two.regions) == {two.exterior, first.inside, second.inside} and len(J.materials(two)) == 2
    for candidate, inside, outside in (("hosted_two", first, second), ("two_hosted", second, first)):
        built = C.build(scene, candidate)
        walls = {i.id: i for i in built.interfaces}
        assert list(walls) == [inside.id, "host-wall", outside.id]
        assert (walls[inside.id].outside, walls["host-wall"].inside, walls["host-wall"].outside) == ("host", "host", built.exterior)
        assert walls[outside.id].outside == built.exterior
        assert walls[inside.id].curve.coefficients.tobytes() == inside.curve.coefficients.tobytes()
        assert walls[outside.id].curve.coefficients.tobytes() == outside.curve.coefficients.tobytes()
        assert np.isclose(J.area_radius(walls["host-wall"].curve), 2*J.area_radius(inside.curve))
        assert np.isclose(J.centre(walls["host-wall"].curve), J.centre(inside.curve))
        assert built.materials[built.regions["host"]] == 1.5 and built.materials[built.regions[built.exterior]] == 1.0
        assert built.materials[built.regions[inside.inside]] == scene.materials[scene.regions[inside.inside]]
        assert built.materials[built.regions[outside.inside]] == scene.materials[scene.regions[outside.inside]]
        assert len(J.materials(built)) == 3
    two_body, _ = C.saved_scene("FoamDielExt", 4)
    assert C.build(two_body, "two").to_record() == two_body.to_record()
    one_body, _ = C.saved_scene("FoamDielExt", 3)
    assert C.build(one_body, "lone").to_record() == one_body.to_record()


def test_part_a_is_32_fits_on_foamdielint():
    slots = by("part_a")
    assert len(slots) == 32 and all(slot["kind"] == "fit" and slot["target"] == "FoamDielInt" for slot in slots)
    assert [slot["name"] for slot in slots] == [arm for arm in ("host_1view", "host_2views", "host_4views", "lone_2views") for _ in range(8)]
    assert {slot["name"]: (len(slot["views"]), slot["start"]) for slot in slots} == dict(
        host_1view=(1, "hosted"), host_2views=(2, "hosted"), host_4views=(4, "hosted"), lone_2views=(2, "lone"))
    assert C.slots()[:32] == tuple(slots)                       # Part A runs first


def test_part_b_counts_before_and_after_the_scene_check():
    """Before the solver's scene check: at most 19, 34 and 53 new fits. After it: 17, 20 and 36."""
    table = C.counts(C.slots())
    total = lambda target, kind: sum(row[kind] for (part, name, _), row in table.items() if (part, name) == ("part_b", target))
    assert [total(t, "fit")+total(t, "no_valid_start") for t in C.TARGETS] == [19, 34, 53]
    assert [total(t, "fit") for t in C.TARGETS] == [17, 20, 36]
    assert [total(t, "pointer") for t in C.TARGETS] == [26, 5, 10]
    assert [total(t, "no_valid_start") for t in C.TARGETS] == [2, 14, 17]
    assert sum(row["fit"] for row in table.values()) == 105     # with the 4 replays: 109 of the 150 allowed
    assert [slot["target"] for slot in by("part_b")] == sorted((slot["target"] for slot in by("part_b")), key=list(C.TARGETS).index)
    print({key: tuple(row.values()) for key, row in table.items()})


def test_same_starts_share_one_fit():
    names = lambda target, name: [slot["view"] for slot in by("part_b", target, name, "pointer")]
    assert names("FoamDielExt", "lone") == [3, 5, 7] and names("FoamDielExt", "two") == [4, 6]
    assert names("FoamTwinDiel", "lone") == [2, 3, 13, 14, 16, 17, 18] and names("FoamTwinDiel", "two") == [6, 11, 12]
    listed = {(s["target"], s["name"], s["view"]): s for s in C.resolved("RUN") if s["part"] == "part_b"}
    assert listed["FoamDielExt", "lone", 3]["points_to"] == "RUN/part_b/FoamDielExt/own/own_tx03"
    assert listed["FoamTwinDiel", "two", 11]["points_to"] == "RUN/part_b/FoamTwinDiel/own/own_tx11"
    for slot in listed.values():
        if slot["kind"] == "pointer" and slot["points_to"].startswith("RUN/"):
            target = listed[slot["target"], slot["same_as"], slot["view"]]
            assert target["kind"] == "fit" and C._start(target)[0].to_record() == C._start(slot)[0].to_record()


def test_foamdielint_reuses_the_fits_of_activity_02():
    listed = {(s["name"], s["view"]): s for s in C.resolved("RUN") if (s["part"], s["target"]) == ("part_b", "FoamDielInt")}
    for candidate, arm in C.REUSED.items():
        for view in range(1, 9):
            slot = listed[candidate, view]
            assert slot["kind"] == "pointer" and slot["points_to"] == f"2026-12-20_join_measured_views/{arm}/{arm}_tx{view:02d}"
            record = json.loads((J.OUT/slot["points_to"]/"record.json").read_text())
            assert record["status"] == "ok" and record["start"]["scene"] == C._start(slot)[0].to_record()
            assert record["views"] == slot["views"]
    assert [view for (name, view), slot in listed.items() if name == "two" and slot["kind"] == "pointer"] == [2, 8]
    assert listed["two", 2]["points_to"] == "2026-12-20_join_measured_views/eight/eight_tx02"   # a two-body scene
    assert listed["lone", 4]["points_to"] == "2026-12-20_join_measured_views/densest/densest_tx04"   # one body: also `own`


def test_a_start_the_solver_refuses_is_listed_and_recorded(tmp_path):
    """View 3 of FoamDielExt holds one 44 mm body: a host of twice that leaves the box."""
    slot = next(s for s in by("part_b", "FoamDielExt", "hosted") if s["view"] == 3)
    assert slot["kind"] == "no_valid_start" and slot["reason"] == "Interface 'host-wall' leaves the geometry domain."
    assert {s["reason"].split(" are too close")[0].split(" intersect")[0].split("'")[0] for s in C.slots() if s["kind"] == "no_valid_start"} <= {
        "Interface ", "Interfaces "}
    scene, _ = C.saved_scene("FoamDielExt", 1)
    assert C.refusal(scene, C.observations("FoamDielExt", range(1, 9))[1]) is None
    done = C.run((slot, str(tmp_path/"hosted_tx03")))
    record = json.loads((tmp_path/"hosted_tx03/record.json").read_text())
    assert done[3] == record["status"] == "no_valid_start" and record["reason"] == slot["reason"]
    assert not (tmp_path/"hosted_tx03/receipts").exists() and not (tmp_path/"hosted_tx03/map.npz").exists()


def test_a_refusal_at_run_time_is_a_refused_start_not_a_failure(tmp_path, monkeypatch):
    def refuse(*args, **kwargs):
        raise ValueError("Interfaces 'a' and 'b' intersect or touch.")
    monkeypatch.setattr(J, "fit", refuse)
    slot = next(s for s in by("part_b", "FoamDielExt", "own") if s["view"] == 1)
    done = C.run((slot, str(tmp_path/"own_tx01")))
    record = json.loads((tmp_path/"own_tx01/record.json").read_text())
    assert done[3] == record["status"] == "no_valid_start" and record["kind"] == "no_valid_start"
    assert record["reason"] == "Interfaces 'a' and 'b' intersect or touch." and "error" not in record


def test_a_pointer_writes_a_record_and_no_fit(tmp_path):
    slot = next(s for s in C.resolved("RUN") if (s["target"], s["name"], s["view"]) == ("FoamDielExt", "lone", 3))
    done = C.run((slot, str(tmp_path/"lone_tx03")))
    record = json.loads((tmp_path/"lone_tx03/record.json").read_text())
    assert done[3] == record["status"] == "pointer" and record["points_to"] == "RUN/part_b/FoamDielExt/own/own_tx03"
    assert sorted(path.name for path in (tmp_path/"lone_tx03").iterdir()) == ["record.json"]
    reused = next(s for s in C.resolved("RUN") if (s["target"], s["name"], s["view"]) == ("FoamDielInt", "hosted", 5))
    C.run((reused, str(tmp_path/"hosted_tx05")))
    assert json.loads((tmp_path/"hosted_tx05/record.json").read_text())["points_to"] == (
        "2026-12-20_join_measured_views/rod_in_host/rod_in_host_tx05")


def test_folders_and_replays(tmp_path):
    slot = next(s for s in by("part_b", "FoamTwinDiel", "hosted_two") if s["kind"] == "fit")
    assert C.folder_of(slot) == Path("part_b/FoamTwinDiel/hosted_two")/f"hosted_two_tx{slot['view']:02d}"
    assert C.folder_of(by("part_a", name="host_2views")[0]) == Path("part_a/FoamDielInt/host_2views/host_2views_tx01")
    assert not set(C.PART_A) & set(C.CANDIDATES)                 # no name means two things
    assert C.REPLAYS == (("FoamDielExt", 1), ("FoamDielExt", 3), ("FoamTwinDiel", 4), ("FoamTwinDiel", 2))
    for target, view in C.REPLAYS:                              # each replay has a saved refit to repeat
        assert (J.SAVED/"maps/boundary_fit"/C.case(target, view)/"receipts/all_rows/result.json").is_file()
    assert not C.replays_exact(tmp_path)
    for target, view in C.REPLAYS:
        folder = tmp_path/"replay"/f"replay_{C.case(target, view)}"
        folder.mkdir(parents=True)
        (folder/"record.json").write_text(json.dumps(dict(exact=(target, view) != C.REPLAYS[-1])))
    assert not C.replays_exact(tmp_path)
    (tmp_path/"replay"/f"replay_{C.case(*C.REPLAYS[-1])}"/"record.json").write_text(json.dumps(dict(exact=True)))
    assert C.replays_exact(tmp_path)


def test_the_fit_of_a_slot_is_activity_02s_fit(tmp_path):
    """No step allowed: the same start and rows through this driver and through run.py give the same record."""
    slot = dict(part="part_b", target="FoamDielInt", name="own", view=4, start="own", views=C.views("FoamDielInt", 4), kind="fit")
    done = C.run((slot, str(tmp_path/"own_tx04"), dict(max_iterations=0)))
    J.run(("eight", 4, str(tmp_path/"eight_tx04"), dict(max_iterations=0)))
    mine = json.loads((tmp_path/"own_tx04/record.json").read_text())
    theirs = json.loads((tmp_path/"eight_tx04/record.json").read_text())
    assert done[3] == "ok", mine.get("error")
    for key in ("views", "cases", "settings", "start", "input_sha256", "stop_reason", "accepted_states", "work_units",
                "geometry_of_last_state", "offered_state", "kept", "kept_reason", "scene", "fit_scene", "bodies",
                "relative_misfit_by_view", "fitted_misfit"):
        assert mine[key] == theirs[key], key
    timeless = lambda stages: [{k: v for k, v in stage.items() if k != "work"} for stage in stages]   # work holds seconds
    assert timeless(mine["stages"]) == timeless(theirs["stages"])
    assert np.array_equal(np.load(tmp_path/"own_tx04/map.npz")["relative_permittivity"],
                          np.load(tmp_path/"eight_tx04/map.npz")["relative_permittivity"])
    assert C.MODULE in mine["source_sha256"] and "experiments/join_measured_views/run.py" in mine["source_sha256"]


def test_a_start_of_foamdielext_runs_on_eight_rows(tmp_path):
    slot = next(s for s in by("part_b", "FoamDielExt", "own") if s["view"] == 1)
    done = C.run((slot, str(tmp_path/"own_tx01"), dict(max_iterations=0)))
    record = json.loads((tmp_path/"own_tx01/record.json").read_text())
    assert done[:4] == ("part_b", "FoamDielExt", "own_tx01", "ok"), record.get("error")
    assert record["cases"][0] == "FoamDielExt_tx01" and record["views"] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert record["settings"]["max_work"] == 1280 and record["kept"] == "start"
    assert [(stage["stage"], len(stage["frequencies_hz"])) for stage in record["stages"]] == [("warmup_real", 1), ("full_real", 8)]
    assert len(record["relative_misfit_by_view"]["start"]) == 8
    saved = np.load(J.SAVED/"maps/boundary_fit/FoamDielExt_tx01/map.npz")["relative_permittivity"]
    assert np.array_equal(np.load(tmp_path/"own_tx01/map.npz")["relative_permittivity"], saved)


def test_a_hosted_two_start_of_foamtwindiel_runs_on_eighteen_rows(tmp_path):
    slot = next(s for s in by("part_b", "FoamTwinDiel", "hosted_two", "fit"))
    clock = perf_counter()
    done = C.run((slot, str(tmp_path/"hosted_two"), dict(max_iterations=0)))
    seconds = perf_counter()-clock
    record = json.loads((tmp_path/"hosted_two/record.json").read_text())
    assert done[3] == "ok", record.get("error")
    assert len(record["views"]) == 18 and record["views"][0] == slot["view"] and record["settings"]["max_work"] == 2880
    assert [(stage["stage"], len(stage["frequencies_hz"])) for stage in record["stages"]] == [("warmup_real", 1), ("full_real", 18)]
    assert len(record["relative_misfit_by_view"]["start"]) == 18 and all(0 < v < 3 for v in record["relative_misfit_by_view"]["start"])
    assert sorted(body["nested"] for body in record["bodies"]) == [False, False, True]
    image = np.load(tmp_path/"hosted_two/map.npz")["relative_permittivity"]
    assert image.shape == (64, 64) and 1.5 in np.unique(image)
    print(f"18-row call with no step allowed, view {slot['view']}: {seconds:.1f} s; resolution {SV.NODES} nodes")

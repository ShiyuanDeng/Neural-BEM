"""Tests of the joint-fit driver. The last two call the solver with no step allowed: a few forward solves.

    PYTHONPATH=solvers:. python -m pytest experiments/join_measured_views/test_run.py -q
"""
import json

import numpy as np

from bem_inverse import single_view as SV
from bem_inverse.errors import TrialSolveCap
from experiments.join_measured_views import run as J
from experiments.test_measured_fresnel_targets import fresnel_rows as R


def test_slots_are_the_plans_48_fits_in_order():
    slots = J.slots()
    assert len(slots) == 48 and len({J.name(*slot) for slot in slots}) == 48
    assert [arm for arm, _ in slots] == [arm for arm in ("one", "two", "four", "eight", "densest", "rod_in_host") for _ in range(8)]
    assert [first for _, first in slots[:8]] == list(range(1, 9))
    assert {arm: J.ARMS[arm][1] for arm in J.ARMS} == dict(one="saved", two="saved", four="saved", eight="saved",
                                                            densest="densest", rod_in_host="rod_in_host")


def test_views_start_with_the_start_view_and_step_by_90_degrees():
    assert J.views("one", 5) == [5]
    assert J.views("two", 7) == [7, 1]
    assert J.views("four", 3) == [3, 5, 7, 1]
    assert J.views("eight", 5) == [5, 6, 7, 8, 1, 2, 3, 4]
    assert J.views("densest", 5) == J.views("rod_in_host", 5) == J.views("eight", 5)
    assert all(J.views(arm, first)[0] == first for arm, first in J.slots())


def test_the_start_is_the_scene_activity_37_scored():
    for view in range(1, 9):
        scene, _ = J.saved_scene(view)
        row = R.read_row(J.SAVED/"inputs"/f"{J.case(view)}.npz")
        x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
        saved = np.load(J.SAVED/"maps/boundary_fit"/J.case(view)/"map.npz")["relative_permittivity"]
        assert np.array_equal(SV.rasterize_scene(scene, x, y, 1.0), saved)
        assert J.materials(scene) == SV._materials(scene)
        assert J.start_scene(view, "saved")[0].to_record() == scene.to_record()


def test_the_densest_body_breaks_a_tie_by_area():
    """View 1's saved scene has two bodies at the upper limit 3.2: one of 17.2 mm and one of 5.0 mm."""
    saved, _ = J.saved_scene(1)
    values = sorted(saved.materials[saved.regions[i.inside]] for i in saved.interfaces)
    assert values[-1] == values[-2] == 3.2
    body = J.densest_interface(saved)
    assert np.isclose(J.area_radius(body.curve), .01716, atol=1e-5) and np.isclose(J.centre(body.curve).real, -.01996, atol=1e-5)
    for view in range(1, 9):
        saved, _ = J.saved_scene(view)
        scene, _ = J.start_scene(view, "densest")
        value = scene.materials[scene.regions[scene.interfaces[0].inside]]
        assert len(scene.interfaces) == 1 and value >= max(saved.materials[saved.regions[i.inside]] for i in saved.interfaces)-J.TIE
        assert scene.materials[scene.regions[scene.exterior]] == 1.0 and len(J.materials(scene)) == 1
        assert 16e-3 < J.area_radius(scene.interfaces[0].curve) < 17.5e-3      # the rod-sized body in every view
    assert J.start_scene(4, "saved")[0].to_record() == J.start_scene(4, "densest")[0].to_record()   # view 4 has one body


def test_the_rod_in_host_start_is_a_valid_nested_scene_built_from_no_truth():
    for view in range(1, 9):
        lone, _ = J.start_scene(view, "densest")
        scene, _ = J.start_scene(view, "rod_in_host")
        rod, host = scene.interfaces
        assert rod.curve.coefficients.tobytes() == lone.interfaces[0].curve.coefficients.tobytes()
        assert (rod.outside, host.inside, host.outside) == ("host", "host", scene.exterior)
        assert np.isclose(J.area_radius(host.curve), 2*J.area_radius(rod.curve)) and np.isclose(J.centre(host.curve), J.centre(rod.curve))
        assert scene.materials[scene.regions["host"]] == 1.5 and scene.materials[scene.regions[scene.exterior]] == 1.0
        assert scene.materials[scene.regions[rod.inside]] == lone.materials[lone.regions[rod.inside]]
        assert len(J.materials(scene)) == 2
        scene.nodes(SV.NODES)                                   # raises unless the rod lies inside the host with room


def test_settings_are_the_single_view_refits_with_work_per_row():
    one, eight = J.settings(1), J.settings(8)
    assert (one["update_modes"], one["resolution"], one["max_iterations"], one["max_work"]) == (2, 64, 16, 160)
    assert one["length_unit_m"] == 1. and one["origin_m"] == 0j and one["execution"] is SV.EXECUTION
    assert np.array_equal(one["bounds_m"], R.BOX_M) and tuple(one["material_bounds"]) == (1.0, 3.2)
    assert eight["max_work"] == 1280 and eight["max_iterations"] == 16
    assert eight.keys() == one.keys()


def test_misfit_reads_the_fitted_views_only():
    values = [.1, .2, .3, .4, .5, .6, .7, .8]
    assert np.isclose(J.misfit(values, [7, 1]), (.7**2+.1**2)/2)
    assert np.isclose(J.misfit(values, [3]), .09)


def test_the_last_admissible_state_is_found_walking_back():
    assert J.last_admissible(5, lambda index: True) == 4
    assert J.last_admissible(5, lambda index: index <= 2) == 2
    assert J.last_admissible(5, lambda index: False) is None
    seen = []
    J.last_admissible(5, lambda index: seen.append(index) or index == 3)
    assert seen == [4, 3]                                       # it stops at the first state that passes


def test_choose_keeps_the_start_unless_an_admissible_state_explains_the_fitted_rows_better():
    assert J.choose(.04, .01, "completed", 0) == ("endpoint", "completed")
    assert J.choose(.04, .01, TrialSolveCap.code, 0) == ("endpoint", "work limit")
    assert J.choose(.04, .01, "completed", 3) == ("earlier", "completed; the last 3 accepted states leave the geometry limits")
    assert J.choose(.04, .04, "completed", 0)[0] == "start"
    assert J.choose(.04, .05, "completed", 2)[0] == "start"
    assert J.choose(.04, np.inf, "completed", None) == ("start", "no accepted state inside the geometry limits")
    assert J.choose(.04, .01, "NUMERICAL_FAILURE", 0)[0] == "start"


def test_replays_must_all_be_exact(tmp_path):
    assert not J.replays_exact(tmp_path)
    for view in range(1, 9):
        folder = tmp_path/"replay"/f"replay_tx{view:02d}"
        folder.mkdir(parents=True)
        (folder/"record.json").write_text(json.dumps(dict(exact=view != 6)))
    assert not J.replays_exact(tmp_path)
    (tmp_path/"replay/replay_tx06/record.json").write_text(json.dumps(dict(exact=True)))
    assert J.replays_exact(tmp_path)


def test_fit_regions_takes_two_rows_of_one_frequency(tmp_path):
    """No step is allowed, so the scene cannot move: the record and the map are the start's."""
    done = J.run(("two", 7, str(tmp_path/"two_tx07"), dict(max_iterations=0)))
    record = json.loads((tmp_path/"two_tx07/record.json").read_text())
    assert done[:2] == ("two_tx07", "ok"), record.get("error")
    assert record["views"] == [7, 1] and record["cases"] == ["FoamDielInt_tx07", "FoamDielInt_tx01"]
    assert record["stop_reason"] == "completed" and record["settings"]["max_work"] == 320
    assert [(stage["stage"], len(stage["frequencies_hz"])) for stage in record["stages"]] == [("warmup_real", 1), ("full_real", 2)]
    assert record["fit_scene"] == record["start"]["scene"] and record["kept"] == "start"
    assert record["kept_reason"] == "fitted rows not explained better than by the start"
    assert len(record["relative_misfit_by_view"]["start"]) == 8 and all(
        0 < value < 2 for value in record["relative_misfit_by_view"]["start"])
    assert np.allclose(record["relative_misfit_by_view"]["start"], record["relative_misfit_by_view"]["offered"], rtol=1e-9)
    saved = np.load(J.SAVED/"maps/boundary_fit/FoamDielInt_tx07/map.npz")["relative_permittivity"]
    assert np.array_equal(np.load(tmp_path/"two_tx07/map.npz")["relative_permittivity"], saved)
    assert sorted(path.name for path in (tmp_path/"two_tx07/receipts").iterdir()) == [
        "accepted.json", "checkpoint.json", "configuration.json", "result.json"]


def test_fit_regions_takes_a_nested_start_on_eight_rows(tmp_path):
    """The rod_in_host start with no step allowed: the solver accepts the nesting and all eight rows."""
    done = J.run(("rod_in_host", 4, str(tmp_path/"rod_in_host_tx04"), dict(max_iterations=0)))
    record = json.loads((tmp_path/"rod_in_host_tx04/record.json").read_text())
    assert done[:2] == ("rod_in_host_tx04", "ok"), record.get("error")
    assert record["views"] == [4, 5, 6, 7, 8, 1, 2, 3] and record["start_kind"] == "rod_in_host"
    assert [(stage["stage"], len(stage["frequencies_hz"])) for stage in record["stages"]] == [("warmup_real", 1), ("full_real", 8)]
    assert [body["nested"] for body in record["bodies"]] == [True, False]
    assert sorted(round(body["relative_permittivity"], 3) for body in record["bodies"]) == [1.5, 3.2]
    image = np.load(tmp_path/"rod_in_host_tx04/map.npz")["relative_permittivity"]
    assert set(np.unique(image)) == {1.0, 1.5, 3.2}

"""Tests of the joint-fit driver. The last one calls the solver with no step allowed: a few forward solves.

    PYTHONPATH=solvers:. python -m pytest experiments/join_measured_views/test_run.py -q
"""
import json

import numpy as np

from bem_inverse import single_view as SV
from bem_inverse.errors import TrialSolveCap
from experiments.join_measured_views import run as J
from experiments.test_measured_fresnel_targets import fresnel_rows as R


def test_slots_are_the_plans_32_fits_in_order():
    slots = J.slots()
    assert len(slots) == 32 and len({J.name(*slot) for slot in slots}) == 32
    assert [arm for arm, _ in slots] == ["one"]*8+["two"]*8+["four"]*8+["eight"]*8
    assert [first for _, first in slots[:8]] == list(range(1, 9))


def test_views_start_with_the_start_view_and_step_by_90_degrees():
    assert J.views("one", 5) == [5]
    assert J.views("two", 7) == [7, 1]
    assert J.views("four", 3) == [3, 5, 7, 1]
    assert J.views("eight", 5) == [5, 6, 7, 8, 1, 2, 3, 4]
    assert all(sorted(J.views("eight", first)) == list(range(1, 9)) for first in range(1, 9))
    assert all(J.views(arm, first)[0] == first for arm, first in J.slots())


def test_the_start_is_the_scene_activity_37_scored():
    for view in range(1, 9):
        scene, _ = J.saved_scene(view)
        row = R.read_row(J.SAVED/"inputs"/f"{J.case(view)}.npz")
        x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
        saved = np.load(J.SAVED/"maps/boundary_fit"/J.case(view)/"map.npz")["relative_permittivity"]
        assert np.array_equal(SV.rasterize_scene(scene, x, y, 1.0), saved)
        assert J.materials(scene) == SV._materials(scene)


def test_the_densest_start_is_the_saved_scenes_densest_body_alone():
    expected = {1: (-.0200, 3.2), 3: (-.0053, 3.1717), 6: (.0081, 2.8453)}   # centre x in metres, permittivity; record.json of activity 37
    for view in range(1, 9):
        saved, _ = J.saved_scene(view)
        scene, _ = J.start_scene(view, "densest")
        assert len(scene.interfaces) == 1 and set(scene.regions) == {saved.exterior, scene.interfaces[0].inside}
        value = scene.materials[scene.regions[scene.interfaces[0].inside]]
        assert value == max(saved.materials[saved.regions[i.inside]] for i in saved.interfaces)
        assert scene.materials[scene.regions[scene.exterior]] == 1.0 and J.materials(scene) == (scene.regions[scene.interfaces[0].inside],)
        if view in expected:
            centre = scene.interfaces[0].curve.coefficients[len(scene.interfaces[0].curve.coefficients)//2]
            assert np.isclose(centre.real, expected[view][0], atol=1e-4) and np.isclose(value, expected[view][1], atol=5e-4)
    assert J.start_scene(4, "saved")[0].to_record() == J.start_scene(4, "densest")[0].to_record()   # view 4 has one body
    assert J.name("eight", 1) == "eight_tx01" and J.name("eight", 1, "densest") == "eight_densest_tx01"
    assert J.group("two") == "two" and J.group("two", "densest") == "two_densest"


def test_settings_are_the_single_view_refits_with_work_per_row():
    one, eight = J.settings(1), J.settings(8)
    assert (one["update_modes"], one["resolution"], one["max_iterations"], one["max_work"]) == (2, 64, 16, 160)
    assert one["length_unit_m"] == 1. and one["origin_m"] == 0j and one["execution"] is SV.EXECUTION
    assert np.array_equal(one["bounds_m"], R.BOX_M) and tuple(one["material_bounds"]) == (1.0, 3.2)
    assert eight["max_work"] == 1280
    assert {key: value for key, value in eight.items() if key != "max_work"}.keys() == one.keys()-{"max_work"}


def test_misfit_reads_the_fitted_views_only():
    values = [.1, .2, .3, .4, .5, .6, .7, .8]
    assert np.isclose(J.misfit(values, [7, 1]), (.7**2+.1**2)/2)
    assert np.isclose(J.misfit(values, [3]), .09)


def test_choose_keeps_the_start_unless_the_fit_explains_the_fitted_rows_better():
    assert J.choose(.04, .01, True, "completed") == ("endpoint", "completed")
    assert J.choose(.04, .01, True, TrialSolveCap.code) == ("endpoint", "work limit, misfit lowered")
    assert J.choose(.04, .04, True, "completed")[0] == "start"
    assert J.choose(.04, .05, True, "completed")[0] == "start"
    assert J.choose(.04, .01, False, "completed")[0] == "start"
    assert J.choose(.04, .01, True, "NUMERICAL_FAILURE")[0] == "start"
    assert J.choose(.04, np.inf, False, "completed")[0] == "start"


def test_fit_regions_takes_two_rows_of_one_frequency(tmp_path):
    """No step is allowed, so the scene cannot move: the record and the map are the start's."""
    done = J.run(("two", 7, str(tmp_path/"two_tx07"), dict(max_iterations=0)))
    record = json.loads((tmp_path/"two_tx07/record.json").read_text())
    assert done[:2] == ("two_tx07", "ok"), record.get("error")
    assert record["views"] == [7, 1] and record["cases"] == ["FoamDielInt_tx07", "FoamDielInt_tx01"]
    assert record["stop_reason"] == "completed" and record["settings"]["max_work"] == 320
    assert [(stage["stage"], len(stage["frequencies_hz"])) for stage in record["stages"]] == [("warmup_real", 1), ("full_real", 2)]
    assert record["fit_scene"] == record["start"]["scene"] and record["kept"] == "start"
    assert len(record["relative_misfit_by_view"]["start"]) == 8 and all(
        0 < value < 2 for value in record["relative_misfit_by_view"]["start"])
    assert np.allclose(record["relative_misfit_by_view"]["start"], record["relative_misfit_by_view"]["fit"], rtol=1e-9)
    saved = np.load(J.SAVED/"maps/boundary_fit/FoamDielInt_tx07/map.npz")["relative_permittivity"]
    assert np.array_equal(np.load(tmp_path/"two_tx07/map.npz")["relative_permittivity"], saved)
    assert sorted(path.name for path in (tmp_path/"two_tx07/receipts").iterdir()) == [
        "accepted.json", "checkpoint.json", "configuration.json", "result.json"]

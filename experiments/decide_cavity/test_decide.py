"""Checks of the decision step and the input gate. No fit is run."""
import json

import numpy as np

from experiments.decide_cavity import decide as D


def endpoint(usable=True, held=.5, core=None, host=2., radius=.3, slack=.05, enclosed=True):
    record = dict(usable=usable, reason=None if usable else "failed, fit_exception", held_back_relative_residual=held if usable else None,
                  map="prediction.npz", map_sha256="0"*64, materials=dict(background=1., host=host))
    if core is not None:
        record["materials"]["core"] = core
        record.update(interfaces=[dict(interface="outer"), dict(interface="inner", equal_area_radius_m=radius, enclosed_area_m2=np.pi*radius**2)],
                      clearance=dict(slack_m=slack), valid_enclosure=enclosed)
    return record


def test_all_tests_pass_gives_cavity_and_the_nested_map():
    result = D.decide(dict(outer_only=endpoint(held=.8), outer_plus_nested=endpoint(held=.3, core=1.0)))
    assert (result["decision"], result["selected_topology"], result["failed_tests"]) == ("cavity", "outer_plus_nested", [])


def test_a_failed_test_is_not_supported_and_keeps_the_outer_map():
    result = D.decide(dict(outer_only=endpoint(held=.8), outer_plus_nested=endpoint(held=.3, core=1.3)))
    assert result["decision"] == "cavity_not_supported" and result["selected_topology"] == "outer_only"
    assert result["failed_tests"] == ["core_ceiling failed"] and "not evidence" in result["meaning"]


def test_a_missing_nested_fit_is_invalid_not_negative():
    result = D.decide(dict(outer_only=endpoint(held=.8), outer_plus_nested=dict(usable=False, reason="FileNotFoundError: result.json")))
    assert result["decision"] == "invalid_fit" and result["selected_topology"] == "outer_only" and "outer_plus_nested" in result["unusable_fits"]


def test_a_failed_outer_fit_is_invalid_with_no_map():
    result = D.decide(dict(outer_only=endpoint(usable=False), outer_plus_nested=endpoint(held=.3, core=1.0)))
    assert result["decision"] == "invalid_fit" and result["selected_topology"] is None


def observation(path, material_range):
    axis = np.linspace(-1., 1., 64)
    angle = 2*np.pi*np.arange(32)/32
    k = 2*np.pi/.75
    np.savez(path, schema="singletx-observation/1", case_id="t0001", dataset="test", release_sha256="0"*64, transmitter_index=0,
             scattered=np.exp(1j*angle), time_convention="exp(-i w t)",
             incident_convention="incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)",
             grid_axis_order="relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); grid_x_m ascends, grid_y_m descends",
             noise=json.dumps(dict(kind="none", level=0.0)), sources_m=np.array([[3., 0.]]), receivers_m=3*np.c_[np.cos(angle), np.sin(angle)],
             wavenumber_per_m=k, frequency_hz=.4e9, wave_speed_m_per_s=3e8, incident_strength=1j*k*376.99, background_relative_permittivity=1.,
             grid_x_m=axis, grid_y_m=-axis, sampling_box_m=np.array([[-1., -1.], [1., 1.]]),
             dataset_relative_permittivity_range=np.array(material_range))
    return path


def test_the_input_gate_accepts_the_native_range_and_refuses_another(tmp_path):
    assert D.check_input(observation(tmp_path/"native.npz", [1., 2.5]))[1] is None
    digest, reason = D.check_input(observation(tmp_path/"cylinder.npz", [1., 1.5]))
    assert digest and "supports the native range" in reason
    assert D.check_input(tmp_path/"missing.npz")[0] is None


def test_an_unsupported_input_writes_a_decision_and_no_fit(tmp_path):
    record = D.run(observation(tmp_path/"cylinder.npz", [1., 1.5]), tmp_path/"out")
    assert record["decision"] == "unsupported_input" and D.EXIT[record["decision"]] == 2
    assert sorted(p.name for p in (tmp_path/"out").iterdir()) == ["decision.json"]

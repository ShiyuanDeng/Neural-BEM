"""Reconstruct an exact-series disk using only the native single-transmitter geometry."""
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from bem_inverse import Observation, PointSourceAcquisition, RegionScene
from bem_inverse.mie_localize import paired_data
from bem_inverse import single_view


BOUNDS = ((-1., -1.), (1., 1.))
TRAINING = [i for i in range(32) if i % 4 != 3]
SELECTION = [i for i in range(32) if i % 4 == 3]


def disk_observation():
    frequency = 4e8
    wave = 2*np.pi*frequency/3e8
    theta = 2*np.pi*np.arange(32)/32
    receivers = 3*np.column_stack((np.cos(theta), np.sin(theta)))
    strength = 1j*wave*120*np.pi
    acquisition = PointSourceAcquisition(receivers[[0]], receivers, strength=strength,
                                         paired=False, allow_coincident_scattered=True)
    sources = np.repeat(acquisition.sources, 32, axis=0)
    field = strength*paired_data(wave, 1.55, [0j], [.15], sources, receivers, cutoff=22)[0, 0]
    return Observation(wave, acquisition, field.reshape(1, 32), frequency)


def test_centered_disk_recovers_positive_contrast_and_maps_only_training_rows(monkeypatch):
    observation = disk_observation()
    mapped_views = []
    original = single_view.inclusion_score

    def track_map(map_observation, *args, **kwargs):
        acquisition = map_observation.acquisition
        used = (acquisition.receivers if acquisition.mask is None else
                acquisition.receivers[np.flatnonzero(acquisition.mask[0])])
        np.testing.assert_array_equal(used, observation.acquisition.receivers[TRAINING])
        np.testing.assert_array_equal(map_observation.scattered.ravel(), observation.scattered.ravel()[TRAINING])
        mapped_views.append(len(used))
        return original(map_observation, *args, **kwargs)

    monkeypatch.setattr(single_view, 'inclusion_score', track_map)
    receipt = single_view.reconstruct_single_view(observation, bounds_m=BOUNDS)
    assert mapped_views and receipt['attempts']
    assert receipt['training_rows'] == TRAINING
    assert sorted(np.asarray(receipt['selection_rows']).ravel()) == SELECTION
    assert receipt['scene'] is not None, receipt['status']
    scene = RegionScene.from_record(receipt['scene'])
    body, = scene.interfaces
    assert body.outside == scene.exterior
    assert scene.materials[scene.regions[body.inside]] > scene.materials[scene.regions[scene.exterior]] > 0.


def test_multiple_transmitters_rejected():
    single = disk_observation()
    receivers = single.acquisition.receivers
    acquisition = PointSourceAcquisition(receivers[[0, 16]], receivers, strength=single.acquisition.strength,
                                         paired=False, allow_coincident_scattered=True)
    observation = Observation(single.wavenumber, acquisition, np.ones((2, 32), complex), single.frequency_hz)
    with pytest.raises(ValueError, match='(?i)(single|one|transmitter)'):
        single_view.reconstruct_single_view(observation, bounds_m=BOUNDS)


def test_ineligible_addition_keeps_last_accepted_image(monkeypatch):
    original = single_view._refine

    def fail_second_proposal(scene, *args):
        if len(scene.interfaces) == 2:
            return scene, dict(ok=False, stop_reason="completed", work_units=1,
                               bounds=dict(ok=False, reason="insufficient_pair_clearance"))
        return original(scene, *args)

    monkeypatch.setattr(single_view, "_refine", fail_second_proposal)
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS)
    assert result["status"] == "ineligible_update"
    assert [a["accepted"] for a in result["attempts"]] == [True, False]
    assert len(result["scene"]["interfaces"]) == 1
    assert result["refit"]["ok"]

def capped_refinements(monkeypatch, *, stop="TRIAL_SOLVE_CAP", change=None, group_errors=(.2, .3)):
    proposal = single_view._birth(None, "exterior", (0., 0.), .15, .005, 1.)
    monkeypatch.setattr(single_view, "_proposal", lambda *args: (proposal, {}))
    monkeypatch.setattr(single_view, "_errors", lambda *args: list(group_errors))

    def fit_regions(initial, observations, **kwargs):
        obs, = observations
        all_rows = obs.scattered.size == 32
        material = initial.regions[initial.interfaces[0].inside]
        scene = replace(initial, materials={**initial.materials, material: initial.materials[material] + .1})
        common = dict(frequencies_hz=[obs.frequency_hz], residual_status="evaluated")
        first = dict(**common, status="initial", step_length=0., loss=.15, scene=initial.to_record())
        last = dict(**common, status="accepted", step_length=1., loss=.10, scene=scene.to_record())
        fit = SimpleNamespace(scene=scene, accepted=[first, last], stop_reason=stop,
                              detail="fabricated stop", work={"work_units": 160})
        if change is not None:
            change(fit, all_rows)
        return fit

    monkeypatch.setattr(single_view, "fit_regions", fit_regions)


@pytest.mark.parametrize(("policy", "stop", "accepted"), [
    ("completed_only", "TRIAL_SOLVE_CAP", False),
    ("last_accepted", "TRIAL_SOLVE_CAP", True),
    ("last_accepted", "NUMERICAL_FAILURE", False),
    ("last_accepted", "TRIAL_WALL_LIMIT", False),
    ("last_accepted", "completed", True),
])
def test_budget_endpoint_is_opt_in_for_work_cap_only(monkeypatch, policy, stop, accepted):
    capped_refinements(monkeypatch, stop=stop)
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS, arm="one", budget_endpoint=policy)
    attempt, = result["attempts"]
    fit = attempt["fit"]
    assert result["budget_endpoint"] == fit["budget_endpoint"] == policy
    assert fit["stop_reason"] == stop and attempt["accepted"] is accepted
    assert fit["capped_endpoint_offered"] is (accepted and stop == "TRIAL_SOLVE_CAP")
    assert fit["capped_endpoint_accepted"] is fit["capped_endpoint_offered"]
    if accepted:
        refit = result["refit"]
        assert refit["capped_endpoint_accepted"] is fit["capped_endpoint_accepted"]
        assert result["scene"] == refit["scene"]
    else:
        assert result["scene"] is None


@pytest.mark.parametrize("defect", ["missing_move", "missing_scene", "mismatch", "nonfinite",
                                    "no_gain", "other_frequency", "bounds"])
def test_unverified_work_cap_endpoint_is_ineligible(monkeypatch, defect):
    def alter(fit, all_rows):
        first, last = fit.accepted
        if defect == "missing_move":
            fit.accepted[:] = [first]
        elif defect == "missing_scene":
            del last["scene"]
        elif defect == "mismatch":
            last["scene"] = first["scene"]
        elif defect == "nonfinite":
            last["loss"] = np.nan
        elif defect == "no_gain":
            last["loss"] = first["loss"]
        elif defect == "other_frequency":
            first["frequencies_hz"] = [2.]
        else:
            interface, = fit.scene.interfaces
            outside = replace(interface, curve=single_view.FourierCurve.circle(.15, center=1.1))
            fit.scene = replace(fit.scene, interfaces=(outside,))
            last["scene"] = fit.scene.to_record()

    capped_refinements(monkeypatch, change=alter)
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS, arm="one",
                                               budget_endpoint="last_accepted")
    fit = result["attempts"][0]["fit"]
    assert result["scene"] is None and result["status"] == "ineligible_update"
    assert fit["stop_reason"] == "TRIAL_SOLVE_CAP"
    assert not fit["capped_endpoint_offered"] and not fit["capped_endpoint_accepted"]


def test_work_cap_offer_still_needs_both_receiver_groups(monkeypatch):
    capped_refinements(monkeypatch, group_errors=(.2, .99))
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS, arm="one",
                                               budget_endpoint="last_accepted")
    fit = result["attempts"][0]["fit"]
    assert result["status"] == "insufficient_receiver_gain" and result["scene"] is None
    assert fit["capped_endpoint_offered"] and not fit["capped_endpoint_accepted"]


def test_work_cap_all_row_refit_needs_its_own_measured_improvement(monkeypatch):
    def alter(fit, all_rows):
        if all_rows:
            fit.accepted[-1]["loss"] = fit.accepted[0]["loss"]

    capped_refinements(monkeypatch, change=alter)
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS, arm="one",
                                               budget_endpoint="last_accepted")
    retained = result["attempts"][0]["fit"]
    assert retained["capped_endpoint_accepted"] and result["scene"] == retained["scene"]
    assert result["refit"]["stop_reason"] == "TRIAL_SOLVE_CAP"
    assert not result["refit"]["capped_endpoint_offered"] and not result["refit"]["capped_endpoint_accepted"]


@pytest.mark.parametrize("arm", ["bounded_raw", "feasible_point", "feasible_disk"])
def test_bounded_single_view_keeps_every_fitted_material_in_range(arm):
    observation = disk_observation()
    result = single_view.reconstruct_single_view(observation, bounds_m=BOUNDS, arm=arm,
                                                  budget_endpoint="last_accepted", material_bounds=(1., 1.5))
    assert result["scene"] is not None
    fits = [attempt["fit"] for attempt in result["attempts"] if "fit" in attempt]
    for fit in [*fits, result["refit"]]:
        assert all(1. <= value <= 1.5 for value in fit["scene"]["materials"].values())
    if arm != "bounded_raw":
        proposal = result["attempts"][0]["proposal"]
        assert 0 < proposal["predicted_fractional_loss_decrease"] <= 1.
        assert 0 < proposal["feasible_material_jump"] <= .5
